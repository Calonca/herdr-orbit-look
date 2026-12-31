// Derived from herdr-app's `spaces` mod (Apache-2.0) and changed: restyled
// rows, identity symbols and colours, worktrees under their repo, the glass
// background, rows reordered by dragging (drag.js).

import { View, div } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { look, glass, spaceLook, probeColor, accentBand, spaceStatus } from "./look.js";
import { backdrop, orbitPlace, orbitRadius, zoom, viewport } from "./glass.js";
import { spaces, machines, panes, run, openOverlay, closeOverlay, exec, hc, theme, shared, setShared, watchFolder, window, props, focused } from "herdr";
import { DRAG, START, GHOST, DragLayer, dragging, pointer, face, shape, slots } from "./drag.js";

function place(s, ps) {
  const tabs = new Set((s.tabs ?? []).map((c) => c.id));
  return ps.find((p) => tabs.has(p.tab) && p.cwd)?.cwd || s.folder;
}
let LINE = 27, SUB = 16, GAP = 15, K = 1, R = 4;
const DOT_X = 14;
const sz = (n) => Math.round(n * K);
const where = (s, ps) => JSON.stringify([s.machine ?? null, place(s, ps)]);
const base = (path) => path.replace(/\/+$/, "").split("/").pop();
const FALLBACK = 60000;

// Every folder's git state in one run (one exec a machine, not three a
// space): a part each after a \x1e line, "ok", the top level, the common git
// folder and the branch lines, or "no" and why.
// No optional locks: a status that touched the index would wake the watch again.
const READ_GIT = `for d do
  printf '\\036\\n'
  if s=$(cd "$d" 2>&1 && git --no-optional-locks status --porcelain=v2 --branch --untracked-files=no 2>&1); then
    printf 'ok\\n'
    (cd "$d" && git rev-parse --path-format=absolute --show-toplevel --git-common-dir)
    printf '%s\\n' "$s" | grep '^# branch\\.'
  else
    printf 'no\\n%s\\n' "$s"
  fi
done`;

// One folder's part of READ_GIT's answer: {git, unsure}, git null for no
// repository; null when the part is missing or cut short.
export function readGit(part, on) {
  if (part === undefined) return null;
  const [state, ...lines] = part.split("\n");
  if (state !== "ok") return { git: null, unsure: !/not a git repository/i.test(lines.join("\n")) };
  const [top, repo] = lines;
  if (!top || !repo || top.startsWith("# ") || repo.startsWith("# ")) return null;
  const name = repo.endsWith("/.git") ? base(repo.slice(0, -5)) : base(repo).replace(/\.git$/, "");
  const info = { name, branch: null, ahead: 0, behind: 0, repo: JSON.stringify([on, repo]), linked: repo !== `${top}/.git` };
  for (const line of lines.slice(2)) {
    if (line.startsWith("# branch.head ")) info.branch = line.slice(14);
    else if (line.startsWith("# branch.ab ")) {
      const [a, b] = line.slice(12).split(" ");
      info.ahead = Math.abs(parseInt(a, 10)) || 0;
      info.behind = Math.abs(parseInt(b, 10)) || 0;
    }
  }
  return { git: info, unsure: false };
}

const GIT_KEPT = "spaces.git", GIT_KEEP = 100;

function keptGit() {
  try { return JSON.parse(localStorage.getItem(GIT_KEPT) ?? "{}") ?? {}; } catch { return {}; }
}

const AWAY = {
  unreachable: "unreachable: the machine is off, asleep, or on another network",
  refused: "ssh connection refused: is the ssh server running there, on that port?",
};

export function glyph(status) {
  return status === "blocked" || status === "done" ? "●" : "·";
}

export function tone(t, status) {
  return t[status] ?? t.unknown;
}

