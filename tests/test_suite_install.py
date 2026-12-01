import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL_SCRIPT = ROOT / "scripts" / "install-suite.sh"


class SuiteInstallTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repo = self.root / "repo"
        self.scripts = self.repo / "scripts"
        self.manifests = self.repo / "catalog" / "suites"
        self.sources = self.repo / "skills" / "default"
        self.target = self.root / "installed"
        self.scripts.mkdir(parents=True)
        self.manifests.mkdir(parents=True)
        self.sources.mkdir(parents=True)
        shutil.copy2(INSTALL_SCRIPT, self.scripts / "install-suite.sh")

    def write_manifest(self, suite_id, installable, skills):
        payload = {
            "id": suite_id,
            "title": suite_id,
            "source": "https://github.com/example/skills",
            "skills": skills,
        }
        if installable is not None:
            payload["installable"] = installable
        (self.manifests / f"{suite_id}.json").write_text(
            json.dumps(payload), encoding="utf-8"
        )

    def make_skill(self, skill_id):
        path = self.sources / skill_id / "SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_text(skill_id, encoding="utf-8")

    def run_suite(self, suite_id, dry_run=False):
        command = ["bash", str(self.scripts / "install-suite.sh"), suite_id]
        if dry_run:
            command.append("--dry-run")
        environment = dict(os.environ)
        environment["OPENCLAW_SKILLS_DIR"] = str(self.target)
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )

    def test_reference_suite_prints_guidance_without_installing(self):
        self.write_manifest("reference", False, ["missing-skill"])
        result = self.run_suite("reference")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Reference-only suite", result.stdout)
        self.assertFalse(self.target.exists())

    def test_missing_installable_flag_defaults_to_reference(self):
        self.write_manifest("unmarked", None, ["missing-skill"])
        result = self.run_suite("unmarked", dry_run=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Reference-only suite", result.stdout)

    def test_installable_suite_preflights_every_member_before_writing(self):
        self.write_manifest("partial", True, ["present", "missing"])
        self.make_skill("present")
        result = self.run_suite("partial", dry_run=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing local skill sources: missing", result.stderr)
        self.assertFalse(self.target.exists())

    def test_complete_installable_suite_copies_all_members(self):
        self.write_manifest("complete", True, ["one", "two"])
        self.make_skill("one")
        self.make_skill("two")
        result = self.run_suite("complete")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.target / "one" / "SKILL.md").read_text(), "one")
        self.assertEqual((self.target / "two" / "SKILL.md").read_text(), "two")


if __name__ == "__main__":
    unittest.main()
