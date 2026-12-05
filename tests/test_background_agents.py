import json, pathlib, re, sqlite3, subprocess, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import background_patch, helper, patch


# The shape of T3 Code 0.1.13's delegated-task wait (server bundle)
SOURCE = '''function endsTaskWait(result) {
\treturn result.hasPendingQuestion || result.pendingApproval !== null || isTerminalTaskStatus(result.status);
}
function buildResult(task, status) {
\t\tconst result = {
\t\t\ttaskId: task.id,
\t\t\tchildThreadId: task.childThreadId,
\t\t\tstatus,
\t\t\thasPendingQuestion: false,
\t\t\tpendingApproval: null
\t\t};
\t\treturn result;
}
function awaitTask(taskId, waitForTask, restore, onExit, isSuccess$1, delivered, void_, upgradeWake, isSome, scope, timeoutMs) {
\t\tconst waited = yield* restore(waitForTask(scope, taskId, timeoutMs)).pipe(onExit((exit) => isSuccess$1(exit) && delivered(exit.value) ? void_ : upgradeWake));
\t\tif (isSome(waited) && delivered(waited)) return waited.value;
}
'''
SCHEMA = '''import { a as Boolean$1, q as String$1, zn as optional } from "./schema.mjs";
const OrchestratorMcpDelegateTaskResult = Struct({
\ttaskId: NodeId,
});
'''


class ServerPatch(unittest.TestCase):
    def test_idempotent_and_does_not_interrupt_work(self):
        result = background_patch.background_agents(SOURCE)
        self.assertEqual(background_patch.background_agents(result), result)
        self.assertIn('result.backgrounded === true', result)
        self.assertIn('olympusStartWake.get(task.id) !== "always" && task.completionWake === "always" '
                      '&& !isTerminalTaskStatus(status)', result)
        self.assertIn('backgroundNotice:', result)
        self.assertNotIn('run.interrupt', result)
        self.assertNotIn('thread.stop', result)
        self.assertNotIn('completion-delivery.dispose', result)

    def test_schema_carries_flag_and_notice(self):
        result = background_patch.background_schema(SCHEMA)
        self.assertIn('Struct({\n\tbackgrounded: optional(Boolean$1),\n\tbackgroundNotice: optional(String$1),', result)
        self.assertEqual(background_patch.background_schema(result), result)
        for source in ('no schema', SCHEMA.replace('zn as optional', 'zn as maybe'), SCHEMA + SCHEMA.split('\n', 1)[1]):
            with self.subTest(source=source[:40]), self.assertRaises(ValueError):
                background_patch.background_schema(source)

    def test_changed_or_duplicate_anchors_fail_closed(self):
        for anchor in ('return result.hasPendingQuestion', '\t\tconst result = {',
                       'const waited = yield* restore(',
                       'if (isSome(waited) && delivered(waited)) return waited.value;'):
            with self.subTest(anchor=anchor), self.assertRaises(ValueError):
                background_patch.background_agents(SOURCE.replace(anchor, 'changed'))
        with self.assertRaises(ValueError):
            background_patch.background_agents(SOURCE + SOURCE)

    def test_only_a_wake_change_during_this_wait_counts_as_backgrounded(self):
        result = background_patch.background_agents(SOURCE)
        sets = result[result.index('const olympusActiveWaits'):result.index('function endsTaskWait')]
        predicate = re.search(r'function endsTaskWait\(result\) \{.*?\n\}', result, re.S).group()
        build = re.search(r'function buildResult\(task, status\) \{.*?\n\}', result, re.S).group()
        wait = re.search(r'function awaitTask\(.*?\n\}', result, re.S).group().replace('function awaitTask', 'function* awaitTask')
        script = '''const assert = require("node:assert/strict");
const isTerminalTaskStatus = status => ["completed", "failed", "cancelled", "interrupted"].includes(status);
''' + sets + predicate + '\n' + build + '\n' + wait + '''
const task = { id: "t1", childThreadId: "child", completionWake: "settled_only" };
// a wait that sees the user's background button: wake goes settled_only -> always while waiting
const run = (wakeDuringWait) => {
  let exited = false;
  const waitForTask = () => {
    const first = buildResult(task, "running");          // the wait's first read notes the starting wake
    assert.equal(first.backgrounded, false);
    task.completionWake = wakeDuringWait;
    return buildResult(task, "running");
  };
  // stands in for an Effect: `yield*` on it gives back the Option T3's wait returns
  const pipeable = (value) => ({ pipe: (hook) => {
    const out = { _tag: "Some", value, *[Symbol.iterator]() { return out; } };
    hook({ ok: true }); exited = true; return out;
  } });
  const gen = awaitTask("t1", (...a) => pipeable(waitForTask(...a)), (x) => x, (fn) => fn, (exit) => exit.ok,
    (w) => w && isTerminalTaskStatus(w.value?.status ?? w.status), "void", "upgrade", (w) => w._tag === "Some", {}, 1000);
  let step = gen.next();
  while (!step.done) step = gen.next(step.value);
  assert.equal(exited, true);
  return step.value;
};
const backgrounded = run("always");
assert.equal(backgrounded.backgrounded, true);
assert.equal(backgrounded.status, "running");
assert.equal(backgrounded.taskId, "t1");
assert.match(backgrounded.backgroundNotice, /ending this parent reply now/);
assert.equal(endsTaskWait(backgrounded), true);
// T3 upgraded the wake after an earlier timeout: a later wait must not count it as the user's button
task.completionWake = "always";
const later = run("always");
assert.equal(later, undefined);
// outside any wait the flag is never set
assert.equal(buildResult(task, "running").backgrounded, false);
const active = { status: "running", hasPendingQuestion: false, pendingApproval: null, backgrounded: false };
assert.equal(endsTaskWait(active), false);
assert.equal(endsTaskWait({ ...active, hasPendingQuestion: true }), true);
assert.equal(endsTaskWait({ ...active, pendingApproval: {} }), true);
assert.equal(endsTaskWait({ ...active, status: "completed" }), true);
'''
        subprocess.run(['node', '-e', script], check=True, capture_output=True, text=True)

    @unittest.skipUnless(patch.BACKUP.exists(), 'no installed T3 archive')
    def test_installed_overlay_is_valid_and_wait_listens_for_policy_updates(self):
        overlays = patch.server_files()
        overlay = next(text for text in overlays.values() if background_patch.AGENTS_MARKER in text)
        self.assertIn('thread: "parent",\n\t\teventType: "subagent.updated"', overlay)
        self.assertRegex(overlay, r'mapEffect(\$\d+)?\(\(\) => readTask\(scope, taskId, false, true\)\), filter(\$\d+)?\(endsTaskWait\)')
        self.assertTrue(any(background_patch.SCHEMA_MARKER in text for text in overlays.values()))
        with tempfile.TemporaryDirectory() as folder:
            for relative, text in overlays.items():
                target = pathlib.Path(folder) / relative.name
                target.write_text(text, encoding='utf-8')
                subprocess.run(['node', '--check', str(target)], check=True, capture_output=True, text=True)


