#!/usr/bin/env python3
import argparse
import base64
import hashlib
import http.client
import json
import os
import re
import ssl
import subprocess
import sys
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
        ORIGIN_OVERRIDES.write_text(
            json.dumps(overrides, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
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
        source_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")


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


def check_source(source: GitHubSource, token: str | None, apply: bool) -> dict:
    ref = normalize_ref(source, token)
    metadata = repo_metadata(source, token)
    base_path = source.path
    status, files = tree_files_for_source(source, token, ref)
    relocated: dict | None = None
    if status == "source_path_missing" and source.path:
        hit = find_relocation(source, token, ref)
        if hit:
            new_ref, new_path, method = hit
            relocated = {
                "relocated_from": source.url,
                "relocated_from_path": source.path,
                "relocated_method": method,
            }
            source = GitHubSource(
                source.skill_id,
                source_url(source.owner, source.repo, new_ref, new_path),
                source.owner,
                source.repo,
                new_ref,
                new_path,
                False,
            )
            ref = new_ref
            base_path = new_path
            relocated["relocated_to"] = source.url
            relocated["relocated_ref"] = new_ref
            status, files = tree_files_for_source(source, token, ref)
            if status != "ok":
                relocated = None
            elif apply:
                persist_relocation(source)
    if status != "ok":
        if (
            status == "metadata_only_root_no_skill_md"
            and source.skill_id in WRAPPER_SKILLS
            and (SKILLS_DIR / source.skill_id / "SKILL.md").exists()
        ):
            status = "wrapper_origin"
        result = {**asdict(source), "status": status, "ref": ref, "upstream": metadata, "changed": [], "added": [], "same": 0}
        if relocated:
            result.update(relocated)
        return result
    changed = []
    added = []
    same = 0
    destination = SKILLS_DIR / source.skill_id
    for entry in files:
        rel = relative_target(source, entry, base_path)
        if any(part in EXCLUDED_PARTS for part in rel.parts):
            continue
        target = destination / rel
        if not target.exists():
            added.append(str(target.relative_to(ROOT)))
            needs_write = True
        elif entry.get("sha") != git_blob_sha_file(target):
            changed.append(str(target.relative_to(ROOT)))
            needs_write = True
        else:
            same += 1
            needs_write = False
        if apply and needs_write:
            data = raw_file_bytes(source, token, ref, entry["path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    if not apply and relocated:
        final_status = "would_relocate"
    else:
        final_status = "updated" if apply and (changed or added) else "would_update" if (changed or added) else "current"
    result = {
        **asdict(source),
        "status": final_status,
        "ref": ref,
        "upstream": metadata,
        "changed": changed,
        "added": added,
        "same": same,
    }
    if relocated:
        result.update(relocated)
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
    lines.extend(["", "| Skill | Status | Changed | Added | Upstream |", "|---|---|---:|---:|---|"])
    for item in sorted(results, key=lambda r: (r["status"], r["skill_id"])):
        lines.append(
            f"| `{item['skill_id']}` | `{item['status']}` | {len(item.get('changed', []))} | "
            f"{len(item.get('added', []))} | [{item['owner']}/{item['repo']}]({item['url']}) |"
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
    sources = load_sources()
    for index, source in enumerate(sources, start=1):
        print(f"[{index}/{len(sources)}] {source.skill_id} -> {source.owner}/{source.repo}", file=sys.stderr, flush=True)
        try:
            results.append(check_source(source, token, args.apply))
        except Exception as error:
            results.append({**asdict(source), "status": "error", "error": str(error), "changed": [], "added": [], "same": 0})
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    write_reports(results, output)
    summary = {}
    for item in results:
        summary[item["status"]] = summary.get(item["status"], 0) + 1
    errors = sum(1 for item in results if item.get("status") == "error")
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
