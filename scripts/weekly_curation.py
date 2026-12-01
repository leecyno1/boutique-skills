#!/usr/bin/env python3
"""Weekly GitHub skills discovery, scoring, import/export curation.

Pipeline stages:
  discover  Search GitHub for new skill candidates, score them, and write a
            weekly report under reports/weekly-curation/.
  import    Download approved high-score candidates into skills/default/,
            register them in catalog/default-skills.json and
            catalog/native-origin-overrides.json, and write a review note.
  prune     Check existing skills for dead upstreams, low scores, and
            clearly dominated duplicates inside the same conflict group.
            Writes removal suggestions; --apply performs the removal.
  run       discover --import + prune (suggestion-only) in one pass.

Scoring thresholds follow QODER_HANDOFF.md: >=75 import, <60 remove.
"""

from __future__ import annotations

import argparse
import http.client
import json
import math
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ENRICHED_CATALOG = ROOT / "catalog" / "skills.enriched.json"
DEFAULT_CATALOG = ROOT / "catalog" / "default-skills.json"
ORIGIN_OVERRIDES = ROOT / "catalog" / "native-origin-overrides.json"
RETIRED_SKILLS = ROOT / "catalog" / "retired-skills.json"
CAPABILITY_MAP = ROOT / "profiles" / "capabilities.json"
PROFILES_DIR = ROOT / "profiles"
SUITES_DIR = ROOT / "catalog" / "suites"
SKILLS_DIR = ROOT / "skills" / "default"
ARCHIVE_DIR = ROOT / "archive" / "skills"
REPORT_DIR = ROOT / "reports" / "weekly-curation"
DISCOVERY_DIR = ROOT / "reports" / "source-discovery"

IMPORT_SCORE = 75
REVIEW_SCORE = 60
REMOVE_SCORE = 60
DOMINATED_GAP = 15
DOMINATED_MAX_SCORE = 70
MIN_STARS = 20
# Safety valve: never auto-import more than this many repos per weekly run.
# Lower-scored import verdicts fall back to the manual review queue.
MAX_WEEKLY_IMPORTS = 5
# Repos without a root SKILL.md (frameworks shipping a skills/ folder on the
# side) need a higher bar before auto-import: more skills and higher score.
MONOREPO_IMPORT_SCORE = 80
MONOREPO_MIN_SUBDIRS = 3
MAX_IMPORT_FILES = 120
MAX_IMPORT_BYTES = 4_000_000
AUTO_IMPORT_LICENSES = {"MIT", "Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "ISC", "MPL-2.0"}
EXCLUDED_PARTS = {".git", "node_modules", "__pycache__", ".venv", "dist", ".next"}

SEARCH_QUERIES = [
    "claude skills in:name,description,readme",
    "topic:claude-skills",
    "topic:agent-skills",
    "agent skills SKILL.md in:readme",
    "claude code skills in:name,description",
    "openclaw skills in:name,description,readme",
]

SKILL_FILE_NAMES = {"SKILL.md", "README.md", "GUIDE.md", "LICENSE", "LICENSE.md", "SOURCE.txt"}
SKILL_DIR_NAMES = {"scripts", "references", "assets", "agents", "examples", "zh"}
# Only directories matching these patterns may contain skills; keeps the
# structure inspection within a couple of API calls per candidate.
SKILL_CONTAINER_HINTS = {
    "skills", "skill", "claude-skills", "agent-skills", "agents",
    "commands", "plugins", "packs",
}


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
    return result.stdout.strip() or None


def _curl_config_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _curl_fetch(
    url: str, token: str | None, accept: str | None = None, timeout: int = 20
) -> tuple[int | None, bytes | None]:
    """Fetch a URL via the curl subprocess, returning (status, body).

    Some networks cut Python's OpenSSL TLS fingerprint mid-handshake while
    letting curl (LibreSSL) through, so this serves as the transport fallback.
    Headers go in via `--config -` on stdin so the token stays out of `ps`.
    """
    command = ["curl", "-sSL", "--max-time", str(timeout), "-w", "\n%{http_code}"]
    config = b""
    lines = []
    if accept:
        lines.append(f'header = "Accept: {_curl_config_escape(accept)}"')
    if token:
        lines.append(
            f'header = "Authorization: Bearer {_curl_config_escape(token)}"'
        )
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
    if status is not None and 200 <= status < 300 and body is not None:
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
            with urlopen(request, timeout=15) as response:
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
            # RemoteDisconnected and truncated reads (IncompleteRead) and
            # friends: fall back to curl immediately.
            return _api_get_curl(endpoint, token)
        time.sleep(1 + attempt)
    return None


def raw_file_bytes(owner: str, repo: str, ref: str, path: str, token: str | None) -> bytes | None:
    url = f"https://raw.githubusercontent.com/{owner}/{repo}/{ref}/{path}"
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request(url, headers=headers), timeout=20) as response:
            return response.read()
    except (HTTPError, URLError) as error:
        if isinstance(getattr(error, "reason", None), ssl.SSLError):
            status, body = _curl_fetch(url, token, timeout=20)
            if status is not None and 200 <= status < 300 and body is not None:
                return body
        return None
    except (OSError, http.client.HTTPException):
        status, body = _curl_fetch(url, token, timeout=20)
        if status is not None and 200 <= status < 300 and body is not None:
            return body
        return None


