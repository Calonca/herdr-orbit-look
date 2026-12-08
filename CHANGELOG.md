# Changelog

The top entry's bullets are the release notes: `tools/release.sh` publishes
them, and the look's update card shows them.

## Unreleased

- **The look's settings are in Herdr's Settings.** Density, corners, gap, the terminals' background, the tab rows, notifications and the look's update notices are in the orbit card of Settings > Look; `ctrl-,` opens it there. What you had chosen is carried over on the first start, so the look stays as it was; the look's own settings tab is gone. The theme and fonts were Herdr's already. The background picture is in the sidebar's menu: "Background picture…", and "Generated background" to go back. This needs herdr-app 0.1.20 or later: `./install.sh` refuses an older one, and on an older one the look shows its default density, corners and gap until Herdr is updated.
- **"Background picture…" opens the system's file picker.** Herdr's own, in place of `kdialog` or `zenity`: no other program is started, and it no longer depends on which desktop you use.
- **The sidebar's text keeps its size at every density.** A density changes the room between the rows, not the size of the letters: for larger or smaller text, change Herdr's zoom.
- **The look starts at the default density.** It started at comfortable. If you never chose a density, the corners, gaps and rows get a step smaller; choose comfortable in Herdr's Settings > Look (`ctrl-,`) to have them as before.
- **Switching is as fast as in plain Herdr.** A tab or a space shows a frame or more sooner: the glass drew its blurred picture about 160 times a frame, and now draws it once per surface.
- **The keys go to the view you show.** Opening a view, or showing it with its tab, the pane keys, the space switch or the closing of the one over it, gives it the keys, in both panes, if it takes them when asked (`focus` from `nextCommand()`).

## 0.6.0

- **A bar for every machine.** cpu, ram and disk in the status bar show a bar for each of your Herdr machines, one over the other: this computer, then the others by name. An offline machine's bar is empty; the tooltip names each.
- **Smaller meters.** Their bars are shorter (22px, was 34) and sit closer together.
- **No empty strips in a pane.** What a pane shows touches its outline at the top and the bottom, at every zoom, density and tab row place: no gap as tall as the corners, and no padding above and below a terminal's rows. The sides are as they were.
- **A steady tab row.** The first tab starts at the pane's own edge, and showing another tab moves only the outline: every icon and name stays where it was.
- **Smooth corners.** The shown tab's outline and the pane's bottom edge are one line, at every zoom and screen scale.
- **Drag a tab anywhere.** The tab follows the pointer and leaves a pale ghost; a bar shows where it would land, in its own row or the other pane's. A terminal keeps running when it moves, on another machine too. Escape, or a drop elsewhere, changes nothing.

## 0.5.4

- **The pane outline changes colour all at once.** Its top, both sides and its tab row now follow the keys and the space together; the sides used to lag a few frames behind.
- **Solid side lines.** The outline's sides are 2px lines drawn by the look, not the layout's divider.
- **Under the hood.** Comments the code already said are gone, and new checks keep the parts of the look that must agree in step. Nothing you see changes from these.

## 0.5.3

- **Terminals closer to their border.** Less padding between a terminal and its pane's outline: at the sides 2px at compact, 4px at default, 8px at comfortable (was 8, 14 and 18).
- **Still by density.** The padding steps up from compact to comfortable, as before.

## 0.5.2

- **The update button downloads again.** In 0.5.0 and 0.5.1 GitHub refused its download ("HTTP Error 415"). Those copies can't update themselves: run `./install.sh` from a fresh clone once, or give an agent the update prompt from the README.
- **All the release notes.** The update card shows every note, wrapped; long ones scroll inside the card.
- **Readable errors.** An error on the card wraps over up to three lines, and a failed update offers "copy update prompt" too.

## 0.5.1

- **Font and size from Herdr's Settings.** The layout no longer names a terminal font or size, so the ones you set there apply.
- **Terminal background.** A new "terminal" row in the Orbit look settings: clear, tinted or solid.
- **Settings, not the layout file.** Everything you'd change is in the look's settings or Herdr's, so the update button keeps working.

## 0.5.0

- **Update card.** A newer release shows a small card at the bottom right; its "update" button replaces the look's files, if you haven't changed them.
- **Undo.** The copy you had is kept, and the card's "undo" puts it back.
- **No update pill.** The status bar leaves Herdr's own update to Herdr's notice.
