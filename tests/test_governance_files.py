import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GovernanceFilesTests(unittest.TestCase):
    def test_standard_bundle_overrides_are_well_formed(self):
        path = ROOT / "catalog" / "standard-bundle-overrides.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertIsInstance(data.get("pinned_capabilities"), dict)
        self.assertIsInstance(data.get("excluded_skills"), dict)
        for skill_id, reason in data["excluded_skills"].items():
            self.assertTrue(skill_id)
            self.assertTrue(reason)

    def test_skillopt_usage_doc_exists(self):
        path = ROOT / "docs" / "SKILLOPT_USAGE.md"
        self.assertTrue(path.exists())
        text = path.read_text(encoding="utf-8")
        self.assertIn("Quality Gates", text)
        self.assertIn("Suggested First Targets", text)
        self.assertIn("check_skillopt_ready.py", text)

    def test_skillopt_candidates_are_well_formed(self):
        path = ROOT / "optimization" / "skillopt-candidates.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        candidates = data.get("candidates", [])
        self.assertTrue(candidates)
        priorities = [item["priority"] for item in candidates]
        self.assertEqual(priorities, sorted(priorities))
        for item in candidates:
            self.assertTrue((ROOT / "skills" / "default" / item["skill_id"] / "SKILL.md").exists())
            self.assertIn(item["template"], {"qa", "finance-analysis", "content-rubric", "coding-rubric"})
            self.assertTrue(item["failure_mode"])
            self.assertTrue(item["acceptance_gate"])

    def test_profiles_resolve_against_active_catalog(self):
        spec = importlib.util.spec_from_file_location(
            "catalog_under_test", ROOT / "scripts" / "catalog.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for profile_path in sorted((ROOT / "profiles").glob("*.json")):
            with self.subTest(profile=profile_path.stem):
                self.assertTrue(module.resolve_profile_skills(profile_path.stem))

    def test_skill_manual_links_resolve(self):
        path = ROOT / "docs" / "SKILL_MANUALS.md"
        text = path.read_text(encoding="utf-8")
        links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
        self.assertTrue(links)
        for link in links:
            if link.startswith(("http://", "https://")):
                continue
            with self.subTest(link=link):
                self.assertTrue((path.parent / link).resolve().exists(), link)

    def test_skillopt_helper_scripts_exist(self):
        for name in [
            "create_skillopt_dataset.py",
            "check_skillopt_ready.py",
            "review_skillopt_candidate.py",
        ]:
            self.assertTrue((ROOT / "optimization" / "scripts" / name).exists())


if __name__ == "__main__":
    unittest.main()
