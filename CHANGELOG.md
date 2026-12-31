# Changelog

The top entry's bullets are the release notes: `tools/release.sh` publishes
them, and the look's update card shows them. Older notes are on the
[releases page](https://github.com/Calonca/herdr-orbit-look/releases).

## Unreleased

- **A right pane you put away stays away** when a shell on the left ends or its tab is closed.
- **A view's tab made with `herdr-app do tab.new`** gets the keys when it is shown, without a click in it.
- **A space's symbol turns green only once none of its agents works any more**, not as soon as the first one is done.
- **Tabs with icons of their own**, small [glisk](https://github.com/Calonca/glisk) drawings: a widget's own, one given with the tab, or one an agent sets for any tab with a one-line command. The new-window list shows them too, and each agent's own icon.
- **The graphics card in the bar**, beside the processor: how busy it is on every machine, with its own and shared memory in the popup (AMD, and NVIDIA through `nvidia-smi`; without such a card the bar stays as it was). If your `orbit-bar.json` has a `bar` list, add `"gpu"` to it.

## 0.8.0

### Bar and widgets

- **Your own bottom bar**: choose, order and add widgets in `orbit-bar.json`.
- **[Glisk](https://github.com/Calonca/glisk) widgets** in the bar and in tabs, from your settings files (glisk installed separately).
- **Updates keep** your settings files, widgets and mods.

### Look

- **Blurred glass behind the panes**, with your own background picture too (needs Pillow, ImageMagick or ffmpeg).

### Spaces and tabs

- **Tab rows and the taskbar scroll** when they overflow.
- **Drag a space as you drag a tab**; a repo takes its worktrees along.
- **Worktrees sit under their repo at once** after a layout switch.

## 0.7.0

- **Settings in Herdr's Settings.** Density, corners, gap, terminal background, tab rows, notifications and update notices are in the orbit card of Settings > Look (`ctrl-,`). Your choices are carried over; the look's own settings tab is gone.
- **Needs herdr-app 0.1.20.** `./install.sh` refuses an older one; there the look shows its default density, corners and gap.
- **Background picture** is in the sidebar's menu and opens the system's file picker.
- **Starts at the default density.** It started at comfortable; choose comfortable in Settings > Look to have it as before.
- **Sidebar text keeps its size** at every density: a density changes the room between rows. For larger text, change Herdr's zoom.
- **Faster switching.** The glass draws its blurred picture once per surface, not about 160 times a frame.
- **The keys go to the view you show**, in both panes.

## 0.6.0

- **A bar for every machine** in cpu, ram and disk; smaller meters.
- **No empty strips** above and below what a pane shows.
- **A steady tab row** with smooth corners: showing another tab moves only the outline.
- **Drag a tab anywhere**, to the other pane too; a terminal keeps running.
