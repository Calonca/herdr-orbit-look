import { theme } from "herdr";

export const LINE = 2;

export const GENERATED = { image: "mods/orbit/backgrounds/space.png", blur: "mods/orbit/backgrounds/space-blur.png", width: 2560, height: 1600 };

export const PANEL_DRAG_MIN = 24;

export function glass(t = theme()) {
  return t.surface.slice(0, 7) + "9e";
}

export function find(node, id) {
  if (node?.id === id) return node;
  for (const child of node?.children ?? []) {
    const found = find(child, id);
    if (found) return found;
  }
  return null;
}
