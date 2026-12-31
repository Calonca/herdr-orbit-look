import assert from "node:assert/strict";
import { drawingOf, iconKey } from "../mods/orbit/iconkey.js";
import { leftOver, readFiles, readTabs } from "../mods/orbit/iconread.js";

const canvas = { k: "canvas", w: 16, h: 16, kids: [{ k: "circle", id: "circle@2", x: 8, y: 8, r: 6, css: { color: "good" } }] };
assert.deepEqual(drawingOf(JSON.stringify(canvas)), { w: 16, shapes: [{ k: "circle", x: 8, y: 8, r: 6, color: "good" }] });
for (const broken of ["", "null", "{", "[]", "3", '{"k":"text"}', '{"k":"canvas","w":16}', '{"k":"canvas","w":0,"kids":[]}',
  '{"k":"canvas","w":16,"kids":[]}', '{"k":"canvas","w":16,"kids":[null,{"k":"picture"}]}']) assert.equal(drawingOf(broken), null, broken);

assert.equal(iconKey("@pr", { a: "1", b: "2" }), iconKey("@pr", { b: "2", a: "1" }));
assert.notEqual(iconKey("@pr", { a: "1" }), iconKey("@pr", { a: "2" }));

const doc = JSON.stringify({ jsonrpc: "2.0", id: 1, result: { version: 3, value: { spaces: [{ id: "s", tabs: [
  { id: "ta", root: { type: "row", children: [{ id: "pa", content: { terminal: "t1" } }, { type: "column", children: [{ id: "pb", content: { mod: "m", props: { icon: "R" } } }] }] } },
  { id: "tb" }] }] } } });
const read = readFiles(`${doc}\n\x1et1\x1fcircle 8 8 6\n\x1etgone\x1fR\n\x1e../x\x1fno\n`);
assert.deepEqual(read.files, { t1: "circle 8 8 6", tgone: "R" });
const tabs = readTabs(read.doc);
assert.deepEqual(tabs.ta.map((b) => [b.pane, b.terminal, b.mod, b.props?.icon]), [["pa", "t1", null, undefined], ["pb", null, "m", "R"]]);
assert.deepEqual(leftOver(read.files, tabs), ["tgone"]);
for (const broken of ["", "nonsense", '{"error":{}}', '{"result":{"value":null}}']) {
  assert.equal(readTabs(broken), null);
  assert.deepEqual(leftOver(read.files, readTabs(broken)), []);
}
console.log("icon-test: ok");
