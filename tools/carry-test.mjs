import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { asOptions, mergeOptions, OLD_SETTING_KEYS } from "../mods/orbit/carry.js";

const layout = JSON.parse(readFileSync(new URL("../layouts/orbit.json", import.meta.url), "utf8"));
const declared = layout.options;
const valid = (key, value) => {
  const o = declared[key];
  assert.ok(o, `asOptions writes ${key}, which layouts/orbit.json doesn't declare`);
  if (o.kind === "switch") return typeof value === "boolean";
  return o.choices.some((c) => c.value === value);
};

const offered = {
  density: ["compact", "default", "comfortable"],
  rounding: [null, 0, 4, 8, 12],
  gap: [null, 0, 4, 8, 12, 16],
  opacity: [0, 0.5, 1],
  tabs: ["bottom", "top"],
  notify: ["all", "errors"],
  updates: [true, false],
};
assert.deepEqual(Object.keys(offered).sort(), [...OLD_SETTING_KEYS].sort());
const expect = {
  density: (v) => ({ density: v }),
  rounding: (v) => (v === null ? {} : { corners: String(v) }),
  gap: (v) => (v === null ? {} : { gap: v === 0 ? "none" : String(v) }),
  opacity: (v) => ({ terminal: { 0: "clear", 0.5: "tinted", 1: "solid" }[v] }),
  tabs: (v) => ({ tabs: v }),
  notify: (v) => ({ notifications: v }),
  updates: (v) => ({ update_notices: v }),
};
for (const [key, values] of Object.entries(offered)) {
  for (const v of values) {
    const got = asOptions({ [key]: v });
    assert.deepEqual(got, expect[key](v), `${key}: ${JSON.stringify(v)}`);
    for (const [k, value] of Object.entries(got)) assert.ok(valid(k, value), `${k}: ${JSON.stringify(value)} isn't a declared value`);
  }
}

assert.equal(declared.corners.default, "auto");
assert.equal(declared.gap.default, "auto");

const OLD_DEFAULTS = { density: "default", rounding: null, gap: null, tabs: "bottom", background: null, notify: "all", updates: true, opacity: 0, views: null };
for (const [k, v] of Object.entries(asOptions(OLD_DEFAULTS))) assert.equal(declared[k].default, v, `${k}: the old default isn't the option's`);

assert.deepEqual(asOptions({ background: "backgrounds/x.png", views: [] }), {});
assert.deepEqual(asOptions({ density: "huge", rounding: 6, gap: "x", tabs: "left", notify: "none", updates: "yes" }), {});

const text = JSON.stringify({ zoom: 1.399999976158142, sounds: { enabled: true }, layouts: { orbit: { density: "comfortable" }, main: { x: true } } }, null, 2);
const merged = JSON.parse(mergeOptions(text, "orbit", { density: "compact", tabs: "top" }, true));
assert.deepEqual(merged, { zoom: 1.399999976158142, sounds: { enabled: true }, layouts: { orbit: { density: "comfortable", tabs: "top" }, main: { x: true } } });
assert.equal(JSON.parse(mergeOptions(text, "orbit", { density: "compact" })).layouts.orbit.density, "compact");
assert.equal(mergeOptions(text, "orbit", { density: "comfortable" }), null);
assert.equal(mergeOptions(text, "orbit", { density: "compact" }, true), null);
assert.deepEqual(JSON.parse(mergeOptions(null, "orbit", { gap: "none" })), { layouts: { orbit: { gap: "none" } } });

console.log("carry: ok");
