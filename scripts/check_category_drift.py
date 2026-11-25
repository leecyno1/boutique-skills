#!/usr/bin/env python3
"""Fail the weekly cycle when an upstream description change moves a skill's category.

classify_category is deterministic and tests/test_category_classifier.py keeps the
catalog in sync with it, but neither checks stability across an upstream sync: one
new sentence in a SKILL.md description can outrank the old keyword and silently
reclassify a skill (book-to-skill did exactly that on 2026-11-21). This gate
reclassifies each surviving skill twice with the current classifier -- once
against the description recorded in the pre-sync catalog, once against the
description now on disk -- so local keyword edits do not raise false alarms.

New skills are listed for manual review but do not fail the gate; they have no
pre-sync description to compare against.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_enriched_catalog import ROOT, classify_category, parse_frontmatter

CATALOG = ROOT / "catalog" / "skills.enriched.json"
SKILLS_DIR = ROOT / "skills" / "default"


def load_skills(path: Path) -> list[dict]:
    if not path.exists():
        raise SystemExit(f"[ERROR] catalog not found: {path}")
    return json.loads(path.read_text(encoding="utf-8")).get("skills", [])


def compare(before: list[dict], after: list[dict], skills_dir: Path = SKILLS_DIR):
    before_desc = {item.get("id"): item.get("description") or "" for item in before}
    changes: list[tuple[str, str, str]] = []
    new_skills: list[tuple[str, str]] = []
    for item in after:
        skill_id = item.get("id")
        if not skill_id:
            continue
        if skill_id not in before_desc:
            new_skills.append((skill_id, item.get("primary_category") or "?"))
            continue
        meta = parse_frontmatter(skill_id, skills_dir)
        description = meta.get("description") or item.get("description") or ""
        old_category = classify_category(skill_id, before_desc[skill_id])
        new_category = classify_category(skill_id, description)
        if old_category != new_category:
            changes.append((skill_id, old_category, new_category))
    return changes, new_skills


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", default=str(CATALOG), help="pre-sync catalog snapshot")
    parser.add_argument("--catalog", default=str(CATALOG), help="current enriched catalog")
    args = parser.parse_args()

    changes, new_skills = compare(load_skills(Path(args.before)), load_skills(Path(args.catalog)))
    print(
        json.dumps(
            {"changed": len(changes), "new_skills": len(new_skills)},
            ensure_ascii=False,
        )
    )
    for skill_id, old_category, new_category in changes:
        print(f"[DRIFT] {skill_id} :: {old_category} -> {new_category}")
    for skill_id, category in new_skills:
        print(f"[NEW] {skill_id} :: {category} (review category before publishing)")
    if changes:
        print(
            "[FAIL] upstream descriptions changed the category; read each SKILL.md, then "
            "either pin it in CATEGORY_OVERRIDES or accept the new category in findings.md"
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
