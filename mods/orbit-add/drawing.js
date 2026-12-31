// A tab's own icon (shared "orbit.icons", made by the orbit mod): glisk's
// shapes painted in a square as wide as the other icons' place. Its paths are
// built once for each drawing and size. This file is the same in every orbit
// mod that uses it.
import { div, svg, PathBuilder } from "gpui-kit";
import { h_flex } from "gpui-base";
import { theme } from "herdr";

export const SIZE = 14;
const NAMES = { fg: "foreground", muted: "muted", accent: "accent", good: "ansi2", bad: "ansi1", warn: "ansi3", blue: "ansi4",
  purple: "ansi5", cyan: "ansi6", border: "border", track: "raised", selected: "selected" };

function colour(text, t) {
  const own = /^#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$/i.exec(text);
  if (own) return own[1].length === 3 ? "#" + [...own[1]].map((c) => c + c).join("") : text;
  const [name, share] = text.split(" ");
  if (name === "transparent") return "#00000000";
  const c = t[NAMES[name]] ?? t.foreground;
  return share ? c.slice(0, 7) + Math.round(Math.max(0, Math.min(100, parseFloat(share))) * 2.55).toString(16).padStart(2, "0") : c;
}

function path(k, s) {
  const p = (...xy) => xy.map((v) => v * s);
  const line = k.k === "line" || k.hollow === true;
  const b = line ? PathBuilder.stroke(Math.max(1, (k.stroke ?? 1.5) * (k.fixed ? 1 : s))) : PathBuilder.fill();
  const points = (list) => list.map(([x, y]) => p(x, y));
  if (k.k === "rect") {
    const [x, y, w, h] = p(k.x, k.y, k.w, k.h), r = Math.min((k.round ?? 0) * s, w / 2, h / 2);
    if (!(r > 0)) return b.add_polygon([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], true).build();
    return b.move_to(x + r, y).line_to(x + w - r, y).arc_to(r, r, 0, false, true, x + w, y + r).line_to(x + w, y + h - r)
      .arc_to(r, r, 0, false, true, x + w - r, y + h).line_to(x + r, y + h).arc_to(r, r, 0, false, true, x, y + h - r)
      .line_to(x, y + r).arc_to(r, r, 0, false, true, x + r, y).close().build();
  }
  if (k.k === "circle") {
    const [x, y, r] = p(k.x, k.y, k.r), c = r * Math.sqrt(3) / 2;
    return b.move_to(x + r, y).arc_to(r, r, 0, false, true, x - r / 2, y + c).arc_to(r, r, 0, false, true, x - r / 2, y - c)
      .arc_to(r, r, 0, false, true, x + r, y).close().build();
  }
  if (k.k === "line") {
    const at = points(k.points ?? [[k.x1, k.y1], [k.x2, k.y2]]);
    if (at.length < 2) return null;
    const to = b.add_polygon(at, false);
    if (!k.arrow) return to.build();
    const [[x1, y1], [x2, y2]] = at.slice(-2), a = Math.atan2(y2 - y1, x2 - x1), l = Math.max(4, (k.stroke ?? 1.5) * s * 3);
    return to.move_to(x2 + l * Math.cos(a + 2.6), y2 + l * Math.sin(a + 2.6)).line_to(x2, y2)
      .line_to(x2 + l * Math.cos(a - 2.6), y2 + l * Math.sin(a - 2.6)).build();
  }
  if (k.k === "poly") return k.points?.length > 1 ? b.add_polygon(points(k.points), true).build() : null;
  if (k.k !== "path" || !k.d?.length) return null;
  return k.d.reduce((b, [c, ...v]) => {
    const q = p(...v);
    if (c === "M") return b.move_to(q[0], q[1]);
    if (c === "L") return b.line_to(q[0], q[1]);
    if (c === "Q") return b.curve_to(q[2], q[3], q[0], q[1]);
    if (c === "C") return b.cubic_bezier_to(q[4], q[5], q[0], q[1], q[2], q[3]);
    return b.close();
  }, b).build();
}

const KEPT = 200;
const built = new Map();

function parts(drawing) {
  const key = JSON.stringify(drawing);
  let made = built.get(key);
  if (made === undefined) {
    if (built.size >= KEPT) built.clear();
    try {
      const s = SIZE / drawing.w;
      made = drawing.shapes.map((k) => ({ color: k.color ?? null,
        ...(k.k === "label" ? { text: String(k.text ?? ""), x: k.x * s, y: k.y * s, size: 12 * s, center: Boolean(k.center) } : { path: path(k, s) }) }))
        .filter((p) => p.path || p.text);
    } catch (_) {
      made = [];
    }
    built.set(key, made);
  }
  return made;
}

// Whether a shape of it has a colour of its own.
export function coloured(drawing) {
  return !drawing.svg && parts(drawing).some((p) => p.color);
}

// The icon as an element, or null when nothing of it can be drawn. `text`: the
// colour of the shapes with none of their own, as of the other icons there; `change`: what to make of each colour.
export function drawn(drawing, text, change = null) {
  if (drawing.svg) return svg(drawing.svg).size(SIZE).flex_none().text_color(change ? change(text) : text);
  const list = parts(drawing);
  if (!list.length) return null;
  const t = theme();
  return div().relative().size(SIZE).flex_none().overflow_hidden().children(list.map((p) => {
    const plain = p.color ? colour(p.color, t) : text;
    const c = change ? change(plain) : plain;
    if (p.path) return globalThis.window.paint_path(p.path, c).absolute().left(0).top(0).w(SIZE).h(SIZE);
    return h_flex().absolute().left(p.center ? p.x - 20 : p.x).w(40).when(p.center, (el) => el.justify_center()).top(p.y - p.size * 0.75)
      .whitespace_nowrap().text_size(p.size).font_weight(700).text_color(c).child(p.text);
  }));
}
