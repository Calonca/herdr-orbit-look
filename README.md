# Orbit layout for Herdr

A layout for the Herdr app (herdr-app): a space picture behind everything,
glass panels over it, and each space with a colour and a symbol of its own.

This is an unofficial layout. It is not affiliated with or endorsed by Herdr.
It uses only what herdr-app offers to everyone (a layout, mods and a theme)
and doesn't change the app. Needs herdr-app 0.1.20 or later (its layout options hold the look's settings).

**Version 0.8.0**. See [Updating](#updating).

![Orbit: the sidebar, two panes with the picker open in the right one, the taskbar with a pinned space](preview.png)

## Add it

Copy the three folders into herdr-app's home (`~/.config/herdr-app`, or
`$HERDR_APP_HOME`):

```sh
cp -r layouts/. ~/.config/herdr-app/layouts/
cp -r mods/. ~/.config/herdr-app/mods/
cp -r themes/. ~/.config/herdr-app/themes/
```

Then merge `keys.json` into herdr-app's `keys.json`: add its `"layout:orbit"`
section (those keys apply only while the orbit layout shows; see Keys), and
pick the **orbit** layout in herdr-app's settings (or `ctrl-shift-l`).
`ctrl-shift-l` switches back to your own layout; deleting the files removes it.
Check a name isn't taken first: the layout is `orbit`, the mods are `orbit` and
`orbit-*`, the themes are named by their palettes: `tokyo-night`,
`catppuccin-mocha`, `everforest`, `gruvbox-dark`, `kanagawa`, `nord`,
`rose-pine`.
A theme of yours under one of those names is moved aside by `./install.sh`
(to its backup folder), never overwritten.

The picker's own list is `orbit-windows.json` in herdr-app's home (see the
picker below). Without the file the list is empty; to start one, copy
`defaults/orbit-windows.json` there.

`./install.sh` does the same copy and the keys merge, creates
`orbit-windows.json` from `defaults/` when it's missing (never overwriting
it), keeps a list of what it copied, moves aside anything of yours under the same name, and
`./install.sh --remove` takes it away again. It is a convenience: nothing
needs it.

## Updating

When a newer release is out, a small card at the bottom right says so (the
look asks GitHub once a day, without a login and with nothing about you). Its
**update** button downloads the release and replaces the look's files with it:
`layouts/orbit.json` and `orbit.svg`, the `mods/orbit*` folders and the
look's themes, and the `layout:orbit` section of `keys.json`. Nothing is
replaced before you click it. It does that only when those files are as they
were installed: `mods/orbit/VERSION` records the version, the files and their
hash, and if you or an agent changed them, the card says so and offers
**copy update prompt** instead (a line to give an agent). The copy you had is
kept in `data/orbit-updates/previous/`, and the card's **undo** puts it back.
**stop notifications** turns the check and the card off; "Look update
notices" in Herdr's Settings > Look turns them on again.

If the update fails (a download error, say), the card shows why and offers
**update** again and **copy update prompt**. In 0.5.0 and 0.5.1 the button
can't download any release ("HTTP Error 415: Unsupported Media Type"): update
those once by hand, with `./install.sh` from a fresh clone or the agent
prompt below, and the button works from 0.5.2 on.

So change the look through Herdr's Settings (`ctrl-,` opens its Look: the
look's density, corners, gap and the rest in the orbit card, the theme, the
terminals' font and text size, the zoom) and the background picture through
the sidebar's menu, not by editing `layouts/orbit.json`:
an edited layout counts as a changed copy. A layout with another structure is
your own copy, and its updates come as a prompt for an agent.

To see which version you have: the first line of `mods/orbit/VERSION`, or
`"orbit.version"` in `shared.json` in herdr-app's home.

Herdr's add flow never overwrites: adding this repo again would make a second
copy (`orbit-2`, ...). To update, either:

