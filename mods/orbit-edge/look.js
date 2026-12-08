import { theme, shared, spaces } from "herdr";

export const LINE = 2;

export const GENERATED = { image: "mods/orbit/backgrounds/space.png", blur: "mods/orbit/backgrounds/space-blur.png", width: 2560, height: 1600 };

const START = { radius: 12, gap: 10, header: 38, status: 34, footer: 75, scale: 1 / 1.15, small: 4, top: false, background: GENERATED };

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
