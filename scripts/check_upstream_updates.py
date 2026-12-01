#!/usr/bin/env python3
import argparse
import base64
import hashlib
import http.client
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ENRICHED_CATALOG = ROOT / "catalog" / "skills.enriched.json"
SKILLS_DIR = ROOT / "skills" / "default"
WRAPPER_ORIGINS = ROOT / "catalog" / "wrapper-origins.json"
ORIGIN_OVERRIDES = ROOT / "catalog" / "native-origin-overrides.json"
SYNC_BASELINE = ROOT / "catalog" / "upstream-sync-baseline.json"
STAGING_DIR = ROOT / ".upstream-sync-staging"


def load_wrapper_allowlist() -> set[str]:
    """Skills whose upstream URL is a whole repo or docs page (informational
    origin, not a SKILL.md path). We should not flag them as
    metadata_only_root_no_skill_md when the local SKILL.md exists."""
    try:
        data = json.loads(WRAPPER_ORIGINS.read_text(encoding="utf-8"))
        return set(data.get("wrappers", []))
    except FileNotFoundError:
        return set()


WRAPPER_SKILLS = load_wrapper_allowlist()
MAX_ROOT_FILES = 200
MAX_ROOT_BYTES = 2_000_000
EXCLUDED_PARTS = {".git", "node_modules", "__pycache__", ".next", "dist", ".venv", "canvas-fonts"}
ROOT_SYNC_FILE_NAMES = {
    "SKILL.md",
    "GUIDE.md",
    "README.md",
    "README-zh.md",
    "LICENSE",
    "LICENSE.md",
    "requirements.txt",
    "pyproject.toml",
    "package.json",
}
ROOT_SYNC_DIR_NAMES = {"scripts", "references", "examples", "zh"}
TREE_CACHE: dict[tuple[str, str, str], list[dict]] = {}
REPO_META_CACHE: dict[tuple[str, str], dict] = {}
BRANCH_CACHE: dict[tuple[str, str], list[str]] = {}
# Repos that keep older skill layouts on a versioned branch (e.g.
# Leonxlnx/taste-skill v1.9 vs v2). Only these refs are searched when a
# configured path disappears from the default branch.
VERSION_BRANCH_RE = re.compile(r"(^|[-_/])v\d", re.IGNORECASE)
STABLE_BRANCH_RE = re.compile(r"(^|[-_])(stable|legacy|archive|release)([-_]|$)", re.IGNORECASE)
MAX_RELOCATION_REFS = 6


@dataclass
class GitHubSource:
    skill_id: str
    url: str
    owner: str
    repo: str
    ref: str | None
    path: str
    is_file: bool


