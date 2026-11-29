import copy
import tempfile
import unittest
from pathlib import Path
from validate_research_plan import validate


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "plan.md").write_text("# Roadmap", encoding="utf-8")
        self.manifest = {"version": 1, "groups": [{"title": "Track", "source": "plan.md",
                         "items": [{"id": "A", "label": "Milestone", "pr": None}]}]}

    def test_valid(self):
        self.assertEqual(validate(self.manifest, self.root), 1)

    def test_duplicate(self):
        items = self.manifest["groups"][0]["items"]
        items.append(copy.deepcopy(items[0]))
        with self.assertRaises(ValueError):
            validate(self.manifest, self.root)

    def test_missing_and_traversal(self):
        for path in ["missing.md", "../plan.md"]:
            self.manifest["groups"][0]["source"] = path
            with self.assertRaises(ValueError):
                validate(self.manifest, self.root)

    def test_invalid_pr(self):
        for value in [True, 0, -1, "42", 9007199254740992]:
            self.manifest["groups"][0]["items"][0]["pr"] = value
            with self.assertRaises(ValueError):
                validate(self.manifest, self.root)

    def test_missing_pr(self):
        del self.manifest["groups"][0]["items"][0]["pr"]
        with self.assertRaises(ValueError):
            validate(self.manifest, self.root)
