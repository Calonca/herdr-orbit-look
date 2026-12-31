// Each tab's own icon, drawn in glisk (https://github.com/Calonca/glisk), for
// the tab rows: shared "orbit.icons", by the tab's id (a view's in the right
// pane or the side panel: its own). The first there is of
//   1. a file tab-icons/<tab id or terminal> in Herdr's folder, on the space's machine
//   2. the prop `icon` the tab was opened with
//   3. the widget's own, or the mod's (mods/<mod>/tab.glisk, else drawings/<mod>.glisk here)
// A tab with none, or with one that can't be drawn, isn't in it.
// The new-window list (orbit-add) leaves what its rows would open in shared
// "orbit.icons.wanted" ({ key: { mod, props } }); their icons are under the
// same keys in "orbit.icons.list".
import { appHome, exec, panes, readTextFile, setShared, shared, spaces, watchFolder } from "herdr";
import { main } from "./labels.js";
import { state } from "./sides.js";
import { panelViews, viewId } from "./layout.js";
import { LIVE, drawingOf, iconKey } from "./iconkey.js";
import { CLEAN, DRAW, READ, leftOver, readFiles, readTabs } from "./iconread.js";

export const ICONS = "orbit.icons";
const WANTED = "orbit.icons.wanted", LIST = "orbit.icons.list";
const FAR_MS = 10000, NEAR_MS = 60000, AGAIN_MS = 300000, SOON_MS = 1500;

const bare = (id) => id.split("/").pop();

const seen = () => JSON.stringify([shared(LIVE) ?? {}, shared(WANTED) ?? {}]);

export class Icons {
  constructor() {
    this.machines = new Map();
    this.drawn = new Map();
    this.stale = true;
  }

  start(cx) {
    cx.timer.every(500, (cx) => { try { this.tick(cx); } catch (e) { console.log(`orbit icons: ${e}`); } });
    cx.spawn(async (cx) => {
      for (;;) {
        await cx.sleep(1);
        const here = this.machines.get(null);
        if (!here?.files) continue;
        try { await watchFolder(`${appHome()}/tab-icons`); } catch (_) { await cx.sleep(NEAR_MS / 1000); }
        here.next = 0;
      }
    });
  }

  tick(cx) {
    const now = Date.now(), ps = panes(), all = spaces();
    const at = new Map();
    for (const s of all) at.set(s.machine, [...(at.get(s.machine) ?? []), ...s.tabs.map((t) => t.id)]);
    for (const [machine, ids] of at) {
      const mine = new Set(ids);
      const sig = [...ids, ...ps.filter((p) => mine.has(p.tab)).map((p) => p.pane)].sort().join(" ");
      let m = this.machines.get(machine);
      if (!m) this.machines.set(machine, m = { sig: null, tabs: null, files: null, next: 0, tries: 0 });
      if (m.reading) continue;
      const changed = m.sig !== sig;
      if (!changed && now < m.next) continue;
      if (changed) m.tries = 0;
      this.read(cx, machine, m, sig, changed || m.tries > 0 || !m.tabs);
    }
    if (this.stale || now - (this.checked ?? 0) > AGAIN_MS || this.live !== seen()) this.publish(cx, all, ps);
  }

  read(cx, machine, m, sig, doc) {
    m.reading = true;
    const root = machine ? "" : appHome();
    cx.spawn(async () => {
      let again = machine ? FAR_MS : NEAR_MS;
      try {
        const r = await exec("sh", ["-c", READ, "sh", root, doc ? "doc" : ""], { on: machine });
        if (r.code !== 0) throw new Error(r.stderr.trim().split("\n")[0]);
        const got = readFiles(r.stdout);
        m.files = got.files;
        if (doc) {
          const tabs = readTabs(got.doc);
          if (tabs) m.tabs = tabs;
          const known = new Set(Object.values(tabs ?? {}).flat().map((b) => b.pane));
          const late = sig.split(" ").some((id) => bare(id).startsWith("p") && !known.has(bare(id)));
          m.tries = late && m.tries < 5 ? m.tries + 1 : 0;
          if (m.tries) again = SOON_MS;
          const old = late ? [] : leftOver(got.files, tabs);
          if (old.length) await exec("sh", ["-c", CLEAN, "sh", root, ...old], { on: machine });
        }
      } catch (e) {
        again = Math.max(again, FAR_MS);
        if (!m.failed) console.log(`orbit icons${machine ? ` on ${machine}` : ""}: ${e?.message ?? e}`);
        m.failed = true;
      } finally {
        m.sig = sig;
        m.next = Date.now() + again;
        m.reading = false;
        this.stale = true;
      }
    });
  }

