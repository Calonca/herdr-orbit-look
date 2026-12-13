// Reordering spaces in the list, as orbit-tabs drags a tab (its drag.js): a
// press on a row and a move of START px pick it up. While it lasts, shared
// "orbit.spaces.drag" says which space and where it would land; its row (and a
// repo's worktrees) is drawn at GHOST. A see-through window over everything
// (DragLayer) draws the copy that follows the pointer and the bar where it
// would land: a mod hears no pointer outside its own elements. The bar is only
// ever where the move is allowed (slots). Escape, a press, or the pointer
// leaving the window ends it with nothing moved; the release moves the space
// (space.move).

import { div } from "gpui-kit";
import { h_flex } from "gpui-base";
import { props, shared, setShared, openOverlay, closeOverlay, run, theme, spaces } from "herdr";
import { spaceSymbol } from "./look.js";
import { zoom, viewport } from "./glass.js";

export const DRAG = "orbit.spaces.drag";

export const START = 5;

export const GHOST = 0.3;

// A drag nothing ended (the layer failed, say) is none after this long.
const STALE = 120000;

export const pointer = () => globalThis.window?.mouse_position?.() ?? null;

export function dragging() {
  const d = shared(DRAG);
  return d && Date.now() - d.n < STALE ? d : null;
}

// A row's sizes, in the lengths a mod writes (`m`: LINE, SUB, GAP, DOT_X).
export function shape(g, nested, m) {
  const two = !nested && Boolean(g);
  return { two, h: nested ? m.LINE - 3 : two ? m.LINE + m.SUB - 2 : m.LINE, r: nested ? 12 : 14, dotX: nested ? m.DOT_X + m.GAP + 4 : m.DOT_X };
}

// What a row shows: its symbol, its name, and a repo's branch line. The row
// and the copy that follows the pointer both draw it.
export function face({ w, g, tree, kids }, t, m) {
  const on = w.active, nested = Boolean(tree);
  const { two, h, r, dotX } = shape(g, nested, m);
  return [
    div().absolute().left(dotX - r / 2).top((nested ? h : m.LINE) / 2 - r / 2).size(r)
      .child(spaceSymbol(w, r, on ? (t.idle ?? t.foreground) : t.muted, "sidebar")),
    h_flex().absolute().left(dotX + m.GAP).right(kids > 0 ? 28 : 8).top(0).h(nested ? h : m.LINE).items_center()
      .text_size(nested ? 15 : 16).text_color(on ? t.foreground : t.ansi7).when(on, (el) => el.font_bold())
      .child(div().min_w(0).truncate().child(w.name)),
    two ? h_flex().absolute().left(dotX + m.GAP).right(8).top(m.LINE - 3).h(m.SUB).items_center().gap(5)
      .text_size(14).text_color(on ? t.foreground : t.muted.slice(0, 7) + "9e")
      .child(div().min_w(0).truncate().child(g.branch ?? "detached"))
      .when(g.ahead > 0, (el) => el.child(div().flex_none().text_color(t.ansi2).child(`↑${g.ahead}`)))
      .when(g.behind > 0, (el) => el.child(div().flex_none().text_color(t.ansi1).child(`↓${g.behind}`))) : null,
  ].filter(Boolean);
}

// Where the dragged row would land with the pointer at `p` (window pixels):
// the slot nearest to it ({index, y}: space.move's index, the bar's middle),
// or null outside the list or at the row's own place.
export function landing(d, p) {
  if (p.x < d.x || p.x > d.x + d.w || p.y < d.top || p.y > d.bottom) return null;
  let best = null;
  for (const s of d.slots) if (!best || Math.abs(s.y - p.y) < Math.abs(best.y - p.y)) best = s;
  return best && !best.noop ? { index: best.index, y: best.y } : null;
}


