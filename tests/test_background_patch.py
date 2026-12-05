import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import background_patch, patch

# The shape of T3 Code 0.1.13's Claude text generation (server bundle)
SOURCE = '''import { a as decodeJsonReply, o as fromRunner } from "./ProviderEventLoggers.mjs";
before();
const makeClaudeTextGeneration = fn("makeClaudeTextGeneration")(function* (claudeSettings) {
	const runClaudeJson = fn("runClaudeJson")(function* ({ operation, cwd, prompt, outputSchema: outputSchemaJson, modelSelection, investigate, attachments }) {
		const settings = {
			...typeof thinking === "boolean" ? { alwaysThinkingEnabled: thinking } : {},
		};
		const apiModelId = resolveClaudeCatalogApiModelId(catalog, resolvedModelSelection);
		const runClaudeCommand = fn("runClaudeJson.runClaudeCommand")(function* (noSessionPersistence, withImages) {
			const spawnCommand = yield* resolveSpawnCommand(claudeSettings.binaryPath || "claude", [
				"--json-schema",
				jsonSchemaStr,
				...cliEffort ? ["--effort", cliEffort] : [],
			], { env: claudeEnvironment });
			const command = make$133(spawnCommand.command, spawnCommand.args, {
				env: claudeEnvironment,
				stdin: { stream: encodeText(make$115(stdin)) },
			});
		});
		const output = yield* decodeClaudeOutput(rawStdout);
		return yield* decodeEffect(outputSchemaJson)(envelope?.structured_output);
	});
	return fromRunner("ClaudeTextGeneration", (request) => scoped(runClaudeJson(request)));
});
after();
'''

# The shared runner (ProviderEventLoggers bundle)
RUNNER = '''function fromRunner(name, run) {
	const generateThreadTitle = fn(`${name}.generateThreadTitle`)(function* (input) {
		const generated = yield* run({
			operation: "generateThreadTitle",
			cwd: input.cwd,
			modelSelection: input.modelSelection,
		});
	});
}
'''


class BackgroundPatch(unittest.TestCase):
    def test_ordinary_titles_use_small_command(self):
        result = background_patch.lean_titles(SOURCE)
        self.assertIn('operation === "generateThreadTitle" && !investigate && typeof titleMessage === "string"', result)
        self.assertIn('attachments, titleMessage }) {', result)
        self.assertIn('title_request.py', result)
        self.assertIn('"--cli", claudeSettings.binaryPath || "claude", "--model", apiModelId] : [', result)
        self.assertIn('make$115(ordinaryTitle ? String(titleMessage).slice(0, 2000) : stdin)', result)
        self.assertIn('if (ordinaryTitle) return yield* decodeJsonReply', result)
        self.assertIn('...typeof thinking === "boolean" ? { alwaysThinkingEnabled: thinking }', result)
        self.assertIn('"--json-schema",\n\t\t\t\tjsonSchemaStr,', result)
        self.assertEqual(result.count('env: claudeEnvironment'), 2)
        self.assertTrue(result.startswith(SOURCE.split("before();")[0]))
        self.assertTrue(result.endswith("after();\n"))

    def test_only_plain_new_titles_send_the_message(self):
        result = background_patch.title_messages(RUNNER)
        self.assertIn('cwd: input.cwd,\n\t\t\ttitleMessage: input.previousTitle === void 0 && input.forkSource === void 0 '
                      '&& !input.instructions?.trim() ? input.message : void 0,', result)
        self.assertEqual(background_patch.title_messages(result), result)
        with self.assertRaises(ValueError):
            background_patch.title_messages(RUNNER.replace('cwd: input.cwd,', 'cwd: changed,'))
        with self.assertRaises(ValueError):
            background_patch.title_messages('no runner here')

    def test_idempotent(self):
        result = background_patch.lean_titles(SOURCE)
        self.assertEqual(background_patch.lean_titles(result), result)

    def test_sqlite_sidecars_are_replaceable(self):
        source = (
            'const REPLACEABLE_SHARED_RUNTIME_ENTRIES = /* @__PURE__ */ new Set(["mcp-oauth-locks"]);\n'
            'function resolveHomePath(path, home, value) {}\n'
            'if (!REPLACEABLE_SHARED_RUNTIME_ENTRIES.has(input.entryName)) '
            'return yield* new CodexShadowHomeEntryConflictError({\n'
        )
        result = background_patch.sqlite_sidecars(source)
        self.assertIn('entryName.endsWith(".sqlite-shm") || entryName.endsWith(".sqlite-wal")', result)
        self.assertIn('!isReplaceableSqliteSidecar(input.entryName)', result)
        self.assertEqual(result.count('CodexShadowHomeEntryConflictError'), 1)
        self.assertEqual(background_patch.sqlite_sidecars(result), result)
        with self.assertRaises(ValueError):
            background_patch.sqlite_sidecars('no shadow home here')

    def test_unknown_source_fails_closed(self):
        for source in ("new T3 implementation",
                       SOURCE.replace('modelSelection, investigate, attachments }) {', 'changed header'),
                       SOURCE.replace('stdin: { stream: encodeText(make$115(stdin)) },', 'stdin: changed,'),
                       SOURCE.replace('a as decodeJsonReply', 'a as somethingElse'),
                       '"olympus-lean-title-v1";' + SOURCE, '"olympus-title-small-v1";' + SOURCE):
            with self.subTest(source=source[:60]), self.assertRaises(ValueError):
                background_patch.lean_titles(source)

    @unittest.skipUnless(patch.BACKUP.exists(), "no installed T3 archive")
    def test_installed_version_has_checked_overlays(self):
        overlays = patch.server_files()
        self.assertEqual(len(overlays), len({locator for locator, _ in patch.SERVER_PATCHES}))
        text = "\n".join(overlays.values())
        for marker in (background_patch.MARKER, background_patch.TITLE_MESSAGE_MARKER, background_patch.SQLITE_MARKER,
                       background_patch.AGENTS_MARKER, background_patch.SCHEMA_MARKER):
            self.assertEqual(text.count(marker), 1, marker)
        self.assertIn("title_request.py", text)
        self.assertIn('!isReplaceableSqliteSidecar(input.entryName)', text)
        for overlay in overlays.values():
            again = overlay
            for locator, steps in patch.SERVER_PATCHES:
                if locator in overlay:
                    for step in steps:
                        again = step(again)
            self.assertEqual(again, overlay)


if __name__ == "__main__":
    unittest.main()
