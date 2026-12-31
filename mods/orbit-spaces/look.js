import { div, svg } from "gpui-kit";
import { agents, theme, shared, setShared } from "herdr";

export const GENERATED = { image: "mods/orbit/backgrounds/space.png", blur: "mods/orbit/backgrounds/space-blur.png", width: 2560, height: 1600 };

const START = { radius: 12, gap: 10, header: 38, status: 34, footer: 75, scale: 1 / 1.15, small: 4, top: false, background: GENERATED };

export function look() {
  return { ...START, ...(shared("orbit.look") ?? {}) };
}

export function glass(t = theme()) {
  return t.surface.slice(0, 7) + "9e";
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

export function accentBand(color) {
  return color.slice(0, 7) + "29";
}

export function probeColor(where, color) {
  if (shared("orbit.probe") !== true) return;
  const all = shared("orbit.probe.colors") ?? {};
  if (all[where] !== color) setShared("orbit.probe.colors", { ...all, [where]: color });
}

export function spaceSymbol(space, r, outline, where = null) {
  const { glyph } = spaceLook(space);
  const fill = statusColor(spaceStatus(space));
  if (where && shared("orbit.probe") === true) {
    const key = `${where}:${space.id}`, all = shared("orbit.probe.symbols") ?? {};
    const now = { glyph, fill: fill ?? null };
    if (JSON.stringify(all[key]) !== JSON.stringify(now)) setShared("orbit.probe.symbols", { ...all, [key]: now });
  }
  return div().relative().size(r).flex_none()
    .when(Boolean(fill), (el) => el.child(svg(glyphPath(glyph, true)).absolute().top(0).left(0).size(r).text_color(fill)))
    .child(svg(glyphPath(glyph, false)).absolute().top(0).left(0).size(r).text_color(outline));
}
