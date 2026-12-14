const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

function fixture({ split = false, current = "Dev", expanded = true, missingParent = false } = {}) {
  const watchers = [];
  const list = { children: [], attributes: {}, style: {} };
  const element = () => ({
    attributes: {}, style: {},
    getAttribute(name) { return this.attributes[name] ?? null; },
    setAttribute(name, value) { this.attributes[name] = value; },
    hasAttribute(name) { return name in this.attributes; },
    removeAttribute(name) { delete this.attributes[name]; },
  });
  Object.assign(list, element());
  const rows = ["Operations / Renders", "Dev", "Operations", "Operations / Plans", "Unrelated"]
    .filter((title) => !missingParent || title !== "Operations").map((title) => {
      const label = { ...element(), textContent: title };
      const control = { ...element(), open: expanded, clicks: 0,
        click() { this.open = !this.open; this.clicks++; },
        querySelector() { return this.open ? {} : null; } };
      const item = { ...element(), parentElement: list };
      const header = { ...element(), firstElementChild: control,
        querySelector() { return label; }, closest() { return item; } };
      list.children.push(item);
      return { title, label, control, item, header };
    });
  const groups = { Operations: [
    { title: "Operations / Renders", label: "Renders" },
    { title: "Operations / Plans", label: "Plans" },
  ] };
  const context = {
    window: {}, document: {
      addEventListener() {},
      createElement: element, head: { append() {} },
      querySelector(selector) {
        if (selector.includes('New thread') || selector.includes('Search threads')) return null;
        return selector.includes("sidebar-inner") ? { querySelectorAll: () => rows.map((row) => row.header) } : { textContent: current };
      },
    }, olympus: { onDom(callback) { watchers.push(callback); } },
  };
  context.top = split ? {} : context.window;
  const source = fs.readFileSync(path.join(__dirname, "../workspaces.js"), "utf8")
    .replace("/*WORKSPACES*/ {}", JSON.stringify(groups));
  vm.runInNewContext(source, context);
  return { rows, list, watchers, get: (title) => rows.find((row) => row.title === title) };
}

test("departments start collapsed with projects hidden, without moving native nodes", () => {
  const view = fixture();
  assert.equal(view.get("Operations").control.open, false);
  assert.equal(view.get("Operations / Renders").item.hasAttribute("data-olympus-project-hidden"), true);
  assert.equal(view.get("Operations / Renders").item.parentElement, view.list);
  assert.equal(view.get("Unrelated").item.hasAttribute("data-olympus-project-hidden"), false);
});

test("native department arrow reveals indented project rows in manifest order", () => {
  const view = fixture();
  view.get("Operations").control.click();
  view.watchers[0]();
  for (const title of ["Operations / Renders", "Operations / Plans"]) {
    assert.equal(view.get(title).item.hasAttribute("data-olympus-project-hidden"), false);
    assert.equal(view.get(title).item.getAttribute("data-olympus-project-child"), "Operations");
  }
  assert.equal(Number(view.get("Operations / Renders").item.style.order), Number(view.get("Operations").item.style.order) + 1);
  assert.equal(Number(view.get("Operations / Plans").item.style.order), Number(view.get("Operations").item.style.order) + 2);
});

test("opening on a child project leaves its department expanded", () => {
  const view = fixture({ current: "Operations / Renders", expanded: false });
  assert.equal(view.get("Operations").control.open, true);
  assert.equal(view.get("Operations / Renders").item.hasAttribute("data-olympus-project-hidden"), false);
});

test("DOM updates preserve the user's disclosure choice and do not repeat clicks", () => {
  const view = fixture();
  view.get("Operations").control.click();
  for (let count = 0; count < 5; count++) view.watchers[0]();
  assert.equal(view.get("Operations").control.clicks, 2);
  assert.equal(view.get("Operations").control.open, true);
});

test("labels are shortened visually without replacing React-owned text", () => {
  const view = fixture();
  assert.equal(view.get("Operations / Renders").label.textContent, "Operations / Renders");
  assert.equal(view.get("Operations / Renders").label.getAttribute("data-olympus-project-label"), "Renders");
  assert.equal(view.get("Dev").header.hasAttribute("data-olympus-project-header"), true);
});

test("a missing department does not hide orphaned native projects", () => {
  const view = fixture({ missingParent: true });
  assert.equal(view.get("Operations / Renders").item.hasAttribute("data-olympus-project-hidden"), false);
});

test("split panes leave sidebar grouping to the top window", () => {
  assert.equal(fixture({ split: true }).watchers.length, 0);
});

test("picker offers projects even when the profile has no sidebar row", () => {
  const ids = new Map();
  const element = () => ({
    children: [], attributes: {}, value: "", listeners: {},
    setAttribute(name, value) { this.attributes[name] = value; },
    append(...children) { this.children.push(...children); },
    replaceChildren() { this.children = []; },
    addEventListener(name, callback) { this.listeners[name] = callback; },
  });
  let picker;
  const fresh = {};
  const row = { contains: (node) => node === fresh, after(node) { picker = node; ids.set(node.id, node); } };
  const search = { parentElement: row };
  const selected = [];
  const context = { window: {}, document: {
    head: { append() {} }, createElement: element, getElementById: (id) => ids.get(id),
    querySelector(selector) {
      if (selector.includes("New thread")) return fresh;
      if (selector.includes("Search threads")) return search;
      if (selector.includes("sidebar-inner")) return { querySelectorAll: () => [] };
      return null;
    }, addEventListener() {},
  }, olympus: { onDom() {}, pickProject: (title) => selected.push(title) } };
  context.top = context.window;
  const source = fs.readFileSync(path.join(__dirname, "../workspaces.js"), "utf8")
    .replace("/*WORKSPACES*/ {}", JSON.stringify({ Operations: [{ label: "Plans", title: "Operations / Plans" }] }));
  vm.runInNewContext(source, context);
  const [profiles, projects] = picker.children[1].children;
  assert.equal(projects.disabled, true);
  profiles.value = "Operations";
  profiles.listeners.change();
  assert.equal(projects.children[1].textContent, "Plans");
  projects.value = "Operations / Plans";
  projects.listeners.change();
  assert.deepEqual(selected, ["Operations / Plans"]);
  assert.equal(picker.open, false);
});