def gh_token() -> str | None:
    env_token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if env_token:
        return env_token
    try:
        result = subprocess.run(
            ["gh", "auth", "token"],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    except FileNotFoundError:
        return None
    token = result.stdout.strip()
    return token or None


def _curl_config_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _curl_fetch(
    url: str, token: str | None, accept: str | None = None, timeout: int = 20
) -> tuple[int | None, bytes | None]:
    """Fetch a URL via curl, returning (status, body).

    Some networks cut Python's OpenSSL TLS fingerprint mid-handshake while
    letting curl through, so this is the transport fallback. Headers go in via
    `--config -` on stdin so the token stays out of `ps`.
    """
    command = ["curl", "-sSL", "--max-time", str(timeout), "-w", "\n%{http_code}"]
    config = b""
    lines = []
    if accept:
        lines.append(f'header = "Accept: {_curl_config_escape(accept)}"')
    if token:
        lines.append(f'header = "Authorization: Bearer {_curl_config_escape(token)}"')
    if lines:
        command += ["--config", "-"]
        config = ("\n".join(lines) + "\n").encode("utf-8")
    command.append(url)
    try:
        result = subprocess.run(
            command, input=config, capture_output=True, check=False, timeout=timeout + 5
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None, None
    body, _, status_text = result.stdout.rpartition(b"\n")
    try:
        return int(status_text.strip()), body
    except ValueError:
        return None, None


def _api_get_curl(endpoint: str, token: str | None) -> dict | list | None:
    """curl-backed api_get fallback; 404 means missing, 403 fails closed."""
    status, body = _curl_fetch(
        endpoint, token, accept="application/vnd.github+json", timeout=15
    )
    if status == 403:
        raise URLError(f"api_get curl fallback failed for {endpoint} (HTTP 403)")
    if status == 404:
        return None
    if status is not None and 200 <= status < 300 and body:
        return json.loads(body.decode("utf-8"))
    raise URLError(f"api_get curl fallback failed for {endpoint} (HTTP {status})")


def api_get(path: str, token: str | None) -> dict | list | None:
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    endpoint = f"https://api.github.com/{path.lstrip('/')}"
    request = Request(endpoint, headers=headers)
    for attempt in range(3):
        try:
            with urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            if error.code == 404:
                return None
            if attempt == 2:
                raise
        except URLError as error:
            if isinstance(getattr(error, "reason", None), ssl.SSLError):
                # Python's TLS fingerprint is being cut; retrying urllib is futile.
                return _api_get_curl(endpoint, token)
            if attempt == 2:
                return _api_get_curl(endpoint, token)
        except (OSError, http.client.HTTPException):
            return _api_get_curl(endpoint, token)
        time.sleep(1 + attempt)
    return None


def parse_github_url(skill_id: str, url: str | None) -> GitHubSource | None:
    if not url or "github.com" not in url:
        return None
    clean = url.split("#", 1)[0].rstrip("/")
    match = re.match(r"https?://github.com/([^/]+)/([^/]+?)(?:\.git)?(?:/(.*))?$", clean)
    if not match:
        return None
    owner, repo, rest = match.groups()
    if repo.endswith(".git"):
        repo = repo[:-4]
    ref = None
    path = ""
    is_file = False
    parts = (rest or "").split("/")
    if len(parts) >= 3 and parts[0] in {"tree", "blob"}:
        is_file = parts[0] == "blob"
        if (
            len(parts) >= 3
            and parts[1] in {"release", "stable", "legacy"}
            and re.match(r"^v\d", parts[2])
        ):
            ref = "/".join(parts[1:3])
            path = "/".join(parts[3:])
        else:
            ref = parts[1]
            path = "/".join(parts[2:])
    return GitHubSource(skill_id, url, owner, repo, ref, path, is_file)


def load_sources() -> list[GitHubSource]:
    catalog = json.loads(ENRICHED_CATALOG.read_text(encoding="utf-8"))
    local_skills = {path.name for path in SKILLS_DIR.iterdir() if path.is_dir()}
    sources = []
    for item in catalog.get("skills", []):
        skill_id = item.get("id")
        if skill_id not in local_skills:
            continue
        origin_url = (item.get("origin") or {}).get("origin_url")
        source = parse_github_url(skill_id, origin_url)
        if source:
            sources.append(source)
    return sources


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def git_blob_sha_bytes(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("utf-8") + data).hexdigest()


def git_blob_sha_file(path: Path) -> str:
    return git_blob_sha_bytes(path.read_bytes())


def load_sync_baseline() -> dict:
    try:
        data = json.loads(SYNC_BASELINE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"schema_version": 1, "skills": {}}
    if not isinstance(data, dict) or not isinstance(data.get("skills"), dict):
        raise URLError(f"Invalid upstream sync baseline: {SYNC_BASELINE}")
    return data


def write_json_atomic(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def restore_file(path: Path, content: bytes | None) -> None:
    if content is None:
        if path.exists():
            path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".rollback")
    temporary.write_bytes(content)
    os.replace(temporary, path)


def git_local_changes() -> set[str]:
    commands = (
        ["git", "diff", "--name-only", "HEAD", "--", "skills/default"],
        ["git", "ls-files", "--others", "--exclude-standard", "--", "skills/default"],
    )
    changed: set[str] = set()
    for command in commands:
        result = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
        changed.update(line for line in result.stdout.splitlines() if line)
    return changed


def baseline_matches(entry: dict | None, source: GitHubSource, ref: str) -> bool:
    return bool(entry) and all((
        entry.get("owner") == source.owner,
        entry.get("repo") == source.repo,
        entry.get("ref") == ref,
        entry.get("path") == source.path,
        entry.get("is_file") == source.is_file,
    ))


def local_files(destination: Path) -> dict[str, Path]:
    if not destination.exists():
        return {}
    return {
        path.relative_to(destination).as_posix(): path
        for path in destination.rglob("*")
        if path.is_file() and not any(part in EXCLUDED_PARTS for part in path.relative_to(destination).parts)
    }


def normalize_ref(source: GitHubSource, token: str | None) -> str:
    if source.ref:
        return source.ref
    repo = repo_metadata(source, token)
    if isinstance(repo, dict) and repo.get("default_branch"):
        return repo["default_branch"]
    return "main"


def repo_metadata(source: GitHubSource, token: str | None) -> dict:
    key = (source.owner, source.repo)
    if key in REPO_META_CACHE:
        return REPO_META_CACHE[key]
    repo = api_get(f"/repos/{source.owner}/{source.repo}", token)
    if not isinstance(repo, dict):
        REPO_META_CACHE[key] = {}
        return {}
    REPO_META_CACHE[key] = {
        "stars": repo.get("stargazers_count"),
        "forks": repo.get("forks_count"),
        "pushed_at": repo.get("pushed_at"),
        "updated_at": repo.get("updated_at"),
        "default_branch": repo.get("default_branch"),
        "license": (repo.get("license") or {}).get("spdx_id"),
    }
    return REPO_META_CACHE[key]


def repo_tree(source: GitHubSource, token: str | None, ref: str) -> list[dict]:
    key = (source.owner, source.repo, ref)
    if key in TREE_CACHE:
        return TREE_CACHE[key]
    encoded_ref = quote(ref, safe="")
    tree = api_get(f"/repos/{source.owner}/{source.repo}/git/trees/{encoded_ref}?recursive=1", token)
    if tree is None:
        return []
    if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list):
        raise URLError(f"Invalid GitHub tree response for {source.owner}/{source.repo}@{ref}")
    if tree.get("truncated"):
        raise URLError(f"GitHub tree response truncated for {source.owner}/{source.repo}@{ref}")
    files = [
        item for item in tree["tree"]
        if item.get("type") == "blob" and not any(part in EXCLUDED_PARTS for part in Path(item.get("path", "")).parts)
    ]
    TREE_CACHE[key] = files
    return files


def list_branches(source: GitHubSource, token: str | None) -> list[str]:
    key = (source.owner, source.repo)
    if key in BRANCH_CACHE:
        return BRANCH_CACHE[key]
    data = api_get(f"/repos/{source.owner}/{source.repo}/branches?per_page=100", token)
    names = []
    if isinstance(data, list):
        names = [item.get("name") for item in data if isinstance(item, dict) and item.get("name")]
    BRANCH_CACHE[key] = names
    return names


def version_key(name: str) -> tuple[int, ...]:
    match = re.search(r"v(\d+(?:\.\d+)*)", name)
    if not match:
        return (0,)
    return tuple(int(part) for part in match.group(1).split("."))


def candidate_refs(source: GitHubSource, current_ref: str, token: str | None) -> list[str]:
    """Current ref first, then versioned/stable branches, newest version first."""
    refs = [current_ref]
    branches = sorted(list_branches(source, token), key=version_key, reverse=True)
    for name in branches:
        if name == current_ref or "/" in name:
            continue
        if VERSION_BRANCH_RE.search(name) or STABLE_BRANCH_RE.search(name):
            refs.append(name)
        if len(refs) >= MAX_RELOCATION_REFS:
            break
    return refs


def source_url(owner: str, repo: str, ref: str, path: str) -> str:
    return f"https://github.com/{owner}/{repo}/tree/{ref}/{path}"


def find_relocation(source: GitHubSource, token: str | None, current_ref: str) -> tuple[str, str, str] | None:
    """Locate a moved upstream skill directory.

    Evidence is ranked: identical SKILL.md content (git blob sha), then the
    same directory path on a versioned branch, then a uniquely named
    directory. Ambiguous name matches are ignored rather than guessed.
    """
    if not source.path or source.is_file:
        return None
    old_base = Path(source.path.rstrip("/")).name
    local_md = SKILLS_DIR / source.skill_id / "SKILL.md"
    local_sha = git_blob_sha_file(local_md) if local_md.exists() else None
    content_hits: list[tuple[str, str]] = []
    path_hits: list[tuple[str, str]] = []
    name_hits: list[tuple[str, str]] = []
    id_hits: list[tuple[str, str]] = []
    for ref in candidate_refs(source, current_ref, token):
        files = repo_tree(source, token, ref)
        if not files:
            continue
        dirs: dict[str, dict] = {}
        for item in files:
            path = item.get("path", "")
            if Path(path).name != "SKILL.md":
                continue
            parent = str(Path(path).parent)
            if parent in {"", "."}:
                continue
            dirs[parent] = item
        if source.path in dirs:
            path_hits.append((ref, source.path))
        if local_sha:
            for dir_path, item in dirs.items():
                if item.get("sha") == local_sha:
                    content_hits.append((ref, dir_path))
        same_name = [dir_path for dir_path in dirs if Path(dir_path).name == old_base]
        if len(same_name) == 1:
            name_hits.append((ref, same_name[0]))
        same_id = [dir_path for dir_path in dirs if Path(dir_path).name == source.skill_id]
        if len(same_id) == 1:
            id_hits.append((ref, same_id[0]))
    for bucket, method in (
        (content_hits, "content"),
        (path_hits, "path"),
        (name_hits, "name"),
        (id_hits, "skill_id"),
    ):
        if not bucket:
            continue
        bucket.sort(
            key=lambda pair: (
                pair[0] != current_ref,
                Path(pair[1]).name != old_base,
                tuple(-value for value in version_key(pair[0])),
                pair[1],
            )
        )
        ref, path = bucket[0]
        return ref, path, method
    return None


def persist_relocation(source: GitHubSource) -> None:
    """Write the relocated origin into the override map and SOURCE.txt."""
    overrides: dict[str, str] = {}
    if ORIGIN_OVERRIDES.exists():
        overrides = json.loads(ORIGIN_OVERRIDES.read_text(encoding="utf-8"))
    if overrides.get(source.skill_id) != source.url:
        overrides[source.skill_id] = source.url
        write_json_atomic(ORIGIN_OVERRIDES, overrides)
    source_txt = SKILLS_DIR / source.skill_id / "SOURCE.txt"
    if not source_txt.exists():
        return
    text = source_txt.read_text(encoding="utf-8")
    lines = text.splitlines()
    updated = False
    for index, line in enumerate(lines):
        if line.startswith("Upstream skill:"):
            lines[index] = f"Upstream skill: {source.url}"
            updated = True
        elif line.startswith("Source:"):
            lines[index] = f"Source: {source.url}"
            updated = True
    if updated:
        temporary = source_txt.with_name(source_txt.name + ".tmp")
        temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.replace(temporary, source_txt)


def tree_files_for_source(source: GitHubSource, token: str | None, ref: str) -> tuple[str, list[dict]]:
    if source.path:
        try:
            files = repo_tree(source, token, ref)
        except URLError as error:
            if "truncated" not in str(error):
                raise
            status, files = list_contents(source, token, ref, source.path, recursive=True)
            return (status, files) if status == "ok" else ("source_path_missing", [])
        if not files:
            return "source_path_missing", []
        if source.is_file:
            selected = [item for item in files if item.get("path") == source.path]
        else:
            prefix = source.path.rstrip("/") + "/"
            selected = [item for item in files if item.get("path", "").startswith(prefix)]
        return ("ok", selected) if selected else ("source_path_missing", [])
    query = f"?ref={ref}" if ref else ""
    root = api_get(f"/repos/{source.owner}/{source.repo}/contents{query}", token)
    if not isinstance(root, list):
        return "source_path_missing", []
    if not any(item.get("name") == "SKILL.md" and item.get("type") == "file" for item in root):
        return "metadata_only_root_no_skill_md", []
    files = repo_tree(source, token, ref)
    if not files:
        return "source_path_missing", []
    selected = []
    for item in files:
        path = Path(item["path"])
        if len(path.parts) == 1:
            if path.name in ROOT_SYNC_FILE_NAMES or path.name.endswith(".md"):
                selected.append(item)
        elif path.parts[0] in ROOT_SYNC_DIR_NAMES:
            selected.append(item)
    total_size = sum(item.get("size") or 0 for item in selected)
    if len(selected) > MAX_ROOT_FILES or total_size > MAX_ROOT_BYTES:
        return "metadata_only_root_too_large", selected
    return "ok", sorted(selected, key=lambda item: item["path"])


def list_contents(source: GitHubSource, token: str | None, ref: str, path: str, recursive: bool = True) -> tuple[str, list[dict]]:
    query = f"?ref={quote(ref, safe='')}" if ref else ""
    encoded_path = quote("/".join(part for part in path.split("/") if part), safe="/")
    contents = api_get(f"/repos/{source.owner}/{source.repo}/contents/{encoded_path}{query}", token)
    if contents is None:
        return "source_path_missing", []
    if isinstance(contents, dict) and contents.get("type") == "file":
        return "ok", [contents]
    if not isinstance(contents, list):
        return "unsupported_source", []
    files = []
    stack = contents[:]
    while stack:
        entry = stack.pop()
        if any(part in EXCLUDED_PARTS for part in Path(entry.get("path", "")).parts):
            continue
        if entry.get("type") == "file":
            files.append(entry)
        elif recursive and entry.get("type") == "dir":
            child_path = quote(entry["path"], safe="/")
            child = api_get(f"/repos/{source.owner}/{source.repo}/contents/{child_path}{query}", token)
            if not isinstance(child, list):
                raise URLError(
                    f"Invalid GitHub contents response for {source.owner}/{source.repo}@{entry['path']}"
                )
            stack.extend(child)
    return "ok", sorted(files, key=lambda item: item["path"])


def list_root_skill_contents(source: GitHubSource, token: str | None, ref: str) -> tuple[str, list[dict]]:
    query = f"?ref={ref}" if ref else ""
    root = api_get(f"/repos/{source.owner}/{source.repo}/contents{query}", token)
    if not isinstance(root, list):
        return "source_path_missing", []
    if not any(item.get("name") == "SKILL.md" and item.get("type") == "file" for item in root):
        return "metadata_only_root_no_skill_md", []
    files = [
        item for item in root
        if item.get("type") == "file" and (item.get("name") in ROOT_SYNC_FILE_NAMES or item.get("name", "").endswith(".md"))
    ]
    for item in root:
        if item.get("type") != "dir" or item.get("name") not in ROOT_SYNC_DIR_NAMES:
            continue
        status, child_files = list_contents(source, token, ref, item["path"], recursive=True)
        if status == "ok":
            files.extend(child_files)
    total_size = sum(item.get("size") or 0 for item in files)
    if len(files) > MAX_ROOT_FILES or total_size > MAX_ROOT_BYTES:
        return "metadata_only_root_too_large", files
    return "ok", sorted(files, key=lambda item: item["path"])


def file_bytes(entry: dict, token: str | None) -> bytes | None:
    content = entry.get("content")
    if content and entry.get("encoding") == "base64":
        return base64.b64decode(content)
    download_url = entry.get("download_url")
    if not download_url:
        hydrated = api_get(entry["url"].replace("https://api.github.com", ""), token)
        if isinstance(hydrated, dict):
            return file_bytes(hydrated, token)
        return None
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(download_url, headers=headers), timeout=45) as response:
        return response.read()


