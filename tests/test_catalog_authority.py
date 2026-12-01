import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, relative_path):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class CatalogAuthorityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_module("catalog_authority_under_test", "scripts/catalog.py")

    def test_capability_map_is_fully_reconciled(self):
        capabilities = self.catalog.load_capability_map()
        self.assertEqual(len(capabilities), 42)
        modes = {}
        for entry in capabilities.values():
            modes[entry["mode"]] = modes.get(entry["mode"], 0) + 1
        self.assertEqual(modes, {"skill": 22, "native": 4, "reference": 16})
        self.assertEqual(self.catalog.validate_capability_map(), [])

    def test_capability_targets_are_active_local_and_not_retired(self):
        active = self.catalog.active_skill_ids()
        retired = set(json.loads((ROOT / "catalog" / "retired-skills.json").read_text(encoding="utf-8"))["skills"])
        for capability, entry in self.catalog.load_capability_map().items():
            if entry["mode"] != "skill":
                continue
            with self.subTest(capability=capability):
                self.assertIn(entry["skill"], active)
                self.assertNotIn(entry["skill"], retired)
                self.assertTrue((ROOT / "skills" / "default" / entry["skill"] / "SKILL.md").is_file())

    def test_every_profile_resolves_to_active_local_skills(self):
        active = self.catalog.active_skill_ids()
        retired = set(json.loads((ROOT / "catalog" / "retired-skills.json").read_text(encoding="utf-8"))["skills"])
        for profile_path in sorted((ROOT / "profiles").glob("*.json")):
            if profile_path.name == "capabilities.json":
                continue
            with self.subTest(profile=profile_path.stem):
                resolved = self.catalog.resolve_profile_skills(profile_path.stem)
                self.assertTrue(resolved)
                self.assertTrue(set(resolved) <= active)
                self.assertFalse(set(resolved) & retired)
                for skill in resolved:
                    self.assertTrue((ROOT / "skills" / "default" / skill / "SKILL.md").is_file())

    def test_native_and_reference_capabilities_install_nothing(self):
        resolved = self.catalog.resolve_profile_skills("core")
        for skill in ("brave-search", "cron-wake", "proactive-agent", "weather", "summarize", "session-logs"):
            self.assertNotIn(skill, resolved)
        self.assertIn("web-search", resolved)
        self.assertIn("openclaw-cron-setup", resolved)

    def test_unknown_profile_capability_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            profiles = Path(tmp)
            (profiles / "broken.json").write_text(json.dumps({
                "id": "broken",
                "capabilities": ["does_not_exist"],
            }), encoding="utf-8")
            with patch.object(self.catalog, "PROFILES_DIR", profiles):
                with self.assertRaises(KeyError):
                    self.catalog.resolve_profile_skills("broken")

    def test_inactive_extra_skill_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            profiles = Path(tmp)
            (profiles / "broken.json").write_text(json.dumps({
                "id": "broken",
                "extra_skills": ["not-active"],
            }), encoding="utf-8")
            with patch.object(self.catalog, "PROFILES_DIR", profiles):
                with self.assertRaises(ValueError):
                    self.catalog.resolve_profile_skills("broken")

    def test_generated_views_match_the_authoritative_map(self):
        capabilities = self.catalog.load_capability_map()
        compatibility = json.loads((ROOT / "catalog" / "skills.json").read_text(encoding="utf-8"))
        expected = sorted(
            (capability, entry["skill"])
            for capability, entry in capabilities.items()
            if entry["mode"] == "skill"
        )
        actual = sorted((item["capability"], item["skill"]) for item in compatibility["skills"])
        self.assertEqual(actual, expected)
        self.assertEqual(
            set(compatibility["native_capabilities"]),
            {capability for capability, entry in capabilities.items() if entry["mode"] == "native"},
        )
        self.assertEqual(
            set(compatibility["reference_capabilities"]),
            {capability for capability, entry in capabilities.items() if entry["mode"] == "reference"},
        )
        enriched = json.loads((ROOT / "catalog" / "skills.enriched.json").read_text(encoding="utf-8"))
        self.assertEqual(enriched["profile_capabilities"], capabilities)

    def test_prune_refuses_profile_referenced_skill(self):
        weekly = load_module("weekly_curation_catalog_guard", "scripts/weekly_curation.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = root / "default.json"
            catalog.write_text(json.dumps({
                "tiers": {"high": {"skills": [{"id": "demo"}]}}
            }), encoding="utf-8")
            capability_map = root / "capabilities.json"
            capability_map.write_text(json.dumps({
                "capabilities": {
                    "demo": {"mode": "skill", "skill": "demo", "reason": "test"}
                }
            }), encoding="utf-8")
            profiles = root / "profiles"
            profiles.mkdir()
            payload = root / "skills" / "demo" / "SKILL.md"
            payload.parent.mkdir(parents=True)
            payload.write_text("demo", encoding="utf-8")
            original = catalog.read_bytes()
            with patch.object(weekly, "DEFAULT_CATALOG", catalog), \
                    patch.object(weekly, "CAPABILITY_MAP", capability_map), \
                    patch.object(weekly, "PROFILES_DIR", profiles), \
                    patch.object(weekly, "SKILLS_DIR", root / "skills"):
                with self.assertRaises(ValueError):
                    weekly.remove_skill("demo")
            self.assertEqual(catalog.read_bytes(), original)
            self.assertTrue(payload.exists())


if __name__ == "__main__":
    unittest.main()
