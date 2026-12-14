(() => {
  const groups = /*WORKSPACES*/ {};
  if (window !== top || !Object.keys(groups).length) return;
  const style = document.createElement("style");
  style.textContent = `
[data-olympus-project-list] { display: flex; flex-direction: column; }
[data-olympus-project-child] { margin-left: 16px; border-left: 1px solid var(--border); padding-left: 4px; }
[data-olympus-project-hidden] { display: none !important; }
[data-olympus-project-header] > :first-child > span.flex.shrink-0 { display: none; }
[data-olympus-project-label] { font-size: 0 !important; }
[data-olympus-project-label]::after { content: attr(data-olympus-project-label); font-size: 14px; }
#olympus-project-picker { position: relative; margin: 2px 4px; }
#olympus-project-picker summary { cursor: pointer; list-style: none; padding: 4px 8px; font-size: 12px;
  color: var(--sidebar-muted-foreground, var(--muted-foreground)); border-radius: 6px; }
#olympus-project-picker summary:hover { background: var(--sidebar-row-hover, var(--secondary)); }
#olympus-project-picker summary::-webkit-details-marker { display: none; }
#olympus-project-picker > div { position: absolute; left: 0; top: 100%; z-index: 100; display: grid; gap: 6px;
  min-width: 180px; padding: 8px; background: var(--popover, Canvas); color: var(--popover-foreground, CanvasText);
  border: 1px solid var(--border); border-radius: 6px; box-shadow: 0 4px 16px #0003; }
#olympus-project-picker select { width: 100%; color: inherit; background: var(--popover, Canvas); }
`;
  document.head.append(style);
  const picker = () => {
    const fresh = document.querySelector('[data-slot="sidebar-inner"] button[aria-label="New thread"]');
    const search = document.querySelector('[data-slot="sidebar-inner"] input[aria-label="Search threads"]');
    if (!fresh || !search || document.getElementById("olympus-project-picker")) return;
    let row = search.parentElement;
    while (row && !row.contains(fresh)) row = row.parentElement;
    if (!row) return;
    const details = document.createElement("details");
    details.id = "olympus-project-picker";
    const summary = document.createElement("summary");
    summary.textContent = "Profiles ▾";
    summary.title = "Start work in a profile project";
    const panel = document.createElement("div");
    const profiles = document.createElement("select");
    const projects = document.createElement("select");
    profiles.setAttribute("aria-label", "Choose profile");
    projects.setAttribute("aria-label", "Choose project");
    const addOption = (select, label, value) => {
      const option = document.createElement("option");
      option.textContent = label;
      option.value = value;
      select.append(option);
    };
    addOption(profiles, "Choose profile…", "");
    for (const profile of Object.keys(groups)) addOption(profiles, profile, profile);
    const resetProjects = () => {
      projects.replaceChildren();
      addOption(projects, "Choose project…", "");
      for (const entry of groups[profiles.value] || []) addOption(projects, entry.label, entry.title);
      projects.disabled = !profiles.value;
    };
    profiles.addEventListener("change", resetProjects);
    projects.addEventListener("change", async () => {
      if (!projects.value) return;
      const title = projects.value;
      projects.value = "";
      details.open = false;
      if (!(await olympus.pickProject(title))) {
        olympus.toast?.("Couldn't open that project. Check that it's registered in T3 and try again.", true);
      }
    });
    resetProjects();
    panel.append(profiles, projects);
    details.append(summary, panel);
    row.after(details);
  };
  const initialized = new Set();
  const set = (element, name, value) => {
    if (element.getAttribute(name) !== value) element.setAttribute(name, value);
  };
  const expanded = (header) => {
    const control = header.firstElementChild;
    const declared = control?.getAttribute("aria-expanded");
    return declared === null ? !!control?.querySelector("svg.rotate-90") : declared === "true";
  };
  const tick = () => {
    picker();
    const sidebar = document.querySelector('[data-slot="sidebar-inner"]');
    if (!sidebar) return;
    const rows = [...sidebar.querySelectorAll('[class*="group/project-header"]')].map((header) => ({
      header,
      title: header.querySelector("span.truncate")?.textContent.trim(),
      item: header.closest('[data-slot="sidebar-menu-item"]'),
    })).filter((row) => row.item);
    for (const row of rows) set(row.header, "data-olympus-project-header", "");
    for (const [profile, entries] of Object.entries(groups)) {
      const parent = rows.find((row) => row.title === profile);
      if (!parent) continue;
      const children = entries.map((entry) => ({ entry, row: rows.find((row) => row.title === entry.title &&
        row.item.parentElement === parent.item.parentElement) })).filter(({ row }) => row);
      if (!children.length) continue;
      const list = parent.item.parentElement;
      set(list, "data-olympus-project-list", "");
      const siblings = [...list.children];
      for (const [index, item] of siblings.entries()) {
        if (!item.hasAttribute("data-olympus-project-child")) {
          const order = String(index * 100);
          if (item.style.order !== order) item.style.order = order;
        }
      }
      if (!initialized.has(profile)) {
        initialized.add(profile);
        const current = document.querySelector('[data-slot="workspace-breadcrumb-text"]')?.textContent.trim();
        const activeChild = entries.some((entry) => entry.title === current);
        if (expanded(parent.header) !== activeChild) parent.header.firstElementChild.click();
      }
      const open = expanded(parent.header);
      for (const [index, { entry, row }] of children.entries()) {
        set(row.item, "data-olympus-project-child", profile);
        if (open) row.item.removeAttribute("data-olympus-project-hidden");
        else set(row.item, "data-olympus-project-hidden", "");
        const order = String(Number(parent.item.style.order) + index + 1);
        if (row.item.style.order !== order) row.item.style.order = order;
        const label = row.header.querySelector("span.truncate");
        if (label) set(label, "data-olympus-project-label", entry.label);
      }
    }
  };
  tick();
  olympus.onDom(tick);
  for (const event of ["click", "keyup"]) document.addEventListener(event, (input) => {
    if (input.target.closest?.('[class*="group/project-header"]')) requestAnimationFrame(tick);
  }, true);
})();
