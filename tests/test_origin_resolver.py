import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module():
    sys.path.insert(0, str(ROOT / "scripts"))
    name = "origin_resolver_under_test"
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "scripts" / "resolve_metadata_only_origins.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class OriginResolverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.skills_dir = Path(cls.tmp.name)
        cls._orig_skills_dir = cls.module.cu.SKILLS_DIR
        cls.module.cu.SKILLS_DIR = cls.skills_dir

    @classmethod
    def tearDownClass(cls):
        cls.module.cu.SKILLS_DIR = cls._orig_skills_dir
        cls.tmp.cleanup()

    def write_local(self, skill_id, body):
        path = self.skills_dir / skill_id / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return self.module.cu.git_blob_sha_bytes(body.encode("utf-8"))

    def test_content_match_beats_name_match(self):
        sha = self.write_local("demo", "body\n")
        dirs = {"skills/other-name": {"sha": sha}, "skills/demo": {"sha": "0" * 40}}
        self.assertEqual(self.module.match_skill("demo", dirs), ("skills/other-name", "content"))

    def test_duplicate_content_prefers_canonical_skills_path(self):
        sha = self.write_local("demo", "body\n")
        dirs = {
            ".claude/skills/demo": {"sha": sha},
            "skills/demo": {"sha": sha},
            "docs/zh-CN/skills/demo": {"sha": sha},
        }
        self.assertEqual(
            self.module.match_skill("demo", dirs), ("skills/demo", "content_canonical")
        )

    def test_unique_name_match_without_content(self):
        self.write_local("demo", "local body\n")
        dirs = {"plugins/x/skills/demo": {"sha": "1" * 40}}
        self.assertEqual(self.module.match_skill("demo", dirs), ("plugins/x/skills/demo", "skill_id"))

    def test_equal_rank_duplicates_stay_ambiguous(self):
        self.write_local("demo", "body\n")
        dirs = {"a/skills/demo": {"sha": "1" * 40}, "b/skills/demo": {"sha": "2" * 40}}
        self.assertEqual(self.module.match_skill("demo", dirs), (None, "ambiguous_skill_id"))

    def test_missing_skill_dir_is_not_found(self):
        self.write_local("demo", "body\n")
        dirs = {"skills/other": {"sha": "1" * 40}}
        self.assertEqual(self.module.match_skill("demo", dirs), (None, "not_found"))

    def test_wrapper_skills_are_not_targets(self):
        base = {"status": "metadata_only_root_no_skill_md", "path": "", "is_file": False,
                "owner": "o", "repo": "r"}
        self.assertTrue(self.module.is_metadata_only_root({**base, "skill_id": "demo"}))
        self.assertFalse(self.module.is_metadata_only_root({**base, "skill_id": "news-radar"}))


if __name__ == "__main__":
    unittest.main()