- tell your agent: "replace my orbit layout, the orbit-* mods and the
  orbit look's themes with the latest from github.com/Calonca/herdr-orbit-look"
  (it removes `layouts/orbit.json`, `layouts/orbit.svg`, `mods/orbit`, every
  `mods/orbit-*`, the look's themes (`themes/orbit*.json` from before, and
  the files in the repo's `themes/`) first, then copies the new ones and
  replaces the `layout:orbit` section of `keys.json`; your other files and
  keys, `orbit-windows.json` and the pictures in `backgrounds/` stay as they
  are); or
- run `./install.sh` from a fresh clone: it replaces what it installed before
  and moves anything else under the same names to a backup folder.

Your clicks (sizes, what's shown) stay in `layouts/.state/`, your settings
(the layout's options in `settings.json`, the background picture in
`"orbit.settings"` in `shared.json`) stay, and your `orbit-windows.json`,
`orbit-bar.json` and widget files are never replaced.

The look's settings moved into Herdr's Settings > Look (the orbit card) in
version 0.7.0. On its first start the `orbit` mod carries what you had
chosen in its own settings over to them (`"orbit.settings"` in `shared.json`
into `layouts.orbit` in `settings.json`), once: the look stays as it was.
It needs herdr-app 0.1.20 or later, and `./install.sh` refuses an older one.
Updated with the card's button on an older Herdr, the look shows its default
density, corners and gap, and keeps your old choices in `shared.json` until
Herdr is updated.

The themes were called `orbit` and `orbit-*` before; they're named by their
palettes now (`orbit` is `tokyo-night`). `./install.sh` picks your theme
again under its new name, so the colours stay; by hand, pick it again in
Herdr's Settings.

Version 0.5.0 (after 4: versions have three numbers now) adds the update
card above, and drops the status bar's "update ready" pill: Herdr shows its
own update notice.

Version 4 adds the taskbar to the status bar (a card for each pinned, shown,
waiting or working space; right-click to pin, drag to move), cpu, ram and
disk as bars that open a popup, the look settings in the right pane (`ctrl-,`)
and a split for each space (the panes' sizes and the side panel's width). The
status bar's side panel button, `?` and agent counts are gone: the
`orbit.side-panel` command opens the side panel. The themes are renamed (see
above). A space's colour and symbol now come from its repository, so some
spaces change theirs once.

Version 3 adds the settings, the six themes and the `ctrl-,` key. Its
corners and gap start on "auto", the density's (12 and 10 at default):
the panels stand apart with rounded corners. For the look of versions 1 and 2
(panels touching, corners of 4), pick corners 4 and gap "none". From
version 1, two mods go: `orbit-panel-tabs` and `orbit-nothing` (now part of
`orbit-tabs` and `orbit-edge`).

## What you see

- **Background**: a generated space picture (`mods/orbit/backgrounds/`), with
  the sidebar, the pane, its tab row and the status bar as glass over it: the
  theme's surface, a little see-through, over a blurred copy of the picture.
  A picture of your own can replace it ("Background picture…" in the
  sidebar's menu; "Generated background" goes back); its blurred copy is made once with
  Pillow, ImageMagick or ffmpeg, whichever is there. With none of them the
  glass is the plain see-through surface, and a notice says so.
- **Space colours**: every space gets one of six colours and one of 8 symbols
  from a hash of its repository's name (its origin's, else its main
  checkout's folder), so the same repo on another machine and every worktree
  of it look the same; a space outside a repo goes by its own name. The pane's outline, its tab row and the space's row in
  the sidebar use that colour.
- **Sidebar** (`orbit-spaces`, a restyled clone of herdr-app's `spaces`, and
  `orbit-sidebar-footer`): a header per machine; each space with its symbol
  (filled by its agents' state), its name, and its branch and ahead/behind;
  worktrees hang from their repo with tree lines and a fold toggle. Click
  switches, right-click opens herdr's space menu, drag reorders. At the foot,
  "▸ agents" folds herdr's agents list in, and "open folder" makes a space.
- **Two panes** (`orbit-tabs`, `orbit-edge`): each framed by an outline, the
  one with the keys in the space's colour, and its tab row as the bottom of
  that outline, the shown tab a folder tab open into the content. Each tab has
  its program's icon and its agent's state (working yellow, blocked red, done
  green). Too many tabs for the row: they narrow, then the row scrolls with
    the wheel; an arrow at an end where tabs are hidden scrolls by one (held,
    it goes on), and the shown tab is always scrolled into view.
  - The left pane shows the space's own tabs (the space's symbol and name
    are in the status bar's taskbar). The right pane, beside it, holds terminals and views of its own,
    per space; the split toggle at the left row's right end shows it or puts
    it away (nothing closes).
  - Each space keeps its own split: drag the divider between the panes (or
    the side panel's edge) in one space, and the others keep theirs;
    switching back gives that space's again. A space never resized, and a
    new one, has the split the layout had before any space kept one.
  - Click shows a tab; double-click renames it; drag it along its row or
    to the other pane (a bar shows where it lands; a terminal keeps running,
    a view starts again); middle-click
    closes it (a terminal asks first: Enter or the same close again confirms);
    right-click opens its menu (Rename, then herdr's pane items: split, zoom,
    close the pane).
  - `+ >_` opens a new terminal in that pane; `+ ⠿` a "new window" tab with
    the picker (`orbit-add`): a shell, the coding agents installed here,
    herdr's files, changes and agents, your own list, herdr's settings (at
    Look), and
    "configure windows…". Type to filter, ↑/↓, Enter, Esc puts back what was
    shown.
  - Your own list is `orbit-windows.json` in herdr-app's home. Each entry is
    a `title`, an optional `about` and `icon` (an .svg under that folder,
    or a [drawing](#icons-for-tabs); without one, the widget's or mod's own),
    then either a `mod` (a folder in `mods/`) with optional `props`, opened in
    the pane, or a `glisk` widget ([below](#glisk-widgets)), or a `command`
    (any herdr-app command) with optional `args`.
    `$folder` in props or args becomes the pane's folder:
    `{ "windows": [ { "title": "Notes", "mod": "my-notes", "props": { "folder": "$folder" } } ] }`.
    The picker reads the file each time it shows; a broken file shows its
    error there, and the rest of the picker still works.
  - "configure windows…" copies a prompt for your own agent to the clipboard
    (the file, the format, where installed mods and their props are) and
    shows a toast with the file's path.
- **Side panel** (its tab row is `orbit-tabs` too): herdr's files and changes to start
  with, framed as the panes are, with a tab each. `+ ⠿` picks another view
  for it; tabs rename, move and close like the panes' (right-click: Rename,
  Close, Hide the panel). The `orbit.side-panel` command opens and closes
  it; dragged narrower than half its smallest width, it closes. Clicking in
  the panel moves the coloured outline there.
- **Menus and dialogs** (`orbit-dialogs`): the sidebar's "menu" (search,
  settings, background picture, add machine, new space, the space's rename,
  worktrees and close, keybinds), a tab's menu, the close dialog, the
  switcher of recent spaces, and the "make tab N" prompt.
- **Settings**: the look's are in Herdr's Settings > Look, in the orbit
  card (`ctrl-,` opens it there): density (compact, default, comfortable),
  corners, the gap between the panels, the terminals' background (clear: the
  glass shows through; tinted; solid), the tab rows at the bottom or on top,
  notifications (all, or errors only: the others close at once) and the
  look's update notices. Corners and gap start on "auto", the density's own.
  They apply at once and are kept in `settings.json` (`layouts.orbit`). The
  background picture is the sidebar menu's "Background picture…" (Herdr's
  file picker; "Generated background" goes back), kept in `shared.json`
  (`"orbit.settings"`).
- **Status bar** (`orbit-status`): on the left the sidebar toggle, then
  after a thin line the taskbar, then "herdr offline" while the core can't be
  reached and folded tabs; on the right cpu, gpu, ram and disk
  use as small bars, one over the other for each machine (this computer
  first; empty while a machine is offline), blue, yellow from 70%, red from
  90%, and the clock. Linux machines only. gpu (how busy the graphics card
  is) needs the amdgpu driver or `nvidia-smi`, and is not drawn while no
  machine has such a card; of several cards it shows the one with the most
  memory that is awake, and wakes none.
  - **Your own bar** (`orbit-bar.json` in herdr-app's home, yours to make;
    with no file the bar is as described above):

    ```json
    {
      "bar": ["sidebar", "spaces", "notices", "space", "cpu", "gpu", "ram", "disk", "clock"],
      "widgets": [{ "mod": "my-widget", "width": 160 }]
    }
    ```

    `bar` is what the bar itself draws, in that order: take a name out and
    that widget is gone, move it and it moves. `spaces` is the taskbar,
    `notices` is "herdr offline" and the folded tabs, `space` is the stretch
    that pushes what follows to the right. `widgets` are mods of your own
    (folders in `mods/`), each in a box after the bar's, in that order, as
    wide as `width` says (160 without one); `"box": false` for a mod that
    draws its own background. A mod can't be put between the bar's own
    widgets. Either key can be left out: without `bar` you get the bar's
    usual widgets, without `widgets` no others. The file is read again every
    few seconds, so a change shows without a restart.
    - A [glisk](https://github.com/Calonca/glisk) widget goes anywhere in
      `bar`, in place of a name (or in `widgets`, for a box of its own):

      ```json
      { "bar": ["sidebar", "spaces", "space",
                { "glisk": "~/widgets/backups.glisk", "data": "~/widgets/backups.json", "width": 190 },
                "cpu", "ram", "clock"] }
      ```

      See [glisk widgets](#glisk-widgets) for what an entry can hold.
    - A file that isn't valid JSON changes nothing, and a name that isn't a
      widget or a mod is skipped: the bar says which in red until it's fixed.
    - Updates (`install.sh` again, or the update card) never write this file
      and leave alone any mod whose folder the look doesn't ship, so both
      stay. Don't name your mod `orbit-…`.
    - When a later version adds a widget to the bar, a file with `bar` keeps
      showing exactly what it lists: add the new name (the changelog gives
      it) to get it. A file without `bar` gets it at once.
    - A widget with nothing to show can give up its room: it sets
      `{ "<its name>": false }` in the shared value `orbit.bar`, and `true`
      (or nothing) to come back.
  - The taskbar: a card per space that is pinned (in pin order), shown, or
    has agents that finished or wait for you, then those at work (each group
    most recent first). A card is the space's symbol, drawn as the sidebar draws it (filled in
    its agents' state colour: red while one is blocked, else yellow while one
    works, else green when one is done, else empty; outlined in the space's colour when shown), and its name.
    Click shows the space; right-click pins or unpins it; drag a card onto
    another to move it there (it's pinned then). A pinned card has a pin after
    its name. An unpinned space leaves once
    its agents are idle. Pins are kept in `shared.json` (`"orbit.pinned"`).
    Too many cards: the taskbar scrolls as a tab row does (wheel, arrows, the
    shown space in view).
  - cpu, gpu, ram and disk open a popup with the details above them (each core,
    the load; busy, own and shared memory; used, available, swap; the filesystem); a second click closes
    it, and "open in pane ⇥" opens the same view in the right pane.
- **Themes**: Tokyo Night (`tokyo-night`, the layout's own), Catppuccin
  Mocha, Everforest, Gruvbox Dark, Kanagawa, Nord and Rosé Pine
  (`themes/*.json`, each palette as it is), each with its own six space
  colours. Pick one in
  Herdr's Settings > Look (any other theme works too: the space
  colours are then its ANSI colours). The terminals' font and text size are
  Herdr's own (its Settings; JetBrains Mono 14 unless you pick others).

## Glisk widgets

A [glisk](https://github.com/Calonca/glisk) widget is a small text file that
draws some data. The bottom bar and the new-window picker show one named in
your own settings files, with no mod to write and nothing of the look to
change, so updates leave it all in place. Install glisk once (`./install.sh`
in its repository); without it, the widget's place says so.

In the bar, `orbit-bar.json`:

```json
{ "bar": ["sidebar", "spaces", "space",
          { "glisk": "~/widgets/backups.glisk", "data": "~/widgets/backups.json", "width": 190 },
          "cpu", "ram", "clock"] }
```

In a tab (or the side panel), `orbit-windows.json`:

```json
{ "windows": [
  { "title": "Last commit", "about": "what it changed", "glisk": "@diff", "params": { "dir": "$folder" } }
] }
```

- `glisk`: a `.glisk` file, or `@name` for one of glisk's library (`glisk
  list` shows them).
- `data`: a `.json` file, or the data itself. A library widget with a source
  of its own (`@diff`) needs none.
- `params`: a library widget's parameters. In `orbit-windows.json`,
  `$folder` becomes the pane's folder.
- `every`: the seconds between reads of the widget and its data (30).
- `width`: in the bar, its width (160). The bar is 28 to 40 px high, so a
  widget there is one row.

Paths start with `/` or `~/`, or are relative to herdr-app's home. The files
and the commands a library widget runs are this computer's, also in a space
on another machine.

## Icons for tabs

With many tabs of one kind, give each its own icon: a drawing in
[glisk](https://github.com/Calonca/glisk)'s shapes on 16 × 16, a shape a line,
or one or two letters or digits; picture characters are refused. A shape
without a `color` is drawn as the other icons there are (muted, the tab's text
colour when it is shown), so whoever gives the drawing decides, shape by shape,
what is coloured. A tab shows the first of these it has, else its program's
icon as before:

1. A file named after its terminal or its tab's id, in `tab-icons/` in
   herdr-app's home on the space's machine. An agent gives its own tab one, and
   takes it away, with

   ```sh
   echo 'circle 8 8 6 color="good"' > ~/.config/herdr-app/tab-icons/$HC_TERMINAL_ID
   rm ~/.config/herdr-app/tab-icons/$HC_TERMINAL_ID
   ```

   (`herdr-app ls` has the ids of other tabs.) It shows within two seconds, ten
   on another machine, and stays after a restart; the files of closed tabs are
   deleted.
2. The prop `icon` it was opened with (an entry's `icon` in `orbit-windows.json`):
   `herdr-app do tab.new '{"mod": "orbit-glisk", "props": {"widget": "@diff", "icon": "D"}}'`.
3. The widget's own, `canvas 16 16 layer="tab"` in its file, which follows its
   data; for another mod, a drawing in `mods/<mod>/tab.glisk`.

The new-window list shows each row with the icon its tab would get.

`glisk icon -e 'DRAWING'` says what is wrong with one that doesn't show. It
needs a glisk that has the `icon` command.

## Keys

`keys.json`'s `"layout:orbit"` section, on the pane with the keys:

| Keys | What they do |
|---|---|
| `ctrl-1` … `ctrl-9` | its tab N (on the left with no tab N: a prompt to make it, a name and an optional command) |
| `ctrl-pagedown`, `alt-]` / `ctrl-pageup`, `alt-[`, `ctrl-shift-tab` | its next / previous tab |
| `ctrl-shift-t` | a new terminal in it |
| `ctrl-shift-o`, `ctrl-shift-e` | a "new window" tab in the right pane (opens it) |
| `ctrl-shift-w`, `ctrl-shift-x` | close its shown tab (a terminal asks; again confirms) |
| `alt-h`, `alt-left` / `alt-l`, `alt-right` | the keys to the left / right pane |
| `alt-shift-h`, `alt-shift-l` | move the shown terminal tab to the other pane |
| `ctrl-tab` | back to the space shown before this one |
| `ctrl-shift-space` | the recent spaces, most recent first (↑/↓ or Tab, 1-9 or Enter, Esc) |
| `ctrl-,` | Herdr's Settings, at Look (the look's options are in its orbit card) |

They are commands of the `orbit` mod (`orbit.<name>`); its header lists the
rest (`orbit.split`, `orbit.side-panel`, `orbit.add`, `orbit.window`,
`orbit.background`: a picture for the background, from the sidebar menu).
herdr-app's own keys work as usual for everything else (`ctrl-shift-b` the
sidebar, `ctrl-shift-l` the layout).

## What the mods run and read

- `orbit-spaces` runs `git status` and `git rev-parse` in each space's folder
  (on that space's machine), runs `hc machine ls`, and watches local repos'
  git folders for changes.
- `orbit` runs `git rev-parse` in each space's folder, so a worktree gets its
  repo's colour; `orbit-sidebar-footer` and `orbit-dialogs` (the menu) run it
  to offer the worktree items.
- `orbit` runs `mods/orbit/blur.py` (python3) when the background is a
  picture of yours: it keeps a small blurred copy in `data/orbit-blur/` in
  herdr-app's home.
- `orbit` reads each machine's tabs (`hc connect`) and `tab-icons/` when tabs
  change, and that folder every 10 seconds on another machine (it makes it if
  it is missing); it runs `glisk icon` once for each tab icon.
- `orbit-status` and `orbit-glisk`, only for a glisk widget you list: copy
  the scripts of your `mods/glisk` into a hidden `.glisk` folder of their own
  (a mod can load no other mod's files) and run the `glisk` program, from
  `PATH` or `~/.local/bin`. A library widget's package may run commands.
- `orbit`, only when you pick "Background picture…" in the sidebar's menu:
  opens the system's file picker. The picture you choose is copied (`cp`)
  into `backgrounds/` in herdr-app's home. Once, after the update that moved
  the settings, it writes your old choices into `settings.json`
  (`layouts.orbit`), and when you click "stop notifications" on its update
  card, it sets the update notices option there.
- `orbit-add` asks herdr-app which coding agents are installed
  (`knownAgents`), and reads `orbit-windows.json` from herdr-app's home each
  time it shows: what that file lists opens or runs when you pick it (a mod,
  or a herdr-app command with its args). "configure windows…" writes a prompt
  to the clipboard.
- `orbit-status` reads `/proc/stat`, `/proc/loadavg` and `/proc/meminfo`, and
  runs `df` on your home folder every 30 s.
- `orbit` reads and writes `layouts/orbit.json` in herdr-app's home: it puts
  the background picture, the tab rows' place, the shown theme's glass
  colours, the right pane's terminals and views and the side panel's views
  there. The rest of the settings are the layout's `options`, applied by
  Herdr.
- None of them uses the network.

## Files

- `layouts/orbit.json`, `layouts/orbit.svg` (its preview in settings)
- `mods/orbit/`: the layout's own block, with the background pictures. It
  is the only one that changes the layout file and the panes' state: it keeps
  them in step, takes the keys' commands, and makes the changes the other
  mods ask for (a tab shown, closed, renamed, moved, a new one).
- `mods/orbit-*/`: what you see: the sidebar (`orbit-spaces`,
  `orbit-sidebar-footer`), the status bar (`orbit-status`), the tab rows
  (`orbit-tabs`), the pane outline (`orbit-edge`), the picker (`orbit-add`),
  the menus and dialogs (`orbit-dialogs`), a glisk widget (`orbit-glisk`).
- A mod can only import files from its own folder, so a few small shared
  files (`look.js`, `glass.js`, ...) are copied into the mods that use them:
  the copies are the same file. What every mod would otherwise work out
  again (each space's colour and symbol, the look, where the tab rows sit)
  the `orbit` mod works out once and shares.
- `themes/`: Tokyo Night and the six others
- `keys.json`: the keys, to merge into herdr-app's
- `defaults/orbit-windows.json`: an empty list for the picker, to copy into
  herdr-app's home when you have none
- `scripts/space.py` and `scripts/blur.py` make the background and its blurred
  copy; `scripts/glyphs.py` the symbols. Only needed to change them.
- `scripts/sandbox`: a throwaway herdr-app on its own core, home and display,
  to try changes in. The display is headless Wayland on the GPU, with no X
  server: it needs `sway`, or else `cage` and `wlr-randr` (`SANDBOX_DISPLAY`
  picks one), `wl-clipboard` for its clipboard, and a render node
  (`/dev/dri/renderD*`). In cage the window always fills the display, so
  `tools/regress.py` skips the checks that need the pointer outside the
  window. `scripts/sandbox input` is its mouse and
  keyboard, held by `scripts/sandbox-input` as long as the display lives.
  `tools/regress.py` clicks through the status bar there (its popups and
  menus where they open, the taskbar's order, pins and drag, the look
  settings), by default on a HiDPI screen (scale 2) at zoom 1.2; `--reuse`
  runs on the sandbox the last run left up. It needs Pillow.
  `node tools/taskbar-test.mjs`, `node tools/identity-test.mjs` and
  `node tools/bar-test.mjs` check the taskbar's order, what a space's colour
  is keyed on and how `orbit-bar.json` is read, without a window.

## Credits

- The `tokyo-night` theme's colours are the Tokyo Night palette by Enkia
  ([tokyo-night-vscode-theme](https://github.com/tokyo-night/tokyo-night-vscode-theme),
  MIT).
- The six others' colours are each palette's own:
  - Catppuccin Mocha by Catppuccin, [catppuccin/catppuccin](https://github.com/catppuccin/catppuccin)
    ([MIT](https://github.com/catppuccin/catppuccin/blob/main/LICENSE));
  - Everforest by sainnhe, [sainnhe/everforest](https://github.com/sainnhe/everforest)
    ([MIT](https://github.com/sainnhe/everforest/blob/master/LICENSE));
  - Gruvbox Dark by morhetz, [morhetz/gruvbox](https://github.com/morhetz/gruvbox)
    (MIT/X11, as its README states; the repo has no license file);
  - Kanagawa by Tommaso Laurenzi, [rebelot/kanagawa.nvim](https://github.com/rebelot/kanagawa.nvim)
    ([MIT](https://github.com/rebelot/kanagawa.nvim/blob/master/LICENSE));
  - Nord by Sven Greb, [nordtheme/nord](https://github.com/nordtheme/nord)
    ([MIT](https://github.com/nordtheme/nord/blob/develop/license));
  - Rosé Pine by mvllow, [rose-pine/rose-pine-palette](https://github.com/rose-pine/rose-pine-palette)
    ([MIT](https://github.com/rose-pine/rose-pine-palette/blob/main/LICENSE)).
- The space background is generated by `scripts/space.py` (procedural:
  gradients, seeded stars, a planet), not a photo or a third-party image;
  `scripts/blur.py` makes its blurred copy. Both scripts reproduce the files
  in `mods/orbit/backgrounds/` exactly.

## License

Apache-2.0 (see `LICENSE`), the same as Herdr.

Parts derived from herdr-app's own files (Apache-2.0) and changed:

- `mods/orbit-spaces/` from herdr-app's `spaces` mod: restyled rows, identity
  symbols and colours, worktrees under their repo, the glass background (its
  `main.js` says so too, and its `mod.json` records `cloned_from`);
- `layouts/orbit.json` from herdr-app's `main` layout: rebuilt into the
  sidebar, two framed panes with their tab rows, the side panel and the
  status bar, with its own theme, fonts and background;
- `mods/orbit-dialogs/menu.js` from herdr-app's `menu` mod, and the pane
  items in each `tabmenu.js` from that menu's pane items: other items, Rename
  opening a tab's name field (the file says so too). Its icons are herdr-app's
  own, from its shipped `workspace-chrome` mod.
