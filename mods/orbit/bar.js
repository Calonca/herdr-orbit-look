// The bottom bar's settings: orbit-bar.json in herdr-app's home, the person's
// own file (never installed, never overwritten):
//   { "bar": ["sidebar", "spaces", "notices", "space", "cpu", "gpu", "ram", "disk", "clock"],
//     "widgets": [{ "mod": "my-widget", "width": 160 }] }
// "bar": orbit-status' own widgets, in the order drawn; "space" is the stretch
// that pushes what follows to the right. "widgets": mods shown after the bar's
// box, each in a block of its own (herdr gives a mod no way to draw another
// mod's view inside its own), in order, on the look's glass unless it says
// "box": false (a mod that draws its own). A missing file or key is BAR and no
// mods. A glisk widget ({ "glisk": ..., "width" }, gliskentry.js) goes in either
// list: in "bar" it is drawn among the bar's own. tools/bar-test.mjs reads this
// file without a window.
import { gliskEntry } from "./gliskentry.js";

export const BAR = ["sidebar", "spaces", "notices", "space", "cpu", "gpu", "ram", "disk", "clock"];
export const WIDTH = 160;

// { bar, widgets: [{ mod, props, width, box }], problems: [text], broken } of the
// file's text. A glisk widget in `bar` is { glisk: props, width }. broken: nothing
// could be read from it (the caller keeps what it had). `dir`: the file's folder.
export function parseBar(text, dir = "") {
  const out = { bar: BAR, widgets: [], problems: [] };
  if (!text || !text.trim()) return out;
  let data = null;
  try { data = JSON.parse(text); } catch (_) { /* below */ }
  if (!data || typeof data !== "object" || Array.isArray(data)) return { ...out, broken: true, problems: ["not valid JSON"] };
  const say = (what) => { if (!out.problems.includes(what)) out.problems.push(what); };
  const wide = (w) => (Number.isFinite(w.width) && w.width > 0 ? w.width : WIDTH);
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  // The props of a glisk entry; null for one that isn't right, said.
  const widget = (w) => {
    const { props, problem } = gliskEntry(w, dir);
    if (problem) say(problem);
    return props ?? null;
  };
  if (Array.isArray(data.bar)) {
    out.bar = [];
    for (const name of data.bar) {
      if (name?.glisk !== undefined) {
        const glisk = widget(name);
        if (glisk && !out.bar.some((n) => same(n.glisk, glisk))) out.bar.push({ glisk, width: wide(name) });
      } else if (!BAR.includes(name)) say(`no widget named ${JSON.stringify(name)}`);
      else if (!out.bar.includes(name)) out.bar.push(name);
    }
  } else if (data.bar !== undefined) say('"bar" is not a list');
  if (Array.isArray(data.widgets)) {
    for (const entry of data.widgets) {
      const w = typeof entry === "string" ? { mod: entry } : entry;
      if (w?.glisk !== undefined) {
        const props = widget(w);
        if (props && !out.widgets.some((x) => same(x.props, { ...props, bar: true }))) out.widgets.push({ mod: "orbit-glisk", props: { ...props, bar: true }, width: wide(w), box: w.box !== false });
        continue;
      }
      if (typeof w?.mod !== "string" || !/^[\w-]+$/.test(w.mod)) { say(`a widget needs "mod": a mod's name`); continue; }
      if (out.widgets.some((x) => x.mod === w.mod)) continue;
      out.widgets.push({ mod: w.mod, width: wide(w), box: w.box !== false });
    }
  } else if (data.widgets !== undefined) say('"widgets" is not a list');
  return out;
}
