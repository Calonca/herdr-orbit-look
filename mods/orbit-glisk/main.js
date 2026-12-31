import { View, div } from "gpui-kit";
import { exec, nextCommand, props, setShared, shared } from "herdr";
import { look, glass } from "./look.js";
import { backdrop, orbitRadius } from "./glass.js";
import { GliskWidget } from "./glisk.js";
import { LIVE, drawingOf, iconKey } from "./iconkey.js";

// A glisk widget in a tab, the side panel or a box of the bottom bar. Props, as
// gliskentry.js makes them from a settings file's entry: widget, data, params,
// every; in the bar also bar: true and box, its block's id when it has the
// glass box behind it (layout.js shape()).
export default class OrbitGlisk extends View {
  init(p, cx) {
    const mine = props() ?? p ?? {};
    this.bar = mine.bar === true;
    if (mine.widget) this.widget = new GliskWidget(cx, "orbit-glisk", mine, this.bar);
    if (this.bar || !this.widget) return;
    this.widget.onRead = (view) => this.icon(cx, view, iconKey(mine.widget, mine.params));
    // The orbit mod asks the view just shown to take the keys.
    cx.spawn(async (cx) => {
      for (;;) {
        if (await nextCommand() === "focus") { this.widget.takeKeys(); cx.notify(); }
        await cx.sleep(0);
      }
    });
  }

  // The tab's icon as the widget draws it for the data just read, for the orbit
  // mod (its icons.js), which draws it without data until then; false when it
  // can't be drawn for that data.
  icon(cx, view, key) {
    if (this.plain || view.data === this.iconData) return;
    this.iconData = view.data;
    const o = view.opts;
    const data = view.fromSource() ? (view.haveData ? view.dataFile() : null) : o.data;
    const args = ["icon", o.widget, ...(data ? [typeof data === "string" ? data : JSON.stringify(data)] : []), ...view.params()];
    cx.spawn(async () => {
      let r = null;
      try { r = await exec(o.glisk, args); } catch (_) { return; }
      if (view.data !== this.iconData) return;
      const drawing = r.code === 0 ? drawingOf(r.stdout) : false;
      if (drawing === null) { this.plain = true; return; }
      const live = shared(LIVE) ?? {};
      if (JSON.stringify(live[key]) !== JSON.stringify(drawing)) setShared(LIVE, { ...live, [key]: drawing });
    });
  }

  render() {
    const box = div().size_full().min_w(0).overflow_hidden();
    if (!this.widget) return box;
    if (this.bar) {
      const at = shared("orbit.places")?.[props()?.box];
      return box.relative().when(Boolean(at), (el) => el.child(backdrop({ x: at.x, y: at.y, w: at.width, h: at.height, radius: orbitRadius(look()), corners: "tl tr bl br", fill: glass() })))
        .child(div().size_full().px(12).child(this.widget.el()));
    }
    return this.widget.child ? box.child(this.widget.child) : box.child(div().w_full().h(44).px(14).child(this.widget.el()));
  }
}
