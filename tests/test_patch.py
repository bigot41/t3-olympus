"""Tests for patch.files() (needs T3's original server.asar backup)."""
import pathlib, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import patch


class Resilience(unittest.TestCase):
    def test_server_hook_failure_keeps_other_hooks_and_source(self):
        source = 'return fromRunner("ClaudeTextGeneration",'
        header = {"files": {"binCli-test.mjs": {"offset": "0", "size": len(source)}}}
        for name in ("dist", "server", "apps"):
            header = {"files": {name: header}}
        def fail(value):
            raise ValueError("changed anchor")
        with mock.patch.object(patch, "read_asar", return_value=(header, source.encode())), \
             mock.patch.object(patch, "lean_titles", side_effect=lambda value: value + " A"), \
             mock.patch.object(patch, "sqlite_sidecars", side_effect=fail), \
             mock.patch.object(patch, "background_agents", side_effect=lambda value: value + " B"), \
             mock.patch.object(patch, "reasoning_controls", side_effect=lambda value: value + " C"), \
             mock.patch("sys.stderr"):
            first = patch.server_files()
            self.assertEqual(first, patch.server_files())
        self.assertEqual(next(iter(first.values())), source + " A B C")

    def test_is_patched_handles_value_error(self):
        with mock.patch.object(patch, "read_asar", side_effect=ValueError("bad header")):
            self.assertFalse(patch.is_patched())

    def test_patch_writes_ui_without_rewriting_archive_data(self):
        header = {"files": {}}
        for name in reversed(patch.CLIENT):
            header = {"files": {name: header}}
        with tempfile.TemporaryDirectory() as directory, \
             mock.patch.object(patch, "BACKUP", pathlib.Path(directory)), \
             mock.patch.object(patch, "OUT", pathlib.Path(directory) / "ui"), \
             mock.patch.object(patch, "is_unpacked", return_value=True), \
             mock.patch.object(patch, "read_asar", return_value=(header, b"original")), \
             mock.patch.object(patch, "files", return_value={"index.html": "html", "olympus.css": "css", "olympus.js": "js"}), \
             mock.patch.object(patch, "server_files", return_value={}), \
             mock.patch.object(patch, "stage_server"), \
             mock.patch.object(patch, "write_asar") as write, mock.patch("sys.stderr"):
            patch.patch()
            self.assertEqual((patch.OUT / "olympus.js").read_text(), "js")
            self.assertEqual((patch.OUT / "index.html").read_text(), "html")
            self.assertEqual((patch.OUT / "olympus.css").read_text(), "css")
            self.assertEqual(write.call_args.args[2], b"original")


@unittest.skipUnless(patch.BACKUP.exists(), "no server.asar backup")
class Files(unittest.TestCase):
    def test_index_html(self):
        html = patch.files()["index.html"]
        hook = html.index("olympus:thread")
        self.assertLess(hook, html.index('<script type="module"'))
        self.assertLess(html.rfind("<script", 0, hook), hook)
        self.assertIn("/olympus.css", html)
        self.assertIn("/olympus.js", html)

    def test_olympus_js(self):
        js = patch.files()["olympus.js"]
        self.assertIn("OlympusTurn", js)
        self.assertIn("olympus-turn", js)
        self.assertNotIn("olympus-next", js)  # the old polled card is gone
        self.assertIn("data-olympus-project-child", js)
        self.assertNotIn("olympus-workspace-dialog", js)
        self.assertNotIn("olympus-workspace-button", js)
        self.assertNotIn("/*WORKSPACES*/", js)

    def test_invalid_workspace_manifest_does_not_break_other_assets(self):
        with mock.patch.object(patch, "groups", side_effect=ValueError("invalid manifest")), mock.patch("sys.stderr"):
            assets = patch.files()
        self.assertIn("OlympusTurn", assets["olympus.js"])
        self.assertIn("/olympus.css", assets["index.html"])
        self.assertNotIn("/*WORKSPACES*/", assets["olympus.js"])


if __name__ == "__main__":
    unittest.main()
