// Draws a glisk widget (https://github.com/Calonca/glisk) inside a mod, with
// the glisk the person installed: its program and its mod, mods/glisk. This
// file is the same in every orbit mod that uses it.
//
// herdr loads no file from outside the mod's own folder, so glisk's scripts are
// copied into `.glisk/<their checksum>` in this one (the look's updates leave
// hidden files out of its hash). An updated glisk is a new checksum: views
// opened after it use it.
import { div } from "gpui-kit";
import { v_flex } from "gpui-base";
import { appHome, exec, focused, run, settings, theme } from "herdr";

const EVERY = 30;
const MISSING = "glisk isn't installed: run ./install.sh from github.com/Calonca/glisk";

// Prints the copy's name, the program and the home folder; 3: no glisk.
const FIND = `
src=$1/mods/glisk own=$1/mods/$2/.glisk
[ -f "$src/main.js" ] || exit 3
prog=$(command -v glisk) || prog=$HOME/.local/bin/glisk
[ -x "$prog" ] || exit 3
key=$(cat "$src"/*.js | cksum | cut -d' ' -f1) || exit 1
if [ ! -d "$own/$key" ]; then
  mkdir -p "$own" && new=$(mktemp -d "$own/new.XXXXXX") && cp "$src"/*.js "$new"/ || exit 1
  mv "$new" "$own/$key" 2>/dev/null || rm -rf "$new"
  rm -rf "$own/$key"/new.*
fi
printf '%s\\n%s\\n%s\\n' "$key" "$prog" "$HOME"
`;

// glisk's view, reading its data again every so often and, in the bar, without
// its padding and its full screen. What it uses of glisk's main.js: options(),
// refresh(), resized(), expand(), render(), error, tree.
function shown(Glisk, opts, every, bar, owner) {
  return class extends Glisk {
    init(p, cx) {
      super.init(p, cx);
      owner.view = this;
      if (owner.wanted) owner.takeKeys();
      let since = 0;
      cx.timer.every(every * 1000, (cx) => {
        // One read at a time; one herdr cut off never ends.
        if (!this.opts || (since && Date.now() - since < 20000)) return;
        const mine = since = Date.now();
        cx.spawn(async (cx) => {
          this.error = null;
          try { await this.refresh(cx, true); } catch (e) { this.error = String(e?.message ?? e); cx.notify(); } finally { if (since === mine) since = 0; }
        });
      });
    }

    async options() { return opts; }

    async refresh(...how) {
      const r = await super.refresh(...how);
      owner.onRead?.(this);
      return r;
    }

    expand(cx) { if (!bar) super.expand(cx); }

    resized(size, cx) {
      const back = bar ? 24 * (settings()?.zoom || 1) : 0;
      super.resized({ width: size.width + back, height: size.height + back }, cx);
    }

    render(cx) {
      if (!bar) return super.render(cx);
      if (this.error) return line(this.error);
      return super.render(cx).p(0).justify_center().on_mouse_down("left", (_e, cx) => this.giveBack(cx));
    }

    // glisk takes the keys when pressed: in the bar they go back to the pane
    // that had them, unless a text box of the widget was pressed.
    giveBack(cx) {
      const f = focused();
      if (!f?.pane && !f?.terminal) return this.focus.focus();
      cx.timer.after(50, () => { if (!this.inputs.focused) run("pane.focus", f.pane ? { pane: f.pane } : { terminal: f.terminal }); });
    }
  };
}

function line(text) {
  return v_flex().id("glisk-line").size_full().justify_center().tooltip(text)
    .child(div().truncate().text_size(13).text_color(theme().muted).child(text));
}

// One widget of a mod's: `props` as gliskentry.js gives them, `mod` this mod's
// folder name, `bar`: drawn in the bottom bar. el() is what to draw.
export class GliskWidget {
  constructor(cx, mod, props, bar = false) {
    this.text = "";
    cx.spawn(async (cx) => {
      // Looked for again: it shows once the person installs glisk.
      while (!this.gone && !this.child) {
        try { await this.load(cx, mod, props, bar); } catch (e) { this.text = String(e?.message ?? e); }
        cx.notify();
        if (!this.child) await cx.sleep(10);
      }
    });
  }

  async load(cx, mod, props, bar) {
    const r = await exec("sh", ["-c", FIND, "sh", appHome(), mod]);
    if (r.code === 3) { this.text = MISSING; return; }
    if (r.code !== 0) throw new Error(r.stderr.trim().split("\n")[0] || "couldn't copy glisk's files");
    const [key, program, home] = r.stdout.trim().split("\n");
    const at = (v) => (typeof v === "string" && v.startsWith("~/") ? home + v.slice(1) : v);
    const { default: Glisk } = await import(`${appHome()}/mods/${mod}/.glisk/${key}/main.js`);
    if (this.gone) return;
    const opts = { widget: at(props.widget), data: at(props.data), glisk: program,
      params: props.params && Object.fromEntries(Object.entries(props.params).map(([k, v]) => [k, at(v)])) };
    this.child = cx.new(shown(Glisk, opts, props.every ?? EVERY, bar, this), opts);
  }

  // The keys to the widget, as soon as it is there.
  takeKeys() {
    this.wanted = !this.view;
    this.view?.focus.focus();
  }

  el() {
    return this.child ?? line(this.text);
  }

  release() {
    this.gone = true;
    this.child?.release?.();
    this.child = null;
  }
}
