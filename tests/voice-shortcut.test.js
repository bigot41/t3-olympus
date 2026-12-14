const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

function fixture() {
  const listeners = {};
  const calls = [];
  const filled = [];
  let mic;
  let getAudio;
  const audio = new Promise((resolve) => { getAudio = resolve; });
  const element = () => ({
    classList: { add() {}, remove() {} },
    setAttribute(name, value) { this[name] = value; },
    remove() {},
  });
  const attach = { className: "button", before(button) { mic = button; } };
  const context = {
    document: {
      head: { append() {} }, createElement: element,
      querySelector: (selector) => selector.includes("Attach files") ? attach : null,
      getElementById: (id) => id === "olympus-mic" ? mic : null,
    },
    olympus: {
      COMPOSER: "composer", esc: (text) => text,
      onDom(callback) { callback(); },
      post: async (route) => { calls.push(route); return route === "/voice/stop" ? { text: "hello" } : {}; },
      fill(text, options) { filled.push([text, options.append]); },
    },
    navigator: { mediaDevices: { getUserMedia: () => audio } },
    AudioContext: class {
      constructor() { this.destination = {}; }
      createScriptProcessor() { return { connect() {}, disconnect() {} }; }
      createMediaStreamSource() { return { connect() {} }; }
      close() {}
    },
    addEventListener(name, callback) { listeners[name] = callback; },
    setInterval() { return 1; }, clearInterval() {}, setTimeout() {},
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "../voice.js"), "utf8"), context);
  const key = (overrides = {}) => {
    const event = { code: "KeyZ", key: "z", ctrlKey: true, altKey: true,
      preventDefault() { this.prevented = true; }, stopPropagation() { this.stopped = true; }, ...overrides };
    listeners.keydown(event);
    return event;
  };
  return { key, mic, calls, filled, resolveAudio: () => getAudio({ getTracks: () => [{ stop() {} }] }) };
}

test("dictation shortcut starts once and stops into the composer", async () => {
  const view = fixture();
  assert.equal(view.mic["aria-keyshortcuts"], "Control+Alt+Z");
  assert.equal(view.key().prevented, true);
  view.key();
  view.resolveAudio();
  await new Promise(setImmediate);
  assert.deepEqual(view.calls, ["/voice/start"]);
  assert.equal(view.key().stopped, true);
  await new Promise(setImmediate);
  assert.deepEqual(view.calls, ["/voice/start", "/voice/stop"]);
  assert.deepEqual(view.filled, [["hello", true]]);
});

test("other chords, repeats, and AltGr do not start dictation", () => {
  const view = fixture();
  for (const event of [{ repeat: true }, { shiftKey: true }, { metaKey: true },
    { code: "KeyD" }, { code: "KeyX" }, { getModifierState: () => true }]) {
    assert.equal(view.key(event).prevented, undefined);
  }
  assert.deepEqual(view.calls, []);
});