// The places a row may land, from the rows in window pixels (Spaces.rects):
// {y, index, noop}. A space or repo goes between the groups of its machine
// (before a repo's row or after its last worktree), a worktree only among its
// own repo's worktrees, where its order is that of the spaces (space.move).
// `noop`: next to where it is now.
export function slots(rows, id, gap) {
  const me = rows.find((r) => r.id === id);
  if (!me) return [];
  const peers = rows.filter((r) => r.m === me.m && r.nested === me.nested && (!me.nested || r.repo === me.repo));
  const index = (t) => (t > me.i ? t - 1 : t) + 1;
  const out = peers.map((r, n) => ({ y: r.y - gap / 2, index: index(r.i), noop: r.id === id || peers[n - 1]?.id === id }));
  const last = peers[peers.length - 1];
  out.push({ y: (me.nested ? last.y + last.h : last.end) + gap / 2, index: index(last.i + 1), noop: last.id === id });
  return out.map((s) => ({ ...s, y: Math.round(s.y) }));
}
export class DragLayer {
  init(_props, cx) {
    this.d = shared(DRAG);
    if (!this.d) return this.end();
    this.at = this.d.at;
    this.keys = cx.focus_handle();
    this.keys.focus();
    cx.timer.every(50, (cx) => {
      // Outside the window no release is heard: the drag ends there.
      const p = pointer(), view = viewport();
      if (p && view && (p.x < 0 || p.y < 0 || p.x >= view.width || p.y >= view.height)) this.end();
      else if (p) this.follow(p, cx);
    });
  }

  follow(p, cx) {
    if (this.done || (this.at.x === p.x && this.at.y === p.y)) return;
    this.at = { x: p.x, y: p.y };
    const d = shared(DRAG);
    if (!d) return;
    const over = landing(d, this.at);
    if (JSON.stringify(over) !== JSON.stringify(d.over)) setShared(DRAG, { ...d, over });
    cx.notify();
  }

  end(drop = null) {
    if (this.done) return;
    this.done = true;
    const d = this.d;
    setShared(DRAG, null);
    if (d?.back) run("pane.focus", d.back);
    if (d && drop) run("space.move", { id: d.id, index: drop.index });
    if (props()?.overlay) closeOverlay(props().overlay);
  }

  async close() {
    if (!this.done) { this.done = true; setShared(DRAG, null); if (this.d?.back) run("pane.focus", this.d.back); }
  }

  render() {
    const d = this.d, view = viewport();
    const w = d && spaces().find((s) => s.id === d.id);
    if (!w || !view) return div();
    const t = theme(), z = zoom();
    const px = (v) => v / z;
    const over = shared(DRAG)?.over;
    return div().id("orbit-spaces-drag").w(px(view.width)).h(px(view.height)).relative().overflow_hidden().cursor_grabbing()
      .track_focus(this.keys)
      .on_key_down((e, cx) => { cx.stop_propagation(); if (e.key === "escape") this.end(); })
      .on_mouse_move((e, cx) => this.follow(e.position, cx))
      .on_mouse_down("left", (_e, cx) => { cx.stop_propagation(); this.end(); })
      .on_mouse_down("right", (_e, cx) => { cx.stop_propagation(); this.end(); })
      .on_mouse_up("left", (e) => this.end(landing(this.d, e.position)))
      .child(div().absolute().left(px(Math.round(this.at.x - d.grab.x))).top(px(Math.round(this.at.y - d.grab.y))).w(px(d.w)).h(px(d.h))
        .rounded(d.radius).bg((t.popover ?? t.surface).slice(0, 7) + "f2")
        .child(div().absolute().left(0).top(0).size_full().rounded(d.radius).border(1).border_color(d.color))
        .children(face({ w, ...d.face }, t, d.m)))
      .when(Boolean(over), (el) => el.child(div().absolute().left(px(d.x + 4 * z)).top(px(over.y - z)).w(px(d.w - 8 * z)).h(2).rounded(1).bg(d.color)));
  }
}