@dataclass
class Candidate:
    owner: str
    repo: str
    url: str
    stars: int = 0
    forks: int = 0
    pushed_at: str = ""
    description: str = ""
    topics: list[str] = field(default_factory=list)
    license: str | None = None
    default_branch: str = "main"
    has_root_skill: bool = False
    skill_subdirs: list[str] = field(default_factory=list)
    score: int = 0
    breakdown: dict[str, int] = field(default_factory=dict)
    overlap: str | None = None
    verdict: str = "review"


def today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json_atomic(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def _restore_file(path: Path, content: bytes | None) -> None:
    if content is None:
        if path.exists():
            path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".rollback")
    temporary.write_bytes(content)
    os.replace(temporary, path)


def load_enriched_index() -> dict[str, dict]:
    data = load_json(ENRICHED_CATALOG, {})
    return {item["id"]: item for item in data.get("skills", [])}


def load_retired() -> tuple[set[str], set[str]]:
    """(skill ids, owner/repo) retired by human review; never auto re-imported."""
    data = load_json(RETIRED_SKILLS, {})
    ids = set((data.get("skills") or {}).keys())
    repos = {r.lower() for r in data.get("blocked_repos", [])}
    return ids, repos


def known_github_repos(skills: dict[str, dict]) -> set[str]:
    repos = set()
    for item in skills.values():
        url = (item.get("origin") or {}).get("origin_url") or ""
        match = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?(?:/|$)", url)
        if match:
            repos.add(f"{match.group(1).lower()}/{match.group(2).lower()}")
    return repos


# ---------------------------------------------------------------- discovery


def search_github(token: str | None) -> list[dict]:
    repos: dict[str, dict] = {}
    for query in SEARCH_QUERIES:
        path = f"search/repositories?q={query.replace(' ', '+')}&sort=stars&order=desc&per_page=30"
        payload = api_get(path, token)
        if not isinstance(payload, dict):
            continue
        for item in payload.get("items", []) or []:
            full_name = (item.get("full_name") or "").lower()
            if full_name and full_name not in repos:
                repos[full_name] = item
        time.sleep(2)
    return sorted(repos.values(), key=lambda item: -(item.get("stargazers_count") or 0))


