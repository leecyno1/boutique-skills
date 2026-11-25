import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module():
    name = "category_drift_under_test"
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "check_category_drift.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class CategoryDriftTests(unittest.TestCase):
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
        self._orig_classify = self.module.classify_category
        # The classifier itself is covered elsewhere; here the description is
        # the category so the comparison logic is what gets tested.
        self.module.classify_category = lambda skill_id, description: description.strip()

    def tearDown(self):
        self.module.classify_category = self._orig_classify

    def write_skill(self, skill_id, description):
        path = self.skills_dir / skill_id / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\nname: {skill_id}\ndescription: {description}\n---\n\nbody\n",
            encoding="utf-8",
        )

    def item(self, skill_id, category, description=""):
        return {
            "id": skill_id,
            "primary_category": category,
            "description": description or category,
        }

    def test_unchanged_description_is_stable(self):
        self.write_skill("a", "finance-trading")
        changes, new = self.module.compare([self.item("a", "finance-trading")], [self.item("a", "finance-trading")])
        self.assertEqual(changes, [])
        self.assertEqual(new, [])

    def test_upstream_description_change_is_flagged(self):
        self.write_skill("a", "writing-content")
        changes, new = self.module.compare(
            [self.item("a", "finance-trading", "trade stocks")],
            [self.item("a", "writing-content", "write blog posts")],
        )
        self.assertEqual(changes, [("a", "trade stocks", "write blog posts")])
        self.assertEqual(new, [])

    def test_new_skill_is_listed_but_not_a_failure(self):
        self.write_skill("b", "coding-devtools")
        changes, new = self.module.compare([], [self.item("b", "coding-devtools")])
        self.assertEqual(changes, [])
        self.assertEqual(new, [("b", "coding-devtools")])

    def test_removed_skill_is_ignored(self):
        changes, new = self.module.compare([self.item("gone", "design-ui")], [])
        self.assertEqual(changes, [])
        self.assertEqual(new, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
