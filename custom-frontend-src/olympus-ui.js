/* T3 Olympus Custom Frontend runtime
 * - Per-profile Pantheon god switching (from gods.json)
 * - Window chrome light/dark sync for single-appearance gods
 * - Live animated ASCII SVG wallpapers ported from claude-theme/mod/olympus/hooks/ascii.ts
 */
(() => {
  const GODS = /*GODS*/ {};
  const MODES = /*MODES*/ {};

  // ---------- 1. Animated ASCII SVG engine (ported from ascii.ts) ----------
  const W = 1600, H = 900, CW = 8, CH = 12, OX = 0;
  const RAMP = " .:-=+*#%@";
  const TIER = [0, 1, 1, 2, 2, 3, 3, 3, 4, 4];
  const LESS = 0.5;
  let uid = 0;
  const k = () => `k${uid++}`;
  const f = (n) => String(Math.round(n * 10) / 10);

  const mix = (a, b, t) => {
    const p = (h, i) => parseInt(h.slice(1 + i * 2, 3 + i * 2), 16);
    return "#" + [0, 1, 2].map((i) => Math.round(p(a, i) + (p(b, i) - p(a, i)) * t).toString(16).padStart(2, "0")).join("");
  };
  const tiers = (p) => p.light
    ? ["", mix(p.s[0], p.accent, 0.55), p.accent, mix(p.accent, p.t[0], 0.35), mix(p.accent, p.t[0], 0.65)]
    : ["", mix(p.s[0], p.accent, 0.72), mix(p.accent, p.t[0], 0.15), mix(p.accent, p.t[0], 0.55), p.t[0]];

  const rnd = (seed) => {
    let x = seed * 9301 + 49297;
    return () => ((x = (x * 9301 + 49297) % 233280) / 233280);
  };
  const seedOf = (id) => [...id].reduce((a, c) => a * 31 + c.charCodeAt(0), 7) % 9973;

  function cells(grid, cw, ch, ox) {
    let out = "";
    grid.split("\n").forEach((row, y) => {
      const by = [[], [], [], [], []], xs = [[], [], [], [], []];
      for (let x = 0; x < row.length; x++) {
        const r = RAMP.indexOf(row[x]);
        if (r <= 0) continue;
        const t = TIER[r];
        by[t].push(row[x]);
        xs[t].push(f(ox + x * cw + cw / 2));
      }
      let line = "";
      for (let t = 1; t <= 4; t++) {
        if (by[t].length) line += `<text class="t${t}" x="${xs[t].join(" ")}" y="${f(y * ch + ch / 2)}">${by[t].join("")}</text>`;
      }
      if (line) out += `<g>${line}</g>`;
    });
    return out;
  }

  const drift = (chars, n, dir, sway, slow, color) => (p, r) => {
    const c = k(), col = color ? color(p) : mix(p.accent, p.t[0], 0.25);
    let body = "";
    for (let i = 0; i < Math.round(n * LESS); i++) {
      const d = slow + r() * slow, sw = f((r() - 0.5) * 2 * sway);
      body += `<text class="${c}" x="${f(r() * W)}" y="${f(80 + r() * 780)}" style="--sw:${sw}px;animation-duration:${f(d)}s;animation-delay:-${f(r() * d)}s;opacity:${f(0.25 + r() * 0.35)}">${chars[i % chars.length]}</text>`;
    }
    const a = dir < 0 ? "420px" : "-420px", b = dir < 0 ? "-420px" : "420px";
    return {
      body,
      css: `.${c}{fill:${col};animation:${c} linear infinite}@keyframes ${c}{0%{transform:translate(0,${a});opacity:0}15%{opacity:.75}50%{transform:translate(var(--sw),0)}85%{opacity:.75}100%{transform:translate(0,${b});opacity:0}}`,
    };
  };

  const stars = (n, shooting = true) => (p, r) => {
    const c = k();
    let body = "";
    for (let i = 0; i < Math.round(n * LESS); i++) {
      const d = 2 + r() * 3;
      body += `<text class="${c}" x="${f(r() * W)}" y="${f(r() * 620)}" style="animation-duration:${f(d)}s;animation-delay:-${f(r() * d)}s">${"+*.+*"[i % 5]}</text>`;
    }
    let css = `.${c}{fill:${p.t[0]};font-size:15px;opacity:.5;animation:${c} ease-in-out infinite alternate}@keyframes ${c}{from{opacity:.04}to{opacity:.95}}`;
    if (shooting) {
      body += `<g class="${c}s"><text x="0" y="0" style="fill:${p.t[0]}">.--=*</text></g>`;
      css += `.${c}s{opacity:0;animation:${c}s 15s linear infinite}@keyframes ${c}s{0%,82%{transform:translate(260px,90px) rotate(14deg);opacity:0}84%{opacity:.9}94%{transform:translate(980px,260px) rotate(14deg);opacity:0}100%{opacity:0}}`;
    }
    return { body, css };
  };

  const waves = (p) => {
    const c = k(), pat = "~^~-~=~-~^~~-=~", row = (n) => pat.repeat(Math.ceil(n / pat.length)).slice(0, n);
    let body = "", css = "";
    [[770, 46, 0.22], [815, 32, 0.32], [860, 22, 0.45]].forEach(([y, d, o], i) => {
      body += `<text class="${c}${i}" x="0" y="${y}" textLength="3200" lengthAdjust="spacing" style="opacity:${o}">${row(266)}</text>`;
      css += `.${c}${i}{fill:${p.accent};animation:${c} ${d}s linear infinite${i === 1 ? " reverse" : ""}}`;
    });
    return { body, css: css + `@keyframes ${c}{from{transform:translateX(0)}to{transform:translateX(-1600px)}}` };
  };

  const rays = (cx, cy0, r0, r1, n) => (p, _r, oy) => {
    const c = k(), cy = cy0 + oy;
    let body = "";
    for (let i = 0; i < n; i++) {
      const a = (360 / n) * i, len = Math.round((r1 - r0) / 12);
      const xs = Array.from({ length: len }, (_, j) => f(cx + r0 + j * 12)).join(" ");
      body += `<text x="${xs}" y="${cy}" transform="rotate(${f(a)} ${cx} ${cy})" style="opacity:${i % 2 ? 0.25 : 0.45}">${(i % 2 ? "·-·-·-·-·-·-" : "-=-=-=-=-=-=").slice(0, len)}</text>`;
    }
    return { body: `<g class="${c}">${body}</g>`, css: `.${c}{fill:${p.accent};transform-origin:${cx}px ${cy}px;animation:${c} 140s linear infinite}@keyframes ${c}{to{transform:rotate(360deg)}}` };
  };

  const wind = (n) => (p, r) => {
    const c = k();
    let body = "";
    for (let i = 0; i < n; i++) {
      const d = 7 + r() * 6;
      body += `<text class="${c}" x="${f(r() * 200)}" y="${f(60 + r() * 760)}" style="animation-duration:${f(d)}s;animation-delay:-${f(r() * d)}s">${["----  --", "-- ---", "------ -  -"][i % 3]}</text>`;
    }
    return { body, css: `.${c}{fill:${mix(p.accent, p.t[0], 0.4)};opacity:.3;animation:${c} linear infinite}@keyframes ${c}{from{transform:translateX(-300px);opacity:0}20%{opacity:.4}80%{opacity:.4}to{transform:translateX(1700px);opacity:0}}` };
  };

  const serpent = (p) => {
    const c = k();
    let body = "", css = "";
    [[790, 26, 30], [855, 18, 44]].forEach(([y0, amp, d], s) => {
      const xs = [], ys = [];
      let txt = "";
      for (let x = 0; x < 2000; x += 11) {
        const ph = (x / 400) * Math.PI * 2 + s;
        xs.push(f(x)); ys.push(f(y0 + Math.sin(ph) * amp)); txt += Math.cos(ph) > 0 ? "S" : "s";
      }
      body += `<g class="${c}${s}"><text x="${xs.join(" ")}" y="${ys.join(" ")}">${txt}</text></g>`;
      css += `.${c}${s}{fill:${p.accent};opacity:${s ? 0.3 : 0.45};animation:${c} ${d}s linear infinite${s ? " reverse" : ""}}`;
    });
    return { body, css: css + `@keyframes ${c}{from{transform:translateX(0)}to{transform:translateX(-400px)}}` };
  };

  const bolt = (x0, y0) => (p, r, oy) => {
    const c = k(), xs = [], ys = [];
    let txt = "", x = x0, y = y0 + oy;
    for (let i = 0; i < 26; i++) {
      const right = Math.floor(i / 4) % 2 === 0;
      xs.push(f(x)); ys.push(f(y)); txt += right ? "\\" : "/";
      x += right ? 7 : -5; y += 16 + r() * 4;
    }
    return { body: `<text class="${c}" x="${xs.join(" ")}" y="${ys.join(" ")}">${txt}</text>`, css: `.${c}{fill:${p.t[0]};opacity:0;font-size:17px;animation:${c} 6s ease-in-out infinite}@keyframes ${c}{0%,70%{opacity:0}78%{opacity:.95}100%{opacity:0}}` };
  };

  const warm = (p) => mix(p.accent, p.light ? "#7a2a00" : "#ffd27a", 0.35);
  const embers = drift(".*'`.", 46, -1, 40, 9, warm);
  const dust = drift(".:.", 34, -1, 30, 12);
  const bubbles = drift("oO.o", 30, -1, 24, 10);
  const petals = drift("*o~*", 30, 1, 90, 12);
  const leaves = drift("~,'~", 28, 1, 110, 13);
  const grains = drift(",'.", 32, 1, 40, 11);
  const sand = drift(".:", 40, 1, 6, 14);
  const snow = drift("*.+", 36, 1, 50, 14);
  const feathers = drift("',~", 22, 1, 120, 15);
  const wings = drift("vwVw", 18, -1, 140, 16);
  const letters = drift("abcdefghijklmnopqrstuvwxyz", 30, 1, 30, 16);
  const confetti = drift("*+~*", 30, 1, 70, 11);

  const KITS = {
    poseidon: [waves, bubbles], oceanus: [waves], "oceanus-light": [waves],
    hades: [embers], hephaestus: [embers, embers], prometheus: [embers], hestia: [embers], mars: [embers],
    heracles: [dust], "heracles-light": [dust], kronos: [sand], "kronos-light": [sand],
    nyx: [stars(110)], selene: [stars(80), rays(1493, 213, 70, 130, 18)], dioscuri: [stars(100)], "dioscuri-light": [stars(70)],
    mnemosyne: [letters], "mnemosyne-light": [letters], daedalus: [feathers, wind(10)],
    helios: [rays(622, 213, 120, 300, 24), dust], apollo: [rays(560, 230, 110, 260, 20), dust],
    olympus: [stars(70, false), bolt(1290, 40)],
    aphrodite: [petals], hera: [petals], proserpina: [petals], psyche: [wings], "psyche-light": [wings],
    demeter: [grains], artemis: [leaves, stars(30, false)], athena: [leaves], nike: [confetti], "nike-light": [confetti],
    dionysus: [bubbles], boreas: [wind(16), snow], "boreas-light": [wind(16), snow],
    medusa: [serpent], caduceus: [serpent], laocoon: [serpent],
  };

  const sceneCache = new Map();
  function buildScene(id) {
    const data = window.OLYMPUS_ASCII;
    if (!data || !data.THEMES[id] || !data.GRIDS[id]) return null;
    if (sceneCache.has(id)) return sceneCache.get(id);
    const p = data.THEMES[id];
    const grid = data.GRIDS[id];
    uid = 0;
    const r = rnd(seedOf(id));
    const [, c1, c2, c3, c4] = tiers(p);
    const s0 = p.s[0], s2 = p.s[2];
    const artH = grid.split("\n").length * CH;
    const oy = Math.max(0, Math.round((H - artH) / 2));
    const kits = (KITS[id] || [dust]).map((kit) => kit(p, r, oy));
    const art = cells(grid, CW, CH, OX);
    const veil = p.light ? 0.25 : 0.3;

    const bright = [];
    grid.split("\n").forEach((row, y) => {
      for (let x = 0; x < row.length; x++) if (row[x] === "@") bright.push([x, y]);
    });
    let glints = "";
    for (let i = 0; i < Math.min(8, bright.length); i++) {
      const [gx, gy] = bright[Math.floor(r() * bright.length)];
      const d = 5 + r() * 6;
      glints += `<text class="gl" x="${f(OX + gx * CW + CW / 2)}" y="${f(oy + gy * CH + CH / 2)}" style="animation-duration:${f(d)}s;animation-delay:-${f(r() * d)}s">+</text>`;
    }
    const css =
      `text{font:600 11px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;text-anchor:middle;dominant-baseline:central}` +
      `g,text,rect{transform-box:view-box}` +
      `.t1{fill:${c1}}.t2{fill:${c2}}.t3{fill:${c3}}.t4{fill:${c4}}` +
      `.art{animation:rv 2.4s ease-out backwards}@keyframes rv{from{opacity:0;transform:translateY(-10px)}}` +
      `.gl{font-size:15px;fill:${p.light ? p.accent : "#ffffff"};opacity:0;animation:gl ease-in-out infinite}@keyframes gl{0%,70%,100%{opacity:0}85%{opacity:.9}}` +
      kits.map((x) => x.css).join("");
    const svg =
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid slice"><style>${css}</style>` +
      `<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s2}"/><stop offset="1" stop-color="${s0}"/></linearGradient>` +
      `<linearGradient id="vl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${s0}" stop-opacity="0"/><stop offset=".3" stop-color="${s0}" stop-opacity="${veil}"/><stop offset=".7" stop-color="${s0}" stop-opacity="${veil}"/><stop offset="1" stop-color="${s0}" stop-opacity="0"/></linearGradient>` +
      `<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s0}" stop-opacity="0"/><stop offset="1" stop-color="${s0}" stop-opacity=".7"/></linearGradient>` +
      `<pattern id="dots" width="24" height="36" patternUnits="userSpaceOnUse"><text x="12" y="18" style="fill:${c1};opacity:.22">.</text></pattern>` +
      `<pattern id="art" x="0" y="${oy}" width="${W}" height="${artH}" patternUnits="userSpaceOnUse">${art}</pattern></defs>` +
      `<rect width="${W}" height="${H}" fill="url(#bg)"/><rect width="${W}" height="${H}" fill="url(#dots)"/>` +
      kits.map((x) => x.body).join("") +
      `<rect class="art" y="${oy}" width="${W}" height="${artH}" fill="url(#art)"/>${glints}` +
      `<rect x="300" y="0" width="1000" height="${H}" fill="url(#vl)"/><rect y="700" width="${W}" height="200" fill="url(#ft)"/></svg>`;
    sceneCache.set(id, svg);
    return svg;
  }

  function activeGodSceneId() {
    const themeId = document.documentElement.dataset.themeId || "";
    if (!themeId.startsWith("pantheon-")) return null;
    const base = themeId.slice("pantheon-".length);
    const isLight = !document.documentElement.classList.contains("dark");
    const data = window.OLYMPUS_ASCII;
    if (!data) return null;
    if (isLight && data.THEMES[base + "-light"]) return base + "-light";
    return data.THEMES[base] ? base : null;
  }

  let mountedSceneId = null;
  function syncBackdrop() {
    const area = document.querySelector('[data-workspace-area="conversation"]');
    const sceneId = activeGodSceneId();
    const existing = document.getElementById("olympus-ascii-backdrop");
    if (!area || !sceneId) {
      if (existing) existing.remove();
      mountedSceneId = null;
      return;
    }
    if (existing && existing.parentElement === area && mountedSceneId === sceneId) return;
    const svg = buildScene(sceneId);
    if (!svg) return;
    const host = existing || document.createElement("div");
    host.id = "olympus-ascii-backdrop";
    host.setAttribute("aria-hidden", "true");
    if (mountedSceneId !== sceneId || !host.firstChild) {
      host.innerHTML = svg;
      mountedSceneId = sceneId;
    }
    if (host.parentElement !== area) area.prepend(host);
  }

  // ---------- 2. Per-profile god switching (from gods.json) ----------
  const THEME_KEY = "t3code:theme";
  const HALVES_KEY = "t3code:theme-halves:v1";
  let lastProject = null;

  function syncProfileTheme() {
    if (window !== top) return;
    const crumb = document.querySelector('[data-slot="workspace-breadcrumb-text"]');
    const project = crumb && crumb.textContent.trim();
    if (!project || project === lastProject) return;
    lastProject = project;
    const god = GODS[project] || GODS[project.split(" / ")[0]];
    if (!god) return;
    const id = "pantheon-" + god;
    if (localStorage.getItem(THEME_KEY) === id && !localStorage.getItem(HALVES_KEY)) return;
    localStorage.removeItem(HALVES_KEY);
    localStorage.setItem(THEME_KEY, id);
    window.dispatchEvent(new StorageEvent("storage", { key: THEME_KEY }));
  }

  // ---------- 3. Window chrome light/dark sync for single-appearance gods ----------
  let shellMode = null;
  function syncShellButtons() {
    if (window !== top || typeof window.desktopBridge?.setTheme !== "function") return;
    const themeId = document.documentElement.dataset.themeId || "";
    const mode = themeId.startsWith("pantheon-") && MODES[themeId.slice("pantheon-".length)];
    if (!mode) {
      if (shellMode) {
        shellMode = null;
        let own = "system";
        try { own = localStorage.getItem("t3code:theme-appearance-mode") || own; } catch {}
        Promise.resolve(window.desktopBridge.setTheme(own)).catch(() => {});
      }
      return;
    }
    if (shellMode !== mode) {
      shellMode = mode;
      Promise.resolve(window.desktopBridge.setTheme(mode)).catch(() => {});
    }
  }

  // ---------- Observers ----------
  let scheduled = false;
  function tick() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => {
      scheduled = false;
      syncProfileTheme();
      syncShellButtons();
      syncBackdrop();
    });
  }

  new MutationObserver(tick).observe(document.documentElement, {
    subtree: true,
    childList: true,
    attributes: true,
    attributeFilter: ["data-theme-id", "class"],
  });
  window.addEventListener("hashchange", tick);
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", tick, { once: true });
  } else {
    tick();
  }
})();
