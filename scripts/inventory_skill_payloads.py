#!/usr/bin/env python3
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "catalog" / "default-skills.json"
SUITES_DIR = ROOT / "catalog" / "suites"
SKILLS_DIR = ROOT / "skills" / "default"
OUTPUT = ROOT / "catalog" / "payload-inventory.json"


def load_json(path: Path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return fallback


def build_inventory() -> dict:
    catalog = load_json(DEFAULT_CATALOG, {})
    registered = {
        item["id"]
        for tier in catalog.get("tiers", {}).values()
        for item in tier.get("skills", [])
        if item.get("id")
    }
    suite_members: dict[str, list[str]] = {}
    for manifest in sorted(SUITES_DIR.glob("*.json")):
        payload = load_json(manifest, {})
        for skill_id in payload.get("skills", []):
            suite_members.setdefault(skill_id, []).append(manifest.stem)

    entries = []
    for path in sorted(SKILLS_DIR.iterdir()):
        if not path.is_dir():
            continue
        has_skill_md = (path / "SKILL.md").is_file()
        suites = suite_members.get(path.name, [])
        if path.name in registered:
            classification = "installable"
        elif suites:
            classification = "suite"
        elif not has_skill_md:
            classification = "reference"
        else:
            classification = "quarantine"
        entries.append({
            "id": path.name,
            "classification": classification,
            "has_skill_md": has_skill_md,
            "suites": suites,
        })

    counts = Counter(entry["classification"] for entry in entries)
    return {
        "schema_version": 1,
        "summary": {
            "payload_directories": len(entries),
            "registered_skills": len(registered),
            "unregistered_payloads": sum(entry["classification"] != "installable" for entry in entries),
            "classifications": dict(sorted(counts.items())),
        },
        "skills": entries,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventory and classify local skill payload directories.")
    parser.add_argument("--check", action="store_true", help="fail if the tracked inventory is stale")
    args = parser.parse_args()
    inventory = build_inventory()
    if args.check:
        existing = load_json(OUTPUT, None)
        if existing != inventory:
            print(f"[ERROR] stale payload inventory: {OUTPUT.relative_to(ROOT)}")
            return 1
        print(f"[OK] payload inventory covers {inventory['summary']['payload_directories']} directories")
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_name(OUTPUT.name + ".tmp")
    temporary.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(OUTPUT)
    print(json.dumps(inventory["summary"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