def days_since(date_text: str) -> int | None:
    if not date_text:
        return None
    try:
        pushed = datetime.strptime(date_text[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return max(0, (datetime.now(timezone.utc) - pushed).days)


def inspect_repo_structure(candidate: Candidate, token: str | None) -> None:
    root = api_get(f"/repos/{candidate.owner}/{candidate.repo}/contents", token)
    if isinstance(root, list):
        names = {item.get("name") for item in root}
        dirs = [
            item.get("name")
            for item in root
            if item.get("type") == "dir" and item.get("name") in SKILL_CONTAINER_HINTS
        ]
        candidate.has_root_skill = "SKILL.md" in names
        for dirname in sorted(dirs)[:4]:
            child = api_get(
                f"/repos/{candidate.owner}/{candidate.repo}/contents/{dirname}", token
            )
            if isinstance(child, list):
                checked = 0
                for entry in child:
                    if entry.get("type") != "dir":
                        continue
                    checked += 1
                    if checked > 15:  # cap grandchild probes on large collections
                        break
                    grandchild = api_get(
                        f"/repos/{candidate.owner}/{candidate.repo}/contents/{entry['path']}",
                        token,
                    )
                    if isinstance(grandchild, list) and any(
                        item.get("name") == "SKILL.md" for item in grandchild
                    ):
                        candidate.skill_subdirs.append(entry["path"])
                    time.sleep(0.2)
                    if len(candidate.skill_subdirs) >= 5:
                        break
            if len(candidate.skill_subdirs) >= 5:
                break


def score_candidate(candidate: Candidate, skills: dict[str, dict]) -> None:
    stars = candidate.stars
    if stars >= 2000:
        star_points = 30
    elif stars >= 500:
        star_points = 26
    elif stars >= 200:
        star_points = 22
    elif stars >= 100:
        star_points = 18
    elif stars >= 50:
        star_points = 14
    elif stars >= MIN_STARS:
        star_points = 10
    else:
        star_points = 4

    age = days_since(candidate.pushed_at)
    if age is None:
        activity_points = 0
    elif age <= 30:
        activity_points = 20
    elif age <= 90:
        activity_points = 15
    elif age <= 180:
        activity_points = 10
    elif age <= 365:
        activity_points = 5
    else:
        activity_points = -8

    structure_points = 0
    if candidate.has_root_skill:
        structure_points += 15
    if candidate.skill_subdirs:
        structure_points += min(10, 5 * len(candidate.skill_subdirs))
    if candidate.license in AUTO_IMPORT_LICENSES:
        structure_points += 5

    quality_points = 0
    if len(candidate.description or "") >= 60:
        quality_points += 5
    if any(topic in {"claude-skills", "agent-skills", "claude-code", "ai-agents", "openclaw"} for topic in candidate.topics):
        quality_points += 5
    if candidate.stars >= 100:
        quality_points += 5

    overlap = detect_overlap(candidate, skills)
    overlap_penalty = 15 if overlap else 0

    score = star_points + activity_points + structure_points + quality_points - overlap_penalty
    candidate.score = max(0, min(100, score))
    candidate.breakdown = {
        "stars": star_points,
        "activity": activity_points,
        "structure": structure_points,
        "quality": quality_points,
        "overlap_penalty": -overlap_penalty,
    }
    candidate.overlap = overlap
    if detect_aggregator(candidate):
        candidate.verdict = "review"
        return
    if candidate.score < REVIEW_SCORE:
        candidate.verdict = "skip"
        return
    if candidate.license not in AUTO_IMPORT_LICENSES:
        candidate.verdict = "review"
        return
    if candidate.has_root_skill:
        import_score = IMPORT_SCORE
    else:
        import_score = max(IMPORT_SCORE, MONOREPO_IMPORT_SCORE)
        if len(candidate.skill_subdirs) < MONOREPO_MIN_SUBDIRS:
            import_score = 101  # effectively unreachable: side-project skills
    if (
        candidate.score >= import_score
        and (candidate.has_root_skill or candidate.skill_subdirs)
        and stars >= MIN_STARS
        and (age is not None and age <= 365)
        and not overlap
    ):
        candidate.verdict = "import"
    else:
        candidate.verdict = "review"


def detect_overlap(candidate: Candidate, skills: dict[str, dict]) -> str | None:
    """Return a conflict group when the candidate clearly duplicates a curated capability."""
    text = " ".join(
        [candidate.repo, candidate.description, *candidate.skill_subdirs]
    ).lower()
    overlap_rules = [
        ("web-search", ["web search", "search engine", "multi-search", "tavily", "brave search", "serpapi"]),
        ("document-docx", ["docx", "word document", "ms word"]),
        ("document-pdf", ["pdf processing", "pdf tools", "pdf manipulation"]),
        ("document-pptx", ["pptx", "powerpoint", "slide generation"]),
        ("spreadsheet-xlsx", ["xlsx", "excel spreadsheet", "spreadsheet processing"]),
        ("finance-data", ["a-share data", "tushare", "akshare", "chinese stock data"]),
        ("finance-global-data", ["yfinance", "us stock data", "global stock data"]),
        ("image-generation", ["image generation", "text-to-image", "ai image gen"]),
        ("url-extraction", ["url to markdown", "webpage to markdown", "web extraction"]),
        ("email-agent", ["email agent", "agentmail", "send email"]),
        ("browser-automation", ["browser automation", "browser-use", "browser use", "web automation", "playwright"]),
        ("database", ["prisma", "object-relational", "database migration", "sql orm"]),
        ("persistent-memory", ["mem0", "memory context", "persistent memory", "cross-session memory"]),
        ("humanizer", ["humanizer", "humanize text", "de-ai text"]),
        ("video-generation", ["video generation", "text-to-video", "ai video gen"]),
        ("music-generation", ["music generation", "text-to-music", "ai music"]),
        ("mcp-builder", ["mcp server builder", "create mcp", "mcp scaffold"]),
        ("github-automation", ["github automation", "pull request automation", "pr review bot"]),
    ]
    for group, needles in overlap_rules:
        if any(needle in text for needle in needles):
            return group
    return None


# ---------------------------------------------------------------- importing


def detect_aggregator(candidate: Candidate) -> bool:
    """Aggregator stores re-package skills scraped from other repos; the curation
    policy requires native origins, so they never auto-import."""
    text = f"{candidate.repo} {candidate.description}".lower()
    needles = (
        "awesome", "collection of", "curated list", "aggregated", "mirror",
        "收录", "聚合", "商店", "汇总", "精选技能包",
    )
    return any(needle in text for needle in needles)


def register_candidate(candidate: Candidate, token: str | None, apply: bool) -> list[str]:
    """Download SKILL.md (+ support files) for a candidate repo and register it.

    Returns the list of installed skill ids.
    """
    if candidate.license not in AUTO_IMPORT_LICENSES:
        print(
            f"[SKIP] {candidate.owner}/{candidate.repo}: license "
            f"{candidate.license or 'unspecified'} is not auto-importable",
            file=sys.stderr,
            flush=True,
        )
        return []
    installed: list[str] = []
    retired_ids, _ = load_retired()
    targets: list[tuple[str, str]] = []  # (skill_id, remote path or "")
    if candidate.has_root_skill:
        repo_name = re.sub(r"[^a-z0-9-]+", "-", candidate.repo.lower()).strip("-")
        targets.append((repo_name, ""))
    for dirname in candidate.skill_subdirs[:5]:
        skill_id = Path(dirname).name
        if skill_id.startswith("_"):
            continue
        targets.append((skill_id, dirname))
    for skill_id, remote_path in targets:
        destination = SKILLS_DIR / skill_id
        if destination.exists():
            continue
        if skill_id in retired_ids:
            print(f"[SKIP] {skill_id} is retired (catalog/retired-skills.json)", file=sys.stderr, flush=True)
            continue
        files = collect_skill_files(candidate, remote_path, token)
        if not files:
            print(
                f"[WARN] {skill_id}: no importable files at "
                f"{candidate.owner}/{candidate.repo}:{remote_path or '/'} "
                "(missing SKILL.md or empty tree); skipped",
                file=sys.stderr,
                flush=True,
            )
            continue
        total = sum(size for _, size in files)
        if len(files) > MAX_IMPORT_FILES or total > MAX_IMPORT_BYTES:
            print(
                f"[SKIP] {skill_id}: import exceeds limits "
                f"({len(files)} files, {total} bytes; max {MAX_IMPORT_FILES} files / "
                f"{MAX_IMPORT_BYTES} bytes)",
                file=sys.stderr,
                flush=True,
            )
            continue
        if not apply:
            installed.append(skill_id)
            continue
        destination.mkdir(parents=True, exist_ok=True)
        failed = 0
        for rel_path, size in files:
            data = raw_file_bytes(candidate.owner, candidate.repo, candidate.default_branch, rel_path, token)
            if data is None:
                failed += 1
                continue
            target = destination / Path(rel_path).name if not remote_path else destination / Path(rel_path).relative_to(remote_path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        if failed:
            print(
                f"[WARN] {skill_id}: {failed} of {len(files)} files could not be downloaded",
                file=sys.stderr,
                flush=True,
            )
        source_text = "\n".join([
            f"Source: {candidate.url}",
            f"Base source commit: {candidate.default_branch} @ {today()}",
            f"License: {candidate.license or 'unspecified (verify before redistribution)'}",
            f"Stars at import: {candidate.stars}",
            f"Imported by: scripts/weekly_curation.py on {today()} (score {candidate.score}).",
        ])
        (destination / "SOURCE.txt").write_text(source_text + "\n", encoding="utf-8")
        installed.append(skill_id)
    if apply and installed:
        write_catalog_registration(candidate, installed)
        write_review_note(candidate, installed)
    return installed


def collect_skill_files(candidate: Candidate, remote_path: str, token: str | None) -> list[tuple[str, int]]:
    prefix = f"{remote_path}/" if remote_path else ""
    tree = api_get(
        f"/repos/{candidate.owner}/{candidate.repo}/git/trees/{candidate.default_branch}?recursive=1",
        token,
    )
    if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list):
        return []
    selected = []
    for item in tree["tree"]:
        if item.get("type") != "blob":
            continue
        path = item.get("path", "")
        if prefix and not path.startswith(prefix):
            continue
        parts = Path(path).parts
        if any(part in EXCLUDED_PARTS for part in parts):
            continue
        if not prefix and len(parts) > 1 and parts[0] not in SKILL_DIR_NAMES:
            continue
        if prefix and len(parts) - len(Path(prefix).parts) > 2:
            continue
        name = Path(path).name
        if prefix or name in SKILL_FILE_NAMES or path.endswith(".md"):
            selected.append((path, item.get("size") or 0))
    has_skill_md = any(Path(p).name == "SKILL.md" for p, _ in selected)
    if not has_skill_md:
        return []
    return selected


def write_catalog_registration(candidate: Candidate, installed: list[str]) -> None:
    catalog = load_json(DEFAULT_CATALOG, {})
    tiers = catalog.setdefault("tiers", {})
    high = tiers.setdefault("high", {"id": "high", "title": "High", "description": "", "skills": []})
    existing = {item["id"] for item in high.get("skills", [])}
    for skill_id in installed:
        if skill_id in existing:
            continue
        high["skills"].append({
            "id": skill_id,
            "name": skill_id,
            "description": candidate.description or f"Imported from {candidate.owner}/{candidate.repo}.",
            "manual": f"skills/default/{skill_id}/SKILL.md",
            "source": candidate.url,
            "requires_api_keys": False,
            "api_keys": [],
            "groups": [],
        })
    DEFAULT_CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    overrides = load_json(ORIGIN_OVERRIDES, {})
    changed = False
    for skill_id in installed:
        if skill_id not in overrides:
            overrides[skill_id] = candidate.url
            changed = True
    if changed:
        ORIGIN_OVERRIDES.write_text(json.dumps(overrides, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_review_note(candidate: Candidate, installed: list[str]) -> None:
    DISCOVERY_DIR.mkdir(parents=True, exist_ok=True)
    name = installed[0] if len(installed) == 1 else re.sub(r"[^a-z0-9-]+", "-", candidate.repo.lower()).strip("-")
    path = DISCOVERY_DIR / f"{name}-review-{today()}.md"
    lines = [
        f"# Review: {candidate.owner}/{candidate.repo}",
        "",
        f"- URL: {candidate.url}",
        f"- Stars: {candidate.stars} | Forks: {candidate.forks} | License: {candidate.license or 'unknown'}",
        f"- Last push: {candidate.pushed_at or 'unknown'}",
        f"- Auto score: {candidate.score} ({candidate.verdict})",
        f"- Breakdown: {candidate.breakdown}",
        f"- Imported skills: {', '.join(installed) or 'none'}",
        "",
        "## Notes",
        "",
        "Auto-imported by the weekly curation pipeline. Re-run manual scoring",
        "during the next monthly review to confirm the rating.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- pruning


def profile_skill_references() -> dict[str, set[str]]:
    references: dict[str, set[str]] = {}
    capability_map = load_json(CAPABILITY_MAP, {})
    for capability, entry in capability_map.get("capabilities", {}).items():
        if entry.get("mode") == "skill":
            references.setdefault(entry["skill"], set()).add(f"capability:{capability}")
    for profile_path in sorted(PROFILES_DIR.glob("*.json")):
        if profile_path.name == "capabilities.json":
            continue
        profile = load_json(profile_path, {})
        for key in ("extra_skills", "skills"):
            for skill in profile.get(key, []):
                references.setdefault(skill, set()).add(f"profile:{profile_path.stem}:{key}")
        for suite_ref in profile.get("skill_suites", []):
            suite_path = SUITES_DIR / f"{suite_ref}.json"
            suite = load_json(suite_path, {}) if isinstance(suite_ref, str) else suite_ref
            suite_id = suite_ref if isinstance(suite_ref, str) else suite.get("id", "inline")
            for skill in suite.get("skills", []):
                references.setdefault(skill, set()).add(f"profile:{profile_path.stem}:suite:{suite_id}")
    return references


def prune_checks(token: str | None, apply: bool, upstream_report: Path | None = None) -> dict:
    skills = load_enriched_index()
    suggestions = []
    seen: set[str] = set()

    def suggest(skill_id: str, reason: str, detail: str) -> None:
        if skill_id in seen:
            return
        seen.add(skill_id)
        suggestions.append({"skill": skill_id, "reason": reason, "detail": detail})

    # 1. Dead upstreams (GitHub 404/Gone).
    checked = 0
    for skill_id, item in sorted(skills.items()):
        if item.get("preset_excluded"):
            continue
        url = (item.get("origin") or {}).get("origin_url") or ""
        match = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?(?:/|$)", url)
        if not match:
            continue
        owner, repo = match.groups()
        repo_data = api_get(f"/repos/{owner}/{repo}", token)
        checked += 1
        if repo_data is None:
            suggest(skill_id, "upstream_gone", f"{owner}/{repo} is gone or inaccessible")
        time.sleep(0.3)

    # 2. Low internal score.
    for skill_id, item in sorted(skills.items()):
        if item.get("preset_excluded"):
            continue
        score = item.get("rating", {}).get("score", 0)
        if score < REMOVE_SCORE:
            suggest(skill_id, "low_score", f"internal score {score} < {REMOVE_SCORE}")

    # 3. Dominated duplicates inside the same conflict group.
    groups: dict[str, list[tuple[str, int]]] = {}
    for skill_id, item in skills.items():
        if item.get("preset_excluded"):
            continue
        groups.setdefault(item.get("conflict_group") or skill_id, []).append(
            (skill_id, item.get("rating", {}).get("score", 0))
        )
    for group, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        best_score = max(score for _, score in members)
        for skill_id, score in members:
            if best_score - score >= DOMINATED_GAP and score <= DOMINATED_MAX_SCORE:
                suggest(
                    skill_id,
                    "dominated_duplicate",
                    f"conflict group '{group}' has a member scoring {best_score}",
                )

    # 4. Upstream directories that no longer exist (repo alive, path deleted
    # or moved). check_upstream_updates.py relocates what it can; whatever is
    # still `source_path_missing` after that is a true orphan.
    path_missing = 0
    if upstream_report and upstream_report.exists():
        report = json.loads(upstream_report.read_text(encoding="utf-8"))
        overrides = load_json(ORIGIN_OVERRIDES, {})
        for item in report.get("results", []):
            if item.get("status") != "source_path_missing":
                continue
            skill_id = item.get("skill_id")
            if not skill_id or skill_id not in skills:
                continue
            if skills[skill_id].get("preset_excluded"):
                continue
            path_missing += 1
            reported_url = item.get("url") or ""
            current_url = overrides.get(skill_id) or (
                (skills[skill_id].get("origin") or {}).get("origin_url") or ""
            )
            if reported_url and current_url and current_url.rstrip("/") != reported_url.rstrip("/"):
                # The origin already moved after this report was written.
                continue
            suggest(
                skill_id,
                "upstream_path_missing",
                f"{item.get('owner')}/{item.get('repo')} no longer has {item.get('path')}",
            )

    applied = []
    blocked = []
    if apply:
        for suggestion in suggestions:
            skill_id = suggestion["skill"]
            origin_url = ((skills.get(skill_id) or {}).get("origin") or {}).get("origin_url") or ""
            try:
                removed = remove_skill(
                    skill_id,
                    reason=suggestion["reason"],
                    detail=suggestion["detail"],
                    origin_url=origin_url,
                )
            except ValueError as error:
                blocked.append({"skill": skill_id, "reason": str(error)})
                continue
            if removed:
                applied.append(skill_id)
    return {
        "checked_upstreams": checked,
        "path_missing_checked": path_missing,
        "suggestions": suggestions,
        "applied": applied,
        "blocked": blocked,
    }


def remove_skill(
    skill_id: str,
    reason: str = "manual",
    detail: str = "",
    origin_url: str = "",
) -> bool:
    """Retire a skill, archiving its payload instead of deleting it."""
    catalog = load_json(DEFAULT_CATALOG, {})
    removed = False
    for tier in catalog.get("tiers", {}).values():
        skills = tier.get("skills", [])
        before = len(skills)
        tier["skills"] = [item for item in skills if item.get("id") != skill_id]
        if len(tier["skills"]) != before:
            removed = True
    if not removed:
        return False

    references = profile_skill_references().get(skill_id)
    if references:
        raise ValueError(
            f"refusing to prune profile-referenced skill {skill_id}: {', '.join(sorted(references))}"
        )

    overrides = load_json(ORIGIN_OVERRIDES, {})
    retired = load_json(RETIRED_SKILLS, {})
    origin_url = origin_url or overrides.get(skill_id, "")
    destination = SKILLS_DIR / skill_id
    archive_path = ARCHIVE_DIR / today() / skill_id
    if archive_path.exists():
        archive_path = ARCHIVE_DIR / today() / f"{skill_id}-{datetime.now():%H%M%S%f}"
    try:
        archive_display = archive_path.relative_to(ROOT).as_posix()
    except ValueError:
        archive_display = (Path("archive") / "skills" / today() / archive_path.name).as_posix()

    paths = (DEFAULT_CATALOG, ORIGIN_OVERRIDES, RETIRED_SKILLS)
    originals = {path: path.read_bytes() if path.exists() else None for path in paths}
    moved = False
    try:
        if destination.exists():
            archive_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(destination), str(archive_path))
            moved = True
        write_json_atomic(DEFAULT_CATALOG, catalog)
        if skill_id in overrides:
            overrides.pop(skill_id)
            write_json_atomic(ORIGIN_OVERRIDES, overrides)
        retired.setdefault("skills", {})[skill_id] = {
            "group": "weekly-prune",
            "reason": f"{reason}: {detail}" if detail else reason,
            "origin_url": origin_url,
            "retired_at": today(),
            "archive_path": archive_display,
        }
        write_json_atomic(RETIRED_SKILLS, retired)
    except Exception:
        for path, content in reversed(originals.items()):
            _restore_file(path, content)
        if moved and archive_path.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(archive_path), str(destination))
        raise
    return True


# ---------------------------------------------------------------- reporting


def write_discovery_report(candidates: list[Candidate], imported: list[str]) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = today()
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "thresholds": {"import": IMPORT_SCORE, "review": REVIEW_SCORE, "remove": REMOVE_SCORE},
        "candidates": [asdict(item) for item in candidates],
        "imported": imported,
    }
    json_path = REPORT_DIR / f"discovery-{stamp}.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"# Weekly Skills Discovery {stamp}",
        "",
        f"- Candidates evaluated: {len(candidates)}",
        f"- Import verdicts: {sum(1 for c in candidates if c.verdict == 'import')}",
        f"- Review verdicts: {sum(1 for c in candidates if c.verdict == 'review')}",
        f"- Imported now: {len(imported)} ({', '.join(imported) if imported else 'none'})",
        "",
        "| Repo | Stars | Score | Verdict | Overlap | License |",
        "|---|---:|---:|---|---|---|",
    ]
    for item in sorted(candidates, key=lambda c: -c.score)[:40]:
        lines.append(
            f"| [{item.owner}/{item.repo}]({item.url}) | {item.stars} | {item.score} | "
            f"`{item.verdict}` | {item.overlap or '-'} | {item.license or '-'} |"
        )
    md_path = REPORT_DIR / f"discovery-{stamp}.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path


def write_prune_report(result: dict) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = today()
    payload = {"generated_at": datetime.now().isoformat(timespec="seconds"), **result}
    json_path = REPORT_DIR / f"prune-{stamp}.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"# Weekly Skills Prune {stamp}",
        "",
        f"- Upstreams checked: {result['checked_upstreams']}",
        f"- Path-deleted skills checked: {result.get('path_missing_checked', 0)}",
        f"- Removal suggestions: {len(result['suggestions'])}",
        f"- Applied removals: {len(result['applied'])}",
        f"- Blocked removals: {len(result.get('blocked', []))}",
        "",
        "| Skill | Reason | Detail |",
        "|---|---|---|",
    ]
    for item in result["suggestions"]:
        lines.append(f"| `{item['skill']}` | `{item['reason']}` | {item['detail']} |")
    if result.get("blocked"):
        lines.extend(["", "## Blocked Removals", ""])
        for item in result["blocked"]:
            lines.append(f"- `{item['skill']}`: {item['reason']}")
    md_path = REPORT_DIR / f"prune-{stamp}.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path


