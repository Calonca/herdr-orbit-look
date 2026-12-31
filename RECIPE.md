# Orbit

A dark, glassy workspace over a generated space picture. Each space gets a
colour and a symbol of its own, and the pane you're in is outlined in it, with
its tabs as the bottom of that outline. Two panes side by side, each with its
own tabs; a side panel of views; a sidebar of your spaces with their branches;
a status bar with cpu, gpu, ram, disk and what your agents are doing.

![Orbit](preview.png)

This file says how the look is built and what installing or changing it must
keep. The files next to it are the build, for herdr-app 0.1.20 or later: sizes,
colours and exact behaviour are in the code, and README.md says what a person
sees.

## The parts

- **Background**: `mods/orbit/backgrounds/space.png` behind the whole window,
  or a picture the person chose.
- **Glass**: the sidebar, the panes' tab rows and the status bar are the
  theme's surface at 62% over a blurred copy of the background, placed exactly
  where the sharp picture is. Terminals show the sharp picture.
- **Space identity**: one of six colours and one of 8 symbols per space. FNV-1a
  (32-bit) of a name as UTF-8 bytes; colour = hash % 6, symbol =
  (hash >>> 9) % 8. The name is the repository's (`mods/orbit/repokey.js`: the
  last part of `remote.origin.url`, else the main checkout's folder), so every
  worktree and every machine agree; a space outside a repo hashes its own
  name. The six colours are the theme's (the seven themes in `themes/` name
  theirs; any other theme: its ANSI 5, 6, 2, 3, 11, 1).
- **Sidebar**: machines, their spaces with branch and `↑N ↓N`, worktrees hung
  under their repo; at the foot "agents", "open folder" and "menu".
- **Two panes**, left and right, each in an outline: the one with the keys in
  the shown space's colour, the other in the border colour. The left shows the
  space's own Herdr tabs; the right, hidden until it holds something, shows
  terminals and views put there, per space.
