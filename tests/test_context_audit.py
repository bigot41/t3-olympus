"""Context metadata inventory without reading live user state."""
import json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import context_audit


class ContextAudit(unittest.TestCase):
    def test_scoped_inventory_drift_and_secret_redaction(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = pathlib.Path(temporary)
            profiles = home / "profiles"
            project = home / "project"
            (profiles / "operations").mkdir(parents=True)
            project.mkdir()
            (project / "AGENTS.md").write_text("project-private-text", encoding="utf-8")
            (project / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
            (profiles / "workspaces.json").write_text(json.dumps({"Operations": [
                {"title": "Operations / Project", "root": str(project)}]}), encoding="utf-8")
            for relative, text in ((".agents/skills/audio/SKILL.md", "new"),
                                   (".codex/skills/audio/SKILL.md", "old"),
                                   (".codex/config.toml", '[mcp_servers.audio]\ncommand="private-command"\n'),
                                   (".t3/userdata/providers/codex/test/shadow/config.toml", '[mcp_servers.audio]\ncommand="private-command"\n'),
                                   (".claude.json", '{"mcpServers":{"github":{"token":"private-token"}}}')):
                path = home / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            report = context_audit.audit(home, profiles)
            self.assertEqual(report["global_mcp_servers"], {"codex": ["audio"], "claude": ["github"]})
            self.assertEqual(report["t3_codex_mcp_servers"], {"test": ["audio"]})
            self.assertTrue(report["duplicate_global_skills"][0]["content_differs"])
            self.assertTrue(report["projects"][0]["claude_imports_agents"])
            self.assertEqual(report["errors"], [])
            for private in ("private-command", "private-token", "project-private-text"):
                self.assertNotIn(private, json.dumps(report))

    def test_malformed_project_config_is_reported_without_contents(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = pathlib.Path(temporary)
            project = home / "project"
            project.mkdir()
            (project / ".mcp.json").write_text('{"token":"never-print-this",}', encoding="utf-8")
            (home / "workspaces.json").write_text(json.dumps({"Dev": [
                {"title": "Dev / Project", "root": str(project)}, {"title": "bad", "root": "relative"}]}), encoding="utf-8")
            report = context_audit.audit(home, home)
            self.assertEqual({item["error"] for item in report["errors"]}, {"JSONDecodeError", "RelativeWorkspaceRoot"})
            self.assertNotIn("never-print-this", json.dumps(report))
            self.assertIn("no root instruction file", context_audit.summary(report))