# ---------------------------------------------------------------- commands


def cmd_discover(args: argparse.Namespace) -> int:
    token = gh_token()
    skills = load_enriched_index()
    known = known_github_repos(skills)
    _, retired_repos = load_retired()
    known |= retired_repos
    raw_repos = search_github(token)
    candidates: list[Candidate] = []
    for index, repo in enumerate(raw_repos, start=1):
        full_name = (repo.get("full_name") or "").lower()
        if full_name in known or repo.get("fork"):
            continue
        candidate = Candidate(
            owner=full_name.split("/")[0],
            repo=full_name.split("/")[1],
            url=repo.get("html_url") or f"https://github.com/{full_name}",
            stars=repo.get("stargazers_count") or 0,
            forks=repo.get("forks_count") or 0,
            pushed_at=repo.get("pushed_at") or "",
            description=repo.get("description") or "",
            topics=repo.get("topics") or [],
            license=(repo.get("license") or {}).get("spdx_id"),
            default_branch=repo.get("default_branch") or "main",
        )
        age = days_since(candidate.pushed_at)
        if candidate.stars < MIN_STARS or (age is not None and age > 540):
            continue
        print(f"[{index}/{len(raw_repos)}] inspecting {full_name}", file=sys.stderr, flush=True)
        inspect_repo_structure(candidate, token)
        if not candidate.has_root_skill and not candidate.skill_subdirs:
            continue
        score_candidate(candidate, skills)
        candidates.append(candidate)
        time.sleep(0.5)

    imported: list[str] = []
    if args.import_approved:
        approved = [c for c in candidates if c.verdict == "import"]
        approved.sort(key=lambda c: -c.score)
        for candidate in approved[:MAX_WEEKLY_IMPORTS]:
            print(f"[IMPORT] {candidate.owner}/{candidate.repo} (score {candidate.score})", file=sys.stderr, flush=True)
            imported.extend(register_candidate(candidate, token, apply=True))
        deferred = len(approved) - min(len(approved), MAX_WEEKLY_IMPORTS)
        if deferred > 0:
            print(
                f"[INFO] {deferred} import-approved candidates deferred to manual review "
                f"(weekly auto-import cap is {MAX_WEEKLY_IMPORTS})",
                file=sys.stderr,
                flush=True,
            )

    report = write_discovery_report(candidates, imported)
    summary = {
        "candidates": len(candidates),
        "import_verdicts": sum(1 for c in candidates if c.verdict == "import"),
        "review_verdicts": sum(1 for c in candidates if c.verdict == "review"),
        "imported": imported,
        "report": str(report.relative_to(ROOT)),
    }
    print(json.dumps(summary, ensure_ascii=False))
    return 0


