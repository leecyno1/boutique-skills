import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]


def load_module():
    name = "weekly_curation_under_test"
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "weekly_curation.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class RetiredGuardTests(unittest.TestCase):
    """Retired skills must never be auto re-imported by the weekly discover step."""

    def setUp(self):
        self.module = load_module()
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.module.SKILLS_DIR = root / "skills"
        self.module.SKILLS_DIR.mkdir()
        self.module.CAPABILITY_MAP = root / "capabilities.json"
        self.module.CAPABILITY_MAP.write_text(json.dumps({"capabilities": {}}), encoding="utf-8")
        self.module.PROFILES_DIR = root / "profiles"
        self.module.PROFILES_DIR.mkdir()
        self.module.SUITES_DIR = root / "suites"
        self.module.SUITES_DIR.mkdir()
        self.module.RETIRED_SKILLS = root / "retired.json"
        self.module.RETIRED_SKILLS.write_text(json.dumps({
            "skills": {"brainstorming": {"reason": "harness-native"}},
            "blocked_repos": ["Obra/Superpowers"],
        }), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_api_get_keeps_404_as_missing(self):
        error = HTTPError("https://api.github.com/repos/o/r", 404, "Not Found", {}, io.BytesIO())
        self.addCleanup(error.close)
        with patch.object(self.module, "urlopen", side_effect=error):
            self.assertIsNone(self.module.api_get("/repos/o/r", None))

    def test_api_get_does_not_turn_403_into_upstream_gone(self):
        error = HTTPError("https://api.github.com/repos/o/r", 403, "Forbidden", {}, io.BytesIO())
        self.addCleanup(error.close)
        with patch.object(self.module, "urlopen", side_effect=error), patch.object(self.module.time, "sleep"):
            with self.assertRaises(HTTPError):
                self.module.api_get("/repos/o/r", None)

    def test_load_retired_normalises_repo_case(self):
        ids, repos = self.module.load_retired()
        self.assertEqual(ids, {"brainstorming"})
        self.assertEqual(repos, {"obra/superpowers"})

    def test_remove_skill_archives_payload_and_registers_retirement(self):
        m = self.module
        root = Path(self.tmp.name)
        catalog = root / "default.json"
        overrides = root / "origins.json"
        archive = root / "archive"
        catalog.write_text(json.dumps({
            "tiers": {"high": {"skills": [{"id": "demo"}, {"id": "keep"}]}}
        }), encoding="utf-8")
        overrides.write_text(json.dumps({"demo": "https://github.com/o/r"}), encoding="utf-8")
        payload = m.SKILLS_DIR / "demo" / "SKILL.md"
        payload.parent.mkdir(parents=True)
        payload.write_text("demo", encoding="utf-8")

        with patch.object(m, "DEFAULT_CATALOG", catalog), \
                patch.object(m, "ORIGIN_OVERRIDES", overrides), \
                patch.object(m, "ARCHIVE_DIR", archive), \
                patch.object(m.subprocess, "run") as run:
            self.assertTrue(m.remove_skill(
                "demo", reason="low_score", detail="score 10", origin_url="https://github.com/o/r"
            ))
            self.assertFalse(m.remove_skill("demo"))
        run.assert_not_called()

        self.assertFalse(payload.exists())
        archived = archive / m.today() / "demo" / "SKILL.md"
        self.assertTrue(archived.exists())
        self.assertEqual(archived.read_text(encoding="utf-8"), "demo")
        self.assertEqual(
            [item["id"] for item in json.loads(catalog.read_text())["tiers"]["high"]["skills"]],
            ["keep"],
        )
        self.assertEqual(json.loads(overrides.read_text()), {})
        retired = json.loads(m.RETIRED_SKILLS.read_text())["skills"]["demo"]
        self.assertEqual(retired["group"], "weekly-prune")
        self.assertIn("low_score", retired["reason"])
        self.assertEqual(retired["origin_url"], "https://github.com/o/r")

    def test_remove_skill_rolls_back_when_metadata_write_fails(self):
        m = self.module
        root = Path(self.tmp.name)
        catalog = root / "default.json"
        overrides = root / "origins.json"
        catalog.write_text(json.dumps({
            "tiers": {"high": {"skills": [{"id": "demo"}]}}
        }), encoding="utf-8")
        overrides.write_text("{}", encoding="utf-8")
        original_catalog = catalog.read_bytes()
        payload = m.SKILLS_DIR / "demo" / "SKILL.md"
        payload.parent.mkdir(parents=True)
        payload.write_text("demo", encoding="utf-8")

        with patch.object(m, "DEFAULT_CATALOG", catalog), \
                patch.object(m, "ORIGIN_OVERRIDES", overrides), \
                patch.object(m, "ARCHIVE_DIR", root / "archive"), \
                patch.object(m, "write_json_atomic", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                m.remove_skill("demo", reason="low_score")
        self.assertTrue(payload.exists())
        self.assertEqual(catalog.read_bytes(), original_catalog)

    def test_register_candidate_skips_retired_id(self):
        m = self.module
        m.collect_skill_files = lambda candidate, remote_path, token: [("skills/x/SKILL.md", 10)]
        candidate = m.Candidate(
            owner="someone", repo="skills", url="https://github.com/someone/skills",
            stars=100, forks=1, pushed_at="2026-10-01T00:00:00Z", description="", topics=[],
            license="MIT", default_branch="main",
        )
        candidate.has_root_skill = False
        candidate.skill_subdirs = ["skills/brainstorming", "skills/fresh-skill"]
        installed = m.register_candidate(candidate, token=None, apply=False)
        self.assertEqual(installed, ["fresh-skill"])

    def test_license_is_a_hard_auto_import_gate(self):
        m = self.module
        candidate = m.Candidate(
            owner="someone",
            repo="native-skill",
            url="https://github.com/someone/native-skill",
            stars=3000,
            forks=10,
            pushed_at=datetime.now(timezone.utc).isoformat(),
            description="A native agent skill with enough description to earn quality points.",
            topics=["claude-skills"],
            license="MIT",
            default_branch="main",
        )
        candidate.has_root_skill = True
        m.score_candidate(candidate, {})
        self.assertEqual(candidate.verdict, "import")
        candidate.license = "NOASSERTION"
        m.score_candidate(candidate, {})
        self.assertEqual(candidate.verdict, "review")

    def test_register_candidate_defensively_rejects_unknown_license(self):
        m = self.module
        candidate = m.Candidate(
            owner="someone",
            repo="native-skill",
            url="https://github.com/someone/native-skill",
            stars=3000,
            forks=10,
            pushed_at=datetime.now(timezone.utc).isoformat(),
            description="",
            topics=[],
            license=None,
            default_branch="main",
        )
        candidate.has_root_skill = True
        with patch.object(m, "collect_skill_files") as collect:
            self.assertEqual(m.register_candidate(candidate, token=None, apply=True), [])
        collect.assert_not_called()

    def test_real_registry_is_consistent(self):
        data = json.loads((ROOT / "catalog" / "retired-skills.json").read_text(encoding="utf-8"))
        catalog = json.loads((ROOT / "catalog" / "default-skills.json").read_text(encoding="utf-8"))
        live = {s["id"] for tier in catalog["tiers"].values() for s in tier["skills"]}
        leaked = sorted(set(data["skills"]) & live)
        self.assertEqual(leaked, [], "retired skills must not remain in default-skills.json")
        for skill_id in data["skills"]:
            self.assertFalse((ROOT / "skills" / "default" / skill_id).exists(), skill_id)

    def test_blocked_repos_do_not_cover_live_origins(self):
        """A whole-repo block must not cut off a skill we still ship.

        Guards the design-school decision: blocking elayadesign is only safe
        because the in-repo redesign-existing-projects comes from taste-skill.
        """
        data = json.loads((ROOT / "catalog" / "retired-skills.json").read_text(encoding="utf-8"))
        blocked = {r.lower() for r in data.get("blocked_repos", [])}
        enriched = json.loads((ROOT / "catalog" / "skills.enriched.json").read_text(encoding="utf-8"))
        clashes = []
        for skill in enriched["skills"]:
            origin = skill.get("origin") or {}
            for key in ("origin_url", "mirror_source_url"):
                url = origin.get(key) or ""
                match = re.search(r"github\.com/([^/]+/[^/]+)", url)
                if match and match.group(1).lower().removesuffix(".git") in blocked:
                    clashes.append(f"{skill['id']} -> {url}")
        self.assertEqual(clashes, [], "blocked_repos must not contain a live skill origin")


if __name__ == "__main__":
    unittest.main()
