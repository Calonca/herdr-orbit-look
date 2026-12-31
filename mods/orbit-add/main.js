import { View, div, svg, image } from "gpui-kit";
import { v_flex, h_flex, InputState, Input } from "gpui-base";
import { run, theme, props, closeOverlay, spaces, panes, knownAgents, shared, setShared, layout, notify } from "herdr";
import { look, find, ask } from "./look.js";
import { coloured, drawn } from "./drawing.js";
import { iconKey } from "./iconkey.js";
import { readWindows, fill, configurePrompt, windowsPath } from "./windows.js";

const ICON = "mods/orbit-add";
const KNOWN = "orbit.add.known";
const WANTED = "orbit.icons.wanted", LIST = "orbit.icons.list";
const wantedKey = (w) => iconKey(w.mod ?? "", w.props);
const OWN = ["files", "changes", "agents", "herdr-settings", "configure-windows"];
const iconOf = (w) => (typeof w.icon === "string" && w.icon.trim() ? { icon: w.icon } : null);
const wants = (w) => (w.mod || iconOf(w) ? { mod: w.mod ?? null, props: w.props || iconOf(w) ? { ...w.props, ...iconOf(w) } : null } : null);
const FRAME = { left: "left-frame", right: "right-frame" };
const PICK = { left: "left-pick", right: "right-pick" };

export default class OrbitAdd extends View {
  init(_props, cx) {
    this.filter = "";
    this.at = 0;
    const machine = this.space()?.machine ?? "";
    const known = shared(KNOWN) ?? {};
    this.agents = known.agents?.[machine] ?? [];
    this.windows = { windows: [], error: null };
    const keep = (cx, change) => {
      Object.assign(this, change);
      const now = shared(KNOWN) ?? {};
      setShared(KNOWN, { agents: { ...now.agents, [machine]: this.agents } });
      cx.notify();
    };
    this.load(cx);
    this.input = InputState.new({ placeholder: "search" });
    this.input.on("change", (_e, cx) => { this.filter = this.input.value(); this.at = 0; cx.notify(); });
    this.input.on("submit", (_e, cx) => this.go(this.rows()[this.at], cx));
    if (this.panel() || this.side()) {
      // In the side panel or a pane it's kept while hidden: it takes the keys
      // each time it's shown.
      this.was = false;
      const [box, stack, me] = this.panel() ? ["panel", "panel-body", "panel-pick"] : [FRAME[this.side()], this.side(), PICK[this.side()]];
      cx.timer.every(100, () => {
        const L = layout();
        const now = find(L, box) && !find(L, box).hidden && find(L, stack)?.active === me;
        if (now && !this.was) {
          if (this.filter) { this.input.set_value(""); this.filter = ""; this.at = 0; cx.notify(); }
          this.input.focus();
          this.load(cx);
        }
        this.was = now;
      });
    } else {
      this.input.focus();
      cx.timer.after(300, () => this.input.focus());
    }
    this.handle = cx.focus_handle();
    cx.spawn(async (cx) => {
      try {
        const agents = (await knownAgents({ on: this.space()?.machine ?? null })).filter((a) => a.installed);
        keep(cx, { agents: agents.map((a) => ({ name: a.name, key: a.key ?? null, run: a.run, icon: a.icon ?? null, tint: a.tint ?? false })) });
      } catch (_) {}
    });
  }

  load(cx) {
    cx.spawn(async (cx) => {
      let next;
      try { next = await readWindows(); } catch (e) { next = { windows: [], error: String(e?.message ?? e) }; }
      if (JSON.stringify(next) !== JSON.stringify(this.windows)) { this.windows = next; cx.notify(); }
      if (!next.error) this.want();
    });
  }

  space() {
    return spaces().find((s) => s.id === props()?.space) ?? spaces().find((s) => s.active);
  }

  folder() {
    const space = this.space();
    const tabs = new Set(space?.tabs.map((t) => t.id) ?? []);
    const ps = panes().filter((p) => tabs.has(p.tab) && p.cwd);
    return (ps.find((p) => p.focused) ?? ps[0])?.cwd ?? space?.folder ?? null;
  }

  panel() {
    return Boolean(props()?.panel);
  }

  side() {
    const side = props()?.side;
    return side === "left" || side === "right" ? side : null;
  }

  rows() {
    const space = this.space()?.id;
    const panel = this.panel();
    const side = this.side();
    const term = (extra) => () => side ? ask("new-terminal", { space, side, extra }) : run("tab.new", { space, ...extra });
    const view = (name, mod, about, extra = {}) => ({ name, mark: "widget", about, wants: { mod, props: extra.props ?? null },
      open: () => panel
        ? ask("view-add", { title: name, mod, props: extra.props ?? null })
        : side ? ask("new-mod", { space, side, title: name, mod, props: extra.props ?? null })
        : run("tab.new", { space, name, mod, ...extra }) });
    const tabsOnly = panel ? [] : null;
    const all = [
      ...(tabsOnly ?? [{ name: "shell", mark: "terminal", about: "a new tab with a terminal", open: term({}) },
        ...this.agents.map((a) => ({ name: a.name.toLowerCase(), mark: "terminal", program: a.icon ? { icon: a.icon, tint: a.tint } : null, about: `a new tab running ${a.run.join(" ")}`,
          open: term({ name: a.key ?? a.name, argv: a.run }) }))]),
      { ...view("files", "files", "this space's files"), pill: "herdr" },
      { ...view("changes", "changes", "unpushed changes, file by file"), pill: "herdr" },
      { ...view("agents", "agents", "every agent and what it's doing"), pill: "herdr" },
      ...this.windows.windows.map((w) => {
        const about = w.about ?? (w.mod ? `the ${w.mod} mod` : w.command);
        const vars = { folder: this.folder() };
        const wanted = wants(w);
        return w.mod
          ? { ...view(w.title, w.mod, about, wanted.props ? { props: { ...fill(w.props ?? {}, vars), ...iconOf(w) } } : {}), wants: wanted }
          : { name: w.title, mark: "widget", about, wants: wanted,
            open: (cx) => {
              if (side) ask("drop-pending", { space, side });
              cx.spawn(async (cx) => { await cx.sleep(300); run(w.command, fill(w.args ?? {}, vars)); });
            } };
      }),
      ...(tabsOnly ?? [{ name: "herdr settings", mark: "widget", wants: { mod: "herdr-settings", props: null }, about: "the look's density, corners, gap and tab rows, the theme, fonts, keys, machines",
        open: () => run("app.settings", { section: "look" }) }]),
      { name: "configure windows…", mark: "widget", wants: { mod: "configure-windows", props: null }, about: "add any mod here: copies a prompt for your agent", stay: true,
        open: (cx) => {
          cx.write_to_clipboard(configurePrompt());
          notify({ title: "Prompt copied", body: `Paste it to your agent, or edit ${windowsPath()}`, level: "info" });
        } },
    ];
    const f = this.filter.toLowerCase();
    return f ? all.filter((r) => `${r.name} ${r.about}`.toLowerCase().includes(f)) : all;
  }

