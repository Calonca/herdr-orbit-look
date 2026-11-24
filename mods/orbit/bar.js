// The bottom bar's settings: orbit-bar.json in herdr-app's home, the person's
// own file (never installed, never overwritten):
//   { "bar": ["sidebar", "spaces", "notices", "space", "cpu", "ram", "disk", "clock"],
//     "widgets": [{ "mod": "my-widget", "width": 160 }] }
// "bar": orbit-status' own widgets, in the order drawn; "space" is the stretch
// that pushes what follows to the right. "widgets": mods shown after the bar's
// box, each in a block of its own (herdr gives a mod no way to draw another
// mod's view inside its own), in order, on the look's glass unless it says
// "box": false (a mod that draws its own). A missing file or key is BAR and no
// mods. No imports: tools/bar-test.mjs reads this file without a window.
export const BAR = ["sidebar", "spaces", "notices", "space", "cpu", "ram", "disk", "clock"];
export const WIDTH = 160;

// { bar, widgets: [{ mod, width, box }], problems: [text], broken } of the file's
// text. broken: nothing could be read from it (the caller keeps what it had).
export function parseBar(text) {
  const out = { bar: BAR, widgets: [], problems: [] };
  if (!text || !text.trim()) return out;
  let data = null;
  try { data = JSON.parse(text); } catch (_) { /* below */ }
  if (!data || typeof data !== "object" || Array.isArray(data)) return { ...out, broken: true, problems: ["not valid JSON"] };
  const say = (what) => { if (!out.problems.includes(what)) out.problems.push(what); };
  if (Array.isArray(data.bar)) {
    out.bar = [];
    for (const name of data.bar) {
      if (!BAR.includes(name)) say(`no widget named ${JSON.stringify(name)}`);
      else if (!out.bar.includes(name)) out.bar.push(name);
    }
  } else if (data.bar !== undefined) say('"bar" is not a list');
  if (Array.isArray(data.widgets)) {
    for (const entry of data.widgets) {
      const w = typeof entry === "string" ? { mod: entry } : entry;
      if (typeof w?.mod !== "string" || !/^[\w-]+$/.test(w.mod)) { say(`a widget needs "mod": a mod's name`); continue; }
      if (out.widgets.some((x) => x.mod === w.mod)) continue;
      out.widgets.push({ mod: w.mod, width: Number.isFinite(w.width) && w.width > 0 ? w.width : WIDTH, box: w.box !== false });
    }
  } else if (data.widgets !== undefined) say('"widgets" is not a list');
  return out;
}
