import { shared, setShared, theme, appHome, exec, readTextFile, writeTextFile, layout, run, notify, panes, spaces, settings as appSettings } from "herdr";
import * as herdr from "herdr";
import { state as sidesState, termChild, PICK } from "./sides.js";
import { glass, find, LINE, PANEL_DRAG_MIN, GENERATED } from "./look.js";
import { OLD_SETTING_KEYS, asOptions, mergeOptions } from "./carry.js";
import { parseBar } from "./bar.js";

export const LAYOUT = "orbit";
export const KEY = "orbit.settings";

export const DEFAULTS = { background: null, views: null };

// The bottom bar's settings (bar.js). BAR_SET is what orbit-status draws:
// { bar: [names], problem: text or null }. BAR_SHOWN is a listed mod's say:
// { "<mod>": false } while it has nothing to show, and its block is hidden.
export const BAR_FILE = "orbit-bar.json";
export const BAR_SET = "orbit.bar.set";
export const BAR_SHOWN = "orbit.bar";
const BAR_BLOCK = "bar-w-";
let barKey = null, bar = parseBar("");

// Reads the file again; true if what the bar shows changed. A file that can't
// be read at all keeps the lists it had; a listed mod with no folder is left
// out. Either way the bar says what is wrong.
export async function readBar() {
  const read = async (path) => { try { return (await readTextFile(path)) ?? ""; } catch (_) { return ""; } };
  let next = parseBar(await read(`${appHome()}/${BAR_FILE}`), appHome());
  if (next.broken) next = { ...bar, problems: next.problems };
  const widgets = [], problems = [...next.problems];
  for (const w of next.widgets) {
    if (await read(`${appHome()}/mods/${w.mod}/mod.json`)) widgets.push(w);
    else problems.push(`no mod named ${JSON.stringify(w.mod)}`);
  }
  const set = { bar: next.bar, problem: problems.length ? `${BAR_FILE}: ${problems.join(", ")}` : null };
  if (JSON.stringify(shared(BAR_SET) ?? null) !== JSON.stringify(set)) setShared(BAR_SET, set);
  const key = JSON.stringify([next.bar, next.widgets, widgets]);
  if (key === barKey) return false;
  barKey = key;
  bar = { bar: next.bar, widgets: next.widgets, shown: widgets };
  return true;
}

export const DENSITIES = {
  compact: { radius: 4, gap: 6, header: 30, status: 28, padding: [2, 0], footer: 67, scale: 0.9 / 1.15 },
  default: { radius: 12, gap: 10, header: 38, status: 34, padding: [4, 0], footer: 75, scale: 1 / 1.15 },
  comfortable: { radius: 16, gap: 14, header: 46, status: 40, padding: [8, 0], footer: 86, scale: 1 },
};

export function settings() {
  return { ...DEFAULTS, ...(shared(KEY) ?? {}) };
}


export function options() {
  return herdr.layoutOptions?.() ?? {};
}

const OPACITY = { clear: 0, tinted: 0.5, solid: 1 };

export async function setOptions(values, keepChosen = false) {
  const path = `${appHome()}/settings.json`;
  for (let tries = 0; ; tries++) {
    const text = await readTextFile(path);
    const next = mergeOptions(text, LAYOUT, values, keepChosen);
    if (!next) return;
    try {
      await writeTextFile(path, next, text ?? null);
      return;
    } catch (e) {
      if (tries) throw e;
    }
  }
}

export async function migrateOldSettings() {
  const old = shared(KEY);
  if (!old || !herdr.layoutOptions) return;
  const kept = Object.fromEntries(Object.entries(old).filter(([k]) => k in DEFAULTS));
  if (Object.keys(kept).length === Object.keys(old).length) return;
  if (OLD_SETTING_KEYS.some((k) => k in old)) await setOptions(asOptions(old), true);
  setShared(KEY, kept);
}
const STARTING = [{ title: "files", mod: "files", props: null }, { title: "changes", mod: "changes", props: null }];
export function panelViews(s = settings()) {
  return Array.isArray(s.views) ? s.views.filter((v) => v?.mod) : STARTING;
}

