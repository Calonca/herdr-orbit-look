// What the bar reads of graphics cards (mods/orbit-status/gpu.js), without a window:
//   node tools/gpu-test.mjs
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { gpuScript, readCards, choose } from "../mods/orbit-status/gpu.js";

const mods = new URL("../mods/", import.meta.url);
for (const f of ["gpu.js", "system.js"]) {
  assert.equal(readFileSync(new URL(`orbit-dialogs/${f}`, mods), "utf8"), readFileSync(new URL(`orbit-status/${f}`, mods), "utf8"), `${f}: two copies`);
}

const G = 1024 ** 3;
const top = mkdtempSync(join(tmpdir(), "orbit-gpu-"));
let made = 0;

function machine(files, smi) {
  const root = join(top, String(++made)), bin = join(root, "bin");
  mkdirSync(bin, { recursive: true });
  for (const [path, text] of Object.entries(files)) {
    mkdirSync(dirname(join(root, path)), { recursive: true });
    writeFileSync(join(root, path), `${text}\n`);
  }
  if (smi !== undefined) {
    writeFileSync(join(bin, "nvidia-smi"), `#!/bin/sh\necho "$@" >>"${root}/asked"\ncat <<'END'\n${smi}\nEND\n`);
    chmodSync(join(bin, "nvidia-smi"), 0o755);
  }
  const read = readCards(execFileSync("sh", ["-c", gpuScript(root)], { encoding: "utf8", env: { PATH: `${bin}:/usr/bin:/bin` } }));
  let asked = "";
  try { asked = readFileSync(join(root, "asked"), "utf8"); } catch (_) { asked = ""; }
  return { ...read, gpu: choose(read.found), asked };
}

function amd(n, { state = "active", control = "on", busy = 37, own = 8 * G } = {}) {
  const d = `sys/class/drm/card${n}/device`;
  return { [`${d}/power/runtime_status`]: state, [`${d}/power/control`]: control, [`${d}/gpu_busy_percent`]: busy,
    [`${d}/mem_info_vram_used`]: G, [`${d}/mem_info_vram_total`]: own, [`${d}/mem_info_gtt_used`]: 2 * G, [`${d}/mem_info_gtt_total`]: 16 * G };
}
const nvidia = (id, state, control = "auto") => ({
  [`sys/bus/pci/drivers/nvidia/${id}/power/runtime_status`]: state, [`sys/bus/pci/drivers/nvidia/${id}/power/control`]: control });

try {
  const one = machine(amd(1), "99, 1, 2");
  assert.deepEqual(one.gpu, { busy: 0.37, own: { used: G, total: 8 * G }, shared: { used: 2 * G, total: 16 * G }, sleeps: false });
  assert.equal(one.asked, "", "a card in sysfs: nvidia-smi is not started");

  const bare = machine({ "sys/class/drm/card0/device/gpu_busy_percent": 5 });
  assert.deepEqual(bare.gpu, { busy: 0.05, own: null, shared: null, sleeps: false }, "what the driver lacks is left out");
  assert.equal(machine({ ...amd(0), "sys/class/drm/card0/device/gpu_busy_percent": "" }).gpu, null, "no busy value: no card");

  const none = machine({ "sys/class/drm/card0/device/vendor": "0x8086" });
  assert.deepEqual([none.gpu, none.folders, none.nvidia], [null, [], false]);

  const two = machine({ ...amd(0, { own: G / 2 }), ...amd(1, { busy: 80, control: "auto" }) });
  assert.equal(two.gpu.busy, 0.8, "the one with the most memory");
  const slept = machine({ ...amd(0, { own: G / 2 }), ...amd(1, { busy: 80, control: "auto", state: "suspended" }) });
  assert.equal(slept.gpu.busy, 0.37, "the big one sleeps: the other");
  assert.deepEqual(slept.folders.map((c) => c.sleeps), [false, true], "the sleeping one is known for later");
  assert.equal(machine(amd(0, { state: "suspended" })).gpu, null);

  const smi = machine({}, "12, 1024, 16384");
  assert.deepEqual(smi.gpu, { busy: 0.12, own: { used: G, total: 16 * G }, shared: null, sleeps: false });
  assert.match(smi.asked, /^--query-gpu=/, "no driver folder: every card is asked");
  assert.equal(machine({}, "12, 1024, 8192\n90, 0, 24576").gpu.busy, 0.9);
  assert.equal(machine({}, "[N/A], 1024, 8192").gpu, null);
  const failed = machine({}, "NVIDIA-SMI has failed because it couldn't communicate with the NVIDIA driver, sorry, bye.");
  assert.deepEqual([failed.gpu, failed.nvidia], [null, true]);
  const dozing = machine(nvidia("0000:01:00.0", "suspended"), "0, 0, 8192");
  assert.deepEqual([dozing.gpu, dozing.asked, dozing.nvidia], [null, "", true], "a sleeping card is not asked");
  const half = machine({ ...nvidia("0000:01:00.0", "suspended"), ...nvidia("0000:02:00.0", "active") }, "0, 0, 8192");
  assert.match(half.asked, /^-i 0000:02:00\.0 --query-gpu/, "only the one that is awake");
  assert.equal(half.gpu.sleeps, true);

  for (const text of ["", null, "sh: 1: nonsense", "card", "nvidia"]) assert.equal(choose(readCards(text).found), null);
} finally {
  rmSync(top, { recursive: true });
}
console.log("gpu: ok");
