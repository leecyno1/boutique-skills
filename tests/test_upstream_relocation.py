import base64
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from datetime import datetime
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
        path = self.module.SKILLS_DIR / skill_id / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def transaction_root(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        skills = root / "skills" / "default"
        skills.mkdir(parents=True)
        for name, value in {
            "ROOT": root,
            "SKILLS_DIR": skills,
            "SYNC_BASELINE": root / "catalog" / "upstream-sync-baseline.json",
            "ORIGIN_OVERRIDES": root / "catalog" / "native-origin-overrides.json",
        }.items():
            patcher = patch.object(self.module, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        return root, skills

    def upstream_entry(self, path, content):
        return {
            "path": path,
            "type": "blob",
            "sha": self.module.git_blob_sha_bytes(content),
        }

    def baseline_for(self, source, files):
        return {
            "schema_version": 1,
            "skills": {
                source.skill_id: {
                    "url": source.url,
                    "owner": source.owner,
                    "repo": source.repo,
                    "ref": source.ref,
                    "path": source.path,
                    "is_file": source.is_file,
                    "files": files,
                }
            },
        }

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
                patch.object(self.module, "plan_source", return_value=({"skill_id": "demo", "status": "error"}, None)), \
                patch.object(self.module, "load_sync_baseline", return_value={"schema_version": 1, "skills": {}}), \
                patch.object(self.module, "git_local_changes", return_value=set()), \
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


    def test_apply_stages_then_atomically_replaces_live_skill(self):
        root, skills = self.transaction_root()
        local = self.make_skill("demo", b"old")
        source = self.source("demo", "skills/demo")
        entry = self.upstream_entry("skills/demo/SKILL.md", b"new")
        baseline = {"schema_version": 1, "skills": {}}
        with patch.object(self.module, "repo_metadata", return_value={}), \
                patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])), \
                patch.object(self.module, "raw_file_bytes", return_value=b"new"):
            result, plan = self.module.plan_source(source, None, baseline, set())
            self.assertEqual(local.read_bytes(), b"old")
            staging = root / "staging"
            self.module.stage_plan(plan, None, staging)
            self.assertEqual(local.read_bytes(), b"old")
            self.assertEqual((staging / "demo" / "SKILL.md").read_bytes(), b"new")
            self.module.commit_plans([plan], staging, baseline)
        self.assertEqual(local.read_bytes(), b"new")
        self.assertEqual(result["status"], "updated")
        saved = json.loads(self.module.SYNC_BASELINE.read_text(encoding="utf-8"))
        self.assertEqual(saved["skills"]["demo"]["files"]["SKILL.md"], entry["sha"])

    def test_apply_refuses_to_overwrite_local_modification_without_baseline(self):
        self.transaction_root()
        local = self.make_skill("demo", b"local edit")
        source = self.source("demo", "skills/demo")
        entry = self.upstream_entry("skills/demo/SKILL.md", b"upstream")
        with patch.object(self.module, "repo_metadata", return_value={}), \
                patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])):
            result, plan = self.module.plan_source(
                source,
                None,
                {"schema_version": 1, "skills": {}},
                {"skills/default/demo/SKILL.md"},
            )
        self.assertEqual(result["status"], "conflict")
        self.assertIsNone(plan)
        self.assertEqual(local.read_bytes(), b"local edit")

    def test_apply_allows_update_when_baseline_matches_live_file(self):
        self.transaction_root()
        local = self.make_skill("demo", b"old")
        source = self.source("demo", "skills/demo")
        old_sha = self.module.git_blob_sha_bytes(b"old")
        entry = self.upstream_entry("skills/demo/SKILL.md", b"new")
        baseline = self.baseline_for(source, {"SKILL.md": old_sha})
        with patch.object(self.module, "repo_metadata", return_value={}), \
                patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])):
            result, plan = self.module.plan_source(source, None, baseline, set())
        self.assertEqual(result["status"], "would_update")
        self.assertIsNotNone(plan)
        self.assertEqual(local.read_bytes(), b"old")

    def test_deletion_reconciliation_preserves_local_only_files(self):
        root, skills = self.transaction_root()
        local = self.make_skill("demo", b"same")
        old_file = skills / "demo" / "old.txt"
        local_file = skills / "demo" / "local.txt"
        old_file.write_bytes(b"old")
        local_file.write_bytes(b"local")
        source = self.source("demo", "skills/demo")
        same_sha = self.module.git_blob_sha_bytes(b"same")
        baseline = self.baseline_for(
            source,
            {"SKILL.md": same_sha, "old.txt": self.module.git_blob_sha_bytes(b"old")},
        )
        entry = self.upstream_entry("skills/demo/SKILL.md", b"same")
        with patch.object(self.module, "repo_metadata", return_value={}), \
                patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])):
            result, plan = self.module.plan_source(source, None, baseline, set())
            self.assertEqual(plan["deletions"], ["old.txt"])
            self.assertEqual(result["deletion_candidates"], ["skills/default/demo/local.txt"])
            staging = root / "staging"
            self.module.stage_plan(plan, None, staging)
            self.module.commit_plans([plan], staging, baseline)
        self.assertEqual(local.read_bytes(), b"same")
        self.assertFalse(old_file.exists())
        self.assertEqual(local_file.read_bytes(), b"local")

    def test_deletion_reconciliation_rejects_locally_modified_baseline_file(self):
        self.transaction_root()
        self.make_skill("demo", b"same")
        modified = self.module.SKILLS_DIR / "demo" / "old.txt"
        modified.write_bytes(b"local edit")
        source = self.source("demo", "skills/demo")
        baseline = self.baseline_for(
            source,
            {
                "SKILL.md": self.module.git_blob_sha_bytes(b"same"),
                "old.txt": self.module.git_blob_sha_bytes(b"original"),
            },
        )
        entry = self.upstream_entry("skills/demo/SKILL.md", b"same")
        with patch.object(self.module, "repo_metadata", return_value={}), \
                patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])):
            result, plan = self.module.plan_source(source, None, baseline, set())
        self.assertEqual(result["status"], "conflict")
        self.assertIsNone(plan)
        self.assertEqual(modified.read_bytes(), b"local edit")

    def test_download_failure_does_not_touch_live_skill(self):
        root, skills = self.transaction_root()
        local = self.make_skill("demo", b"old")
        source = self.source("demo", "skills/demo")
        entry = self.upstream_entry("skills/demo/SKILL.md", b"new")
        with patch.object(self.module, "repo_metadata", return_value={}), \
                patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])):
            _, plan = self.module.plan_source(source, None, {"schema_version": 1, "skills": {}}, set())
        with patch.object(self.module, "raw_file_bytes", side_effect=URLError("download failed")):
            with self.assertRaises(URLError):
                self.module.stage_plan(plan, None, root / "staging")
        self.assertEqual(local.read_bytes(), b"old")

    def test_commit_rollback_restores_all_live_skills(self):
        root, skills = self.transaction_root()
        demos = {skill_id: self.make_skill(skill_id, b"old") for skill_id in ("demo", "other")}
        plans = []
        baseline = {"schema_version": 1, "skills": {}}
        with patch.object(self.module, "repo_metadata", return_value={}):
            for skill_id in demos:
                source = self.source(skill_id, f"skills/{skill_id}")
                entry = self.upstream_entry(f"skills/{skill_id}/SKILL.md", b"new")
                with patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])):
                    _, plan = self.module.plan_source(source, None, baseline, set())
                plans.append(plan)
        staging = root / "staging"
        with patch.object(self.module, "raw_file_bytes", return_value=b"new"):
            for plan in plans:
                self.module.stage_plan(plan, None, staging)
        real_replace = self.module.os.replace

        def fail_second_swap(source_path, destination_path):
            if Path(source_path) == staging / "other" and Path(destination_path) == skills / "other":
                raise OSError("swap failed")
            return real_replace(source_path, destination_path)

        with patch.object(self.module.os, "replace", side_effect=fail_second_swap):
            with self.assertRaises(OSError):
                self.module.commit_plans(plans, staging, baseline)
        for local in demos.values():
            self.assertEqual(local.read_bytes(), b"old")
        self.assertFalse(self.module.SYNC_BASELINE.exists())

    def test_idempotent_rerun_after_apply_has_no_changes(self):
        self.transaction_root()
        local = self.make_skill("demo", b"old")
        source = self.source("demo", "skills/demo")
        entry = self.upstream_entry("skills/demo/SKILL.md", b"new")
        baseline = {"schema_version": 1, "skills": {}}
        with patch.object(self.module, "repo_metadata", return_value={}), \
                patch.object(self.module, "tree_files_for_source", return_value=("ok", [entry])), \
                patch.object(self.module, "raw_file_bytes", return_value=b"new"):
            _, plan = self.module.plan_source(source, None, baseline, set())
            staging = self.module.ROOT / "staging"
            self.module.stage_plan(plan, None, staging)
            self.module.commit_plans([plan], staging, baseline)
            saved_baseline = self.module.load_sync_baseline()
            result, second_plan = self.module.plan_source(source, None, saved_baseline, set())
        self.assertEqual(local.read_bytes(), b"new")
        self.assertEqual(result["status"], "current")
        self.assertEqual(second_plan["changes"], [])
        self.assertEqual(second_plan["deletions"], [])

    def test_latest_report_keeps_timestamp_when_content_is_unchanged(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        output = Path(temporary.name) / "latest.json"
        results = [{
            "skill_id": "demo",
            "status": "current",
            "changed": [],
            "added": [],
            "deleted": [],
            "owner": "o",
            "repo": "r",
            "url": "https://github.com/o/r",
        }]
        times = iter([datetime(2026, 12, 1, 1, 0, 0), datetime(2026, 12, 1, 2, 0, 0)])

        class FakeDateTime:
            @staticmethod
            def now():
                return next(times)

        with patch.object(self.module, "datetime", FakeDateTime):
            self.module.write_reports(results, output)
            first_json = output.read_text(encoding="utf-8")
            first_markdown = output.with_suffix(".md").read_text(encoding="utf-8")
            self.module.write_reports(results, output)
        self.assertEqual(output.read_text(encoding="utf-8"), first_json)
        self.assertEqual(output.with_suffix(".md").read_text(encoding="utf-8"), first_markdown)
        self.assertEqual(json.loads(first_json)["generated_at"], "2026-12-01T01:00:00")

    def test_main_apply_aborts_all_commits_when_one_source_errors(self):
        root, _ = self.transaction_root()
        sources = [self.source("demo", "skills/demo"), self.source("other", "skills/other")]
        plan = {"changes": [{"rel": "SKILL.md", "entry": {}}], "deletions": []}
        with patch.object(self.module, "STAGING_DIR", root / "staging"), \
                patch.object(self.module, "load_sources", return_value=sources), \
                patch.object(self.module, "load_sync_baseline", return_value={"schema_version": 1, "skills": {}}), \
                patch.object(self.module, "git_local_changes", return_value=set()), \
                patch.object(
                    self.module,
                    "plan_source",
                    side_effect=[({"skill_id": "demo", "status": "would_update"}, plan), ({"skill_id": "other", "status": "error"}, None)],
                ), \
                patch.object(self.module, "stage_plan") as stage_plan, \
                patch.object(self.module, "commit_plans") as commit_plans, \
                patch.object(self.module, "write_reports"), \
                patch.object(self.module, "gh_token", return_value=None), \
                patch.object(sys, "argv", ["check_upstream_updates.py", "--apply", "--output", "/tmp/upstream-test.json"]):
            self.assertEqual(self.module.main(), 1)
        stage_plan.assert_called_once()
        commit_plans.assert_not_called()
        self.assertFalse((root / "staging").exists())


if __name__ == "__main__":
    unittest.main()
