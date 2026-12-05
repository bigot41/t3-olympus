"""Server patches for T3 Code 0.1.13: lean chat titles, Codex sqlite scratch files, background agents.

T3 0.1.13 splits its server into several bundle files, so each patch names the file it
belongs in by a locator string (see patch.SERVER_PATCHES) and fails closed if an anchor moved.
"""
import json, pathlib, re, sys

MARKER = '"olympus-title-small-v2"'
TITLE_MESSAGE_MARKER = '"olympus-title-message-v2"'
SQLITE_MARKER = '"olympus-sqlite-sidecar-v1"'
AGENTS_MARKER = '"olympus-background-agents-v2"'
SCHEMA_MARKER = '"olympus-background-schema-v2"'
REQUEST_ENV = {"CLAUDE_CODE_DISABLE_THINKING": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
               "CLAUDE_CODE_DISABLE_TERMINAL_TITLE": "1"}
BACKGROUND_NOTICE = ("The user sent this child task to the background. It continues running and will notify this "
                     "thread on completion. Return control to the user by ending this parent reply now. "
                     "Do not wait, poll, stop the child, or start a replacement task.")


def replace_once(source, original, replacement, what):
    if source.count(original) != 1:
        raise ValueError(f"Unsupported T3 version: {what} changed")
    return source.replace(original, replacement, 1)


def lean_titles(source):
    """Name a plain new chat with Claude's small title command (title_request.py), not a coding run."""
    if MARKER in source:
        return source
    if '"olympus-lean-title-v1"' in source or '"olympus-title-small-v1"' in source:
        raise ValueError("Rebuild the title overlay from the original server backup")
    start = source.find('const makeClaudeTextGeneration = fn("makeClaudeTextGeneration")')
    runner = 'return fromRunner("ClaudeTextGeneration",'
    end = source.find(runner, start)
    if start < 0 or end < 0 or source.count(runner) != 1 or " as decodeJsonReply" not in source:
        raise ValueError("Unsupported T3 version: Claude text-generation runner not found")
    block = source[start:end]
    python = str(pathlib.Path(sys.executable).with_name("python.exe")) if sys.executable.lower().endswith("pythonw.exe") else sys.executable
    script = str(pathlib.Path(__file__).with_name("title_request.py"))
    block = replace_once(block, 'modelSelection, investigate, attachments }) {',
                         'modelSelection, investigate, attachments, titleMessage }) {\n'
                         '\t\tconst ordinaryTitle = operation === "generateThreadTitle" && !investigate && typeof titleMessage === "string";',
                         "title request header")
    block = replace_once(block, 'resolveSpawnCommand(claudeSettings.binaryPath || "claude", [',
                         'resolveSpawnCommand(ordinaryTitle ? ' + json.dumps(python) + ' : claudeSettings.binaryPath || "claude", '
                         'ordinaryTitle ? [' + json.dumps(script) + ', "--cli", claudeSettings.binaryPath || "claude", '
                         '"--model", apiModelId] : [',
                         "title spawn command")
    stdin = re.findall(r'stdin: \{ stream: encodeText(?:\$\d+)?\(make\$\d+\(stdin\)\) \},', block)
    if len(stdin) != 1:
        raise ValueError("Unsupported T3 version: title stdin changed")
    block = block.replace(stdin[0], stdin[0].replace('(stdin))', '(ordinaryTitle ? String(titleMessage).slice(0, 2000) : stdin))'), 1)
    block = replace_once(block, 'const output = yield* decodeClaudeOutput(rawStdout)',
                         'if (ordinaryTitle) return yield* decodeJsonReply({ operation, outputSchema: outputSchemaJson }, "Claude", rawStdout);\n'
                         '\t\tconst output = yield* decodeClaudeOutput(rawStdout)',
                         "title output decoder")
    return source[:start] + MARKER + ';\n' + block + source[end:]


def title_messages(source):
    """Pass the user's first message along with a plain new-chat title request.

    Regenerated titles, forks and custom title instructions keep T3's own prompt.
    """
    if TITLE_MESSAGE_MARKER in source:
        return source
    if 'function fromRunner(name, run) {' not in source:
        raise ValueError("Unsupported T3 version: text-generation runner helper not found")
    anchor = 'operation: "generateThreadTitle",\n\t\t\tcwd: input.cwd,'
    source = replace_once(source, anchor, anchor + '\n\t\t\ttitleMessage: input.previousTitle === void 0 && '
                          'input.forkSource === void 0 && !input.instructions?.trim() ? input.message : void 0,',
                          "title message")
    return source.replace('function fromRunner(name, run) {', TITLE_MESSAGE_MARKER + ';\nfunction fromRunner(name, run) {', 1)


