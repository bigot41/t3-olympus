const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

function fixture({ option = true, current = "Operations / 3D renders", thread = null, busy = false, modern = false } = {}) {
  const source = fs.readFileSync(path.join(__dirname, "../temporary.js"), "utf8");
  const selection = source.slice(source.indexOf("  const choose = async"), source.indexOf("  const start ="));
  const clicks = [];
  let opened = !modern;
  let clock = 0;
  const context = {
    picking: busy,
    performance: { now() { clock += 250; return clock; } },
    async frame() {},
    project: () => current,
    isOption: (title) => (entry) => entry.title === title,
    olympus: { threadId: () => thread, box: () => ({ focus() {} }) },
    document: {
      documentElement: { setAttribute() {}, removeAttribute() {} },
      querySelector: (selector) => selector.includes("data-draft-project-trigger")
        ? (modern ? { click() { clicks.push("picker"); opened = true; }, getAttribute() { return "true"; } } : null)
        : { click() { clicks.push("new"); } },
      querySelectorAll: () => option && opened ? [{ title: "Operations / 3D renders", removeAttribute() {},
        click() { clicks.push("project"); } }] : [],
    },
  };
  vm.runInNewContext(selection, context);
  return { context, clicks };
}

test("project picker confirms a selected unsent draft", async () => {
  const view = fixture();
  assert.equal(await view.context.olympus.pickProject("Operations / 3D renders"), true);
  assert.deepEqual(view.clicks, ["new", "project"]);
});

test("T3 0.1.5 opens the draft project picker before selecting", async () => {
  const view = fixture({ modern: true });
  assert.equal(await view.context.olympus.pickProject("Operations / 3D renders"), true);
  assert.deepEqual(view.clicks, ["new", "picker", "project"]);
});

test("a missing project closes the draft picker", async () => {
  const view = fixture({ modern: true, option: false });
  assert.equal(await view.context.olympus.pickProject("Operations / 3D renders"), false);
  assert.deepEqual(view.clicks, ["new", "picker", "picker"]);
});

test("temporary chat waits for registration and reports failures", async () => {
  const source = fs.readFileSync(path.join(__dirname, "../temporary.js"), "utf8");
  const selection = source.slice(source.indexOf("  const start ="), source.indexOf("  const leave ="));
  const calls = [];
  let ready = false;
  const context = { HELPER: "helper", TITLE: "Temporary", fetch: async () => ({ ok: true, json: async () => ({ ready }) }),
    olympus: { pickProject: async (title) => { calls.push(title); return true; },
      toast: (message) => calls.push(message), esc: (message) => message } };
  vm.runInNewContext(selection + "\nthis.run = start;", context);
  assert.equal(await context.run(), false);
  assert.deepEqual(calls, ["Temporary project isn't ready."]);
  calls.length = 0;
  ready = true;
  assert.equal(await context.run(), true);
  assert.deepEqual(calls, ["Temporary"]);
});

test("missing project, wrong breadcrumb, saved thread and concurrent pick fail closed", async () => {
  for (const options of [{ option: false }, { current: "Finance" }, { thread: "saved-thread" }, { busy: true }]) {
    const view = fixture(options);
    assert.equal(await view.context.olympus.pickProject("Operations / 3D renders"), false);
  }
});
