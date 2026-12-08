import { theme, shared, setShared, run, spaces } from "herdr";

export const LINE = 2;

export const GENERATED = { image: "mods/orbit/backgrounds/space.png", blur: "mods/orbit/backgrounds/space-blur.png", width: 2560, height: 1600 };

const START = { radius: 12, gap: 10, header: 38, status: 34, footer: 75, scale: 1 / 1.15, small: 4, top: false, background: GENERATED };

export const PANEL_MIN = 280;

export function look() {
  return { ...START, ...(shared("orbit.look") ?? {}) };
}

export function glass(t = theme()) {
  return t.surface.slice(0, 7) + "9e";
}

export function keysIn() {
  const st = shared("orbit.sides");
  let f = st?.focus;
  const space = spaces().find((s) => s.active);
  if (st?.keysSpace && space && st.keysSpace !== space.id) f = st.keysBy?.[space.id];
  return f === "right" || f === "panel" ? f : "left";
}

export function spaceLook(space) {
  return shared("orbit.identity")?.[space?.id] ?? { color: theme().accent, glyph: 0 };
}

export function statusColor(status) {
  const k = { blocked: "ansi1", working: "ansi3", done: "ansi2" }[status];
  return k ? theme()[k] : null;
}

export function probeColor(where, color) {
  if (shared("orbit.probe") !== true) return;
  const all = shared("orbit.probe.colors") ?? {};
  if (all[where] !== color) setShared("orbit.probe.colors", { ...all, [where]: color });
}

export function find(node, id) {
  if (node?.id === id) return node;
  for (const child of node?.children ?? []) {
    const found = find(child, id);
    if (found) return found;
  }
  return null;
}

// Asks the orbit mod for a change: the command "orbit.<what> <args as JSON>"
// (a mod's command carries only its name). The orbit mod's main.js lists them.
export function ask(what, args = {}) {
  run(`orbit.${what} ${JSON.stringify(args)}`);
}