export function viewId(v) {
  let h = 0x811c9dc5;
  for (const ch of JSON.stringify([v.mod, v.props ?? null])) h = Math.imul(h ^ ch.codePointAt(0), 0x01000193) >>> 0;
  return `panel-v${h.toString(36)}`;
}

export function shape(root, s, colors) {
  const L = lookOf(options(), s);
  const glassy = glass(colors);
  root.background = { image: L.background.image, fit: "cover" };
  // The bar: a row of the status block and a block for each listed mod.
  const bottom = find(root, "bar");
  if (bottom) {
    const away = shared(BAR_SHOWN) ?? {};
    bottom.children = [...bottom.children.filter((c) => !c.id.startsWith(BAR_BLOCK)), ...(bar.shown ?? []).map((w) => {
      const id = BAR_BLOCK + (w.props ? viewId(w) : w.mod);
      return { id, type: "block", size: { px: w.width }, content: { mod: w.mod, ...(w.props ? { props: { ...w.props, box: w.box ? id : null } } : {}) },
        ...(w.box && !w.props ? { background: glassy, ...(L.gap ? { radius: L.radius } : {}) } : {}), ...(away[w.mod] === false ? { hidden: true } : {}) };
    })];
  }
  for (const id of ["left-frame", "right-frame", "panel"]) {
    const frame = find(root, id);
    const kids = frame?.children ?? [];
    const cap = kids.find((c) => c.id.endsWith("-cap")), mid = kids.find((c) => c.id.endsWith("-mid")), row = kids.find((c) => c.id.endsWith("-tabs"));
    const corners = kids.find((c) => c.id.endsWith("-corners"));
    if (!cap || !mid || !row || !corners) continue;
    frame.children = [...(L.top ? [row, corners, mid, cap] : [cap, corners, mid, row]), ...kids.filter((c) => c !== cap && c !== mid && c !== row && c !== corners)];
  }
  const space = spaces().find((x) => x.active);
  const sidebar = find(root, "sidebar");
  if (sidebar) sidebar.background = glassy;
  const sidePanel = find(root, "panel");
  if (sidePanel) sidePanel.min = PANEL_DRAG_MIN;
  for (const [stack, pane] of [["left", "left"], ["right", "right"], ["panel-body", "panel"]]) {
    const st = find(root, stack);
    if (st) delete st.background;
    const m = find(root, `${pane}-mid`);
    if (!m) continue;
    delete m.divider;
    for (const c of m.children ?? []) {
      if (c.id.endsWith("-s1") || c.id.endsWith("-s2")) {
        c.size = { px: LINE };
        c.content = { mod: "orbit-edge", props: { pane, side: true } };
      }
    }
  }
  const right = find(root, "right");
  if (right) {
    right.children = rightChildren(right.children ?? []);
    const want = space && sidesState().shown?.[space.id];
    if (want && right.children.some((c) => c.id === want)) right.active = want;
  }
  const body = find(root, "panel-body");
  if (body) {
    const views = panelViews(s);
    body.children = [...body.children.filter((c) => !c.id.startsWith("panel-v")),
      ...views.map((v) => ({ id: viewId(v), type: "block", title: v.title, content: { mod: v.mod, ...(v.props ? { props: v.props } : {}) } }))];
    if (!body.children.some((c) => c.id === body.active)) body.active = views.length ? viewId(views[0]) : "panel-pick";
  }
  return root;
}

function rightChildren(old) {
  const st = sidesState();
  const live = new Set(panes().map((p) => p.terminal).filter(Boolean));
  const kids = [old.find((c) => c.id === PICK.right) ?? { id: PICK.right, type: "block", content: { mod: "orbit-add", props: { side: "right" } } }];
  for (const terminal of new Set(Object.values(st.right))) {
    if (live.has(terminal)) kids.push({ id: termChild(terminal), type: "block", content: { terminal } });
  }
  for (const m of st.mods) kids.push({ id: m.id, type: "block", title: m.title, content: { mod: m.mod, ...(m.props ? { props: m.props } : {}) } });
  return kids;
}

