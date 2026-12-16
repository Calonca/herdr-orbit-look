// A glisk widget as the person writes it in a settings file (orbit-bar.json,
// orbit-windows.json):
//   { "glisk": "~/widgets/jobs.glisk" | "@name", "data": "jobs.json" | {...},
//     "params": { "dir": "..." }, "every": 30 }
// This file is the same in every orbit mod that reads one. No imports: the
// tools' tests read it without a window.

// { props } for the orbit-glisk mod (and glisk.js), or { problem: text }.
// `dir`: the folder a relative path starts from.
export function gliskEntry(entry, dir) {
  const { glisk, data, params, every } = entry ?? {};
  const path = (p) => (/^(\/|~\/|\$folder\b)/.test(p) ? p : `${dir}/${p}`);
  const name = typeof glisk === "string" ? glisk.trim() : "";
  if (!/^@[\w-]+$/.test(name) && !/[^/]\.glisk$/.test(name)) return { problem: `"glisk" is a .glisk file or an @name, not ${JSON.stringify(glisk)}` };
  if (data != null && typeof data !== "object" && !(typeof data === "string" && data.trim())) return { problem: `${name}: "data" is a .json file or an object` };
  if (params != null && (typeof params !== "object" || Array.isArray(params))) return { problem: `${name}: "params" is an object` };
  if (every != null && !(Number.isFinite(every) && every >= 1)) return { problem: `${name}: "every" is a number of seconds, 1 or more` };
  return { props: { widget: name.startsWith("@") ? name : path(name),
    ...(data != null ? { data: typeof data === "string" ? path(data.trim()) : data } : {}),
    ...(params ? { params } : {}), ...(every ? { every } : {}) } };
}
