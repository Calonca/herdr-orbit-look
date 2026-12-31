import { panes } from "herdr";

export function main(tab, ps = panes()) {
  const mine = ps.filter((p) => p.tab === tab.id);
  return mine.find((p) => p.program?.agent) ?? mine[0];
}

export function label(tab) {
  if (tab.named) return tab.name;
  return programLabel(main(tab)) ?? tab.name;
}

const PROMPT = /^[^\s@]+@[^\s:]+:/;
const SHELLS = new Set(["bash", "zsh", "fish", "sh", "dash", "nu", "toolbox", "distrobox", "podman", "toolbx"]);

export function programLabel(p) {
  if (!p) return null;
  if (p.mod) return p.title || p.mod;
  if (p.program?.shell || SHELLS.has(p.program?.name)) return "shell";
  if (p.program?.key && p.program.key !== "program") return p.program.key;
  const title = (p.title ?? "").trim();
  if (PROMPT.test(title)) return "shell";
  if (!title) return p.program?.name || "shell";
  return title;
}
