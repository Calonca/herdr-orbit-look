// The bottom bar's settings file (mods/orbit/bar.js), without a window:
//   node tools/bar-test.mjs
import assert from "node:assert/strict";
import { parseBar, BAR, WIDTH } from "../mods/orbit/bar.js";

const none = { bar: BAR, widgets: [], problems: [] };
assert.deepEqual(parseBar(""), none, "no file: today's bar");
assert.deepEqual(parseBar(null), none);
assert.deepEqual(parseBar("{}"), none, "no keys: today's bar");

// The format before "bar" existed: the built-in widgets as they were, the mod after them.
assert.deepEqual(parseBar('{ "widgets": [{ "mod": "my-widget", "width": 188 }] }'),
  { bar: BAR, widgets: [{ mod: "my-widget", width: 188, box: true }], problems: [] });
assert.deepEqual(parseBar('{ "widgets": ["my-widget", { "mod": "other", "width": -3 }, { "mod": "my-widget" }] }').widgets,
  [{ mod: "my-widget", width: WIDTH, box: true }, { mod: "other", width: WIDTH, box: true }], "a name alone, a bad width, a mod listed twice");

assert.equal(parseBar('{ "widgets": [{ "mod": "own-glass", "box": false }] }').widgets[0].box, false);

// "bar": what is listed, in that order; nothing listed, nothing drawn.
assert.deepEqual(parseBar('{ "bar": ["clock", "space", "spaces"] }').bar, ["clock", "space", "spaces"]);
assert.deepEqual(parseBar('{ "bar": [] }').bar, []);
assert.deepEqual(parseBar('{ "bar": ["clock", "clock"] }').bar, ["clock"]);

// What is wrong is said, and the rest still read.
const typo = parseBar('{ "bar": ["sidebar", "clok", "clock"], "widgets": [{ "width": 10 }, { "mod": "../x" }, { "mod": "ok" }] }');
assert.deepEqual(typo.bar, ["sidebar", "clock"]);
assert.deepEqual(typo.widgets, [{ mod: "ok", width: WIDTH, box: true }]);
assert.deepEqual(typo.problems, ['no widget named "clok"', 'a widget needs "mod": a mod\'s name']);
assert.deepEqual(parseBar('{ "bar": "clock", "widgets": {} }').problems, ['"bar" is not a list', '"widgets" is not a list']);
assert.deepEqual(parseBar('{ "bar": "clock" }').bar, BAR);

// Nothing readable: broken, so the caller keeps what it had.
for (const text of ['{ "bar": [', "[]", "7", "null"]) {
  const got = parseBar(text);
  assert.equal(got.broken, true, text);
  assert.deepEqual(got.problems, ["not valid JSON"]);
  assert.deepEqual(got.bar, BAR);
}

// Glisk widgets, in either list; a relative path is from the file's folder.
const g = parseBar(JSON.stringify({
  bar: ["sidebar", { glisk: "jobs.glisk", data: "~/jobs.json", width: 90, every: 5 }, { glisk: "jobs.glisk", data: "~/jobs.json", every: 5 }, "clock"],
  widgets: [{ glisk: "@trend", data: { points: [1] }, params: { dir: "$folder" } }] }), "/home/x");
assert.deepEqual(g, { problems: [],
  bar: ["sidebar", { glisk: { widget: "/home/x/jobs.glisk", data: "~/jobs.json", every: 5 }, width: 90 }, "clock"],
  widgets: [{ mod: "orbit-glisk", props: { widget: "@trend", data: { points: [1] }, params: { dir: "$folder" }, bar: true }, width: WIDTH, box: true }] });
const bad = parseBar(JSON.stringify({ bar: [{ glisk: "jobs" }, { glisk: "@a", every: 0 }, { glisk: "@a", data: 7 }, { glisk: "@a", params: [] }, "clock"] }));
assert.deepEqual(bad.bar, ["clock"]);
assert.equal(bad.problems.length, 4);
console.log("bar: ok");