export default class Spaces extends View {
  init(_props, cx) {
    if (props()?.drag) {
      this.layer = new DragLayer();
      return this.layer.init(_props, cx);
    }
    this.unfinished = false;
    cx.timer.every(1000, (cx) => { if (this.unfinished) { this.unfinished = false; cx.notify(); } });
    // The last answers, so the first frame (after a layout switch, say) already
    // has the worktrees under their repo; they are asked again at once.
    this.git = keptGit();
    this.checked = {};
    this.unsure = new Set();
    this.pending = new Set();
    this.busy = {};
    this.ready = {};
    this.at = {};
    this.watching = new Set();
    this.shown = new Set(spaces().map((s) => s.id));
    this.born = {};
    this.press = null;
    this.items = [];
    this.heights = {};
    this.machines = [];
    this.folded = new Set(JSON.parse(localStorage.getItem("machines.folded") ?? "[]"));
    this.foldedRepos = new Set(JSON.parse(localStorage.getItem("repos.folded") ?? "[]"));
    this.refreshMachines(cx);
    if (Object.keys(this.git).length) this.refreshGit(Object.keys(this.git), cx);
    cx.timer.every(15000, cx => this.refreshMachines(cx));
    cx.timer.every(250, (cx) => this.checkNew(cx));
  }

  checkNew(cx) {
    const now = Date.now();
    const sp = spaces();
    for (const s of sp) if (!this.shown.has(s.id)) this.born[s.id] ??= now;
    const due = this.due(now, sp, panes());
    if (due.size) this.refreshGit(due, cx);
    if (sp.some((s) => !this.shown.has(s.id))) cx.notify();
  }

  due(now, sp, ps) {
    const at = {};
    for (const s of sp) at[s.id] = where(s, ps);
    const keys = new Set(Object.values(at).filter((k) => JSON.parse(k)[1]));
    const due = new Set([...keys].filter((k) => !(k in this.git)));
    for (const [id, k] of Object.entries(at)) if (this.at[id] && this.at[id] !== k && keys.has(k)) due.add(k);
    this.at = at;
    const spaceOf = {};
    for (const s of sp) for (const t of s.tabs ?? []) spaceOf[t.id] = s;
    const busy = {};
    for (const p of ps) {
      if (!p.terminal || !spaceOf[p.tab]) continue;
      busy[p.pane] = p.status === "working" || !(p.program?.shell || p.program?.agent);
      if (this.busy[p.pane] && !busy[p.pane]) this.sameRepo(at[spaceOf[p.tab].id], keys).forEach((k) => due.add(k));
    }
    this.busy = busy;
    for (const m of machines()) {
      const ready = m.layout === "ready";
      if (ready && this.ready[m.name] === false) for (const k of keys) if (JSON.parse(k)[0] === m.name) due.add(k);
      this.ready[m.name] = ready;
    }
    if (window().active) {
      for (const k of keys) {
        const asks = this.git[k] || this.unsure.has(k);
        if (asks && !this.folded.has(JSON.parse(k)[0]) && now - (this.checked[k] ?? 0) > FALLBACK) due.add(k);
      }
    }
    return due;
  }

  sameRepo(key, keys) {
    const repo = this.git[key]?.repo;
    return [key, ...(repo ? [...keys].filter((k) => this.git[k]?.repo === repo) : [])];
  }

  refreshMachines(cx) {
    cx.spawn(async cx => {
      try { const r = await hc(["machine", "ls", "--json"]); if (r.code === 0) this.machines = (JSON.parse(r.stdout).machines ?? []).filter((m) => !m.temporary); } catch {}
      cx.notify();
    });
  }

