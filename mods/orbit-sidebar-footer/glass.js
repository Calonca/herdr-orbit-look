// herdr-app has no backdrop blur, so a mod draws, as its bottom layer, the
// background's blurred copy (scripts/blur.py makes it) placed as the window's
// background is, so it lines up with the sharp picture around the block, then
// the glass fill. This file is the same in every orbit mod that uses it.
//
// Units: herdr-app multiplies the lengths a mod writes by its zoom, but reports
// sizes and positions unzoomed, so everything here is in window pixels and is
// divided by the zoom when written.
//
// gpui clips to rectangles only, and a clipped picture costs the GPU as much
// as the whole one: so the picture is drawn once per surface, in the surface's
// rectangle, and only the glass fill over it is rounded. In a rounded corner
// the blurred picture then reaches a few pixels past the glass, where the
// sharp one would be; a copy per pixel row followed the curve exactly, and
// made every frame of the window four times as dear (tools/switch-speed).

import { div, image } from "gpui-kit";
import { settings } from "herdr";
import { look } from "./look.js";

export function zoom() {
  return settings()?.zoom || 1;
}

export function viewport() {
  const size = globalThis.window?.viewport_size?.();
  return size?.width ? size : null;
}

export function cover(picture, view) {
  const scale = Math.max(view.width / picture.width, view.height / picture.height);
  const width = picture.width * scale, height = picture.height * scale;
  return { x: (view.width - width) / 2, y: (view.height - height) / 2, width, height };
}

export function backdrop({ x, y, w, h, radius = 0, corners = "", fill }) {
  const z = zoom();
  const px = (v) => v / z;
  const base = div().absolute().left(0).top(0).w(px(w)).h(px(h));
  const rr = (el, r) => el.when(corners.includes("tl"), (e) => e.rounded_tl(px(r))).when(corners.includes("tr"), (e) => e.rounded_tr(px(r)))
    .when(corners.includes("bl"), (e) => e.rounded_bl(px(r))).when(corners.includes("br"), (e) => e.rounded_br(px(r)));
  const picture = look().background;
  const view = viewport();
  if (!picture?.blur || !view || !(w > 0) || !(h > 0) || !Number.isFinite(x) || !Number.isFinite(y)) {
    return rr(base.bg(fill), radius);
  }
  const at = cover(picture, view);
  const r = Math.min(radius, w / 2, h / 2);
  return base.overflow_hidden()
    .child(image(picture.blur).absolute().left(px(at.x - x)).top(px(at.y - y)).w(px(at.width)).h(px(at.height)))
    .child(rr(div().absolute().left(0).top(0).size_full().bg(fill), r));
}

export function orbitPlace(L, where, own) {
  const z = zoom(), view = viewport();
  if (!view || !own) return null;
  const gap = Math.round((L.gap || 0) * z), status = Math.round(L.status * z), keys = Math.round(Math.max(4, L.gap || 0) * z);
  if (where === "sidebar-top") return { x: gap, y: gap };
  if (where === "sidebar-bottom") return { x: gap, y: view.height - keys - status - gap - own.height };
  if (where === "status") return { x: gap, y: view.height - keys - own.height };
  return null;
}

export function orbitRadius(L) {
  return L.gap ? L.radius * zoom() : 0;
}