def sqlite_sidecars(source):
    """Let a Codex status check replace stray sqlite scratch files with shortcuts.

    Codex writes -shm/-wal files beside the shadow-home database shortcut. The real
    Codex folder has the same names. T3 used to stop the whole provider check there.
    """
    if SQLITE_MARKER in source:
        return source
    needle = 'if (!REPLACEABLE_SHARED_RUNTIME_ENTRIES.has(input.entryName)) return yield* new CodexShadowHomeEntryConflictError({'
    anchor = 'function resolveHomePath(path, home, value) {'
    if source.count(needle) != 1 or source.count(anchor) != 1:
        raise ValueError("Unsupported T3 version: Codex shadow home conflict check changed")
    helper = (
        'function isReplaceableSqliteSidecar(entryName) {\n'
        '\treturn entryName.endsWith(".sqlite-shm") || entryName.endsWith(".sqlite-wal");\n'
        '}\n'
    )
    source = source.replace(anchor, SQLITE_MARKER + ';\n' + helper + anchor, 1)
    replacement = (
        'if (!REPLACEABLE_SHARED_RUNTIME_ENTRIES.has(input.entryName) && '
        '!isReplaceableSqliteSidecar(input.entryName)) return yield* new CodexShadowHomeEntryConflictError({'
    )
    return source.replace(needle, replacement, 1)


def background_agents(source):
    """End a parent's wait when the user sends its child task to the background, without stopping the child.

    T3 0.1.13 itself turns a task's wake to "always" after a wait times out, so "always" alone
    doesn't mean the user pressed the button. A task counts as backgrounded only when its wake
    turned to "always" during the current wait: the wake is noted at the wait's first read.
    """
    if AGENTS_MARKER in source:
        return source
    source = replace_once(source, 'function endsTaskWait(result) {\n\treturn result.hasPendingQuestion || '
                          'result.pendingApproval !== null || isTerminalTaskStatus(result.status);',
                          AGENTS_MARKER + ';\n'
                          'const olympusActiveWaits = /* @__PURE__ */ new Set();\n'
                          'const olympusStartWake = /* @__PURE__ */ new Map();\n'
                          'function endsTaskWait(result) {\n\treturn result.backgrounded === true || result.hasPendingQuestion || '
                          'result.pendingApproval !== null || isTerminalTaskStatus(result.status);',
                          "background-agent wait predicate")
    source = replace_once(source, '\t\tconst result = {\n\t\t\ttaskId: task.id,\n\t\t\tchildThreadId: task.childThreadId,',
                          '\t\tif (olympusActiveWaits.has(task.id) && !olympusStartWake.has(task.id)) '
                          'olympusStartWake.set(task.id, task.completionWake);\n'
                          '\t\tconst result = {\n'
                          '\t\t\tbackgrounded: olympusActiveWaits.has(task.id) && olympusStartWake.get(task.id) !== "always" && '
                          'task.completionWake === "always" && !isTerminalTaskStatus(status),\n'
                          '\t\t\ttaskId: task.id,\n\t\t\tchildThreadId: task.childThreadId,',
                          "background-agent task result")
    wait = ('const waited = yield* restore(waitForTask(scope, taskId, timeoutMs)).pipe(onExit((exit) => '
            'isSuccess$1(exit) && delivered(exit.value) ? void_ : upgradeWake));')
    source = replace_once(source, wait,
                          'olympusActiveWaits.add(taskId);\n\t\tolympusStartWake.delete(taskId);\n\t\t'
                          'const waited = yield* restore(waitForTask(scope, taskId, timeoutMs)).pipe(onExit((exit) => '
                          '(olympusActiveWaits.delete(taskId), olympusStartWake.delete(taskId), '
                          'isSuccess$1(exit) && delivered(exit.value) ? void_ : upgradeWake)));',
                          "background-agent wait")
    done = 'if (isSome(waited) && delivered(waited)) return waited.value;'
    return replace_once(source, done,
                        'if (isSome(waited) && waited.value.backgrounded === true) return {\n'
                        '\t\t\t...waited.value,\n'
                        '\t\t\tbackgroundNotice: ' + json.dumps(BACKGROUND_NOTICE) + '\n'
                        '\t\t};\n\t\t' + done,
                        "background-agent wait anchor")


def background_schema(source):
    """Let the delegate-task tool result carry the backgrounded flag and its notice."""
    if SCHEMA_MARKER in source:
        return source
    if not all(re.search(rf'\bas {re.escape(name)}\b', source) for name in ("optional", "Boolean$1", "String$1")):
        raise ValueError("Unsupported T3 version: delegate-task schema helpers changed")
    anchor = 'const OrchestratorMcpDelegateTaskResult = Struct({'
    return replace_once(source, anchor, SCHEMA_MARKER + ';\n' + anchor + '\n'
                        '\tbackgrounded: optional(Boolean$1),\n'
                        '\tbackgroundNotice: optional(String$1),',
                        "delegate-task result schema")