let known = null;

export async function apply(next, fresh = false) {
  const s = { ...settings(), ...(next ?? {}) };
  if (next) setShared(KEY, s);
  if (fresh || barKey === null) await readBar();
  const path = `${appHome()}/layouts/${LAYOUT}.json`;
  for (let tries = 0; tries < 2; tries++) {
    if (fresh || tries || known === null) known = await readTextFile(path);
    const text = known;
    if (!text) return;
    const out = JSON.stringify(shape(JSON.parse(text), s, theme()), null, 2) + "\n";
    if (out === text) return;
    try {
      await writeTextFile(path, out, text);
      known = out;
      return;
    } catch (e) {
      if (tries) throw e;
    }
  }
}

export async function closePanelView(id) {
  const views = panelViews();
  const at = views.findIndex((v) => viewId(v) === id);
  const left = views.filter((v) => viewId(v) !== id);
  if (find(layout(), "panel-body")?.active === id) {
    const next = left[Math.min(Math.max(at, 0), left.length - 1)];
    run("layout.select", { stack: "panel-body", child: next ? viewId(next) : "panel-pick" });
  }
  await apply({ views: left });
}

export async function renamePanelView(id, title) {
  const name = (title ?? "").trim();
  if (!name) return;
  await apply({ views: panelViews().map((v) => (viewId(v) === id ? { ...v, title: name } : v)) });
}

export async function movePanelView(id, before) {
  const views = panelViews();
  const from = views.findIndex((v) => viewId(v) === id);
  if (from < 0 || id === before) return;
  const [view] = views.splice(from, 1);
  const at = views.findIndex((v) => viewId(v) === before);
  views.splice(at < 0 ? views.length : at, 0, view);
  await apply({ views });
}

export async function addPanelView(cx, view) {
  const id = viewId(view);
  const there = () => Boolean(find(layout(), id));
  if (!there()) {
    const views = panelViews();
    if (!views.some((v) => viewId(v) === id)) await apply({ views: [...views, view] });
    for (let n = 0; n < 50 && !there(); n++) await cx.sleep(100);
  }
  run("layout.select", { stack: "panel-body", child: id });
  run("layout.show", { id: "panel" });
}

export function lookOf(o = options(), s = settings()) {
  const d = DENSITIES[o.density] ?? DENSITIES.default;
  const number = (v) => (/^\d+$/.test(v ?? "") ? Number(v) : null);
  const radius = number(o.corners) ?? d.radius;
  const gap = o.gap === "none" ? 0 : number(o.gap) ?? d.gap;
  const made = shared(BLUR);
  const background = s.background ? { image: s.background, blur: null, ...(made?.image === s.background ? made : {}) } : GENERATED;
  return { ...d, radius, gap, small: Math.min(4, radius), top: o.tabs === "top", background, opacity: OPACITY[o.terminal] ?? 0, picked: s.background };
}

// The blurred copy of the person's own picture (blur.py), for the glass:
// { image, blur, width, height }, or { image, problem } when none could be made.
export const BLUR = "orbit.blur";

export async function blurBackground() {
  const image = settings().background;
  if (!image) return;
  const r = await exec("python3", [`${appHome()}/mods/orbit/blur.py`, appHome(), image]).catch((e) => ({ code: 1, stderr: String(e?.message ?? e) }));
  const next = r.code === 0 ? { image, ...JSON.parse(r.stdout) } : { image, problem: r.stderr.trim().split("\n").pop() };
  const was = shared(BLUR);
  if (JSON.stringify(was) === JSON.stringify(next)) return;
  setShared(BLUR, next);
  if (next.problem) notify({ title: "The background isn't blurred", body: next.problem, level: "warning" });
}

