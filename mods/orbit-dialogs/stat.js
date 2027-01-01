import { div } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { props, theme, closeOverlay, shared, setShared } from "herdr";
import { System, bytes, pct, level } from "./system.js";
import { pinButton } from "./pin.js";

export const TITLES = { cpu: "cpu", gpu: "graphics", ram: "memory", disk: "disk" };

const ROW = 22, CORE_COLUMNS = 3;

export class Stat {
  init(_props, cx) {
    this.sys = new System();
    this.sys.start(cx);
    this.handle = cx.focus_handle();
    if (props()?.overlay) this.handle.focus();
  }

  probe(key, b) {
    probeBox("orbit.probe.stat", "height", key, b);
  }

  render() {
    const t = theme();
    const p = props() ?? {};
    const s = this.sys;
    const bar = (v, w) => div().w(w).h(6).flex_none().rounded(3).bg(t.muted.slice(0, 7) + "40")
      .child(div().h_full().rounded(3).w(Math.max(1, Math.round((v ?? 0) * w))).bg(level(t, v ?? 0)));
    const row = (label, value, v = null) => h_flex().h(ROW).flex_none().gap(10).items_center().text_size(12.5)
      .child(div().w(80).flex_none().text_color(t.muted).child(label))
      .child(div().flex_1().min_w(0).truncate().text_color(t.foreground).child(value))
      .when(v !== null, (el) => el.child(bar(v, 90)));
    const body = [];
    if (p.stat === "cpu") {
      if (s.cpu !== null) body.push(row("total", pct(s.cpu), s.cpu));
      if (s.load) body.push(row("load", s.load.map((x) => x.toFixed(2)).join("  ")));
      if (s.cores.length) {
        body.push(div().h(18).flex_none().text_size(12.5).text_color(t.muted).child("cores"));
        const per = Math.ceil(s.cores.length / CORE_COLUMNS);
        const cols = [];
        for (let n = 0; n < s.cores.length; n += per) {
          cols.push(v_flex().gap(4).children(s.cores.slice(n, n + per).map((c, i) =>
            h_flex().id(`core-${n + i}`).h(18).gap(6).items_center().text_size(11).text_color(t.muted)
              .on_mouse_move((e) => this.probe(`core:${n + i}`, e?.bounds))
              .child(div().w(18).flex_none().child(String(n + i)))
              .child(bar(c, 44)))));
        }
        body.push(div().id("cores").flex_1().min_h(0).overflow_y_scrollbar()
          .child(h_flex().gap(14).items_start().children(cols)));
      }
    } else if (p.stat === "gpu" && s.gpu) {
      const { busy, own, shared: lent } = s.gpu;
      body.push(row("busy", pct(busy), busy));
      if (own) body.push(row("own memory", `${bytes(own.used)} of ${bytes(own.total)}`, own.used / own.total));
      if (lent) body.push(row("shared", `${bytes(lent.used)} of ${bytes(lent.total)}`, lent.used / lent.total));
    } else if (p.stat === "gpu" && s.cards) {
      body.push(div().text_size(12.5).text_color(t.muted).child("no card to read on this computer"));
    } else if (p.stat === "ram" && s.mem) {
      const m = s.mem;
      body.push(row("used", `${bytes(m.used)} of ${bytes(m.total)}`, m.used / m.total));
      body.push(row("available", bytes(m.available)));
      if (m.swapTotal > 0) body.push(row("swap", `${bytes(m.swapUsed)} of ${bytes(m.swapTotal)}`, m.swapUsed / m.swapTotal));
    } else if (p.stat === "disk" && s.disk) {
      const d = s.disk;
      body.push(row("filesystem", d.path));
      body.push(row("used", `${bytes(d.used)} of ${bytes(d.total)}`, s.full()));
      body.push(row("free", bytes(d.free)));
      body.push(row("full", s.full() === null ? "" : pct(s.full())));
    }
    if (!body.length) body.push(div().text_size(12.5).text_color(t.muted).child("measuring…"));
    const popup = Boolean(p.overlay);
    return v_flex().id("orbit-stat").track_focus(this.handle).w_full()
      .when(popup && p.height, (el) => el.h(p.height)).when(!popup, (el) => el.size_full())
      .p(12).gap(8).when(popup, (el) => el.bg(t.popover)).text_color(t.foreground)
      .on_key_down((e, cx) => {
        if (e.key === "escape" && p.overlay) { closeOverlay(p.overlay); cx.stop_propagation(); }
      })
      .on_mouse_move((e) => this.probe("popup", e?.bounds))
      .child(h_flex().h(24).flex_none().items_center().gap(8)
        .child(div().flex_1().text_size(13.5).font_bold().child(TITLES[p.stat] ?? p.stat ?? ""))
        .children([pinButton(t)].filter(Boolean)))
      .children(body);
  }
}

// For the tests: where a part was drawn, kept under `name` while "orbit.probe"
// is on. Written again only when its place or its `edge` (width or height) changed.
function probeBox(name, edge, key, b) {
  if (!b || shared("orbit.probe") !== true) return;
  const all = shared(name) ?? {};
  const was = all[key];
  if (was && was.x === b.x && was.y === b.y && was[edge] === b[edge]) return;
  setShared(name, { ...all, [key]: { x: b.x, y: b.y, width: b.width, height: b.height } });
}