  // The orbit mod works the rows' icons out (its icons.js): the same for every
  // copy of the list, whatever its folder.
  want() {
    const all = [...OWN.map((mod) => ({ mod, props: null })), ...this.windows.windows.map(wants).filter(Boolean)];
    const wanted = Object.fromEntries(all.map((w) => [wantedKey(w), w]));
    if (JSON.stringify(shared(WANTED)) !== JSON.stringify(wanted)) setShared(WANTED, wanted);
  }

  // On the selected row an icon with colours of its own stands on a plate, one
  // without takes the row's text colour.
  icon(row, on, t) {
    const own = row.wants ? (shared(LIST) ?? {})[wantedKey(row.wants)] : null;
    const picture = !own && row.program && !row.program.tint;
    const plate = on && (picture || Boolean(own && coloured(own)));
    const color = !on ? t.muted : plate ? t.foreground : t.accent_foreground;
    const el = (own ? drawn(own, color) : null) ?? (picture ? image(row.program.icon).w(14).h(14).flex_none()
      : svg(row.program?.icon ?? `${ICON}/${row.mark}.svg`).size(14).flex_none().text_color(color));
    return h_flex().size(22).flex_none().items_center().justify_center().rounded(4).when(plate, (box) => box.bg(t.surface.slice(0, 7))).child(el);
  }

  go(row, cx) {
    if (Date.now() - (this.lastGo ?? 0) < 300) return;
    this.lastGo = Date.now();
    if (row?.stay) return row.open(cx);
    if (this.side()) {
      if (!row) ask("drop-pending", { space: this.space()?.id, side: this.side() });
    } else if (this.panel()) {
      if (!row) run("layout.hide", { id: "panel" });
    } else {
      closeOverlay(props().overlay);
    }
    row?.open(cx);
  }

  render() {
    const t = theme();
    const rows = this.rows();
    this.at = Math.min(this.at, Math.max(0, rows.length - 1));
    const hint = (key, what) => h_flex().gap(5).child(div().text_color(t.accent).child(key)).child(div().child(what));
    const boxed = !this.side() && !this.panel();
    return v_flex().id("orbit-add").track_focus(this.handle).size_full().min_h(0).p(18).gap(12).text_color(t.foreground)
      .when(boxed, (el) => el.bg(t.surface.slice(0, 7) + "f2").border(2).border_color(t.border).rounded(look().radius))
      .on_key_down((e, cx) => {
        if (e.key === "escape") return this.go(null, cx);
        if (e.key === "enter") return this.go(rows[this.at], cx);
        if (e.key === "down") this.at = (this.at + 1) % rows.length;
        else if (e.key === "up") this.at = (this.at + rows.length - 1) % rows.length;
        else return;
        cx.stop_propagation();
        cx.notify();
      })
      .child(div().text_size(16).font_semibold().child(this.panel() ? "what should the panel show?" : "what should this window show?"))
      .when(Boolean(this.windows.error), (el) => el.child(div().text_size(12).text_color(t.ansi3).child(this.windows.error ?? "")))
      .child(Input.new(this.input).h(36).px(12).rounded(4).border(1).border_color(t.input).bg(t.chrome).text_size(14).text_color(t.foreground))
      .child(v_flex().flex_1().min_h(0).overflow_y_scrollbar().children(rows.map((r, i) => {
        const on = i === this.at;
        return h_flex().id(`add-${i}`).h(32).pl(6).pr(10).gap(8).items_center().rounded(4).flex_none()
          .when(on, (el) => el.bg(t.accent).text_color(t.accent_foreground))
          .when(!on, (el) => el.hover((s) => s.bg(t.foreground.slice(0, 7) + "1a")))
          .on_click((_e, cx) => this.go(r, cx))
          .child(this.icon(r, on, t))
          .child(div().flex_none().text_size(14).child(r.name))
          .when(Boolean(r.pill), (el) => el.child(div().flex_none().px(6).rounded(999).border(1)
            .border_color(on ? t.accent_foreground : t.border).text_size(11)
            .text_color(on ? t.accent_foreground : t.muted).child(r.pill)))
          .child(div().flex_1().min_w(0).truncate().text_right().text_size(13).text_color(on ? t.accent_foreground : t.muted).child(r.about));
      })))
      .child(h_flex().gap(18).text_size(12).text_color(t.muted)
        .child(hint("esc", "close")).child(hint("⏎", "open")).child(hint("↑↓", "choose")));
  }
}
