# Changelog

The top entry's bullets are the release notes: `tools/release.sh` publishes
them, and the look's update card shows them. Older notes are on the
[releases page](https://github.com/Calonca/herdr-orbit-look/releases).

## Unreleased

- **Rows that overflow scroll.** A tab row with more tabs than fit, and a taskbar with more cards than fit, scroll with the mouse wheel (up and down or sideways) while the pointer is over them. A small arrow shows at an end where something is hidden; a click scrolls by one, held it goes on. The shown tab or space is scrolled into view.
- **Your own bottom bar.** A file, `orbit-bar.json` in herdr-app's home, says what the bar shows: `"bar"` lists its widgets in order (`sidebar`, `spaces`, `notices`, `space`, `cpu`, `ram`, `disk`, `clock`), so taking a name out removes that widget; `"widgets"` adds mods of your own in boxes after it. No file, no change. It's read while Herdr runs, a mistake in it is said in the bar, and updates keep the file and your mods. The README has an example.
- **Glisk widgets.** An entry `{ "glisk": "~/widgets/jobs.glisk", "data": "~/widgets/jobs.json" }` in `orbit-bar.json` draws a [glisk](https://github.com/Calonca/glisk) widget in the bar, between the bar's own; the same entry with a `title` in `orbit-windows.json` puts it in the new-window list. No mod to write, and updates keep it. It needs glisk installed.
- **Blurred glass behind the panes**, and with your own background picture too: the look makes the picture's blurred copy (with Pillow, ImageMagick or ffmpeg).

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
