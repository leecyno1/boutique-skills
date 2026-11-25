#!/usr/bin/env python3
"""Point metadata-only origins at the skill's own subdirectory.

Some imported skills carry an origin URL that is just the repository root.
When the root has no SKILL.md the weekly sync can only verify existence, so
those skills never receive upstream content updates. This script searches the
repo tree for the skill directory, accepting a candidate only when it is
unambiguous: the SKILL.md is git-blob-identical to the local copy, or exactly
one directory carries the skill id as its name.

Dry-run by default; --apply rewrites catalog/native-origin-overrides.json and
the SOURCE.txt "Upstream skill:" line, matching what relocation does.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_upstream_updates as cu

DEFAULT_REPORT = cu.ROOT / "reports" / "upstream-check-latest.json"


def is_metadata_only_root(item: dict) -> bool:
    return (
        item.get("status") == "metadata_only_root_no_skill_md"
        and not item.get("path")
        and not item.get("is_file")
        and bool(item.get("owner"))
        and bool(item.get("repo"))
        and item.get("skill_id") not in cu.WRAPPER_SKILLS
    )


def skill_dirs(files: list[dict]) -> dict[str, dict]:
    dirs: dict[str, dict] = {}
    for item in files:
        path = item.get("path", "")
        if Path(path).name != "SKILL.md":
            continue
        parent = str(Path(path).parent)
        if parent in {"", "."}:
            continue
        dirs[parent] = item
    return dirs


def canonical_rank(path: str, skill_id: str) -> tuple[int, int, str]:
    """Prefer the repo's top-level skills/ copy over mirrors (.claude/,
    .openclaw/, docs/<lang>/) and plugin-bundled duplicates."""
    parts = Path(path).parts
    penalty = 0
    if parts[0].startswith(".") or parts[0] == "docs":
        penalty += 100
    if path == f"skills/{skill_id}":
        penalty -= 2
    return (penalty, len(parts), path)


def pick_canonical(paths: list[str], skill_id: str) -> str | None:
    if not paths:
        return None
    ranked = sorted(paths, key=lambda value: canonical_rank(value, skill_id))
    if len(ranked) > 1 and canonical_rank(ranked[0], skill_id)[:2] == canonical_rank(ranked[1], skill_id)[:2]:
        return None
    return ranked[0]


def match_skill(skill_id: str, dirs: dict[str, dict]) -> tuple[str | None, str]:
    local_md = cu.SKILLS_DIR / skill_id / "SKILL.md"
    local_sha = cu.git_blob_sha_file(local_md) if local_md.exists() else None
    content = [d for d, item in dirs.items() if local_sha and item.get("sha") == local_sha]
    if content:
        picked = pick_canonical(content, skill_id)
        if picked:
            method = "content" if len(content) == 1 else "content_canonical"
            return picked, method
        return None, "ambiguous_content"
    by_id = [d for d in dirs if Path(d).name == skill_id]
    if by_id:
        picked = pick_canonical(by_id, skill_id)
        if picked:
            method = "skill_id" if len(by_id) == 1 else "skill_id_canonical"
            return picked, method
        return None, "ambiguous_skill_id"
    return None, "not_found"


def resolve(items: list[dict], token: str | None) -> list[dict]:
    grouped: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for item in items:
        grouped[(item["owner"], item["repo"], item.get("ref") or "main")].append(item)

    results = []
    for (owner, repo, ref), skills in sorted(grouped.items()):
        probe = cu.GitHubSource("", "", owner, repo, ref, "", False)
        files = cu.repo_tree(probe, token, ref)
        dirs = skill_dirs(files)
        for item in sorted(skills, key=lambda value: value["skill_id"]):
            skill_id = item["skill_id"]
            row = {"skill": skill_id, "repo": f"{owner}/{repo}", "ref": ref}
            if not files:
                row.update(status="skipped", reason="tree_unavailable")
                results.append(row)
                continue
            path, method = match_skill(skill_id, dirs)
            if not path:
                row.update(status="skipped", reason=method)
                results.append(row)
                continue
            url = cu.source_url(owner, repo, ref, path)
            source = cu.GitHubSource(skill_id, url, owner, repo, ref, path, False)
            verify_status, selected = cu.tree_files_for_source(source, token, ref)
            if verify_status != "ok" or not selected:
                row.update(status="skipped", reason=f"verify_{verify_status}", path=path)
                results.append(row)
                continue
            row.update(status="resolved", method=method, path=path, url=url, files=len(selected))
            results.append(row)
    return results


def apply_overrides(results: list[dict]) -> None:
    for row in results:
        if row["status"] != "resolved":
            continue
        source = cu.GitHubSource(
            row["skill"], row["url"], row["repo"].split("/")[0],
            row["repo"].split("/")[1], row["ref"], row["path"], False,
        )
        cu.persist_relocation(source)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--report", default=str(DEFAULT_REPORT))
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--limit", type=int, default=0, help="max skills to inspect (0 = all)")
    args = parser.parse_args()

    report_path = Path(args.report)
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    items = [item for item in payload.get("results", []) if is_metadata_only_root(item)]
    if args.limit:
        items = items[: args.limit]
    if not items:
        print(json.dumps({"metadata_only": 0}, ensure_ascii=False))
        return 0

    results = resolve(items, cu.gh_token())
    for row in results:
        if row["status"] == "resolved":
            print(f"[OK] {row['skill']} :: {row['method']} :: {row['url']}")
        else:
            print(f"[SKIP] {row['skill']} :: {row['repo']} :: {row['reason']}")

    resolved = [row for row in results if row["status"] == "resolved"]
    summary = {
        "metadata_only": len(items),
        "resolved": len(resolved),
        "skipped": len(results) - len(resolved),
        "applied": False,
    }
    if args.apply and resolved:
        apply_overrides(results)
        summary["applied"] = True
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