const PLACED = ["left-tabs", "right-tabs", "panel-tabs", "left-mid", "right-mid", "panel-mid"];

const zoom = () => appSettings()?.zoom || 1;
function viewport() {
  const size = globalThis.window?.viewport_size?.();
  return size?.width ? size : null;
}

export function share() {
  const put = (key, value) => { if (JSON.stringify(shared(key)) !== JSON.stringify(value)) setShared(key, value); };
  put("orbit.look", lookOf());
  const L = withOptions(layout());
  put("orbit.places", Object.fromEntries([...PLACED, ...(find(L, "bar")?.children ?? []).map((c) => c.id)].map((id) => [id, blockPlace(L, id)]).filter(([, at]) => at)));
}


// Herdr's layout() leaves the selected options' `set` patches out.
export function withOptions(L) {
  const chosen = options();
  const patches = Object.entries(L?.options ?? {}).map(([key, o]) => {
    const v = chosen[key];
    return o?.set?.[typeof v === "boolean" ? (v ? "on" : "off") : v];
  }).filter(Boolean);
  if (!patches.length) return L;
  const walk = (node) => {
    let out = node;
    for (const p of patches) if (p[node.id]) out = { ...out, ...p[node.id] };
    return out.children ? { ...out, children: out.children.map(walk) } : out;
  };
  return walk(L);
}
export function blockPlace(L, id) {
  const view = viewport();
  if (!view || !L) return null;
  const z = zoom();
  const r = (v) => Math.round((v || 0) * z);
  const walk = (node, box) => {
    if (node.id === id) return box;
    const kids = (node.children ?? []).filter((c) => !c.hidden);
    if (!kids.length || (node.type !== "row" && node.type !== "column")) return null;
    const pad = Array.isArray(node.padding) ? node.padding : [node.padding ?? 0, node.padding ?? 0];
    const inner = { x: box.x + r(pad[1]), y: box.y + r(pad[0]), width: box.width - 2 * r(pad[1]), height: box.height - 2 * r(pad[0]) };
    const across = node.type === "row";
    const main = across ? inner.width : inner.height;
    const between = r(node.gap) + r(node.divider?.width);
    const clamp = (c, v) => Math.min(c.max != null ? r(c.max) : Infinity, Math.max(c.min != null ? r(c.min) : 0, v));
    const size = new Map();
    for (const c of kids) if (c.size?.px != null) size.set(c, clamp(c, r(c.size.px)));
    let free = main - between * (kids.length - 1) - [...size.values()].reduce((a, b) => a + b, 0);
    let open = kids.filter((c) => !size.has(c));
    for (let round = 0; round < kids.length && open.length; round++) {
      const total = open.reduce((a, c) => a + (c.size?.weight ?? 1), 0);
      const held = open.filter((c) => clamp(c, free * (c.size?.weight ?? 1) / total) !== free * (c.size?.weight ?? 1) / total);
      if (!held.length) break;
      for (const c of held) { const v = clamp(c, free * (c.size?.weight ?? 1) / total); size.set(c, v); free -= v; }
      open = open.filter((c) => !size.has(c));
    }
    const total = open.reduce((a, c) => a + (c.size?.weight ?? 1), 0);
    for (const c of open) size.set(c, free * (c.size?.weight ?? 1) / total);
    let at = across ? inner.x : inner.y;
    for (const c of kids) {
      const s = size.get(c);
      const childBox = across ? { x: Math.round(at), y: inner.y, width: Math.round(at + s) - Math.round(at), height: inner.height }
        : { x: inner.x, y: Math.round(at), width: inner.width, height: Math.round(at + s) - Math.round(at) };
      if (!c.divider || c.id === id) {
        const found = walk(c, childBox);
        if (found) return found;
      }
      at += s + between;
    }
    return null;
  };
  return walk(L, { x: 0, y: 0, width: view.width, height: view.height });
}
