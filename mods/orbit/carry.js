export function mergeOptions(text, layout, values, keepChosen = false) {
  const s = text ? JSON.parse(text) : {};
  const mine = s.layouts?.[layout] ?? {};
  const add = Object.fromEntries(Object.entries(values).filter(([k, v]) => !(keepChosen && k in mine) && mine[k] !== v));
  if (!Object.keys(add).length) return null;
  s.layouts = { ...(s.layouts ?? {}), [layout]: { ...mine, ...add } };
  return JSON.stringify(s, null, 2) + "\n";
}

export const OLD_SETTING_KEYS = ["density", "rounding", "gap", "tabs", "notify", "updates", "opacity"];

export function asOptions(old) {
  const o = {};
  if (["compact", "default", "comfortable"].includes(old.density)) o.density = old.density;
  if ([0, 4, 8, 12].includes(old.rounding)) o.corners = String(old.rounding);
  if (old.gap === 0) o.gap = "none";
  else if ([4, 8, 12, 16].includes(old.gap)) o.gap = String(old.gap);
  if (typeof old.opacity === "number") o.terminal = old.opacity >= 0.75 ? "solid" : old.opacity >= 0.25 ? "tinted" : "clear";
  if (old.tabs === "top" || old.tabs === "bottom") o.tabs = old.tabs;
  if (old.notify === "all" || old.notify === "errors") o.notifications = old.notify;
  if (typeof old.updates === "boolean") o.update_notices = old.updates;
  return o;
}
