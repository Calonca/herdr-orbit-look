import { div } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { theme, props, closeOverlay, exec, appHome, run, pickFiles } from "herdr";
import { look, ask } from "./look.js";

const PRESETS = ["compact", "default", "comfortable"];
const THEMES = [["tokyo night", "#7aa2f7", "tokyo-night"], ["catppuccin mocha", "#89b4fa", "catppuccin-mocha"], ["everforest", "#a7c080", "everforest"],
  ["gruvbox dark", "#83a598", "gruvbox-dark"], ["kanagawa", "#7e9cd8", "kanagawa"], ["nord", "#88c0d0", "nord"],
  ["rosé pine", "#c4a7e7", "rose-pine"]];
const CORNERS = ["auto", 0, 4, 8, 12];
const GAPS = ["auto", "none", 4, 8, 12, 16];
const OPACITIES = [["clear", 0], ["tinted", 0.5], ["solid", 1]];
const LABEL = 124;
const PICTURES = /\.(png|jpe?g|webp)$/i;

// Copies the chosen picture into herdr-app's backgrounds/ and prints its name
// there. A path of the host's is under /run/host from a toolbox. A KDE
// wallpaper package (Name/contents/images/WxH.png) is named after the package.
const COPY = `
p=$1 home=$2
[ -e "$p" ] || p=/run/host$p
[ -e "$p" ] || { echo "can't read $1" >&2; exit 1; }
case "$p" in
  */contents/images/*) name=$(basename "$(dirname "$(dirname "$(dirname "$p")")")") ;;
  *) name=$(basename "\${p%.*}") ;;
esac
ext=$(printf %s "\${p##*.}" | tr A-Z a-z)
file=$(printf %s "$name" | tr -c 'A-Za-z0-9._-' -).$ext
mkdir -p "$home/backgrounds" && cp -f "$p" "$home/backgrounds/$file" && printf %s "$file"
`;

export class Settings {
  init(_props, cx) {
    this.picking = false;
    this.error = null;
    this.handle = cx.focus_handle();
    cx.timer.after(100, () => this.handle.focus());
  }

  set(change) {
    ask("settings", change);
  }

  close() {
    if (props()?.overlay) closeOverlay(props().overlay);
  }

  async use(path) {
    const c = await exec("sh", ["-c", COPY, "sh", path, appHome()]);
    if (c.code !== 0) throw new Error(c.stderr.trim() || "couldn't copy it");
    this.set({ background: `backgrounds/${c.stdout.trim()}` });
  }

  pick(cx) {
      if (this.picking) return;
      this.picking = true;
      this.error = null;
      cx.notify();
      cx.spawn(async (cx) => {
        try {
          const path = (await pickFiles({ prompt: "Use this picture" }))?.[0];
          if (path && !PICTURES.test(path)) this.error = "background: choose a png, jpg or webp picture";
          else if (path) await this.use(path);
        } catch (e) {
          this.error = `background: ${e.message ?? e}`;
        }
        this.picking = false;
        cx.notify();
      });
    }

  render() {
    const t = theme();
    const L = look();
    const r = L.small;
    const fg = (a) => t.foreground.slice(0, 7) + a;

    const label = (text) => div().w(LABEL).flex_none().pt(6).text_size(14).text_color(t.muted).child(text);
    const toggle = (id, text, on, action) => div().id(id).h(32).px(10).flex().items_center().flex_none().rounded(r)
      .border(1).text_size(14)
      .when(on, (el) => el.border_color(t.accent).bg(t.accent).text_color(t.accent_foreground))
      .when(!on, (el) => el.border_color(t.border).text_color(t.foreground).hover((s) => s.bg(fg("1a"))))
      .when(Boolean(action), (el) => el.on_click((_e, cx) => action(cx)))
      .child(text);
    const line = (name, children) => h_flex().gap(6).items_start().child(label(name))
      .child(h_flex().flex_1().min_w(0).flex_wrap().gap(6).children(children));
    const choices = (key, values, current) => values.map((v) => {
      const value = v === "auto" ? null : v === "none" ? 0 : v;
      return toggle(`${key}-${v}`, String(v), value === current, () => this.set({ [key]: value }));
    });

    const background = [
      ...(L.picked ? [div().pt(6).text_size(14).text_color(t.foreground).child(L.picked.split("/").pop())] : []),
      toggle("background-pick", this.picking ? "choosing…" : "background…", this.picking, (cx) => this.pick(cx)),
      toggle("background-generated", "generated", !L.picked, () => this.set({ background: null })),
    ];
    const hint = (key, what) => h_flex().gap(5).child(div().text_color(t.accent).child(key)).child(div().child(what));

    const popup = Boolean(props()?.overlay);
    return v_flex().id("orbit-settings").track_focus(this.handle).size_full().min_h(0).text_color(t.foreground).overflow_hidden()
      .when(popup, (el) => el.bg(t.surface.slice(0, 7) + "f2").border(2).border_color(t.border).rounded(L.radius))
      .on_key_down((e) => { if (e.key === "escape") this.close(); })
      .child(v_flex().id("settings-body").flex_1().min_h(0).px(24).pt(22).pb(10).gap(10).overflow_y_scrollbar()
        .child(line("theme", THEMES.map(([name, accent, file]) => toggle(`theme-${accent}`, name, t.accent.slice(0, 7).toLowerCase() === accent,
          (cx) => {
            run("app.theme", { name: file ?? name });
            cx.timer.after(300, () => this.handle.focus());
          }))))
        .child(line("font, size", [toggle("theme", "herdr settings…", false, () => { this.close(); run("app.settings", { section: "look" }); })]))
        .child(line("density", choices("density", PRESETS, L.density)))
        .child(line("corners", choices("rounding", CORNERS, L.rounding ?? null)))
        .child(line("gap", choices("gap", GAPS, L.gapSet ?? null)))
        .child(line("terminal", OPACITIES.map(([text, v]) => toggle(`opacity-${text}`, text, (L.opacity ?? 0) === v, () => this.set({ opacity: v })))))
        .child(line("tab rows", ["bottom", "top"].map((v) => toggle(`tabs-${v}`, v, (L.tabs ?? "bottom") === v, () => this.set({ tabs: v })))))
        .child(line("notifications", [["all", "all"], ["errors only", "errors"]].map(([text, v]) =>
          toggle(`notify-${v}`, text, (L.notify ?? "all") === v, () => this.set({ notify: v })))))
        .child(line("update notices", [["on", true], ["off", false]].map(([text, v]) =>
          toggle(`updates-${text}`, text, (L.updates !== false) === v, () => this.set({ updates: v })))))
        .child(line("background", background))
        .when(Boolean(this.error), (el) => el.child(div().ml(LABEL + 6).text_size(13).text_color(t.ansi1).child(this.error ?? ""))))
      .child(h_flex().px(24).py(10).gap(22).flex_none().text_size(13).text_color(t.muted)
        .child(div().flex_1().text_size(16).font_bold().text_color(t.foreground).child("Orbit look settings"))
        .when(popup, (el) => el.child(hint("esc", "close"))));
  }
}