  refreshGit(keys, cx) {
    for (const k of keys) this.pending.add(k);
    if (this.refreshing) return;
    this.refreshing = true;
    cx.spawn(async (cx) => {
      while (this.pending.size) {
        const keys = [...this.pending];
        this.pending.clear();
        const byMachine = new Map();
        for (const k of keys) {
          const on = JSON.parse(k)[0];
          byMachine.set(on, [...(byMachine.get(on) ?? []), k]);
        }
        await Promise.all([...byMachine].map(([on, ks]) => this.check(on, ks, cx)));
      }
      const used = new Set(Object.values(this.git).filter(Boolean).map((g) => JSON.parse(g.repo)).filter(([on]) => !on).map(([, repo]) => repo));
      for (const repo of this.watching) if (!used.has(repo)) this.watching.delete(repo);
      this.refreshing = false;
      this.keepGit();
      cx.notify();
    });
  }

  // The folders of one machine, all in one exec.
  async check(on, keys, cx) {
    const now = Date.now();
    for (const k of keys) { this.checked[k] = now; this.unsure.delete(k); }
    let parts = [];
    try {
      const r = await exec("sh", ["-c", READ_GIT, "sh", ...keys.map((k) => JSON.parse(k)[1])], { on });
      parts = r.stdout.split("\x1e\n").slice(1);
    } catch {}
    keys.forEach((key, n) => {
      const got = readGit(parts[n], on);
      if (!got) {
        this.git[key] ??= null;
        this.unsure.add(key);
        return;
      }
      this.git[key] = got.git;
      if (got.unsure) this.unsure.add(key);
      if (got.git && !on) this.watch(JSON.parse(got.git.repo)[1], cx);
    });
  }

  watch(repo, cx) {
    if (this.watching.has(repo)) return;
    this.watching.add(repo);
    cx.spawn(async (cx) => {
      try {
        while (this.watching.has(repo)) {
          await watchFolder(repo);
          const mine = JSON.stringify([null, repo]);
          if (this.watching.has(repo)) this.refreshGit(Object.keys(this.git).filter((k) => this.git[k]?.repo === mine), cx);
        }
      } catch { this.watching.delete(repo); }
    });
  }

  menu(w) {
    openOverlay({ mod: "menu", kind: "popup", width: 200, height: 260, props: { tab: "space", target: { id: w.id } } });
  }

  ordered() {
    const sp = spaces(), ps = panes();
    const ready = (w) => this.shown.has(w.id) || where(w, ps) in this.git || Date.now() - (this.born[w.id] ??= Date.now()) > 1500;
    for (const w of sp) if (!this.shown.has(w.id) && ready(w)) this.shown.add(w.id);
    const list = sp.map((w, i) => ({ w, i, g: this.git[where(w, ps)] ?? null })).filter((r) => this.shown.has(r.w.id));
    const mains = new Set(list.filter((r) => r.g && !r.g.linked).map((r) => r.g.repo));
    const nested = (r) => r.g?.linked && mains.has(r.g.repo);
    const out = [];
    const placed = new Set();
    for (const r of list) {
      if (nested(r)) continue;
      const first = r.g && !r.g.linked && !placed.has(r.g.repo);
      const kids = first ? list.filter((k) => nested(k) && k.g.repo === r.g.repo) : [];
      out.push({ ...r, tree: null, kids: kids.length });
      if (!first) continue;
      placed.add(r.g.repo);
      if (this.foldedRepos.has(r.g.repo)) continue;
      kids.forEach((k, n) => out.push({ ...k, tree: n === kids.length - 1 ? "└─" : "├─", last: n === kids.length - 1 }));
    }
    return out;
  }

