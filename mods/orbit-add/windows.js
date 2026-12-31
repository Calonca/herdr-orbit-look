import { appHome, readTextFile } from "herdr";
import { gliskEntry } from "./gliskentry.js";

export const WINDOWS_FILE = "orbit-windows.json";
export const windowsPath = () => `${appHome()}/${WINDOWS_FILE}`;

export async function readWindows() {
  let text = null;
  try { text = await readTextFile(windowsPath()); } catch (e) { return { windows: [], error: `can't read ${WINDOWS_FILE}: ${e?.message ?? e}` }; }
  if (text === null || !text.trim()) return { windows: [], error: null };
  let doc;
  try { doc = JSON.parse(text); } catch (e) { return { windows: [], error: `${WINDOWS_FILE} isn't valid JSON: ${e?.message ?? e}` }; }
  const list = Array.isArray(doc) ? doc : Array.isArray(doc?.windows) ? doc.windows : null;
  if (!list) return { windows: [], error: `${WINDOWS_FILE}: no "windows" list` };
  const bad = [], wrong = [];
  const windows = [];
  list.forEach((w, i) => {
    const titled = typeof w?.title === "string" && w.title.trim();
    if (titled && w.glisk !== undefined) {
      const { props, problem } = gliskEntry(w, appHome());
      if (problem) wrong.push(`${w.title}: ${problem}`);
      else windows.push({ title: w.title, about: w.about ?? "a glisk widget", icon: w.icon, mod: "orbit-glisk", props });
    } else if (titled && (typeof w.mod === "string" && w.mod.trim() || typeof w.command === "string" && w.command.trim())) windows.push(w);
    else bad.push(i + 1);
  });
  if (bad.length) wrong.push(`entr${bad.length > 1 ? "ies" : "y"} ${bad.join(", ")} skipped (each needs "title" and "mod", "glisk" or "command")`);
  return { windows, error: wrong.length ? `${WINDOWS_FILE}: ${wrong.join("; ")}` : null };
}

export function fill(value, vars) {
  if (typeof value === "string") return value.replace(/\$folder\b/g, vars.folder ?? "");
  if (Array.isArray(value)) return value.map((v) => fill(v, vars));
  if (value && typeof value === "object") return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, fill(v, vars)]));
  return value;
}

export function configurePrompt() {
  const home = appHome();
  return [
    `Add windows to the "new window" picker of my herdr-app (the orbit layout).`,
    ``,
    `The picker lists the entries of ${windowsPath()} (JSON). Keep what's there and add to "windows", for example:`,
    ``,
    `{ "windows": [`,
    `  { "title": "Notes", "about": "this project's notes", "mod": "my-notes", "props": { "folder": "$folder" } }`,
    `] }`,
    ``,
    `Each entry has "title"; optionally "about" (a short line) and "icon" (an .svg path under ${home},`,
    `a glisk drawing: \`circle 8 8 6 color="good"\`, or one or two letters; its tab shows it too);`,
    `then either "mod" (a mod's folder name) with optional "props", opened in the pane the picker is in,`,
    `or "glisk" (a .glisk file's path, or @name for a widget of the glisk library: \`glisk list\` shows them) with`,
    `optional "data" (a .json file's path, or an object), "params" and "every" (seconds between reads of the data),`,
    `or "command" (a herdr-app command; \`herdr-app commands\` lists them) with optional "args".`,
    `"$folder" in props or args becomes the folder of that pane.`,
    ``,
    `The installed mods are the folders in ${home}/mods/ (the name is the folder). To learn the props a mod`,
    `takes, read its README or main.js (what it reads from props()).`,
    ``,
    `Save the file; the picker's list updates the next time it shows.`,
  ].join("\n");
}