- **The tab row** is the bottom of a pane's outline. The shown tab is a folder
  tab cut out of the line; nothing in the row moves when another tab is shown.
  Too many tabs: they narrow, then the row scrolls between two arrows' places,
  each arrow there only while tabs are hidden on its side.
  After the tabs: `+ >_` (a shell) and `+ ⠿` (the "what should this window
  show?" picker).
- **Side panel**, hidden at first: views (files, changes, agents), framed like
  a pane.
- **Status bar**: the sidebar toggle, the taskbar (a card per pinned, shown or
  active space; it scrolls like a tab row when too full), cpu, gpu, ram and disk (a bar per machine; a click opens the
  details), the clock.
- **Dialogs**: close, switcher, "make tab N", menus, the update card.

## Settings

They are the layout's options (root `options` in `layouts/orbit.json`), shown
in the orbit card of Herdr's Settings > Look (`ctrl-,`), in this order:
density, corners (auto, 0, 4, 8, 12), gap (auto, none, 4, 8, 12, 16), terminal
background (clear, tinted, solid), tab rows (bottom, top), notifications (all,
errors only), look update notices (a switch).

| density | corners | gap | tab row | status bar | terminal padding | sidebar foot |
|---|---|---|---|---|---|---|
| compact | 4 | 6 | 30 | 28 | `[2, 0]` | 67 |
| default | 12 | 10 | 38 | 34 | `[4, 0]` | 75 |
| comfortable | 16 | 14 | 46 | 40 | `[8, 0]` | 86 |

- Density, corners, gap and the terminal background are `set` patches Herdr
  applies. "auto" sets nothing, so the density's value stays; later options
  win, so a gap of none clears the sidebar's radius after corners set it.
- The tab rows' place is an order of blocks, which `set` can't change: the
  `orbit` mod writes it.
- The file holds the default density's sizes. The person's choices are in
  `settings.json` (`layouts.orbit`); the mods read them with `layoutOptions()`.
- The background picture is not an option (none holds a file): "Background
  picture…" in the sidebar menu opens Herdr's file picker, the picture is
  copied into `backgrounds/` in herdr-app's home, and "Generated background"
  puts the space picture back. Shared `"orbit.settings"` holds
  `{ background, views }`.
- Once, after the update that moved them, `migrateOldSettings` (with
  `carry.js`) writes the choices an older version kept in `"orbit.settings"`
  into `settings.json`, unless chosen there already, and closes the old
  settings tab.

## Built from

- **Layout** `layouts/orbit.json`: a root column of `body`, `status`
  (`orbit-status`) and `orbit` (the `orbit` mod, which draws nothing).
  `body` is a row of `sidebar` (`orbit-spaces`, Herdr's `agents`,
  `orbit-sidebar-footer`) and `work`, a row of three frames: `left-frame`,
  `right-frame`, `panel`.
- **A frame** is a column: `<x>-cap` (the outline's top line), `<x>-corners`,
  `<x>-mid` (a side block, the content, a side block) and `<x>-tabs`
  (`orbit-tabs`). The cap, corners and sides are `orbit-edge` blocks. The
  content is a stack: the left's holds `{ "tab": "active" }` and a picker;
  the right's and the panel's hold a picker and what the `orbit` mod writes
  (a terminal block `rt-<id>` or a mod block per view).
- **Mods** (all `place: "none"`):
  - `orbit`: the only writer of the layout file and of shared `"orbit.sides"`
    and `"orbit.settings"`. Other mods ask it with
    `run("orbit.<what> <args as JSON>")`. It writes the glass colour, the
    right pane's children, the panel's views and the tab rows' place; takes
    the keys' commands (`nextCommand`); keeps each space's split
    (`"orbit.splits"`) and identity (`"orbit.identity"`); shares the look
    (`"orbit.look"`, `"orbit.places"`); checks for updates. Its `actions.js`,
    `layout.js`, `split.js` and `identity.js` are only here.
  - `orbit-add`: the picker, in a pane, in the panel or as a dialog. It reads
    the person's own list, `orbit-windows.json` in herdr-app's home:
    `{ "windows": [ { "title", "about"?, "icon"?, "mod" + "props"? |
    "glisk" + "data"? + "params"? + "every"? | "command" + "args"? } ] }`.
  - `orbit-glisk`: a glisk widget in a tab or a box of the bar, drawn by the
    person's own `mods/glisk` (`glisk.js` copies its scripts into `.glisk/`
    and makes its view inside this one). `gliskentry.js` reads an entry.
  - Tab icons: `orbit`'s `icons.js` works them out (`iconread.js`: what it reads
    on each machine) into shared `"orbit.icons"`, by tab id; `orbit-tabs`'
    `drawing.js` paints them. `orbit-glisk` leaves a shown widget's icon, bound
    to its data, in `"orbit.icons.live"` under `iconkey.js`'s key.
  - `orbit-dialogs` (`props.dialog`: `menu`, `confirm`, `switcher`, `new-tab`,
    `stat`, `update`), `orbit-spaces` (a restyled clone of Herdr's `spaces`),
    `orbit-tabs` (`pane.js`, `panel.js`), `orbit-sidebar-footer`,
    `orbit-status`, `orbit-edge`, `orbit-toast`.
- **Shared files**, copied into each mod that imports them and kept identical:
  `look.js`, `sides.js`, `glass.js`, `rowframe.js`, `drag.js`, `tabmenu.js`,
  `labels.js`, `glisk.js`, `gliskentry.js`, `iconkey.js`,
  `drawing.js`. A mod imports only from its own folder.
- **The outline's colour isn't in the layout file**: `orbit-edge` and the tab
  rows draw it from shared `"orbit.sides"` and `"orbit.identity"`, so a keys
  move or a space switch recolours the whole outline in one frame.
- `keys.json`: `{ "layout:orbit": { ... } }`, the keys as `orbit.<command>`.
  `themes/*.json`: the seven themes. `scripts/space.py`, `blur.py` and
  `glyphs.py` render the art.
- **Programs it runs**: `git status` and `git rev-parse` in each space's
  folder (on its machine), `hc machine ls --json`, `df`,
  `nvidia-smi` where no card is in `/sys/class/drm` (every 5 s at most); it reads `/proc` and `/sys`
  (cpu, gpu, ram and disk are Linux only), and `cp`s a chosen picture.

## Why it is built this way

- Herdr clips a pane's content inside its frame and has one focus colour per
  layout, so the outline isn't a pane frame: it is the cap, the corners block,
  two side blocks and the tab row, all reading the same shared state.
- Herdr lays no two blocks over each other. A block whose padding is more than
  its size is as large as its padding and isn't cut to its place: the
  `corners` blocks (0px, padding 2000) reach under the content after them.
- Herdr has no backdrop blur: each glass block draws the blurred picture as
  its bottom layer, placed with the root's cover maths from the window size
  and its own place, divided by the zoom. Under a pane the `corners` block
  draws it. A person's own picture gets its blurred copy from
  `mods/orbit/blur.py`.
- Herdr lays blocks out on whole screen pixels: the outline is a filled path
  whose edges are on them (a ruler element measures the screen's scale).
- Herdr's `layout()` leaves the chosen options' `set` patches out, so the
  glass places are measured with them applied (`withOptions`).
- A mod hears no pointer outside its own elements: a dragged tab is followed
  by a see-through `openOverlay` window.
- `focused()` says nothing when a press lands in a mod block, so the tab rows
  watch every press and take the ones in their own column.
- A right-pane terminal is a Herdr tab of its own. A `layout.select` sent
  before the window has loaded a new child fails: the shown pick is written
  into the stack's `active`, and selected once the window has it.
- Paths across mods: the layout and `look.js` name `mods/orbit/backgrounds/`
  and `mods/orbit-tabs/glyphs/`. Renaming a mod means changing them in every
  copy.

## Installing and updating

`./install.sh` does all of this; by hand:

- **Copy `themes/` too.** Without `themes/tokyo-night.json` herdr-app doesn't
  apply the layout at all.
- **Merge `keys.json`**: add its `layout:orbit` section to the person's
  `keys.json`, asking before replacing a key they already use there.
- **`orbit-windows.json` is the person's own**: copy
  `defaults/orbit-windows.json` into herdr-app's home only when there's none,
  and never replace it. Its entries run what they name: tell the person, and
  add entries only when they ask.
- **Updating**: the look updates itself from its card's "update" button
  (`mods/orbit/update.py`), only when its files hash to what
  `mods/orbit/VERSION` records. By hand: remove `layouts/orbit.json`,
  `layouts/orbit.svg`, `mods/orbit`, every `mods/orbit-*` and the look's
  themes, copy the new ones in, and replace the `layout:orbit` section of
  `keys.json`. Leave the person's other files and keys, `settings.json`,
  `shared.json` and the pictures in `backgrounds/` alone. Copy
  `mods/orbit/VERSION` as it is.
- **Update notices**: ask the person once whether the look should check for
  its own updates, and run `./install.sh --updates on` or `off` with the
  answer.
- A layout's background picture must be inside herdr-app's home.

## Offer WASM Mods

Orbit is whole without this. Once Orbit works ("Done when" below), ask the
person once, in these words, and wait for the answer:

> Orbit is working. Do you also want a diff and a git graph in the "new
> window" list, plus WASM Mods, the system they run on? It lets you write mods
> in Rust. It's an early, experimental add-on.

On no, nothing changes: no files, no entries, and don't ask again. On yes:

1. If `mods/wasm-mods`, `mods/wasm-diff` or `mods/wasm-git-graph` is already in
   herdr-app's home, it would be replaced: ask before going on.
2. Download the latest release and put its mods in herdr-app's home. It needs
   curl and tar, not Rust. The release's `wasm-todo` isn't part of this:

   ```sh
   url=$(curl -fsSLI -o /dev/null -w '%{url_effective}' https://github.com/Calonca/herdr-wasm-mods/releases/latest)
   tag=${url##*/}
   home=${HERDR_APP_HOME:-$HOME/.config/herdr-app}
   curl -fsSL "https://github.com/Calonca/herdr-wasm-mods/releases/download/$tag/wasm-mods-${tag#v}.tar.gz" \
     | tar xz -C "$home/mods" ./wasm-mods ./wasm-diff ./wasm-git-graph
   ```

3. Check each: `herdr-app check "$home/mods/wasm-mods"`, and the same for
   `wasm-diff` and `wasm-git-graph`.
4. Add these to `"windows"` in `orbit-windows.json`, after what's there. Keep
   every entry of the person's and skip one whose title is taken. If the file
   is broken, tell the person and leave it alone.

   ```json
   { "title": "diff", "about": "what changed: uncommitted, unpushed, the branch, a commit", "mod": "wasm-diff" },
   { "title": "git graph", "about": "the repo's history as a commit graph; opens a commit's diff", "mod": "wasm-git-graph" },
   { "title": "WASM Mods", "about": "every WASM mod and what it may do: allow, deny, turn off, remove", "command": "mod.open", "args": { "name": "wasm-mods" } }
   ```

5. Tell the person they're in the list. The first one opened offers to install
   the WASM Mods host: nothing is fetched until they click Download, which
   checks it against the SHA-256 in the mod. Then each asks for its permissions
   the first time, and only they can answer, in the mod's own pane. To write
   mods in Rust: "Write your own module" in the README of
   https://github.com/Calonca/herdr-wasm-mods.

## Done when

- `herdr-app check` passes for each of the 10 mods, and after
  `layout.switch {"name": "orbit"}` `herdr-app status` lists no errors.
- The panes, the sidebar, the tab rows and the status bar show the
  background blurred, lined up with the sharp picture between them, also for
  a picture of the person's own.
- The pane's outline and the shown space's sidebar band are the space's
  colour; another space shows another; a worktree and its repo share one.
- An agent reporting working, blocked or done fills its space's symbol and
  its tab's dot yellow, red or green, and its taskbar card appears.
- The split toggle opens the right pane on the picker; "shell" starts a
  terminal there; the toggle puts it away and brings it back, still running.
- Showing another tab moves only the outline; at any zoom the outline has no
  step or gap, and a view starts right under its pane's line.
- A tab dragged over the other pane's row moves there, a terminal still
  running.
- `ctrl-,` opens Herdr's Settings at Look with the orbit card; each option
  applies at once and stays after a restart.
- After updating from a version with the look's own settings, the look is as
  it was, and the old settings tab is gone.
- If the person said yes to WASM Mods: "diff", "git graph" and "WASM Mods"
  show in the picker and each opens; if no, nothing of it is installed.
