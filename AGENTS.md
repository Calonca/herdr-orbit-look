# AGENTS.md

The Orbit look for herdr-app: a layout, its mods and its themes, installed into
herdr-app's home by `install.sh`. It needs herdr-app 0.1.20 or later.

## Where things are

- `layouts/orbit.json`: the layout, with its `options` (Settings > Look); `layouts/orbit.svg` its preview.
- `mods/orbit/`: the layout's own block. It is the only writer of the layout file and of the
  panes' state; the other mods ask it for changes (`orbit.<what>` commands).
- `mods/orbit-*/`: what you see (sidebar, status bar, tab rows, pane outline, picker, menus, toasts).
- `themes/`: the seven themes. `keys.json`: the look's keys.
- `tools/`: the tests and the regression suite. `scripts/`: the sandbox and the picture generators.
- `install.sh`: install, update or remove the look in herdr-app's home.
- README.md says what a person sees; RECIPE.md says how the look is built. Keep both true.

## Rules a change keeps

- A mod imports only from its own folder. Code several mods use is a copy in each, and the
  copies stay identical; a mod's copy holds only what that mod uses.
- A setting that a Herdr layout option can hold is an option in `layouts/orbit.json`
  (Settings > Look), not a dialog of our own; what the option's `set` can do, the mods leave to
  Herdr. Only what no option kind can hold (the background picture) stays ours.
- Values written in two places are tied by `tools/test_ties.py` (the updater's hash of the
  layout, `shape()`, the densities, `START` in `look.js`): change them together.
- Add a line under "Unreleased" in CHANGELOG.md for what a person sees.

## Checking a change

- `python3 tools/test_ties.py`, `python3 tools/test_update.py`
- `node tools/identity-test.mjs`, `node tools/taskbar-test.mjs`, `node tools/carry-test.mjs`, `node tools/icon-test.mjs`, `node tools/gpu-test.mjs`
- `herdr-app check mods/<mod>` for every mod you changed.
- `tools/regress.py` drives the look in the sandbox with real clicks (`-k <scenario>`,
  `--reuse`); it needs Pillow. Use it for anything you can see.
- The sandbox's display is headless `sway`, or `cage` with `wlr-randr` where sway is missing,
  on a render node (`/dev/dri/renderD*`).

## Safety

- Test only in `scripts/sandbox` (`HERDR_APP_SANDBOX=<name>` on every call), never on a real
  desktop or a real herdr-app.
- Never click anything in the sandbox that opens a system dialog ("Background picture…", a
  file or folder chooser): the request reaches the real desktop.

## Comments

Code here carries no narration comments: names and structure say what it does.
Before a branch is proposed, run `/no-comments` (`.claude/skills/no-comments`) on its diff.
That skill and `.claude/agents/comment-sicko.md` are from pstack by Lauren Tan
(github.com/cursor/plugins, folder `pstack`), MIT licence (`.claude/skills/no-comments/LICENSE`).

## Commits

The title is one plain sentence saying what the look now does, then a short body. No tool or
assistant names, no attribution lines.
