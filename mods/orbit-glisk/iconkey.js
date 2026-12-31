// A widget with its parameters, as a short key: orbit-glisk leaves a shown
// widget's icon under it (shared "orbit.icons.live"), the orbit mod looks it
// up. This file is the same in both. No imports: the tools' tests read it.
export const LIVE = "orbit.icons.live";

export function iconKey(widget, params) {
  let h = 0x811c9dc5, g = 5381;
  for (const ch of JSON.stringify([widget, Object.entries(params ?? {}).sort(([a], [b]) => (a < b ? -1 : 1))])) {
    const c = ch.codePointAt(0);
    h = Math.imul(h ^ c, 0x01000193) >>> 0;
    g = (Math.imul(g, 33) + c) >>> 0;
  }
  return `${h.toString(36)}${g.toString(36)}`;
}

const SHAPES = new Set(["rect", "circle", "line", "path", "poly", "label"]);

// What `glisk icon` prints, as the tab rows draw it; null when it is none.
export function drawingOf(text) {
  let node = null;
  try { node = JSON.parse(text); } catch (_) { return null; }
  if (node?.k !== "canvas" || !(node.w > 0) || !Array.isArray(node.kids)) return null;
  const shapes = node.kids.filter((k) => SHAPES.has(k?.k)).map(({ id, css, ...k }) => ({ ...k, ...(css?.color ? { color: String(css.color) } : {}) }));
  return shapes.length ? { w: node.w, shapes } : null;
}