def cmd_prune(args: argparse.Namespace) -> int:
    token = gh_token()
    report_path = Path(args.upstream_report) if getattr(args, "upstream_report", None) else None
    if report_path and not report_path.is_absolute():
        report_path = ROOT / report_path
    result = prune_checks(token, apply=args.apply, upstream_report=report_path)
    report = write_prune_report(result)
    print(json.dumps({
        "checked_upstreams": result["checked_upstreams"],
        "path_missing_checked": result["path_missing_checked"],
        "suggestions": len(result["suggestions"]),
        "applied": result["applied"],
        "report": str(report.relative_to(ROOT)),
    }, ensure_ascii=False))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    discover_args = argparse.Namespace(import_approved=True)
    prune_args = argparse.Namespace(apply=args.apply_prune, upstream_report=args.upstream_report)
    cmd_discover(discover_args)
    cmd_prune(prune_args)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_discover = sub.add_parser("discover", help="search GitHub and score new candidates")
    p_discover.add_argument("--import-approved", action="store_true", help="auto-import candidates scoring >= %d" % IMPORT_SCORE)
    p_discover.set_defaults(func=cmd_discover)

    p_prune = sub.add_parser("prune", help="check existing skills for removal")
    p_prune.add_argument("--apply", action="store_true", help="perform the removals instead of only suggesting")
    p_prune.add_argument(
        "--upstream-report",
        help="latest check_upstream_updates JSON; source_path_missing rows become removal suggestions",
    )
    p_prune.set_defaults(func=cmd_prune)

    p_run = sub.add_parser("run", help="full weekly pass: discover+import, then prune")
    p_run.add_argument("--apply-prune", action="store_true", help="apply prune removals")
    p_run.add_argument("--upstream-report", help="latest check_upstream_updates JSON for path-level pruning")
    p_run.set_defaults(func=cmd_run)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