  grouped(t, collapsed) {
    const rows = this.ordered();
    // Each element's height, for where the rows are while one is dragged.
    const items = [];
    const put = (key, el, r = null) => {
      items.push({ key, r });
      return el.on_size_change((size) => { this.heights[key] = size.height; });
    };
    const draw = (r) => put(`space-${r.w.id}`, collapsed ? this.compact(r, t) : this.row(r, t), r);
    const remote = [...new Set([...rows.map(r => r.w.machine).filter(Boolean), ...this.machines.map(m => m.name)])].sort();
    const loading = m => {
      const layout = machines().find(k => k.name === m)?.layout;
      return layout === "loading" || (!layout && this.machines.some(k => k.name === m && k.state === "connected"))
        || spaces().some(s => (s.machine ?? null) === m && !this.shown.has(s.id));
    };
    const loadingRow = m => put(`loading-${m ?? "local"}`, div().id(`machine-loading-${m ?? "local"}`).h(28).flex_none().px(8).text_size(12).text_color(t.dim).child(collapsed ? "…" : "Loading…"));
    const out = [null, ...remote].flatMap((m) => {
      const mine = rows.filter((r) => (r.w.machine ?? null) === m);
      const machine = this.machines.find(k => k.name === m);
      const connected = !m || machine?.state === "connected";
      const folded = this.folded.has(m);
      const state = machine?.state ?? "unreachable";
      const why = AWAY[state] ?? state.replace(/_/g, " ");
      const head = put(`machine-${m ?? "local"}`, h_flex().id(`machine-${m ?? "local"}`).h(LINE).flex_none().px(4).gap(8).items_center().rounded(R)
        .text_size(16).text_color(t.foreground).hover(s => s.bg(t.foreground.slice(0, 7) + "1a"))
        .on_click((_e, cx) => {
          folded ? this.folded.delete(m) : this.folded.add(m);
          localStorage.setItem("machines.folded", JSON.stringify([...this.folded]));
          cx.notify();
        })
        .child(div().w(14).flex_none().text_size(15).text_color(t.muted).child(folded ? "▸" : "▾"))
        .child(div().flex_1().truncate().font_semibold().child(m ?? "Local"))
        .when(!connected, el => el.child(div().flex_none().text_size(15).text_color(t.ansi1).child("! attention"))));
      const note = !connected && !folded
        ? [put(`note-${m}`, div().pl(24).pr(8).pb(6).text_size(15).text_color(t.muted).child(why))]
        : [];
      const body = folded || !connected ? [] : mine.length ? mine.map(draw) : loading(m) ? [loadingRow(m)] : [];
      return [head, ...note, ...body];
    });
    this.items = items;
    return out;
  }

  row(r, t) {
    const { w, i, g, tree, kids, last } = r;
    const on = w.active;
    const nested = Boolean(tree);
    const { color } = spaceLook(w);
    const { h, dotX, r: sym } = shape(g, nested, this.metrics());
    const lineColor = t.muted.slice(0, 7) + "73";
    // A repo being dragged takes its worktrees along: they fade with it.
    const d = dragging();
    const folded = this.foldedRepos.has(g?.repo);
    const stub = last ? DOT_X + 4 : DOT_X;
    if (on) { probeColor("sidebar-band", accentBand(color)); probeColor("sidebar-text", t.foreground); probeColor("space", color); }
    return div()
      .relative()
      .id(`space-${w.id}`)
      .h(h)
      .flex_none()
      .rounded(R)
      .when(on, (el) => el.bg(accentBand(color)))
      .when(!on, (el) => el.hover((s) => s.bg(t.foreground.slice(0, 7) + "1a")))
      .when(Boolean(d) && (d.id === w.id || (nested && !d.face.tree && d.face.g?.repo === g?.repo)), (el) => el.opacity(GHOST))
      .on_mouse_down("left", (e) => {
        this.press = e.bounds && e.local_position ? { r, from: e.position, bounds: e.bounds, grab: e.local_position } : null;
      })
      .on_mouse_up("left", (_e, cx) => {
        const p = this.press;
        this.press = null;
        if (p?.r.w.id === w.id) run("space.select", { id: w.id });
        cx.notify();
      })
      .on_mouse_down("right", () => this.menu(w))
      .when(kids > 0 && !folded, (el) => el.child(div().absolute().left(DOT_X).top(LINE / 2 + 8).bottom(0).w(1).bg(lineColor)))
      .when(nested, (el) => el
        .child(div().absolute().left(DOT_X).top(0).h(last ? h / 2 - 4 : h).w(1).bg(lineColor))
        .when(last, (el) => el.child(div().absolute().left(DOT_X).top(h / 2 - 5).size(5).border_l(1).border_b(1).rounded_bl(4).border_color(lineColor)))
        .child(div().absolute().left(stub).top(h / 2).h(1).w(dotX - sym / 2 - 2 - stub).bg(lineColor)))
      .children(face(r, t, this.metrics()))
      .when(kids > 0, (el) => el.child(div().id(`fold-${w.id}`).absolute().right(4).top(LINE / 2 - 10).size(20).rounded(3)
        .flex().items_center().justify_center().text_size(15).text_color(t.accent).hover((s) => s.bg(t.foreground.slice(0, 7) + "1a"))
        .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
        .on_mouse_up("left", (_e, cx) => {
          cx.stop_propagation();
          this.press = null;
          folded ? this.foldedRepos.delete(g.repo) : this.foldedRepos.add(g.repo);
          localStorage.setItem("repos.folded", JSON.stringify([...this.foldedRepos]));
          cx.notify();
        })
        .child(folded ? "▸" : "▾")));
  }