def raw_file_bytes(source: GitHubSource, token: str | None, ref: str, path: str) -> bytes:
    endpoint = (
        f"/repos/{source.owner}/{source.repo}/contents/{quote(path, safe='/')}"
        f"?ref={quote(ref, safe='')}"
    )
    try:
        payload = api_get(endpoint, token)
        if isinstance(payload, dict) and payload.get("content") and payload.get("encoding") == "base64":
            return base64.b64decode(payload["content"])
        if isinstance(payload, dict) and payload.get("git_url"):
            blob = api_get(payload["git_url"].replace("https://api.github.com", "", 1), token)
            if isinstance(blob, dict):
                return file_bytes(blob, token)
    except (HTTPError, URLError, OSError, http.client.HTTPException, ValueError):
        pass
    raw_url = f"https://raw.githubusercontent.com/{source.owner}/{source.repo}/{ref}/{path}"
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request(raw_url, headers=headers), timeout=12) as response:
            return response.read()
    except (HTTPError, URLError, OSError, http.client.HTTPException):
        status, body = _curl_fetch(raw_url, token, timeout=20)
        if status is not None and 200 <= status < 300 and body is not None:
            return body
        raise


def relative_target(source: GitHubSource, entry: dict, base_path: str) -> Path:
    if source.is_file:
        return Path(Path(entry["path"]).name)
    entry_path = Path(entry["path"])
    if base_path:
        return entry_path.relative_to(base_path)
    return entry_path