  // `key`'s drawing: undefined while it is worked out the first time, null for none.
  draw(cx, key, work) {
    const had = this.drawn.get(key);
    if (had?.busy || (had && (had.sure || Date.now() - had.at < AGAIN_MS))) return had.drawing;
    const now = { drawing: had?.drawing, sure: false, busy: true, at: Date.now() };
    this.drawn.set(key, now);
    cx.spawn(async () => {
      let r = null;
      try { r = await work(); } catch (_) { r = null; }
      now.drawing = r ? r.drawing ?? drawingOf(r.stdout ?? "") : null;
      now.sure = Boolean(r);
      now.at = Date.now();
      now.busy = false;
      this.stale = true;
    });
    return now.drawing;
  }

  async glisk(args, machine = null) {
    const r = await exec("sh", ["-c", DRAW, "sh", ...args], { on: machine });
    return r.code === 0 ? r : null;
  }

  given(cx, text) {
    if (typeof text !== "string" || !text.trim()) return null;
    const file = text.trim();
    if (/^[^\s"]+\.svg$/.test(file)) {
      return this.draw(cx, `svg ${file}`, async () => ({ drawing: (await readTextFile(`${appHome()}/${file}`)) === null ? null : { svg: file } }));
    }
    return this.draw(cx, `text ${text}`, () => this.glisk(["-e", text]));
  }

  own(cx, block, machine) {
    const { mod, props } = block;
    if (typeof props?.widget !== "string") {
      return this.draw(cx, `mod ${mod}`, async () => {
        const text = await readTextFile(`${appHome()}/mods/${mod}/tab.glisk`)
          ?? await readTextFile(`${appHome()}/mods/orbit/drawings/${mod}.glisk`);
        return text === null ? { stdout: "null" } : this.glisk(["-e", text]);
      });
    }
    const key = iconKey(props.widget, props.params);
    const live = (shared(LIVE) ?? {})[key];
    if (live !== undefined) return live || null;
    const data = typeof props.data === "string" ? props.data : props.data ? JSON.stringify(props.data) : "";
    const args = [props.widget, data, ...Object.entries(props.params ?? {}).flatMap(([k, v]) => ["--param", `${k}=${v}`])];
    return this.draw(cx, `widget ${machine ?? ""} ${key}`, async () => {
      const here = await this.glisk(args);
      if (!machine || (here && drawingOf(here.stdout))) return here;
      return await this.glisk(args, machine) ?? here;
    });
  }

  first(cx, texts, block, machine) {
    for (const text of [...texts, block?.props?.icon]) {
      const d = this.given(cx, text);
      if (d !== null) return d;
    }
    return block?.mod ? this.own(cx, block, machine) : null;
  }

  publish(cx, all, ps) {
    this.stale = false;
    this.checked = Date.now();
    const known = shared(LIVE) ?? {};
    this.live = seen();
    const had = shared(ICONS) ?? {}, out = {}, used = new Set();
    const put = (id, d) => {
      const icon = d === undefined ? had[id] : d;
      if (icon) out[id] = icon;
    };
    const uses = (b) => { if (typeof b?.props?.widget === "string") used.add(iconKey(b.props.widget, b.props.params)); };
    let whole = true;
    for (const s of all) {
      const m = this.machines.get(s.machine);
      for (const t of s.tabs) {
        const blocks = m?.tabs?.[bare(t.id)];
        if (!blocks || !m.files) { whole = false; put(t.id, undefined); continue; }
        blocks.forEach(uses);
        const pane = main(t, ps)?.pane;
        const block = blocks.find((b) => pane && b.pane === bare(pane)) ?? blocks[0];
        const names = [bare(t.id), block?.terminal, ...blocks.map((b) => b.terminal)].filter(Boolean);
        put(t.id, this.first(cx, names.map((n) => m.files[n]), block, s.machine));
      }
    }
    for (const v of state().mods) {
      uses(v);
      put(v.id, this.first(cx, [], v, all.find((s) => s.id === v.space)?.machine ?? null));
    }
    for (const v of panelViews()) { uses(v); put(viewId(v), this.first(cx, [], v, null)); }
    if (JSON.stringify(out) !== JSON.stringify(had)) setShared(ICONS, out);
    const before = shared(LIST) ?? {}, list = {};
    for (const [key, w] of Object.entries(shared(WANTED) ?? {})) {
      uses(w);
      const d = this.first(cx, [], w, null), icon = d === undefined ? before[key] : d;
      if (icon) list[key] = icon;
    }
    if (JSON.stringify(list) !== JSON.stringify(before)) setShared(LIST, list);
    const live = Object.entries(known);
    if (whole && live.some(([k]) => !used.has(k))) setShared(LIVE, Object.fromEntries(live.filter(([k]) => used.has(k))));
  }
}
