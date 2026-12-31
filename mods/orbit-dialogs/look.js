import { agents, theme, shared, run } from "herdr";

export const GENERATED = { image: "mods/orbit/backgrounds/space.png", blur: "mods/orbit/backgrounds/space-blur.png", width: 2560, height: 1600 };

const START = { radius: 12, gap: 10, header: 38, status: 34, footer: 75, scale: 1 / 1.15, small: 4, top: false, background: GENERATED };

export function look() {
  return { ...START, ...(shared("orbit.look") ?? {}) };
}

export function spaceLook(space) {
  return shared("orbit.identity")?.[space?.id] ?? { color: theme().accent, glyph: 0 };
}

export function glyphPath(kind, filled) {
  return `mods/orbit-tabs/glyphs/${kind}${filled ? "-fill" : ""}.svg`;
}

export function statusColor(status) {
  const k = { blocked: "ansi1", working: "ansi3", done: "ansi2" }[status];
  return k ? theme()[k] : null;
}

/** A space's state for its icon: blocked, then working, then done, so it is green only once none
 *  of its agents works any more. Herdr's own order puts done before working. */
export function spaceStatus(space) {
  const status = space?.status;
  if (status !== "done") return status;
  return agents().some((a) => a.space === space.id && a.status === "working") ? "working" : status;
}

// Asks the orbit mod for a change: the command "orbit.<what> <args as JSON>"
// (a mod's command carries only its name). The orbit mod's main.js lists them.
export function ask(what, args = {}) {
  run(`orbit.${what} ${JSON.stringify(args)}`);
}