def display_path(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def plan_source(
    source: GitHubSource,
    token: str | None,
    baseline: dict,
    modified_files: set[str],
) -> tuple[dict, dict | None]:
    ref = normalize_ref(source, token)
    metadata = repo_metadata(source, token)
    base_path = source.path
    status, files = tree_files_for_source(source, token, ref)
    relocated: dict | None = None
    relocated_source: GitHubSource | None = None
    if status == "source_path_missing" and source.path:
        hit = find_relocation(source, token, ref)
        if hit:
            new_ref, new_path, method = hit
            candidate = GitHubSource(
                source.skill_id,
                source_url(source.owner, source.repo, new_ref, new_path),
                source.owner,
                source.repo,
                new_ref,
                new_path,
                False,
            )
            candidate_status, candidate_files = tree_files_for_source(candidate, token, new_ref)
            if candidate_status == "ok":
                relocated = {
                    "relocated_from": source.url,
                    "relocated_from_path": source.path,
                    "relocated_method": method,
                    "relocated_to": candidate.url,
                    "relocated_ref": new_ref,
                }
                source = candidate
                relocated_source = candidate
                ref = new_ref
                base_path = new_path
                status, files = candidate_status, candidate_files
    if status != "ok":
        if (
            status == "metadata_only_root_no_skill_md"
            and source.skill_id in WRAPPER_SKILLS
            and (SKILLS_DIR / source.skill_id / "SKILL.md").exists()
        ):
            status = "wrapper_origin"
        result = {
            **asdict(source),
            "status": status,
            "ref": ref,
            "upstream": metadata,
            "changed": [],
            "added": [],
            "deleted": [],
            "same": 0,
        }
        if relocated:
            result.update(relocated)
        return result, None

    destination = SKILLS_DIR / source.skill_id
    baseline_entry = baseline.get("skills", {}).get(source.skill_id)
    identity_matches = baseline_matches(baseline_entry, source, ref)
    baseline_files = (baseline_entry or {}).get("files", {})
    upstream: dict[str, dict] = {}
    for entry in files:
        rel = relative_target(source, entry, base_path)
        if rel.is_absolute() or ".." in rel.parts or any(part in EXCLUDED_PARTS for part in rel.parts):
            raise URLError(f"Unsafe upstream path for {source.skill_id}: {entry.get('path')}")
        upstream[rel.as_posix()] = entry

    changed: list[str] = []
    added: list[str] = []
    deleted: list[str] = []
    deletion_candidates: list[str] = []
    conflicts: list[dict] = []
    changes: list[dict] = []
    deletions: list[str] = []
    same = 0
    for rel_name, entry in upstream.items():
        rel = Path(rel_name)
        target = destination / rel
        target_name = display_path(target)
        if not target.exists():
            added.append(target_name)
            changes.append({"rel": rel_name, "entry": entry})
            continue
        current_sha = git_blob_sha_file(target)
        if entry.get("sha") == current_sha:
            same += 1
            continue
        changed.append(target_name)
        changes.append({"rel": rel_name, "entry": entry})
        baseline_sha = baseline_files.get(rel_name)
        if identity_matches and baseline_sha == current_sha:
            continue
        if target_name in modified_files:
            conflicts.append({"path": target_name, "reason": "local modification would be overwritten"})

    for rel_name, target in local_files(destination).items():
        if rel_name in upstream:
            continue
        target_name = display_path(target)
        baseline_sha = baseline_files.get(rel_name)
        if not identity_matches or not baseline_sha:
            deletion_candidates.append(target_name)
            continue
        current_sha = git_blob_sha_file(target)
        if current_sha == baseline_sha and target_name not in modified_files:
            deletions.append(rel_name)
            deleted.append(target_name)
        else:
            conflicts.append({"path": target_name, "reason": "locally modified upstream file would be deleted"})

    result = {
        **asdict(source),
        "status": "would_update" if (changed or added or deleted) else "current",
        "ref": ref,
        "upstream": metadata,
        "changed": changed,
        "added": added,
        "deleted": deleted,
        "deletion_candidates": deletion_candidates,
        "same": same,
    }
    if relocated:
        result.update(relocated)
        result["status"] = "would_relocate"
    if conflicts:
        result["status"] = "conflict"
        result["conflicts"] = conflicts
        result["error"] = "Local changes prevent safe upstream synchronization"
        return result, None

    plan = {
        "result": result,
        "source": source,
        "ref": ref,
        "destination": destination,
        "changes": changes,
        "deletions": deletions,
        "relocated_source": relocated_source,
        "baseline_entry": {
            "url": source.url,
            "owner": source.owner,
            "repo": source.repo,
            "ref": ref,
            "path": source.path,
            "is_file": source.is_file,
            "files": {rel_name: entry.get("sha") for rel_name, entry in upstream.items()},
        },
    }
    return result, plan


def stage_plan(plan: dict, token: str | None, staging_root: Path) -> None:
    if not plan["changes"] and not plan["deletions"]:
        return
    destination = plan["destination"]
    staged = staging_root / plan["source"].skill_id
    if staged.exists():
        shutil.rmtree(staged)
    if destination.exists():
        shutil.copytree(destination, staged)
    else:
        staged.mkdir(parents=True)
    for change in plan["changes"]:
        rel = Path(change["rel"])
        entry = change["entry"]
        data = raw_file_bytes(plan["source"], token, plan["ref"], entry["path"])
        if entry.get("sha") and git_blob_sha_bytes(data) != entry["sha"]:
            raise URLError(f"Downloaded content hash mismatch for {plan['source'].skill_id}/{rel.as_posix()}")
        target = staged / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    for rel_name in plan["deletions"]:
        target = staged / rel_name
        if target.exists():
            target.unlink()


def commit_plans(plans: list[dict], staging_root: Path, baseline: dict) -> None:
    changed_plans = [plan for plan in plans if plan["changes"] or plan["deletions"]]
    backup_root = staging_root / ".backups"
    baseline_original = SYNC_BASELINE.read_bytes() if SYNC_BASELINE.exists() else None
    overrides_original = ORIGIN_OVERRIDES.read_bytes() if ORIGIN_OVERRIDES.exists() else None
    relocation_files = {
        SKILLS_DIR / plan["source"].skill_id / "SOURCE.txt": (
            (SKILLS_DIR / plan["source"].skill_id / "SOURCE.txt").read_bytes()
            if (SKILLS_DIR / plan["source"].skill_id / "SOURCE.txt").exists()
            else None
        )
        for plan in plans
        if plan["relocated_source"]
    }
    journal: list[tuple[dict, Path, Path, Path]] = []
    try:
        for plan in changed_plans:
            destination = plan["destination"]
            staged = staging_root / plan["source"].skill_id
            backup = backup_root / plan["source"].skill_id
            backup.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                os.replace(destination, backup)
            journal.append((plan, destination, staged, backup))
            os.replace(staged, destination)
        for plan in plans:
            if plan["relocated_source"]:
                persist_relocation(plan["relocated_source"])
        new_baseline = {
            "schema_version": 1,
            "skills": dict(baseline.get("skills", {})),
        }
        for plan in plans:
            new_baseline["skills"][plan["source"].skill_id] = plan["baseline_entry"]
        write_json_atomic(SYNC_BASELINE, new_baseline)
    except Exception:
        restore_file(ORIGIN_OVERRIDES, overrides_original)
        for path, content in relocation_files.items():
            restore_file(path, content)
        for plan, destination, staged, backup in reversed(journal):
            if destination.exists():
                shutil.rmtree(destination, ignore_errors=True)
            if backup.exists():
                os.replace(backup, destination)
            elif staged.exists():
                os.replace(staged, destination)
        restore_file(SYNC_BASELINE, baseline_original)
        raise
    else:
        shutil.rmtree(backup_root, ignore_errors=True)
        for plan in plans:
            plan["result"]["status"] = (
                "updated" if plan["changes"] or plan["deletions"] else "current"
            )


def check_source(source: GitHubSource, token: str | None, apply: bool) -> dict:
    baseline = load_sync_baseline()
    modified_files = git_local_changes() if (ROOT / ".git").exists() else set()
    result, plan = plan_source(source, token, baseline, modified_files)
    if apply and plan:
        with tempfile.TemporaryDirectory(prefix=".upstream-sync-", dir=ROOT) as temporary:
            staging_root = Path(temporary)
            stage_plan(plan, token, staging_root)
            commit_plans([plan], staging_root, baseline)
    return result


def write_reports(results: list[dict], output: Path) -> None:
    summary: dict[str, int] = {}
    for item in results:
        summary[item["status"]] = summary.get(item["status"], 0) + 1
    relocations = [item for item in results if item.get("relocated_to")]
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "checked": len(results),
        "summary": dict(sorted(summary.items())),
        "relocated": len(relocations),
        "results": results,
    }
    if output.exists():
        try:
            previous = json.loads(output.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous = None
        if previous and {
            key: value for key, value in previous.items() if key != "generated_at"
        } == {
            key: value for key, value in payload.items() if key != "generated_at"
        }:
            payload["generated_at"] = previous.get("generated_at", payload["generated_at"])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown = output.with_suffix(".md")
    lines = [
        "# Upstream Skill Update Check",
        "",
        f"- Generated at: `{payload['generated_at']}`",
        f"- Checked GitHub-backed local skills: `{len(results)}`",
        f"- Relocated origins: `{len(relocations)}`",
    ]
    for status, count in sorted(summary.items()):
        lines.append(f"- {status}: `{count}`")
    lines.extend(["", "| Skill | Status | Changed | Added | Deleted | Upstream |", "|---|---|---:|---:|---:|---|"])
    for item in sorted(results, key=lambda r: (r["status"], r["skill_id"])):
        lines.append(
            f"| `{item['skill_id']}` | `{item['status']}` | {len(item.get('changed', []))} | "
            f"{len(item.get('added', []))} | {len(item.get('deleted', []))} | "
            f"[{item['owner']}/{item['repo']}]({item['url']}) |"
        )
    if relocations:
        lines.extend(["", "## Relocated origins", "", "| Skill | From | To | Evidence |", "|---|---|---|---|"])
        for item in sorted(relocations, key=lambda r: r["skill_id"]):
            lines.append(
                f"| `{item['skill_id']}` | {item['relocated_from']} | {item['relocated_to']} | "
                f"`{item['relocated_method']}` |"
            )
    markdown.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check and optionally sync GitHub-backed skill sources.")
    parser.add_argument("--apply", action="store_true", help="copy changed upstream files into skills/default")
    parser.add_argument("--output", default=str(ROOT / "reports" / "upstream-check-latest.json"))
    args = parser.parse_args()
    token = gh_token()
    results = []
    plans: list[dict] = []
    sources = load_sources()
    baseline = load_sync_baseline()
    modified_files = git_local_changes()
    if args.apply:
        if STAGING_DIR.exists():
            shutil.rmtree(STAGING_DIR)
        STAGING_DIR.mkdir(parents=True)
    try:
        for index, source in enumerate(sources, start=1):
            print(f"[{index}/{len(sources)}] {source.skill_id} -> {source.owner}/{source.repo}", file=sys.stderr, flush=True)
            try:
                result, plan = plan_source(source, token, baseline, modified_files)
                if args.apply and plan and (plan["changes"] or plan["deletions"]):
                    stage_plan(plan, token, STAGING_DIR)
                results.append(result)
                if plan:
                    plans.append(plan)
            except Exception as error:
                results.append({**asdict(source), "status": "error", "error": str(error), "changed": [], "added": [], "deleted": [], "same": 0})
        if args.apply and plans and not any(item.get("status") in {"error", "conflict"} for item in results):
            try:
                commit_plans(plans, STAGING_DIR, baseline)
            except Exception as error:
                for plan in plans:
                    plan["result"]["status"] = "error"
                    plan["result"]["error"] = str(error)
    finally:
        if args.apply and STAGING_DIR.exists():
            shutil.rmtree(STAGING_DIR, ignore_errors=True)
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    write_reports(results, output)
    summary = {}
    for item in results:
        summary[item["status"]] = summary.get(item["status"], 0) + 1
    errors = sum(1 for item in results if item.get("status") in {"error", "conflict"})
    print(json.dumps({
        "checked": len(results),
        "summary": dict(sorted(summary.items())),
        "relocated": sum(1 for item in results if item.get("relocated_to")),
        "errors": errors,
        "output": str(output),
    }, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
