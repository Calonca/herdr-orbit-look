import { shared, run } from "herdr";

export const GENERATED = { image: "mods/orbit/backgrounds/space.png", blur: "mods/orbit/backgrounds/space-blur.png", width: 2560, height: 1600 };

const START = { radius: 12, gap: 10, header: 38, status: 34, footer: 75, scale: 1 / 1.15, small: 4, top: false, background: GENERATED };

export function look() {
  return { ...START, ...(shared("orbit.look") ?? {}) };
}

export function find(node, id) {
  if (node?.id === id) return node;
  for (const child of node?.children ?? []) {
    const found = find(child, id);
    if (found) return found;
  }
  return null;
}

// Asks the orbit mod for a change: the command "orbit.<what> <args as JSON>"
// (a mod's command carries only its name). The orbit mod's main.js lists them.
export function ask(what, args = {}) {
  run(`orbit.${what} ${JSON.stringify(args)}`);
}