  compact({ w, i }, t) {
    return h_flex()
      .id(`space-${w.id}`)
      .h(26)
      .flex_none()
      .justify_center()
      .gap(4)
      .when(w.active, (el) => el.bg(t.raised))
      .hover((s) => s.bg(t.hover))
      .on_click(() => run("space.select", { id: w.id }))
      .child(div().text_color(w.active ? t.foreground : t.muted).child(String(i + 1)))
      .child(div().text_color(tone(t, spaceStatus(w))).child(glyph(spaceStatus(w))));
  }

  render(cx) {
    if (this.layer) return this.layer.render(cx);
    this.unfinished = true;
    const out = this.draw();
    this.unfinished = false;
    return out;
  }

  draw() {
    const t = theme();
    const L = look();
    K = L.scale; R = L.small;
    LINE = sz(27); SUB = sz(16); GAP = sz(15);
    const collapsed = shared("sidebar.collapsed") === true;
    const palette = ["ansi6", "ansi3", "ansi4", "ansi5", "ansi2", "ansi1"];
    const sp = spaces();
    const ids = new Set(sp.map(p => p.id));
    const kept = Object.fromEntries(Object.entries(shared("space.colors") ?? {}).filter(([id]) => ids.has(id)));
    let changed = Object.keys(kept).length !== Object.keys(shared("space.colors") ?? {}).length;
    for (const p of sp) {
      if (kept[p.id] || p.name === "~") continue;
      const uses = c => Object.values(kept).filter(v => v === c).length;
      kept[p.id] = palette.reduce((best, c) => uses(c) < uses(best) ? c : best);
      changed = true;
    }
    if (changed) setShared("space.colors", kept);
    const at = orbitPlace(L, "sidebar-top", this.own);
    const list = this.grouped(t, collapsed);
    if (shared("orbit.probe") === true) this.probe();
    return v_flex().id("orbit-spaces").size_full().min_h(0).relative().text_size(16)
      .on_size_change((size, cx) => { if (size.width !== this.own?.width || size.height !== this.own?.height) { this.own = size; cx.notify(); } })
      .child(backdrop({ x: at?.x, y: at?.y, w: this.own?.width, h: this.own?.height, radius: orbitRadius(L), corners: "tl tr", fill: glass(t) }))
      .child(v_flex().id("orbit-spaces-list").flex_1().min_h(0).px(11).pt(8).pb(14).gap(1).overflow_y_scrollbar()
        .on_mouse_move((e, cx) => {
          const p = this.press;
          if (p && e.pressed_button !== "left") this.press = null;
          else if (p && Math.hypot(e.position.x - p.from.x, e.position.y - p.from.y) > START * zoom()) this.begin(cx, e.position);
        })
        .on_hover((h, cx) => { const at = pointer(); if (!h && this.press && at) this.begin(cx, at); else if (!h) this.press = null; })
        .on_mouse_up("left", (_e, cx) => {
          this.press = null;
          if (this.layerId && shared(DRAG)) closeOverlay(this.layerId);
          this.layerId = null;
          cx.notify();
        })
        .children(list));
  }

