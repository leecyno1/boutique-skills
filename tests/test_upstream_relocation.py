import base64
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]


def load_module():
    name = "upstream_relocation_under_test"
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "check_upstream_updates.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


TREE = {
    "main": [
        "skills/category/new-name/SKILL.md",
        "skills/category/other/SKILL.md",
        "skills/unrelated/SKILL.md",
    ],
    "stable-v1": [
        "skills/legacy-name/SKILL.md",
    ],
}


class RelocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.skills_dir = Path(cls.tmp.name)
        cls.module.SKILLS_DIR = cls.skills_dir

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self._orig_repo_tree = self.module.repo_tree
        self._orig_candidate_refs = self.module.candidate_refs
        self._orig_list_branches = self.module.list_branches

    def tearDown(self):
        self.module.repo_tree = self._orig_repo_tree
        self.module.candidate_refs = self._orig_candidate_refs
        self.module.list_branches = self._orig_list_branches

    def make_skill(self, skill_id, content=b"same content"):
        path = self.skills_dir / skill_id / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def test_persist_relocation_updates_source_line(self):
        self.make_skill("demo")
        source_txt = self.skills_dir / "demo" / "SOURCE.txt"
        source_txt.write_text("Source: https://github.com/o/r\nLicense: MIT\n", encoding="utf-8")
        source = self.module.GitHubSource(
            "demo", "https://github.com/o/r/tree/main/skills/demo", "o", "r", "main", "skills/demo", False
        )
        overrides = self.skills_dir / "overrides.json"
        with patch.object(self.module, "ORIGIN_OVERRIDES", overrides):
            self.module.persist_relocation(source)
        self.assertEqual(
            source_txt.read_text(encoding="utf-8"),
            f"Source: {source.url}\nLicense: MIT\n",
        )
        self.assertEqual(json.loads(overrides.read_text(encoding="utf-8")), {"demo": source.url})

    def source(self, skill_id, path):
        return self.module.GitHubSource(
            skill_id, f"https://github.com/o/r/tree/main/{path}", "o", "r", "main", path, False
        )

    def patch_tree(self, refs, shas):
        def fake_repo_tree(source, token, ref):
            return [
                {"path": path, "sha": shas.get(path, "0" * 40)}
                for path in TREE.get(ref, [])
            ]

        def fake_candidate_refs(source, current_ref, token):
            return refs

        self.module.repo_tree = fake_repo_tree
        self.module.candidate_refs = fake_candidate_refs

    def test_api_get_keeps_404_as_missing(self):
        error = HTTPError("https://api.github.com/repos/o/r", 404, "Not Found", {}, io.BytesIO())
        self.addCleanup(error.close)
        with patch.object(self.module, "urlopen", side_effect=error):
            self.assertIsNone(self.module.api_get("/repos/o/r", None))

    def test_api_get_does_not_turn_403_into_missing(self):
        error = HTTPError("https://api.github.com/repos/o/r", 403, "Forbidden", {}, io.BytesIO())
        self.addCleanup(error.close)
        with patch.object(self.module, "urlopen", side_effect=error), patch.object(self.module.time, "sleep"):
            with self.assertRaises(HTTPError):
                self.module.api_get("/repos/o/r", None)

    def test_raw_file_bytes_uses_contents_api(self):
        source = self.source("demo", "skills/demo")
        payload = {
            "content": base64.b64encode(b"hello").decode("ascii"),
            "encoding": "base64",
        }
        with patch.object(self.module, "api_get", return_value=payload) as api_get:
            self.assertEqual(
                self.module.raw_file_bytes(source, None, "main", "skills/demo/SKILL.md"),
                b"hello",
            )
        api_get.assert_called_once_with(
            "/repos/o/r/contents/skills/demo/SKILL.md?ref=main", None
        )

    def test_raw_file_bytes_falls_back_to_raw_host(self):
        source = self.source("demo", "skills/demo")
        with patch.object(self.module, "api_get", side_effect=URLError("api unavailable")), \
                patch.object(self.module, "urlopen", return_value=io.BytesIO(b"raw")):
            self.assertEqual(
                self.module.raw_file_bytes(source, None, "main", "skills/demo/SKILL.md"),
                b"raw",
            )

    def test_repo_tree_allows_missing_ref_for_branch_fallback(self):
        source = self.source("demo", "skills/demo")
        self.module.TREE_CACHE.clear()
        with patch.object(self.module, "api_get", return_value=None):
            self.assertEqual(self.module.repo_tree(source, None, "main"), [])

    def test_repo_tree_rejects_invalid_response(self):
        source = self.source("demo", "skills/demo")
        self.module.TREE_CACHE.clear()
        with patch.object(self.module, "api_get", return_value={"message": "Bad credentials"}):
            with self.assertRaises(URLError):
                self.module.repo_tree(source, None, "main")

    def test_repo_tree_rejects_truncated_response(self):
        source = self.source("demo", "skills/demo")
        self.module.TREE_CACHE.clear()
        with patch.object(self.module, "api_get", return_value={"truncated": True, "tree": []}):
            with self.assertRaises(URLError):
                self.module.repo_tree(source, None, "main")

    def test_path_source_falls_back_to_contents_when_tree_is_truncated(self):
        source = self.source("demo", "skills/demo")
        files = [{"path": "skills/demo/SKILL.md", "type": "file"}]
        with patch.object(
            self.module,
            "repo_tree",
            side_effect=URLError("GitHub tree response truncated for o/r@main"),
        ), patch.object(self.module, "list_contents", return_value=("ok", files)) as list_contents:
            self.assertEqual(
                self.module.tree_files_for_source(source, None, "main"),
                ("ok", files),
            )
        list_contents.assert_called_once_with(source, None, "main", "skills/demo", recursive=True)

    def test_path_source_does_not_hide_other_tree_errors(self):
        source = self.source("demo", "skills/demo")
        with patch.object(self.module, "repo_tree", side_effect=URLError("network down")):
            with self.assertRaises(URLError):
                self.module.tree_files_for_source(source, None, "main")

    def test_list_contents_rejects_invalid_child_response(self):
        source = self.source("demo", "skills/demo")
        root = [{"path": "skills/demo/references", "type": "dir"}]
        with patch.object(self.module, "api_get", side_effect=[root, None]):
            with self.assertRaises(URLError):
                self.module.list_contents(source, None, "main", "skills/demo", recursive=True)

    def test_list_contents_encodes_ref_and_path(self):
        source = self.module.GitHubSource(
            "demo", "https://github.com/o/r", "o", "r", "release/v3.8.55", "skills/demo", False
        )
        with patch.object(self.module, "api_get", return_value=[]) as api_get:
            self.assertEqual(
                self.module.list_contents(source, None, "release/v3.8.55", "skills/demo"),
                ("ok", []),
            )
        api_get.assert_called_once_with(
            "/repos/o/r/contents/skills/demo?ref=release%2Fv3.8.55", None
        )

    def test_parse_github_url_keeps_versioned_release_ref(self):
        source = self.module.parse_github_url(
            "cli-a2a",
            "https://github.com/diegosouzapw/OmniRoute/tree/release/v3.8.55/skills/cli-a2a",
        )
        self.assertEqual(source.ref, "release/v3.8.55")
        self.assertEqual(source.path, "skills/cli-a2a")

    def test_parse_github_url_keeps_versioned_release_root(self):
        source = self.module.parse_github_url(
            "cli-a2a",
            "https://github.com/diegosouzapw/OmniRoute/tree/release/v3.8.55",
        )
        self.assertEqual(source.ref, "release/v3.8.55")
        self.assertEqual(source.path, "")

    def test_repo_tree_encodes_refs_with_slashes(self):
        source = self.module.GitHubSource(
            "demo", "https://github.com/o/r", "o", "r", "release/v3.8.55", "skills/demo", False
        )
        self.module.TREE_CACHE.clear()
        with patch.object(
            self.module,
            "api_get",
            return_value={"tree": [{"type": "blob", "path": "skills/demo/SKILL.md"}]},
        ) as api_get:
            files = self.module.repo_tree(source, None, "release/v3.8.55")
        api_get.assert_called_once_with(
            "/repos/o/r/git/trees/release%2Fv3.8.55?recursive=1", None
        )
        self.assertEqual([item["path"] for item in files], ["skills/demo/SKILL.md"])

    def test_main_fails_when_any_source_errors(self):
        source = self.source("demo", "skills/demo")
        with patch.object(self.module, "load_sources", return_value=[source]), \
                patch.object(self.module, "check_source", return_value={"skill_id": "demo", "status": "error"}), \
                patch.object(self.module, "write_reports"), \
                patch.object(self.module, "gh_token", return_value=None), \
                patch.object(sys, "argv", ["check_upstream_updates.py", "--output", "/tmp/upstream-test.json"]):
            self.assertEqual(self.module.main(), 1)

    def test_version_key_orders_branches(self):
        self.assertEqual(self.module.version_key("taste-skill-v1.9"), (1, 9))
        self.assertEqual(self.module.version_key("v2.5"), (2, 5))
        self.assertEqual(self.module.version_key("main"), (0,))

    def test_candidate_refs_only_stable_or_versioned(self):
        self.module.list_branches = lambda source, token: [
            "main",
            "taste-skill-v1.9",
            "taste-skill-v2",
            "feature/v9",
            "scene-media",
            "stable-2024",
        ]
        refs = self.module.candidate_refs(self.source("x", "skills/x"), "main", None)
        self.assertEqual(refs[0], "main")
        self.assertIn("taste-skill-v2", refs)
        self.assertIn("taste-skill-v1.9", refs)
        self.assertIn("stable-2024", refs)
        self.assertNotIn("feature/v9", refs)
        self.assertNotIn("scene-media", refs)

    def test_content_match_beats_name_match(self):
        local = self.make_skill("demo", b"exact")
        sha = self.module.git_blob_sha_bytes(local.read_bytes())
        self.patch_tree(["main"], {"skills/category/new-name/SKILL.md": sha})
        hit = self.module.find_relocation(self.source("demo", "skills/demo"), None, "main")
        self.assertEqual(hit, ("main", "skills/category/new-name", "content"))

    def test_unique_dir_name_is_used(self):
        self.make_skill("demo")
        self.patch_tree(["main"], {})
        hit = self.module.find_relocation(self.source("demo", "skills/new-name"), None, "main")
        self.assertEqual(hit, ("main", "skills/category/new-name", "name"))

    def test_ambiguous_dir_name_is_not_guessed(self):
        self.make_skill("demo")
        self.patch_tree(["main"], {})
        TREE["main"].append("skills/other-category/new-name/SKILL.md")
        try:
            hit = self.module.find_relocation(self.source("demo", "skills/new-name"), None, "main")
            self.assertIsNone(hit)
        finally:
            TREE["main"].pop()

    def test_same_path_on_version_branch(self):
        self.make_skill("legacy")
        self.patch_tree(["main", "stable-v1"], {})
        hit = self.module.find_relocation(self.source("legacy", "skills/legacy-name"), None, "main")
        self.assertEqual(hit, ("stable-v1", "skills/legacy-name", "path"))


if __name__ == "__main__":
    unittest.main()