class WaitingAgents(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = pathlib.Path(self.temp.name) / 'state.sqlite'
        con = sqlite3.connect(self.db)
        con.executescript('''
            create table orchestration_v2_projection_runs (run_id text, thread_id text, status text);
            create table orchestration_v2_projection_subagents (
                thread_id text, run_id text, origin text, status text, payload_json text);
            insert into orchestration_v2_projection_runs values ('run', 'parent', 'running');
            insert into orchestration_v2_projection_runs values ('old', 'parent', 'completed');
            insert into orchestration_v2_projection_runs values ('run-other', 'other', 'running');
        ''')
        con.close()
        patched = mock.patch.object(helper, 'DB', str(self.db))
        patched.start()
        self.addCleanup(patched.stop)

    def add_task(self, name, thread='parent', run='run', origin='app_owned', status='running', **extra):
        payload = {'id': name, 'childThreadId': 'child', 'completionWake': 'settled_only', **extra}
        con = sqlite3.connect(self.db)
        con.execute('insert into orchestration_v2_projection_subagents values (?, ?, ?, ?, ?)',
                    (thread, run, origin, status, json.dumps(payload)))
        con.commit()
        con.close()

    def test_only_live_waiting_delegations_of_this_parent_are_listed(self):
        self.add_task('wanted')
        self.add_task('already-background', completionWake='always')
        self.add_task('native', origin='provider_native')
        self.add_task('finished', status='completed')
        self.add_task('old-run', run='old')
        self.add_task('other-thread', thread='other', run='run-other')
        self.add_task('disposed', completionDelivery={'state': 'disposed'})
        self.add_task('no-child', childThreadId=None)
        self.assertEqual(helper.waiting_agents('parent'), {'tasks': [{'id': 'wanted'}]})

    def test_empty_and_unrelated_threads_have_no_button(self):
        self.assertEqual(helper.waiting_agents('missing'), {'tasks': []})
        self.assertEqual(helper.waiting_agents("' or 1=1 --"), {'tasks': []})

    def test_pending_and_waiting_tasks_remain_eligible(self):
        self.add_task('pending', status='pending', completionDelivery=None)
        self.add_task('waiting', status='waiting')
        self.assertEqual(helper.waiting_agents('parent'), {'tasks': [{'id': 'pending'}, {'id': 'waiting'}]})


if __name__ == '__main__':
    unittest.main()