  async close() {
    await this.layer?.close?.();
  }

  // Not only the places the spaces are at now: while the layout switches, the
  // shown space's panes are not where they were for a moment.
  keepGit() {
    const ps = panes(), now = new Set(spaces().flatMap((s) => [where(s, ps), JSON.stringify([s.machine ?? null, s.folder])]));
    const first = (k) => (now.has(k) ? 1 : 0);
    const keys = Object.keys(this.git).sort((a, b) => first(b) - first(a) || (this.checked[b] ?? 0) - (this.checked[a] ?? 0)).slice(0, GIT_KEEP);
    try { localStorage.setItem(GIT_KEPT, JSON.stringify(Object.fromEntries(keys.map((k) => [k, this.git[k]])))); } catch {}
  }

  metrics() {
    return { LINE, SUB, GAP, DOT_X };
  }

  // The rows in window pixels, the list's first element at `top`: {i, id,
  // name, nested, y, h, end}, `end` past the worktrees shown under a repo.
  rects(top) {
    const gap = zoom();
    const rows = [];
    let y = top, block = null;
    for (const { key, r } of this.items) {
      const h = this.heights[key] ?? 0;
      if (r) {
        const row = { i: r.i, id: r.w.id, name: r.w.name, m: r.w.machine ?? null, repo: r.g?.repo ?? null, nested: Boolean(r.tree), y, h, end: y + h };
        if (row.nested && block) block.end = y + h;
        else block = row;
        rows.push(row);
      } else block = null;
      y += h + gap;
    }
    return rows;
  }

  begin(cx, at) {
    const p = this.press;
    this.press = null;
    const view = viewport(), place = orbitPlace(look(), "sidebar-top", this.own);
    if (!p || !view || !place || dragging()) return;
    const mine = this.rects(0).find((r) => r.id === p.r.w.id);
    if (!mine) return;
    const z = zoom(), f = focused();
    setShared(DRAG, {
      n: Date.now(), id: p.r.w.id, at, grab: p.grab, x: p.bounds.x, w: p.bounds.width, h: p.bounds.height,
      top: place.y, bottom: place.y + this.own.height,
      slots: slots(this.rects(p.bounds.y - mine.y), p.r.w.id, z),
      color: spaceLook(p.r.w).color, m: this.metrics(), radius: R,
      face: { g: p.r.g, tree: p.r.tree, kids: p.r.kids }, over: null,
      back: f?.pane ? { pane: f.pane } : f?.terminal ? { terminal: f.terminal } : null,
    });
    this.layerId = openOverlay({ mod: "orbit-spaces", kind: "window", frame: "none", at: { x: 0, y: 0 },
      width: view.width / z, height: view.height / z, props: { drag: true } });
    cx.notify();
  }

  // For tools/regress.py: what the first frame showed, and where the rows are.
  probe() {
    if (!this.probed) {
      this.probed = true;
      setShared("orbit.probe.spaces.first", { n: Date.now(), rows: this.ordered().map((r) => ({ name: r.w.name, nested: Boolean(r.tree) })) });
    }
    const at = orbitPlace(look(), "sidebar-top", this.own);
    if (!at) return;
    const now = { x: at.x + Math.round(11 * zoom()), w: (this.own.width ?? 0) - Math.round(22 * zoom()), rows: this.rects(at.y + Math.round(8 * zoom())) };
    if (JSON.stringify(shared("orbit.probe.spaces")) !== JSON.stringify(now)) setShared("orbit.probe.spaces", now);
  }
}
