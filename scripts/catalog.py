#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG_PATH = REPO_ROOT / "catalog" / "default-skills.json"
CAPABILITY_MAP_PATH = REPO_ROOT / "profiles" / "capabilities.json"
PROFILES_DIR = REPO_ROOT / "profiles"
SUITES_DIR = REPO_ROOT / "catalog" / "suites"
SKILLS_DIR = REPO_ROOT / "skills" / "default"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_catalog() -> dict:
    return load_json(DEFAULT_CATALOG_PATH)


def load_capability_map() -> dict:
    payload = load_json(CAPABILITY_MAP_PATH)
    capabilities = payload.get("capabilities")
    if not isinstance(capabilities, dict) or not capabilities:
        raise ValueError(f"Invalid capability map: {CAPABILITY_MAP_PATH}")
    return capabilities


def active_skill_ids() -> set[str]:
    return {
        item["id"]
        for tier in load_catalog().get("tiers", {}).values()
        for item in tier.get("skills", [])
        if item.get("id")
    }


def validate_capability_map() -> list[str]:
    capabilities = load_capability_map()
    active = active_skill_ids()
    errors = []
    for capability, entry in capabilities.items():
        if not isinstance(entry, dict):
            errors.append(f"{capability}: capability entry must be an object")
            continue
        mode = entry.get("mode")
        if mode not in {"skill", "native", "reference"}:
            errors.append(f"{capability}: invalid mode {mode!r}")
            continue
        if not entry.get("reason"):
            errors.append(f"{capability}: reason is required")
        if mode == "skill":
            skill = entry.get("skill")
            if not skill:
                errors.append(f"{capability}: skill is required")
            elif skill not in active:
                errors.append(f"{capability}: skill {skill!r} is not in the active registry")
            elif not (SKILLS_DIR / skill / "SKILL.md").is_file():
                errors.append(f"{capability}: skill {skill!r} has no local SKILL.md")
        elif entry.get("skill"):
            errors.append(f"{capability}: {mode} entry must not declare a skill")
    return errors


def load_profile(profile_id: str) -> dict:
    path = PROFILES_DIR / f"{profile_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Profile not found: {profile_id}")
    return load_json(path)


def load_suite(suite_id: str) -> dict:
    path = SUITES_DIR / f"{suite_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Suite not found: {suite_id}")
    return load_json(path)


def capability_skill_ids() -> list[str]:
    errors = validate_capability_map()
    if errors:
        raise ValueError("; ".join(errors))
    return sorted({
        entry["skill"]
        for entry in load_capability_map().values()
        if entry.get("mode") == "skill"
    })


def resolve_profile_skills(profile_id: str) -> List[str]:
    errors = validate_capability_map()
    if errors:
        raise ValueError("; ".join(errors))
    profile = load_profile(profile_id)
    capabilities = load_capability_map()
    active = active_skill_ids()
    resolved = []
    seen = set()

    def add_skill(skill: str) -> None:
        if not skill or skill in seen:
            return
        if skill not in active:
            raise ValueError(f"Profile {profile_id} references inactive skill: {skill}")
        if not (SKILLS_DIR / skill / "SKILL.md").is_file():
            raise ValueError(f"Profile {profile_id} references missing local skill: {skill}")
        seen.add(skill)
        resolved.append(skill)

    for capability in profile.get("capabilities", []):
        if capability not in capabilities:
            raise KeyError(f"Profile {profile_id} references unknown capability: {capability}")
        entry = capabilities[capability]
        if entry.get("mode") == "skill":
            add_skill(entry["skill"])
    for extra in profile.get("extra_skills", []):
        add_skill(extra)
    for skill in profile.get("skills", []):
        add_skill(skill)
    for suite_ref in profile.get("skill_suites", []):
        suite = suite_ref
        if isinstance(suite_ref, str):
            suite = load_suite(suite_ref)
            if not suite.get("installable", False):
                raise ValueError(f"Profile {profile_id} references non-installable suite: {suite_ref}")
        for skill in suite.get("skills", []):
            add_skill(skill)
    return resolved


def profile_skill_references() -> dict[str, set[str]]:
    references: dict[str, set[str]] = {}
    for capability, entry in load_capability_map().items():
        if entry.get("mode") == "skill":
            references.setdefault(entry["skill"], set()).add(f"capability:{capability}")
    for profile_path in sorted(PROFILES_DIR.glob("*.json")):
        if profile_path.name == "capabilities.json":
            continue
        profile = load_json(profile_path)
        profile_id = profile_path.stem
        for key in ("extra_skills", "skills"):
            for skill in profile.get(key, []):
                references.setdefault(skill, set()).add(f"profile:{profile_id}:{key}")
        for suite_ref in profile.get("skill_suites", []):
            suite = load_suite(suite_ref) if isinstance(suite_ref, str) else suite_ref
            suite_id = suite_ref if isinstance(suite_ref, str) else suite.get("id", "inline")
            for skill in suite.get("skills", []):
                references.setdefault(skill, set()).add(f"profile:{profile_id}:suite:{suite_id}")
    return references


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve boutique-skills profiles")
    parser.add_argument("profile", nargs="?", help="Profile ID, e.g. core")
    parser.add_argument("--validate", action="store_true", help="Validate the capability map")
    parser.add_argument("--list-capability-skills", action="store_true", help="List active capability target skills")
    args = parser.parse_args()

    if args.validate:
        errors = validate_capability_map()
        print(json.dumps({"status": "FAIL" if errors else "PASS", "errors": errors}, ensure_ascii=False))
        return 1 if errors else 0
    if args.list_capability_skills:
        for skill in capability_skill_ids():
            print(skill)
        return 0
    if not args.profile:
        parser.error("profile is required unless --validate or --list-capability-skills is used")
    for skill in resolve_profile_skills(args.profile):
        print(skill)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
