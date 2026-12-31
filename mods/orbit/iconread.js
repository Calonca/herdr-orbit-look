// What icons.js reads from a machine in one call, and its answer taken apart.
// No imports: the tools' tests read it.

// $1: Herdr's folder there ("": its usual one), $2: "doc" to read the core's
// layout too. Prints that document's answer, then each icon file.
export const READ = `
d=\${1:-\${HERDR_APP_HOME:-$HOME/.config/herdr-app}}/tab-icons
mkdir -p "$d" && cd "$d" || exit 1
if [ "$2" = doc ]; then
  hc=$(command -v hc) || hc=$HOME/.local/bin/hc
  printf '%s\\n' '{"jsonrpc":"2.0","id":1,"method":"doc.get","params":{"name":"herdr-app"}}' | "$hc" connect
fi
for f in *; do
  [ -f "$f" ] && printf '\\036%s\\037' "$f" && head -c 4096 "$f"
done
exit 0
`;

// $1: Herdr's folder there, the rest: files no tab has any more. One written in
// the last minute stays: its tab may be on its way.
export const CLEAN = `
d=\${1:-\${HERDR_APP_HOME:-$HOME/.config/herdr-app}}/tab-icons
shift
cd "$d" || exit 1
for f in "$@"; do find "./$f" -type f -mmin +1 -exec rm -f {} +; done
`;

// $1: a widget, or -e; $2: its data, or the drawing after -e, or ""; the rest
// as `glisk icon` takes it. 3: no glisk.
export const DRAW = `
prog=$(command -v glisk) || prog=$HOME/.local/bin/glisk
[ -x "$prog" ] || exit 3
w=$1 d=$2; shift 2
case $w in "~/"*) w=$HOME/\${w#??} ;; esac
case $d in "~/"*) d=$HOME/\${d#??} ;; esac
exec "$prog" icon "$w" \${d:+"$d"} "$@"
`;

const NAME = /^[A-Za-z0-9_-]+$/;

export function readFiles(stdout) {
  const [doc, ...files] = stdout.split("\x1e");
  const out = {};
  for (const f of files) {
    const at = f.indexOf("\x1f");
    if (at > 0 && NAME.test(f.slice(0, at))) out[f.slice(0, at)] = f.slice(at + 1).trim();
  }
  return { doc: doc.trim(), files: out };
}

// The document's tabs by id: each one's blocks ({ pane, terminal, mod, props })
// in order. null when the document could not be read.
export function readTabs(doc) {
  let spaces = null;
  for (const line of doc.split("\n")) {
    try { spaces = JSON.parse(line)?.result?.value?.spaces ?? spaces; } catch (_) { continue; }
  }
  if (!Array.isArray(spaces)) return null;
  const tabs = {};
  const walk = (node, into) => {
    if (node?.content) into.push({ pane: node.id, terminal: node.content.terminal ?? null, mod: node.content.mod ?? null, props: node.content.props ?? null });
    for (const c of node?.children ?? []) walk(c, into);
  };
  for (const s of spaces) for (const t of s?.tabs ?? []) if (t?.id) walk(t.root, tabs[t.id] = []);
  return tabs;
}

// The files of tabs and terminals the document no longer has.
export function leftOver(files, tabs) {
  if (!tabs || !Object.keys(tabs).length) return [];
  const known = new Set(Object.keys(tabs));
  for (const blocks of Object.values(tabs)) for (const b of blocks) if (b.terminal) known.add(b.terminal);
  return Object.keys(files).filter((name) => !known.has(name));
}
