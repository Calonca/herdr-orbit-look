import { View, div } from "gpui-kit";
import { nextCommand, props, shared } from "herdr";
import { look, glass } from "./look.js";
import { backdrop, orbitRadius } from "./glass.js";
import { GliskWidget } from "./glisk.js";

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
    // The orbit mod asks the view just shown to take the keys.
    cx.spawn(async (cx) => {
      for (;;) {
        if (await nextCommand() === "focus") { this.widget.takeKeys(); cx.notify(); }
        await cx.sleep(0);
      }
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
