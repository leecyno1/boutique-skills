import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load_module():
    name = "payload_inventory_under_test"
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "inventory_skill_payloads.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class PayloadInventoryTests(unittest.TestCase):
    def setUp(self):
        self.module = load_module()
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.skills = self.root / "skills" / "default"
        self.skills.mkdir(parents=True)
        self.catalog = self.root / "catalog" / "default-skills.json"
        self.catalog.parent.mkdir(parents=True)
        self.catalog.write_text(json.dumps({
            "tiers": {"high": {"skills": [{"id": "registered"}]}}
        }), encoding="utf-8")
        self.suites = self.root / "catalog" / "suites"
        self.suites.mkdir(parents=True)
        (self.suites / "demo.json").write_text(json.dumps({
            "id": "demo",
            "skills": ["suite-member"],
        }), encoding="utf-8")
        for name, value in {
            "ROOT": self.root,
            "DEFAULT_CATALOG": self.catalog,
            "SUITES_DIR": self.suites,
            "SKILLS_DIR": self.skills,
            "OUTPUT": self.root / "catalog" / "payload-inventory.json",
        }.items():
            patcher = patch.object(self.module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def make_payload(self, skill_id, has_skill_md=True):
        path = self.skills / skill_id
        path.mkdir()
        if has_skill_md:
            (path / "SKILL.md").write_text(skill_id, encoding="utf-8")

    def test_inventory_classifies_every_payload(self):
        self.make_payload("registered")
        self.make_payload("suite-member")
        self.make_payload("reference", has_skill_md=False)
        self.make_payload("quarantine")
        inventory = self.module.build_inventory()
        classifications = {
            entry["id"]: entry["classification"] for entry in inventory["skills"]
        }
        self.assertEqual(classifications, {
            "quarantine": "quarantine",
            "reference": "reference",
            "registered": "installable",
            "suite-member": "suite",
        })
        self.assertEqual(inventory["summary"]["unregistered_payloads"], 3)
        self.assertEqual(inventory["summary"]["classifications"], {
            "installable": 1,
            "quarantine": 1,
            "reference": 1,
            "suite": 1,
        })

    def test_check_fails_when_inventory_is_stale(self):
        self.make_payload("new-payload")
        with patch.object(sys, "argv", ["inventory_skill_payloads.py", "--check"]):
            self.assertEqual(self.module.main(), 1)
        with patch.object(sys, "argv", ["inventory_skill_payloads.py"]):
            self.assertEqual(self.module.main(), 0)
        with patch.object(sys, "argv", ["inventory_skill_payloads.py", "--check"]):
            self.assertEqual(self.module.main(), 0)


if __name__ == "__main__":
    unittest.main()
