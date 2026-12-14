"""Workspace grouping and organizer sorting, without touching live sessions."""
import json, pathlib, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import organize, workspace_groups


class Groups(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.manifest = self.root / "workspaces.json"
        patcher = mock.patch.object(workspace_groups, "MANIFEST", self.manifest)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, value):
        self.manifest.write_text(json.dumps(value), encoding="utf-8")

    def entry(self, **changes):
        return {"label": "3D renders", "title": "Operations / 3D renders", "root": str(self.root), **changes}

    def test_missing_manifest_is_optional(self):
        self.assertEqual(workspace_groups.groups(), {})

    def test_loads_only_explicit_roots_without_models_or_scanning(self):
        data = {"Operations": [self.entry()]}
        self.write(data)
        with mock.patch.object(pathlib.Path, "rglob", side_effect=AssertionError("no tree scan")):
            self.assertEqual(workspace_groups.groups(), data)

    def test_bad_entries_fail_closed(self):
        for data in ([], {"Operations": "not a list"}, {"Operations": [{}]},
                     {"Operations": [self.entry(root="relative")]},
                     {"Operations": [self.entry(root=str(self.root / "missing"))]},
                     {"Operations": [self.entry(title="Other / 3D renders")]},
                     {"Operations": [self.entry(), self.entry()]}):
            with self.subTest(data=data):
                self.write(data)
                with self.assertRaises(ValueError):
                    workspace_groups.groups()

    def test_unavailable_roots_can_be_omitted_without_losing_valid_groups(self):
        self.write({"Operations": [self.entry(), self.entry(label="Missing", title="Operations / Missing",
                                                          root=str(self.root / "missing"))]})
        self.assertEqual(workspace_groups.groups(available_only=True), {"Operations": [self.entry()]})


class Organizing(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(organize.CONFIG, {"preserve_project_workspaces": True})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_project_roots_keep_their_actual_binding(self):
        for root in (str(pathlib.Path(organize.P) / "some-project"),
                     str(pathlib.Path(organize.P) / "project with spaces"),
                     str(pathlib.Path(organize.P).parent / "external-project")):
            with self.subTest(root=root):
                self.assertIsNone(organize.target(root, "Client-specific task"))

    def test_profile_threads_are_untouched(self):
        self.assertIsNone(organize.target(str(pathlib.Path(organize.PROFILES) / "operations"), "Task"))

    def test_root_inbox_sorting_still_works(self):
        self.assertEqual(organize.target(organize.P, "Unknown task"), (organize.DEFAULT, False))

    def test_preservation_overrides_archive_rules(self):
        root = str(pathlib.Path(organize.P) / "archive-fragment" / "project")
        with mock.patch.dict(organize.CONFIG, {"archive": ["archive-fragment"]}):
            self.assertIsNone(organize.target(root, "Task"))
            with mock.patch.dict(organize.CONFIG, {"preserve_project_workspaces": False}):
                self.assertEqual(organize.target(root, "Task"), (organize.DEFAULT, True))

    def test_legacy_consolidation_is_opt_in(self):
        with mock.patch.dict(organize.CONFIG, {"preserve_project_workspaces": False}):
            self.assertIsNotNone(organize.target(str(pathlib.Path(organize.P) / "some-project"), "Task"))


if __name__ == "__main__":
    unittest.main()
