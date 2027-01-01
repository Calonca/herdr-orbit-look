#!/usr/bin/env python3
"""Regression suite for the orbit look's status bar: real clicks in a sandbox
(scripts/sandbox: a headless Wayland display of its own, on the GPU, its own
app home and herdr core; never the person's display or app), then state checks.

    tools/regress.py            a fresh sandbox (HERDR_APP_SANDBOX, default
                                "regress"), every scenario, a PASS/FAIL table;
                                the sandbox stays up
    tools/regress.py --down     the same, then the sandbox goes
    tools/regress.py -k drag    only scenarios whose name has "drag"
    tools/regress.py --reuse -k drag   on the sandbox the last run left up (same
                                size, scale and zoom): the mods are installed
                                again and reload live, its spaces are kept, no
                                new start; a fresh one (3 s) if there is none
                                or its agents are not as they were at the start

Shots go to $REGRESS_OUT (default /tmp/herdr-regress). Exit 1 if anything fails.

Clicks find their target with the status bar's probe (orbit-status main.js
probe()): shared "orbit.probe" is set in the sandbox's shared.json before it
starts, the pointer sweeps the bar, and each widget and taskbar card records
where it is. Agent states come from OSC 7501 reports printed in the sandbox's
terminals.

Scenarios:
  popup   a click on cpu opens its popup, a second click closes it; a click
          beside it closes it; gpu (with a card to read), ram and
          disk open theirs; "open in pane ⇥"
          opens the same view in the right pane and closes the popup
  order   the taskbar: pinned in pin order, the shown space, those waiting
          (blocked, done), those at work; an idle unpinned space isn't there
  pin     right-click → Pin puts a card first ("orbit.pinned") and shows a pin
          icon in it (the card one line, as tall as before); Unpin takes it out
          again, and the icon
  drag    a card dragged onto another lands in its place, pinned
  symbols each card's symbol is the sidebar's for that space: filled in the
          state's colour for working, blocked, done; empty with no agent and
          once a finished agent was seen (idle)
  tabs    the shown space's accent (the band behind its sidebar row and its
          taskbar card) is its colour, and the text stays white there and in
          the panes' shown tabs, for two spaces, back and forth
  row     the tab row: the first tab's outline is the pane's own left edge, no
          gap before it; showing another tab moves only the outline (every
          icon and label on the same pixels with each tab shown); the outline
          is one line, each of the shown tab's top corners a quarter circle
          as thick as the lines it joins, at zoom 1, 1.2 and 1.4
  tabdrag dragging a tab: a pale grey ghost in its place, a copy at the
          pointer, the bar where it would land, nothing else changed; moved
          in its row and to the other pane's row and back, at the bar's
          place, its terminal the same process; Escape, a drop on the sidebar
          or outside the window: nothing changed, the keys where they were
  keys    a view that takes keys when asked ("focus"), opened or shown by the
          person, gets the next real key, in both panes; the outline is on its
          pane; a press in the left terminal takes the keys back, and nothing
          that happens by itself does
  identity  a space's colour and symbol come from its repository: the same
          repo at another path (as on another machine), a worktree and its
          main checkout, with or without an origin, look the same; another
          repo has its own
  keep    a mod in the right pane keeps running across space switches (its
          init runs once): A -> B -> A, and to a pinned space and back
  split   each space keeps its own split: the divider dragged in A and in B,
          A -> B -> A gives each its own; a space never resized keeps the one
          it had
  fold    a right pane folded away stays folded when a left shell ends (typed
          exit, the row's middle click, tab.close), the shown one or another,
          after another space and back and after a restart of the window;
          its button, or its terminal's tab chosen, brings it back; not
          folded, a left shell that ends leaves the keys in the pane that had
          them
  settings  orbit.settings (ctrl-,) opens Herdr's Settings (its Look), no
          tab of the look's own
  terminal  the layout names no font: settings.json's font and size apply
          (JetBrains Mono 14 there looks as the default); the "terminal"
          option (settings.json, as Settings > Look writes it) shows, the
          layout file stays as installed,
          show, and the copy still hashes as installed
  padding a terminal's cells near its pane's outline at each density: the
          line and the padding on the left (compact [2, 0] < default [4, 0]
          < comfortable [8, 0], all below the old [8, 6] [14, 12] [18, 16]),
          less than a cell more on the right, half a row at the bottom
  spacing nothing between the pane's outline and its content, above or below:
          Files, Changes and a plain mod touch it at the top and the bottom;
          a terminal (in either pane) has half of what whole
          rows leave over above it and half below; at zoom 1, 1.2 and 1.4, in
          each density, tabs at the bottom and on top
  toast   a notify() of each level (info, success, warning, error): with
          notifications "all" each shows (orbit-toast, the layout's "toast");
          with "errors only" (the layout's option, in settings.json) only
          the error shows, the others close at once
  spacedrag  reordering spaces in the sidebar: not picked up before 5 px;
          a pale ghost in the row's place, a copy at the pointer, the bar where
          it would land; Escape moves nothing; a drop takes the row's place; a
          repo dragged takes its worktree along; a click still shows a space
  spacerules  a space dragged over a repo's worktrees gets a bar only before
          the repo or after its last worktree, and lands there; a worktree
          dragged out of its repo gets a bar only among that repo's worktrees;
          its new place among them holds
  firstframe  a worktree's row is indented under its repo's in the first
          frame after switching to another layout and back
  overflow  a tab row of twenty tabs and a taskbar of fourteen pinned
          spaces scroll: the shown one in view (also after another is shown
          from the hidden end, and in a narrower window); an arrow press
          scrolls by about one, held it goes on; the wheel, up and down or
          sideways, scrolls; an arrow only where something is hidden; a row
          of three and a taskbar that fits: no arrows, nothing moved
  bar     the bottom bar's settings file (orbit-bar.json in the app's home):
          none, the bar as it always was; "bar" takes widgets out and puts
          the others in its order, while running; a mod listed in "widgets"
          (the format before "bar" existed) gets a block after the bar's box,
          shows the space in view, and the look still hashes as installed; a
          broken file keeps the bar and says so, a wrong name is said and the
          rest shown; install.sh run again and update.py's own update keep
          the file and the mod's folder, and the widget is back in the bar
  blur    a background picture of the person's own gets a blurred copy, and
          it is what a pane shows behind its content
  glisk   glisk widgets from the settings files, with a stand-in for glisk
          (its program and its mod): none installed, the bar keeps drawing;
          then shown in the bar, in a box after it and in a tab picked from
          the new-window list, the data read again as it changes; install.sh
          again and update.py keep the files and show them
  update  the look's own update card, against a local fake of GitHub's
          latest-release answer and of its archive (never GitHub): the
          installed copy still hashes as installed after the other scenarios
          (the layout the orbit mod rewrites included); no card for the same
          or an older release, the card for a newer one (its notes the first
          bullets), above the status bar and clear of Herdr's update pill and
          of a toast; × remembers the release; "update" replaces the look
          (settings kept) and the card says "Updated to"; "undo" puts the old
          copy back; a changed copy is left alone, the card says so in one
          line and "copy update prompt" copies the prompt; "stop
          notifications" turns the setting off: no card, no request; the
          status bar's update pill is gone
"""
import argparse, hashlib, json, os, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = os.environ.get("HERDR_APP_SANDBOX", "regress")
ROOT = f"/var/tmp/herdr-app-{NAME}"
HOME = f"{ROOT}/home"
OUT = os.environ.get("REGRESS_OUT", "/tmp/herdr-regress")
W, H = (int(v) for v in os.environ.get("REGRESS_SIZE", "1280x706").split("x"))
SCALE = float(os.environ.get("REGRESS_SCALE", "2"))
ZOOM = float(os.environ.get("REGRESS_ZOOM", "1.2"))
CORES = 32
ENV = {**os.environ, "HERDR_APP_SANDBOX": NAME, "SANDBOX_WIDTH": str(int(W * SCALE)),
       "SANDBOX_HEIGHT": str(int(H * SCALE)), "SANDBOX_SCALE": str(SCALE),
       "DO_NOT_TRACK": "1", "HERDR_TELEMETRY": "0"}

results = []


def sb(*args, check=False):
    r = subprocess.run([f"{REPO}/scripts/sandbox", *args], env=ENV, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"sandbox {' '.join(args)}: {r.stderr or r.stdout}")
    return r.stdout


def do(action, args=None):
    out = sb("do", action, json.dumps(args or {}))
    try:
        return json.loads(out)
    except Exception:
        return {}


def win():
    """The window, for x()'s `--window`: the sandbox has the one."""
    return "herdr"


def x(*args):
    """The sandbox's mouse and keyboard (scripts/sandbox input), in logical
    window pixels: the window is at the display's top left, so the
    `--window <id>` of a mousemove needs nothing done."""
    out, args = [], list(args)
    while args:
        a = args.pop(0)
        if a == "--window":
            args.pop(0)
        else:
            out.append(str(a))
    return sb("input", *out, check=True)


def away():
    x("mousemove", "--window", win(), 700, 300)


def click(px, py, button=1):
    x("mousemove", "--window", win(), int(px), int(py), "click", button)


def shared():
    try:
        return json.load(open(f"{HOME}/shared.json"))
    except Exception:
        return {}


def status():
    try:
        return json.loads(sb("status"))
    except Exception:
        return {}


def overlays():
    return status().get("overlays")


def wait(pred, timeout=3.0):
    end = time.time() + timeout
    while time.time() < end:
        v = pred()
        if v:
            return v
        time.sleep(0.04)
    return pred()


def quiet(hold=0.2, timeout=4.0):
    """Until what the mods share (shared.json, written as they react) has held
    still for `hold` seconds: after an action, they have taken it in."""
    def stamp():
        try:
            st = os.stat(f"{HOME}/shared.json")
            return st.st_mtime_ns, st.st_size
        except OSError:
            return None
    end = time.time() + timeout
    last, since = stamp(), time.time()
    while time.time() < end and time.time() - since < hold:
        time.sleep(0.03)
        now = stamp()
        if now != last:
            last, since = now, time.time()


def select(sid):
    """Shows a space, and waits until it and its panes are the shown ones."""
    do("space.select", {"id": sid})
    wait(lambda: status().get("space") == sid)
    quiet()


def check(scenario, case, ok, detail=""):
    results.append((scenario, case, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {scenario:6} {case}{'  — ' + detail if detail and not ok else ''}", flush=True)


def shot(name):
    os.makedirs(OUT, exist_ok=True)
    sb("shot", f"{OUT}/{name}.png")


def bar_y():
    p = shared().get("orbit.probe.status", {})
    if "sidebar" in p:
        return p["sidebar"]["y"] + p["sidebar"]["height"] / 2
    return H - 34 * ZOOM


def sweep():
    y = int(bar_y())
    moves = []
    for px in range(10, W - 10, 12):
        moves += ["mousemove", "--window", win(), px, y, "sleep", 0.003]
    x(*moves)
    away()
    quiet(0.2)
    return shared().get("orbit.probe.status", {})


def cards():
    """The taskbar's space names, left to right (after a sweep)."""
    p = sweep()
    y = bar_y()
    on = [(v["x"], k[5:]) for k, v in p.items() if k.startswith("task:")]
    return [n for _, n in sorted(on)], p


def centre(b):
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2



KEPT = f"{ROOT}/regress.json"
KIND = [W, H, SCALE, ZOOM]


def kept():
    """What a run left in its sandbox for the next: {kind, ids, port, look}."""
    try:
        return json.load(open(KEPT))
    except Exception:
        return {}


RESET = """import { View, div } from "gpui-kit";
import { setShared } from "herdr";
// tools/regress.py --reuse: nothing pinned.
export default class Reset extends View {
  init() { setShared("orbit.pinned", []); }
  render() { return div(); }
}
"""


def look():
    """A hash of what install.sh installs from this repo."""
    h = hashlib.sha256(open(f"{REPO}/keys.json", "rb").read())
    for sub in ("themes", "mods", "layouts"):
        for at, dirs, files in sorted(os.walk(f"{REPO}/{sub}")):
            for f in sorted(files):
                if "__pycache__" not in at:
                    h.update(f"{at}/{f}".encode() + open(f"{at}/{f}", "rb").read())
    return h.hexdigest()


def keep_for_reuse(ids):
    json.dump({"kind": KIND, "ids": ids, "port": FAKE.port, "look": look()}, open(KEPT, "w"))


def reuse():
    """The spaces of the sandbox that is up, as they are but for what is quick
    to put back: this repo's mods (which reload live), no overlay, nothing
    pinned, no other spaces. None when there is none up (or of another size,
    without those spaces or with their agents in other states)."""
    if kept().get("kind") != KIND or kept().get("port") != FAKE.port:
        return None
    ids = {k: tuple(v) for k, v in kept()["ids"].items()}
    there = {s["id"]: s for s in json.loads(sb("ls") or "{}").get("spaces", [])}
    states = {t["terminal"]: t["status"] for s in there.values() for b in s["tabs"] for t in b["terminals"]}
    if not {v[0] for v in ids.values()} <= set(there) or \
            [states.get(ids[n][1]) for n in ("working", "blocked", "done")] != ["working", "blocked", "done"]:
        return None
    if kept().get("look") != look():
        subprocess.run([f"{REPO}/install.sh"], env={**os.environ, "HERDR_APP_HOME": HOME}, check=True, stdout=subprocess.DEVNULL)
        quiet(1)
        keep_for_reuse(ids)
    x("mouseup", 1)
    for sid in set(there) - {v[0] for v in ids.values()}:
        do("space.close", {"id": sid, "confirmed": True})
    do("space.select", {"id": ids["shown"][0]})
    for _ in range(4):
        if not overlays():
            break
        x("key", "Escape")
        wait(lambda: not overlays(), 0.5)
    if shared().get("orbit.pinned"):
        tab = do("tab.new", {"mod": "regress-reset"}).get("tab")
        wait(lambda: not shared().get("orbit.pinned"))
        do("tab.close", {"id": tab, "confirmed": True})
    quiet()
    return ids


def setup():
    sb("down")
    os.makedirs(HOME, exist_ok=True)
    json.dump({"frame.welcomed": "skipped", "layout": "orbit", "orbit.probe": True, "orbit.probe.cores": CORES,
               "orbit.update.api": FAKE.url},
              open(f"{HOME}/shared.json", "w"))
    json.dump({"zoom": ZOOM, "telemetry": False}, open(f"{HOME}/settings.json", "w"))
    # Herdr's "What's new" already seen: it would cover the window.
    version = subprocess.run([os.environ.get("HERDR_APP_BIN", "herdr-app"), "--version"], capture_output=True, text=True).stdout.split()[-1:]
    if version:
        json.dump({"last_run": version[0], "presented": version}, open(f"{HOME}/update-notes.json", "w"))
    os.makedirs(f"{HOME}/mods/regress-reset", exist_ok=True)
    open(f"{HOME}/mods/regress-reset/main.js", "w").write(RESET)
    open(f"{HOME}/mods/regress-reset/mod.json", "w").write('{ "place": "none" }')
    sb("up", check=True)
    quiet(0.5)
    return spaces()


def report(term, state):
    """The pretend agent (tools/report-state.sh) in that terminal reports it."""
    sb("hc", "keys", term, *state, "enter")
    wait(lambda: f'"state":"{state}"' in sb("hc", "get", term))


def choose_options(**values):
    path = f"{HOME}/settings.json"
    s = json.load(open(path))
    s.setdefault("layouts", {}).setdefault("orbit", {}).update(values)
    json.dump(s, open(path, "w"), indent=2)
    quiet(0.5)


def options():
    return json.load(open(f"{HOME}/settings.json")).get("layouts", {}).get("orbit", {})


def notifications(which):
    choose_options(notifications=which)


def spaces():
    """The five spaces, three with an agent: at work, blocked, and one that
    finished unseen. Only "shown" is looked at."""
    ids = {}
    for n in ["idle", "working", "blocked", "done", "shown"]:
        argv = {} if n == "shown" else {"argv": [f"{REPO}/tools/report-state.sh"]}
        r = do("space.new", {"name": n, "folder": "/tmp", **argv})
        ids[n] = (r.get("space"), r.get("terminal"))
    notifications("errors")  # no toast for the one that finishes
    select(ids["shown"][0])
    report(ids["blocked"][1], "blocked")
    if wait(overlays, 2):  # its toast: a click closes it (and goes there)
        click(W - 60 * ZOOM, H - 50 * ZOOM)
        wait(lambda: not overlays())
        away()
    select(ids["shown"][0])
    report(ids["working"][1], "working")
    report(ids["done"][1], "working")
    report(ids["done"][1], "idle")
    quiet()
    notifications("all")
    keep_for_reuse(ids)
    return ids



def grab(name):
    from PIL import Image
    shot(name)
    return Image.open(f"{OUT}/{name}.png").convert("RGB")


def still(name, box=None, timeout=3.0):
    """A shot once two in a row are the same there (logical `box`; the whole
    window above the bar without one: the bar's figures never hold still)."""
    box = [int(v * SCALE) for v in box or (0, 8, W, bar_y() - 22 * ZOOM)]
    end, last = time.time() + timeout, None
    while True:
        img = grab(name)
        part = img.crop(box).tobytes()
        if part == last or time.time() > end:
            return img
        last = part
        time.sleep(0.1)


def opened_rect(before, after, anchor=None):
    """Where something new appeared between two shots, above the bar (the
    bar's own figures change every second), in logical window pixels. With
    `anchor`: only the run of changed columns that holds the anchor's left
    edge (a toast elsewhere doesn't count)."""
    from PIL import ImageChops
    top = int(8 * SCALE)
    bottom = int((bar_y() - 22 * ZOOM) * SCALE)
    box = (0, top, before.width, bottom)
    diff = ImageChops.difference(before.crop(box), after.crop(box)).convert("L").point(lambda v: 255 if v > 24 else 0)
    if anchor:
        cols = [diff.crop((c, 0, c + 1, diff.height)).getbbox() is not None for c in range(diff.width)]
        a = min(max(0, int(anchor["x"] * SCALE)), diff.width - 1)
        on = [c for c, v in enumerate(cols) if v]
        if not on:
            return None
        c0 = min(on, key=lambda c: abs(c - a))
        lo = hi = c0
        while lo > 0 and cols[lo - 1]:
            lo -= 1
        while hi < diff.width - 1 and cols[hi + 1]:
            hi += 1
        diff = diff.crop((lo, 0, hi + 1, diff.height))
        bb = diff.getbbox()
        bb = bb and (bb[0] + lo, bb[1], bb[2] + lo, bb[3])
    else:
        bb = diff.getbbox()
    if not bb:
        return None
    return {"x": bb[0] / SCALE, "y": (bb[1] + top) / SCALE, "width": (bb[2] - bb[0]) / SCALE, "height": (bb[3] - bb[1]) / SCALE}


def placed_above(scenario, what, rect, anchor, width):
    """The popup's rect sits just above `anchor`: its bottom 6 above it, its
    left edge at the anchor's (or kept inside the window)."""
    if not rect:
        check(scenario, f"{what}: it shows", False, "nothing appeared above the bar")
        return
    want_x = max(8, min(anchor["x"], W - width * ZOOM - 8))
    bottom = rect["y"] + rect["height"]
    check(scenario, f"{what}: just above it", anchor["y"] - 14 <= bottom <= anchor["y"], f"bottom {bottom}, anchor top {anchor['y']}")
    check(scenario, f"{what}: at its left edge, in the window", abs(rect["x"] - want_x) <= 4 and rect["x"] + rect["width"] <= W,
          f"rect {rect}, want x {want_x}")


def popup(ids):
    for _ in range(10):
        _, p = cards()
        if all(w in p for w in ["cpu", "ram", "disk"]):
            break
    for w in ["cpu", "ram", "disk"]:
        if w not in p:
            check("popup", f"{w} widget found", False, "not probed")
            return
    rects = {}
    for w in [w for w in ["cpu", "gpu", "ram", "disk"] if w in p]:
        before = grab(f"popup-{w}-0")
        click(*centre(p[w]))
        check("popup", f"{w} opens", wait(lambda: overlays() == ["orbit-dialogs"]), str(overlays()))
        away()
        quiet()
        rects[w] = opened_rect(before, still(f"popup-{w}"), p[w])
        placed_above("popup", w, rects[w], p[w], 300)
        click(*centre(p[w]))
        check("popup", f"{w}: a second click closes it", wait(lambda: overlays() == []), str(overlays()))
        quiet()
    cx, cy = centre(p["cpu"])
    edge = lambda img: img.getpixel((int((p["cpu"]["x"] + 3) * SCALE), int(cy * SCALE)))
    away()
    quiet()
    plain = edge(grab("popup-plain"))
    click(cx, cy)
    wait(lambda: overlays() == ["orbit-dialogs"])
    quiet()
    r = rects["cpu"]
    if r:
        moves = []
        for yy in range(int(r["y"]) + 4, int(r["y"] + r["height"]) - 2, 6):
            for xx in range(int(r["x"]) + 6, int(r["x"] + r["width"]) - 6, 40):
                moves += ["mousemove", "--window", win(), xx, yy]
        for i in range(0, len(moves), 400):
            x(*moves[i:i + 400])
        quiet()
        st = shared().get("orbit.probe.stat", {})
        rows = [st.get(f"core:{n}") for n in range(CORES)]
        missing = [n for n, b in enumerate(rows) if not b]
        cut = [n for n, b in enumerate(rows) if b and not (r["y"] - 1 <= b["y"] and b["y"] + b["height"] <= r["y"] + r["height"] + 1)]
        check("popup", f"cpu: all {CORES} cores' rows, none cut", not missing and not cut, f"missing {missing}, cut {cut}")
    click(cx, cy)
    wait(lambda: overlays() == [])
    quiet()
    click(cx, cy)
    wait(lambda: overlays() == ["orbit-dialogs"])
    click(W / 2, 200)
    away()
    check("popup", "a click beside closes", wait(lambda: overlays() == []), str(overlays()))
    # (orbit-status sees that at its next sample, 1.5 s after the opening at
    # the earliest: the widget's own background goes.)
    wait(lambda: edge(grab("popup-closed")) == plain, 6)
    click(cx, cy)
    check("popup", "then one click opens it again", wait(lambda: overlays() == ["orbit-dialogs"]), str(overlays()))
    quiet()
    if r:
        click(r["x"] + r["width"] - 50 * ZOOM, r["y"] + 24 * ZOOM)
    mods = lambda: [m for m in shared().get("orbit.sides", {}).get("mods", []) if (m.get("props") or {}).get("stat") == "cpu"]
    check("popup", "open in pane: the view in a pane", wait(mods), json.dumps(shared().get("orbit.sides", {}).get("mods")))
    check("popup", "open in pane: the popup closes", wait(lambda: overlays() == []), str(overlays()))
    shot("popup-pinned")


def order(ids):
    names, _ = cards()
    want = ["shown", "blocked", "done", "working"]
    want_alt = ["shown", "done", "blocked", "working"]
    check("order", "shown, waiting, at work; idle left out", names in (want, want_alt), f"{names}")
    check("order", "waiting: most recent first", names == want_alt, f"{names}")
    shot("order")


def menu_click(card, item=0, scenario=None):
    """Right-clicks a card and picks the menu's item; with `scenario`, also
    checks the menu opened just above that card."""
    away()
    quiet()
    before = still("menu-0")
    click(*centre(card), button=3)
    wait(lambda: overlays() == ["orbit-dialogs"])
    away()
    r = opened_rect(before, still("menu"), card)
    if scenario:
        placed_above(scenario, "its menu", r, card, 160)
    if r:
        click(r["x"] + 40, r["y"] + (5 + 15 + 31 * item) * ZOOM)
    wait(lambda: overlays() == [])
    quiet()


def pin(ids):
    names, p = cards()
    plain = p["task:working"]
    menu_click(p["task:working"], scenario="pin")
    check("pin", "Pin stores it", wait(lambda: shared().get("orbit.pinned") == [ids["working"][0]]), str(shared().get("orbit.pinned")))
    names, p = cards()
    check("pin", "a pinned card leads", names[:1] == ["working"], str(names))
    card, icon = p["task:working"], p.get("pin:working")
    inside = icon and card["x"] < icon["x"] and icon["x"] + icon["width"] <= card["x"] + card["width"] \
        and card["y"] <= icon["y"] and icon["y"] + icon["height"] <= card["y"] + card["height"]
    check("pin", "a pinned card has the pin icon, inside it", inside, f"card {card} icon {icon}")
    check("pin", "the pin makes it wider, not taller", card["width"] > plain["width"] + 10 and card["height"] == plain["height"],
          f"before {plain} after {card}")
    others = [k for k in p if k.startswith("task:") and k != "task:working"]
    check("pin", "unpinned cards: their usual size", all(p[k]["height"] == plain["height"] for k in others), str(others))
    shot("pinned")
    menu_click(p["task:working"], scenario="pin")
    check("pin", "Unpin takes it out", wait(lambda: shared().get("orbit.pinned") == []), str(shared().get("orbit.pinned")))
    names, p = cards()
    check("pin", "unpinned, its group's place again", names[-1:] == ["working"], str(names))
    check("pin", "unpinned: no pin icon (its old size again)", abs(p["task:working"]["width"] - plain["width"]) < 1, f"{p['task:working']} vs {plain}")


def drag(ids):
    names, p = cards()
    a, b = p[f"task:{names[-1]}"], p[f"task:{names[0]}"]
    (ax, ay), (bx, by) = centre(a), centre(b)
    x("mousemove", "--window", win(), int(ax), int(ay), "mousedown", 1, "sleep", 0.2,
      "mousemove", "--window", win(), int((ax + bx) / 2), int(ay), "sleep", 0.2,
      "mousemove", "--window", win(), int(bx), int(by), "sleep", 0.4)
    shot("drag-over")
    x("mouseup", 1)
    moved = names[-1]
    check("drag", "the moved card is pinned", wait(lambda: shared().get("orbit.pinned") == [ids[moved][0]]), str(shared().get("orbit.pinned")))
    after, _ = cards()
    check("drag", "it lands where dropped", after[:1] == [moved], str(after))
    names, p = cards()
    a, b = p[f"task:{names[-1]}"], p[f"task:{names[0]}"]
    (ax, ay), (bx, by) = centre(a), centre(b)
    x("mousemove", "--window", win(), int(ax), int(ay), "mousedown", 1, "sleep", 0.2,
      "mousemove", "--window", win(), int(bx), int(by), "sleep", 0.3, "mouseup", 1)
    second = names[-1]
    check("drag", "dropped in front of a pinned card: both pinned, in that order",
          wait(lambda: shared().get("orbit.pinned") == [ids[second][0], ids[moved][0]]), str(shared().get("orbit.pinned")))
    shot("drag-done")


def settings(ids):
    select(ids["shown"][0])
    do("orbit.settings")
    check("settings", "opens Herdr's Settings", wait(lambda: "frame-settings" in (overlays() or [])), str(overlays()))
    check("settings", "no tab of the look's own", not [m for m in shared().get("orbit.sides", {}).get("mods", [])
                                                       if (m.get("props") or {}).get("dialog") == "settings"])
    shot("settings")
    do("overlay.close", {})
    wait(lambda: "frame-settings" not in (overlays() or []))


PADDING = {"compact": (2, 0), "default": (4, 0), "comfortable": (8, 0)}
OLD_PADDING = {"compact": (8, 6), "default": (14, 12), "comfortable": (18, 16)}


def cell_gaps(name):
    """A shot's green terminal (tools/fill-cells.sh) against its pane's outline,
    found from the left tab row's place (shared "orbit.places": the outline's
    left and right edges and its tab line): {left, right, bottom} in logical
    pixels, or None while the green doesn't fill its pane yet (its program
    redraws on a resize)."""
    img = grab(name)
    px = img.load()
    green = lambda p: p[1] > 200 and p[0] < 60 and p[2] < 60
    xs = [x for x in range(img.width) if green(px[x, img.height // 2])]
    tabs = shared().get("orbit.places", {}).get("left-tabs")
    if len(xs) < 100 or not tabs:
        return None
    ys = [y for y in range(img.height) if green(px[(xs[0] + xs[-1]) // 2, y])]
    return {"left": xs[0] / SCALE - tabs["x"], "right": tabs["x"] + tabs["width"] - (xs[-1] + 1) / SCALE,
            "bottom": tabs["y"] - (ys[-1] + 1) / SCALE}


def padding(ids):
    """A terminal's cells sit close to its pane's outline, a little further at
    each step from compact to comfortable, and closer than before the padding
    was reduced. Left: the outline's line and the padding (herdr puts the
    columns' leftover on the right, the rows' half above and half below), so
    it grows with the padding; right and bottom add less than a cell and less
    than half a row."""
    r = do("space.new", {"name": "padding", "folder": "/tmp", "argv": [f"{REPO}/tools/fill-cells.sh"]})
    sid = r.get("space")
    line = 2 * ZOOM
    cell_w, cell_h = 0.65 * 14 * ZOOM, 1.15 * 1.3 * 14 * ZOOM
    gaps = {}
    try:
        for d in ["compact", "default", "comfortable"]:
            choose_options(density=d)
            wait(lambda: shared().get("orbit.look", {}).get("padding") == list(PADDING[d]), 5)
            quiet()
            pad_x = PADDING[d][0] * ZOOM
            settled = lambda g: g if g and min(g.values()) >= 0 and g["right"] <= line + pad_x + cell_w + 1 else None
            # (Twice the same: the window has drawn the new padding.)
            twice = lambda: (lambda a: a if a and a == settled(cell_gaps(f"padding-{d}")) else None)(settled(cell_gaps(f"padding-{d}")))
            fresh = lambda: (lambda g: g if g and g not in gaps.values() else None)(twice())
            g = wait(fresh, 8) or cell_gaps(f"padding-{d}")
            gaps[d] = g
    finally:
        choose_options(density="comfortable")
        if sid:
            do("space.close", {"id": sid, "confirmed": True})
        quiet()
    said = json.dumps({d: g and {k: round(v, 1) for k, v in g.items()} for d, g in gaps.items()}) + f" (zoom {ZOOM})"
    check("padding", "the filled terminal shows at every density", all(gaps.values()), said)
    if not all(gaps.values()):
        return
    for d, g in gaps.items():
        (pad_x, pad_y), (old_x, _) = (v * ZOOM for v in PADDING[d]), OLD_PADDING[d]
        check("padding", f"{d}: left is the line and the padding", abs(g["left"] - (line + pad_x)) <= 1.5, said)
        check("padding", f"{d}: closer than before ({old_x} at zoom 1)", g["left"] < line + old_x * ZOOM - 1, said)
        check("padding", f"{d}: right under a cell more", 0 <= g["right"] <= line + pad_x + cell_w + 1, said)
        check("padding", f"{d}: bottom under half a row more", 0 <= g["bottom"] <= pad_y + cell_h / 2 + 1, said)
    left = [gaps[d]["left"] for d in ["compact", "default", "comfortable"]]
    check("padding", "it grows from compact to default to comfortable", left[0] < left[1] < left[2], said)
    print(f"      gaps: {said}", flush=True)


def set_zoom(z):
    path = f"{HOME}/settings.json"
    st = json.load(open(path))
    json.dump({**st, "zoom": z}, open(path, "w"))
    wait(lambda: abs(status().get("zoom", 0) - z) < 0.01, 5)
    quiet()


FILLER = """import { View, div } from "gpui-kit";
// tools/regress.py: fills its pane with one colour.
export default class Filler extends View { render() { return div().size_full().bg("#ff00ff"); } }
"""


def edge_gaps(img, sid, side, top):
    """Where a shown pane's outline is, in screen pixels: `first` and `last`,
    the rows just inside it above and below, read down one column of the shot
    (`col`, beside the right corner: the shown tab has no tab line); `left`, the
    line's width at its left edge, `x0` (shared "orbit.places" is within a
    pixel or two of it). The pane has the keys, so its line is the space's
    colour. None when there is no such outline."""
    import math
    place = shared().get("orbit.places", {}).get(f"{side}-tabs")
    if not place:
        return None
    px = img.load()
    near = lambda a, b, d=12: math.dist(a, b) <= d
    z = current_zoom()
    x0, x1 = round(place["x"] * SCALE), min(img.width, round((place["x"] + place["width"]) * SCALE))
    row_y, row_h = round(place["y"] * SCALE), round(place["height"] * SCALE)
    mid = (img.height * 2) // 5
    hex_ = shared().get("orbit.identity", {}).get(sid, {}).get("color", "#000000")
    line = tuple(int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    x0 = next((x for x in range(max(0, x0 - 8), x0 + 9) if near(px[x, mid], line)), None)
    if x0 is None:
        return None
    x = x0
    while near(px[x, mid], line) and x < x1:
        x += 1
    col = x1 - round(30 * z * SCALE)
    y0, y1 = (row_y, img.height - 1) if top else (0, row_y + row_h)
    ys = [y for y in range(y0, y1) if near(px[col, y], line)]
    up = [y for y in ys if y < mid]
    down = [y for y in ys if y > mid]
    if not up or not down:
        return None
    return {"line": line, "left": x - x0, "x0": x0, "x1": x1, "col": col, "first": up[-1] + 1, "last": down[0] - 1, "px": px, "near": near, "mid": mid}


def current_zoom():
    return json.load(open(f"{HOME}/settings.json")).get("zoom", 1)


def spacing(ids):
    os.makedirs(f"{HOME}/mods/regress-filler", exist_ok=True)
    open(f"{HOME}/mods/regress-filler/main.js", "w").write(FILLER)
    open(f"{HOME}/mods/regress-filler/mod.json", "w").write('{ "place": "none" }\n')
    time.sleep(1.5)
    cells = {"argv": [f"{REPO}/tools/fill-cells.sh"]}
    r = do("space.new", {"name": "spacing", "folder": REPO, **cells})
    sid, tab = r.get("space"), r.get("tab")
    time.sleep(2)
    sides = lambda: shared().get("orbit.sides", {})
    mine = lambda: [m["id"] for m in sides().get("mods", []) if m["space"] == sid]
    right = lambda i: lambda: sb("do", "orbit.show " + json.dumps({"space": sid, "side": "right", "id": i}))
    left = lambda i: lambda: do("tab.select", {"id": i})
    shows = [("left", "terminal", left(tab))]
    try:
        for mod in ("files", "changes", "regress-filler"):
            had = mine()
            sb("do", "orbit.new-mod " + json.dumps({"space": sid, "side": "right", "title": mod[0], "mod": mod}))
            new = wait(lambda: [m for m in mine() if m not in had], 5)
            shows.append(("right", mod, right(new[0] if new else None)))
        had = set(sides().get("right", {}).values())
        sb("do", "orbit.new-terminal " + json.dumps({"space": sid, "side": "right", "extra": cells}))
        new = wait(lambda: set(sides().get("right", {}).values()) - had, 8)
        shows.append(("right", "terminal", right(f"rt-{next(iter(new), None)}")))
        own = do("tab.new", {"space": sid, "mod": "regress-filler"}).get("tab")
        shows.append(("left", "regress-filler", left(own)))
        time.sleep(1)
        spacing_cases(sid, shows)
    finally:
        choose_options(density="comfortable", tabs="bottom")
        set_zoom(ZOOM)
        if sid:
            do("space.close", {"id": sid, "confirmed": True})
        do("space.select", {"id": ids["shown"][0]})
        time.sleep(1)


def spacing_cases(sid, shows):
    green = lambda p: p[1] > 200 and p[0] < 60 and p[2] < 60
    said = []

    def gaps(g, what):
        """The rows between the outline and the pane's content: a terminal's
        green cells, or a view's own edge (its colour as at the left)."""
        px, near = g["px"], g["near"]
        if what == "terminal":
            ys = [y for y in range(g["first"], g["last"] + 1) if green(px[(g["x0"] + g["x1"]) // 2, y])]
        else:
            edge = px[g["x0"] + g["left"], g["mid"]]
            ys = [y for y in range(g["first"], g["last"] + 1) if near(px[g["col"], y], edge)]
        return (ys[0] - g["first"], g["last"] - ys[-1]) if ys else None

    for z in (1, 1.2, 1.4):
        set_zoom(z)
        cell = 1.15 * 1.3 * 14 * z * SCALE
        for tabs in ("bottom", "top"):
            for d in PADDING:
                choose_options(density=d, tabs=tabs)
                wait(lambda: (lambda L: L.get("padding") == list(PADDING[d]) and L.get("top") == (tabs == "top"))(shared().get("orbit.look", {})), 5)
                time.sleep(1)
                row = {}
                for side, what, show in shows:
                    show()
                    sb("do", "orbit.focus " + json.dumps({"side": side}))
                    ok = (lambda r: bool(r) and abs(r[0] - r[1]) <= 2 * SCALE and sum(r) < cell) if what == "terminal" else (lambda r: r == (0, 0))
                    got = None
                    # A resize, and the pane's program's redraw, take a moment.
                    for _ in range(8):
                        time.sleep(0.5)
                        g = edge_gaps(grab(f"spacing-{z}-{tabs}-{d}-{side}-{what}"), sid, side, tabs == "top")
                        got = g and gaps(g, what)
                        if ok(got):
                            break
                    row[f"{side} {what}"] = got
                    if g:
                        # The left side, between the rounded end's curve and the tab line.
                        curve = round((shared()["orbit.look"]["radius"] + 2) * z * SCALE / 2) + 1
                        rows = range(g["first"], g["last"] + 1 - curve) if tabs == "top" else range(g["first"] + curve, g["last"] + 1)
                        off = [y for y in rows if not g["near"](g["px"][g["x0"] + 1, y], g["line"], 30)]
                        if off:
                            check("spacing", f"zoom {z}, tabs {tabs}, {d}: the {side} pane's side is unbroken", False, f"rows {off[:5]}")
                    said_so = "has only what whole rows leave over" if what == "terminal" else "touches the outline above and below"
                    check("spacing", f"zoom {z}, tabs {tabs}, {d}: {side} {what} {said_so}", ok(got), f"rows of pixels {got}")
                said.append(f"zoom {z}, tabs {tabs}, {d}: {row}")
    print("      rows of pixels above and below:\n" + "\n".join("      " + s for s in said), flush=True)


COUNTER = """import { View, div } from "gpui-kit";
import { shared, setShared, props } from "herdr";
// tools/regress.py: counts how often a copy starts (init), by its props.tag.
export default class Counter extends View {
  init() {
    const tag = props()?.tag ?? "?";
    const all = shared("regress.inits") ?? {};
    setShared("regress.inits", { ...all, [tag]: (all[tag] ?? 0) + 1 });
  }
  render() { return div().size_full().child(`counter ${props()?.tag}`); }
}
"""


NOTIFIER = """import { View, div } from "gpui-kit";
import { props, notify, run } from "herdr";
// tools/regress.py: posts a notify() of props.level.
export default class Notifier extends View {
  init() {
    const p = props() ?? {};
    if (p.level) notify({ title: `${p.level} toast`, body: `a ${p.level} notification from the regression suite`, level: p.level, timeout: 1500 });
  }
  render() { return div().size_full().child("notifier"); }
}
"""

LEVELS = ["info", "success", "warning", "error"]


def terminal(ids):
    """The terminals' font and size come from settings.json (the layout names
    none); their background from the layout's "terminal" option, which
    leaves the layout file (and the update hash) as it was."""
    select(ids["shown"][0])
    root = lambda: json.load(open(f"{HOME}/layouts/orbit.json"))
    check("terminal", "the layout names no font or size", not {"font", "font_size"} & set(root()), str(sorted(root())))

    def change(c):
        choose_options(**c)

    def terms(name, other=None):
        """The panes, still; with `other`, once they are not as in it (or
        that takes too long)."""
        box = (420 * ZOOM, 0, W, H - 60 * ZOOM)
        crop = lambda: still(name, box).crop([int(v * SCALE) for v in box])
        img = crop()
        end = time.time() + 2
        while other and same(img, other) and time.time() < end:
            img = crop()
        return img

    def same(a, b):
        from PIL import ImageChops
        return ImageChops.difference(a, b).getbbox() is None

    # (Its cursor hidden: it blinks, the window has the keyboard.)
    sb("hc", "send", ids["shown"][1], "printf '\\033[?25l'")
    for i in range(4):
        sb("hc", "send", ids["shown"][1], f"echo line {i} of the regression suite's terminal text")
    wait(lambda: "line 3" in sb("hc", "read", ids["shown"][1]))
    default = terms("terminal-default")
    shown = default
    for op in ["solid", "clear"]:
        c = {"terminal": op}
        change(c)
        got = lambda: shared().get("orbit.look", {}).get("opacity")
        check("terminal", f"{json.dumps(c)}: taken in", wait(lambda: got() == {"solid": 1, "clear": 0}[op]), str(got()))
        ok, v = installed_ok()
        check("terminal", f"{json.dumps(c)}: still hashes as installed", ok and v == INSTALLED, str(v))
        img = terms(f"terminal-opacity-{op}", shown)
        shown = img
        check("terminal", f"{json.dumps(c)}: {'as before' if op == 'clear' else 'shows'}", same(img, default) == (op == "clear"))

    base = json.load(open(f"{HOME}/settings.json"))
    def fonts(extra, name, other=None):
        json.dump({**base, **extra}, open(f"{HOME}/settings.json", "w"))
        time.sleep(0.5)  # nothing says the app has read it when it changes nothing
        return terms(name, other)
    check("terminal", "settings.json JetBrains Mono 14: as the default (0.5.0's)",
          same(fonts({"font": "JetBrains Mono", "font_size": 14}, "terminal-font-14"), default))
    check("terminal", "settings.json Geist Mono 20: applies",
          not same(fonts({"font": "Geist Mono", "font_size": 20}, "terminal-font-20", default), default))
    json.dump(base, open(f"{HOME}/settings.json", "w"))
    sb("hc", "send", ids["shown"][1], "printf '\\033[?25h'")


def toast(ids):
    os.makedirs(f"{HOME}/mods/regress-notify", exist_ok=True)
    open(f"{HOME}/mods/regress-notify/main.js", "w").write(NOTIFIER)
    open(f"{HOME}/mods/regress-notify/mod.json", "w").write('{ "place": "none" }')
    check("toast", "the layout names orbit-toast", json.load(open(f"{HOME}/layouts/orbit.json")).get("toast") == "orbit-toast")
    select(ids["shown"][0])

    def run_mod(props, then=lambda: None):
        r = do("tab.new", {"mod": "regress-notify", "props": props})
        quiet(0.2)
        then()
        if r.get("tab"):
            do("tab.close", {"id": r["tab"], "confirmed": True})

    toasts = lambda: [o for o in overlays() or [] if o == "orbit-toast"]
    for setting in ["all", "errors"]:
        notifications(setting)
        for level in LEVELS:
            wait(lambda: not toasts(), 8)
            def look():
                shown = bool(wait(toasts, 0.7))
                want = setting == "all" or level == "error"
                check("toast", f"{setting}: {level} {'shows' if want else 'closes at once'}", shown == want, str(overlays()))
                still(f"toast-{setting}-{level}")
            run_mod({"level": level}, look)
    wait(lambda: not toasts(), 8)
    notifications("all")


def keep(ids):
    os.makedirs(f"{HOME}/mods/regress-counter", exist_ok=True)
    open(f"{HOME}/mods/regress-counter/main.js", "w").write(COUNTER)
    open(f"{HOME}/mods/regress-counter/mod.json", "w").write('{ "place": "none" }\n')
    time.sleep(0.5)  # the app finds it
    a, b = ids["shown"][0], ids["working"][0]
    select(a)
    run_name = "orbit.new-mod " + json.dumps({"space": a, "side": "right", "title": "counter", "mod": "regress-counter", "props": {"tag": "A"}})
    inits = lambda: shared().get("regress.inits", {}).get("A", 0)
    before = inits()
    sb("do", run_name)
    check("keep", "the mod starts in the right pane", wait(lambda: inits() > before, 5), str(shared().get("regress.inits")))
    quiet(1)
    start = inits()
    for target in [b, a, b, a]:
        select(target)
    check("keep", "A -> B -> A twice: it never starts again", inits() == start, f"inits {start} -> {inits()}")
    select(ids["blocked"][0])
    select(a)
    check("keep", "to another space and back: still the same copy", inits() == start, f"inits {start} -> {inits()}")
    shot("keep")


def split(ids):
    """Each space keeps its own split: the divider between the panes dragged
    in A (left wider) and B (left narrower), 60 px each, inside the panes'
    minimums (a drag past one lands a moment later at it), then A -> B -> A. Where the panes
    are is read from the tab rows' places (shared "orbit.places")."""
    os.makedirs(f"{HOME}/mods/regress-counter", exist_ok=True)
    open(f"{HOME}/mods/regress-counter/main.js", "w").write(COUNTER)
    open(f"{HOME}/mods/regress-counter/mod.json", "w").write('{ "place": "none" }\n')
    time.sleep(0.5)  # the app finds it
    a, b, other = ids["shown"][0], ids["working"][0], ids["blocked"][0]
    left = lambda: (shared().get("orbit.places", {}).get("left-tabs") or {}).get("width", 0)
    def still():
        """The left pane's width once it holds still (a drag settles)."""
        quiet(0.5, 10)
        return left()
    def drag_by(dx):
        pl = shared().get("orbit.places", {})
        l, r = pl.get("left-tabs"), pl.get("right-tabs")
        if not l or not r:
            return False
        gx = (l["x"] + l["width"] + r["x"]) / 2
        y = l["y"] - 120
        to = gx + dx
        x("mousemove", "--window", win(), int(gx), int(y), "mousedown", 1)
        for i in range(1, 9):
            x("mousemove", "--window", win(), int(gx + (to - gx) * i / 8), int(y))
            time.sleep(0.05)
        x("mouseup", 1)
        away()
        return True
    for sp, tag in [(a, "A"), (b, "B"), (other, "C")]:
        select(sp)
        sb("do", "orbit.new-mod " + json.dumps({"space": sp, "side": "right", "title": "split", "mod": "regress-counter", "props": {"tag": "split" + tag}}))
        quiet(0.5)
    select(a)
    base = left()
    check("split", "both panes shown", wait(lambda: drag_by(60), 3), str(shared().get("orbit.places")))
    wait(lambda: left() > base + 40, 6)
    wide = still()
    near = lambda want: wait(lambda: abs(left() - want) <= 2, 6)
    do("space.select", {"id": b})
    check("split", "a space never resized has the split it had", near(base), f"{left()} vs {base}")
    quiet()
    drag_by(-60)
    wait(lambda: left() < base - 40, 6)
    narrow = still()
    nodes = lambda: json.load(open(f"{HOME}/layouts/.state/orbit.json")).get("nodes", {})
    kept = lambda sp: (shared().get("orbit.splits") or {}).get("spaces", {}).get(sp)
    at_b = (nodes().get("left-frame"), nodes().get("right-frame"), kept(b))
    check("split", "the drags took (A wide, B narrow)", wide > base + 40 and narrow < base - 40, f"base {base} A {wide} B {narrow}")
    seen = []
    for sp, want in [(a, wide), (b, narrow), (a, wide)]:
        do("space.select", {"id": sp})
        seen.append((bool(near(want)), left(), want, nodes().get("left-frame"), kept(sp)))
    check("split", "A -> B -> A: each keeps its own", all(v[0] for v in seen), f"{seen} B after its drag: {at_b}")
    do("space.select", {"id": other})
    check("split", "another space, never resized: the split it had", near(base), f"{left()} vs {base}")
    select(a)
    shot("split")


def fold(ids):
    """The right pane's terminal is a tab of the space too, after the left
    pane's: the one Herdr goes to when the left tab before it closes."""
    sides = lambda: shared().get("orbit.sides", {})
    orbit = lambda what, **args: (do(f"orbit.{what} " + json.dumps(args)), quiet(0.5))
    is_open = lambda: "right-tabs" in shared().get("orbit.places", {})
    tabs_of = lambda sid: next(s["tabs"] for s in json.loads(sb("ls"))["spaces"] if s["id"] == sid)
    on_right = lambda sid: [t["id"] for t in tabs_of(sid) if t["id"] in sides().get("right", {})]
    on_left = lambda sid: [t["id"] for t in tabs_of(sid) if t["id"] not in sides().get("right", {})]
    shown = lambda sid: next((t["id"] for t in tabs_of(sid) if t["active"]), None)

    def make(folded=True):
        sid = do("space.new", {"name": "fold", "folder": "/tmp"})["space"]
        select(sid)
        first = on_left(sid)[0]
        orbit("new-terminal", space=sid, side="right")
        wait(lambda: is_open() and on_right(sid), 6)
        orbit("new-terminal", space=sid, side="left")
        wait(lambda: len(on_left(sid)) == 2, 6)
        if folded:
            orbit("split")
            wait(lambda: not is_open(), 6)
        time.sleep(1)
        return sid, first, shown(sid)

    def stays(case, sid, left):
        time.sleep(2)
        check("fold", case, not is_open() and sides()["folded"].get(sid) and sides()["focus"] == "left" and shown(sid) in on_left(sid)
              and len(on_left(sid)) == left, f"open {is_open()}, focus {sides()['focus']}, shown {shown(sid)}, left {on_left(sid)}")

    def left_exit():
        place = shared()["orbit.places"]["left-tabs"]
        click(place["x"] + place["width"] / 2, place["y"] / 2)
        time.sleep(0.4)
        type_line("exit")

    def middle_click(tab):
        r = rows()["left"]
        click(*at_tab(r, next(t for t in r["tabs"] if t["key"] == tab)), button=2)
        wait(overlays)
        time.sleep(0.4)
        press_key("Return")

    sid, _, _ = make()
    left_exit()
    stays("the shown left shell ends with a typed exit", sid, 1)
    select(ids["shown"][0])
    select(sid)
    stays("another space and back", sid, 1)
    sb("restart", check=True)
    quiet(1)
    stays("the window started again", sid, 1)
    do("tab.select", {"id": on_right(sid)[0]})
    check("fold", "its terminal's tab chosen: back", wait(is_open, 4) and sides()["focus"] == "right", str(sides()))
    orbit("split")
    wait(lambda: not is_open(), 4)
    orbit("split")
    check("fold", "its button: back", wait(is_open, 4))
    do("space.close", {"id": sid, "confirmed": True})

    for case, close in [("a middle click on the shown left tab", middle_click), ("tab.close of the shown left tab", lambda t: do("tab.close", {"id": t, "confirmed": True}))]:
        sid, _, last = make()
        close(last)
        stays(case, sid, 1)
        do("space.close", {"id": sid, "confirmed": True})

    sid, first, _ = make()
    middle_click(first)
    stays("a middle click on another left tab", sid, 1)
    do("space.close", {"id": sid, "confirmed": True})

    for side in ("left", "right"):
        sid, _, last = make(folded=False)
        if side == "right":
            orbit("show", space=sid, side="right", id=rows()["right"]["tabs"][0]["key"])
        do("tab.close", {"id": last, "confirmed": True})
        time.sleep(2)
        tab = on_right(sid)[0] if side == "right" else shown(sid)
        terminal = next(t["terminals"][0]["terminal"] for t in tabs_of(sid) if t["id"] == tab)
        mark = f"keys{side}"
        x("type", mark)
        got = wait(lambda: mark in sb("hc", "read", terminal))
        check("fold", f"not folded, the keys in the {side} pane: they stay there", is_open() and sides()["focus"] == side and got, str(sides()))
        do("space.close", {"id": sid, "confirmed": True})
    select(ids["shown"][0])


def symbols(ids):
    """Each card's symbol against the sidebar's, per state. The idle case: an
    agent that reports idle, as a finished one is once seen, in the shown
    space so it has a card."""
    ansi = json.load(open(f"{HOME}/themes/tokyo-night.json"))["ansi"]
    cases = [("working", "working", ansi[3]), ("blocked", "blocked", ansi[1]), ("done", "done (finished, not seen)", ansi[2]),
             ("shown", "no agent", None), ("idle", "idle (finished and seen)", None)]
    report(ids["idle"][1], "idle")
    quiet()
    for name, what, fill in cases:
        if name == "idle":
            select(ids["idle"][0])
        sid = ids[name][0]
        syms = shared().get("orbit.probe.symbols", {})
        bar, side = syms.get(f"taskbar:{sid}"), syms.get(f"sidebar:{sid}")
        check("symbols", f"{what}: the card's symbol is the sidebar's", bar is not None and bar == side, f"taskbar {bar} sidebar {side}")
        got = (bar or {}).get("fill")
        ok = got is None if fill is None else (got or "").lower()[:7] == fill.lower()[:7]
        check("symbols", f"{what}: {'empty' if fill is None else 'filled ' + fill}", bar is not None and ok, f"{bar}")
    shot("symbols")
    select(ids["shown"][0])


def tabs(ids):
    """The shown space's accent (a band of its colour behind the sidebar's row
    and the taskbar's card) and white text (those two and the panes' shown
    tabs), for two spaces of different colours, back and forth."""
    colors = lambda: shared().get("orbit.probe.colors", {})
    fg = json.load(open(f"{HOME}/themes/tokyo-night.json"))["foreground"].lower()[:7]
    seen = {}
    for name in ["shown", "blocked"]:
        sid = ids[name][0]
        select(sid)
        sb("do", "orbit.new-mod " + json.dumps({"space": sid, "side": "right", "title": "memory", "mod": "orbit-dialogs",
                                                 "props": {"dialog": "stat", "stat": "ram"}}))
        quiet(0.5)
    for name in ["shown", "blocked", "shown", "blocked"]:
        select(ids[name][0])
        c = {k: (v or "").lower() for k, v in colors().items()}
        band = c.get("space", "")[:7] + "29"
        check("tabs", f"{name}: the sidebar's and the taskbar's accent is the space's colour",
              c.get("space") and c.get("sidebar-band") == band and c.get("taskbar-band") == band, str(c))
        texts = {k: c.get(k, "")[:7] for k in ["sidebar-text", "taskbar-text", "left-text", "right-text"]}
        check("tabs", f"{name}: the text stays white", all(v == fg for v in texts.values()), f"{texts} want {fg}")
        seen[name] = c.get("space")
    check("tabs", "the two spaces' colours differ (the test means something)", seen["shown"] != seen["blocked"], str(seen))
    shot("tabs")
    select(ids["shown"][0])


def rows():
    return {k: shared().get(f"orbit.row.{k}") for k in ("left", "right")}


def labels(side):
    return [t["label"] for t in (rows()[side] or {}).get("tabs", [])]


def keys_of(side):
    return [t["key"] for t in (rows()[side] or {}).get("tabs", [])]


def at_tab(r, t):
    """The middle of a tab's label area, in window pixels."""
    return r["x"] + t["x"] + t["w"] / 2, r["y"] + r["low"] + (r["h"] - r["band"] - r["line"]) / 2


def row_space(name, left=3, right=0):
    """A space with that many terminals in its left and right panes."""
    sid = do("space.new", {"name": name, "folder": "/tmp"}).get("space")
    time.sleep(1)
    for _ in range(left - 1):
        do("tab.new", {"space": sid})
        time.sleep(0.5)
    do("space.select", {"id": sid})
    time.sleep(1)
    for _ in range(right):
        sb("do", "orbit.new-terminal " + json.dumps({"space": sid, "side": "right"}))
        time.sleep(2)
    time.sleep(1.5)
    wait(lambda: len(labels("left")) == left and (not right or len(labels("right")) == right), 8)
    return sid


def set_zoom(z):
    path = f"{HOME}/settings.json"
    st = json.load(open(path))
    json.dump({**st, "zoom": z}, open(path, "w"))
    time.sleep(2.5)


def stroke(img, color, cx, cy, dx, dy, reach):
    """How thick (in screen pixels) a line of `color` is where a ray from
    (cx, cy) along the unit (dx, dy) crosses it, and how far out its middle
    is: how much of the colour each step shows, summed along the ray."""
    import math
    px = img.load()
    def at(x, y):
        x, y = min(max(x, 0), img.width - 1.001), min(max(y, 0), img.height - 1.001)
        x0, y0 = int(x), int(y)
        fx, fy = x - x0, y - y0
        out = [0, 0, 0]
        for ix, iy, w in ((x0, y0, (1 - fx) * (1 - fy)), (x0 + 1, y0, fx * (1 - fy)), (x0, y0 + 1, (1 - fx) * fy), (x0 + 1, y0 + 1, fx * fy)):
            for c in range(3):
                out[c] += px[ix, iy][c] * w
        return out
    step, lo, hi = 0.1, reach[0], reach[1]
    ends = [at(cx + dx * d - 0.5, cy + dy * d - 0.5) for d in (lo, hi)]
    back = [(a + b) / 2 for a, b in zip(*ends)]
    span = math.dist(back, color)
    if span < 1:
        return 0, 0
    total = weighted = 0
    for k in range(int((hi - lo) / step)):
        d = lo + (k + 0.5) * step
        v = at(cx + dx * d - 0.5, cy + dy * d - 0.5)
        share = min(1, max(0, 1 - math.dist(v, color) / span))
        share = 0 if share < 0.12 else share
        total += share * step
        weighted += share * step * d
    return total, (weighted / total if total else 0)


def moved(a, b):
    """By how many pixels b's profile (its ink per column or row) is a's,
    moved: the shift they match best at, whatever each one's brightness."""
    import math
    if not any(a) or not any(b):
        return None
    norm = lambda v: math.sqrt(sum(q * q for q in v)) or 1
    na, nb = norm(a), norm(b)
    fit = lambda s: sum(a[i] * b[i + s] for i in range(len(a)) if 0 <= i + s < len(b)) / (na * nb)
    return max(range(-4, 5), key=lambda s: (fit(s), -abs(s)))


def row(ids):
    import math
    sid = row_space("row")
    try:
        for z in (1, 1.2, 1.4):
            set_zoom(z)
            r = wait(lambda: (lambda v: v if v and len(v["tabs"]) == 3 and abs(v["line"] - round(2 * z * SCALE) / SCALE) < 0.01 and abs(v["w"] - shared()["orbit.places"]["left-tabs"]["width"]) <= 1.5 else None)(rows()["left"]), 12)
            if not r:
                check("row", f"zoom {z}: three tabs", False, str(rows()["left"]))
                continue
            # A press tells the row where it is, to the pixel.
            click(*at_tab(r, r["tabs"][0]))
            time.sleep(0.5)
            away()
            time.sleep(1)
            r, place = rows()["left"], shared()["orbit.places"]["left-tabs"]
            check("row", f"zoom {z}: the first tab starts at the pane's left edge", r["tabs"][0]["x"] == 0 and abs(r["x"] - place["x"]) <= 2, f"{r} {place}")
            box = lambda: tuple(int(v * SCALE) for v in (r["x"], r["y"] - 40, r["x"] + r["w"], r["y"] + r["h"]))
            S, line = SCALE, r["line"] * SCALE
            ink, geom = [], []
            for i, t in enumerate(r["tabs"]):
                click(*at_tab(r, t))
                away()
                wait(lambda: shared().get("orbit.sides", {}).get("last", {}).get(sid) == t["key"], 6)
                time.sleep(1.5)
                img = grab(f"row-{z}-{i}").crop(box())
                now = rows()["left"]
                geom.append([(q["x"], q["w"]) for q in now["tabs"]])
                top = 40 * S + r["band"] * S
                got = []
                for q in now["tabs"]:
                    x0, x1 = int((q["x"] + 5 * z) * S), int((q["x"] + q["w"] - 5 * z) * S)
                    y0, y1 = int(top + 8 * z * S), int(img.height - 8 * z * S)
                    g = img.crop((x0, y0, x1, y1)).convert("L")
                    bg = sorted(g.tobytes())[len(g.tobytes()) // 2]
                    d = [[max(0, g.getpixel((xx, yy)) - bg - 12) for yy in range(g.height)] for xx in range(g.width)]
                    got.append(([sum(col) for col in d], [sum(d[xx][yy] for xx in range(g.width)) for yy in range(g.height)]))
                ink.append(got)
                if i == 1:
                    color = img.getpixel((int(S), int(4 * S)))
                    h = line / 2
                    xa, xb = t["x"] * S + h, (t["x"] + t["w"]) * S - h
                    y = 40 * S + r["band"] * S - h
                    c = round(6 * z * S) - h
                    reach = (c - 3 * line if c > 3 * line else 0, c + 3 * line)
                    straight = [stroke(img, color, xa - c - 4 * S, y - 3 * line, 0, 1, (0, 6 * line))[0],
                                stroke(img, color, xa - 3 * line, y + c + 6 * S, 1, 0, (0, 6 * line))[0],
                                stroke(img, color, xb - 3 * line, y + c + 6 * S, 1, 0, (0, 6 * line))[0],
                                stroke(img, color, xb + c + 4 * S, y - 3 * line, 0, 1, (0, 6 * line))[0]]
                    check("row", f"zoom {z}: the lines are {r['line']} thick", all(abs(v - line) <= 0.35 * S for v in straight), f"{straight} want {line}")
                    for name, cx, sign in (("left", xa - c, 1), ("right", xb + c, -1)):
                        arc = [stroke(img, color, cx, y + c, sign * math.sin(math.radians(a)), -math.cos(math.radians(a)), reach) for a in range(0, 91, 5)]
                        off = [(round(w, 1), round(d, 1)) for w, d in arc if abs(w - line) > 0.4 * S or abs(d - c) > 0.4 * S]
                        check("row", f"zoom {z}: the {name} top corner is a quarter circle of that thickness", not off, f"want ({line}, {c}), off: {off}")
                if i == 0:
                    color = img.getpixel((int(S), int(4 * S)))
                    edge = [img.getpixel((int(S), yy)) for yy in range(0, img.height - int(20 * z * S))]
                    check("row", f"zoom {z}: the first tab's side is the pane's left edge, unbroken", all(math.dist(p, color) < 30 for p in edge),
                          f"{sum(math.dist(p, color) >= 30 for p in edge)} pixels off")
            check("row", f"zoom {z}: with any tab shown, the tabs are where they were", geom[0] == geom[1] == geom[2], str(geom))
            off = [(i, k, axis, moved(ink[0][k][axis], ink[i][k][axis])) for i in (1, 2) for k in range(3) for axis in (0, 1)]
            check("row", f"zoom {z}: every icon and label on the same pixels", all(v[3] == 0 for v in off), f"(shown, tab, x/y, moved by): {off}")
    finally:
        set_zoom(ZOOM)
        if sid:
            do("space.close", {"id": sid, "confirmed": True})
        do("space.select", {"id": ids["shown"][0]})
        time.sleep(1)


KEY_VIEW = """import { View, div } from "gpui-kit";
import { props, nextCommand, run, shared, setShared } from "herdr";
export default class KeyView extends View {
  init(_p, cx) {
    this.handle = cx.focus_handle();
    cx.spawn(async (cx) => { for (;;) { if (await nextCommand() === "focus") { this.handle.focus(); cx.notify(); } await cx.sleep(0); } });
  }
  render() {
    return div().id("key-view").size_full().track_focus(this.handle).on_key_down((e, cx) => {
      if (e.key === "enter" && props()?.opens) run("orbit.new-mod " + JSON.stringify({ side: "right", title: "opened", mod: "regress-keys-two", props: { who: "opened" } }));
      setShared("regress.keys", [...(shared("regress.keys") ?? []), [props()?.who, e.key]]);
      cx.stop_propagation();
    });
  }
}
"""
KEY_TERMINAL = "import os, sys, tty\ntty.setraw(0)\nf = open(sys.argv[1], 'ab', 0)\nwhile True:\n    f.write(os.read(0, 100))\n"


def keys(ids):
    """The view just shown has the keys. Each case: one real key, and who got it."""
    for name in ("regress-keys-one", "regress-keys-two"):
        os.makedirs(f"{HOME}/mods/{name}", exist_ok=True)
        open(f"{HOME}/mods/{name}/main.js", "w").write(KEY_VIEW)
        open(f"{HOME}/mods/{name}/mod.json", "w").write('{ "place": "none" }')
    log = f"{ROOT}/keys.log"
    open(log, "w").close()
    open(f"{ROOT}/keys.py", "w").write(KEY_TERMINAL)
    letters = iter("bcdefghijklmnopqrstuvwxyz")
    sides = lambda: shared().get("orbit.sides", {})
    orbit = lambda what, **args: (do(f"orbit.{what} " + json.dumps(args) if args else f"orbit.{what}"), quiet(0.5))
    right_id = lambda title: next((m["id"] for m in sides().get("mods", []) if m["title"] == title and m["space"] == a), None)

    def got():
        return [tuple(k) for k in shared().get("regress.keys") or []] , [("terminal", c) for c in open(log).read()]

    def key_goes(case, side, who, name=None):
        v, t = got()
        c = name or next(letters)
        x("key", c)
        wait(lambda: got() != (v, t), 0.8)
        time.sleep(0.1)
        v2, t2 = got()
        new = v2[len(v):] + t2[len(t):]
        check("keys", case, sides().get("focus") == side and new == [(who, (name or c).lower())], f"outline {sides().get('focus')}, got {new}; wanted {side}, {who}")

    a = do("space.new", {"name": "keys", "folder": "/tmp", "argv": ["python3", f"{ROOT}/keys.py", log]}).get("space")
    select(a)
    key_goes("the left terminal", "left", "terminal")
    orbit("new-mod", side="right", title="view", mod="regress-keys-one", props={"who": "view", "opens": True})
    wait(lambda: right_id("view") and sides().get("focus") == "right", 6)
    quiet(0.5)
    key_goes("a view opened on the right", "right", "view")
    x("key", "Return")
    wait(lambda: right_id("opened"))
    quiet(0.5)
    key_goes("a view opened from it with Enter: Esc", "right", "opened", "Escape")
    orbit("close")
    key_goes("closed: the view before", "right", "view")
    orbit("left-pane")
    key_goes("the left pane", "left", "terminal")
    orbit("right-pane")
    key_goes("the right pane", "right", "view")
    orbit("new-mod", side="right", title="other", mod="regress-keys-two", props={"who": "other"})
    key_goes("another view", "right", "other")
    orbit("prev")
    key_goes("the tab before", "right", "view")
    orbit("next")
    key_goes("the tab after", "right", "other")
    select(ids["shown"][0])
    select(a)
    key_goes("another space and back", "right", "other")
    place = shared()["orbit.places"]["left-tabs"]
    click(place["x"] + place["width"] / 2, place["y"] / 2)
    quiet(0.5)
    time.sleep(1.5)
    key_goes("a press in the left terminal, and later", "left", "terminal")
    orbit("new-mod", space=ids["shown"][0], side="right", title="elsewhere", mod="regress-keys-one", props={"who": "elsewhere"})
    key_goes("a view opened in another space", "left", "terminal")
    orbit("new-mod", side="left", title="left view", mod="regress-keys-one", props={"who": "left view"})
    key_goes("a view opened on the left", "left", "left view")
    orbit("tab1")
    key_goes("the left terminal's tab", "left", "terminal")
    orbit("tab2")
    key_goes("the left view's tab", "left", "left view")
    do("tab.new", {"space": a, "mod": "regress-keys-one", "props": {"who": "tab.new"}})
    quiet(0.5)
    orbit("tab1")
    orbit("tab3")
    key_goes("a view's tab made with tab.new, shown", "left", "tab.new")
    orbit("tab2")
    select(ids["shown"][0])
    select(a)
    key_goes("another space and back, the left view", "left", "left view")
    do("space.close", {"id": a, "confirmed": True})


def pid_of(term):
    """The shell's own process id, as it prints it."""
    sb("hc", "send", term, "echo pid=$$.")
    time.sleep(0.8)
    import re
    found = re.findall(r"pid=(\d+)\.", sb("hc", "read", term))
    return found[-1] if found else None


def hold(start, *points):
    """Presses at `start`, drags over the points, and holds."""
    x("mousemove", "--window", win(), *start, "sleep", 0.3, "mousedown", 1, "sleep", 0.2, "mousemove", "--window", win(), start[0] + 9, start[1])
    wait(lambda: overlays() == ["orbit-tabs"], 6)
    time.sleep(0.8)
    for pt in points:
        x("mousemove", "--window", win(), *pt)
        time.sleep(0.6)
    time.sleep(1)


def release():
    x("mouseup", 1)


def press_key(name):
    x("key", name)


def type_line(text):
    x("type", text)
    press_key("Return")


def resize_window(*size):
    """The sandbox's window, in logical pixels; with none, the whole display."""
    sb("size", *([str(int(v)) for v in size] or ["full"]), check=True)
    quiet()
    away()
    time.sleep(1)


def drop():
    release()
    wait(lambda: not shared().get("orbit.drag") and overlays() == [], 6)
    time.sleep(2)
    away()
    time.sleep(0.4)


def tabdrag(ids):
    from PIL import ImageChops
    dragging = lambda: shared().get("orbit.drag")
    sid = row_space("tabdrag", 3, 2)
    terms = {}
    try:
        do("space.select", {"id": sid})
        time.sleep(1)
        L, R = rows()["left"], rows()["right"]
        check("tabdrag", "both rows there", L and R and len(L["tabs"]) == 3 and len(R["tabs"]) == 2, f"{L} {R}")
        tabs = {t["id"]: t for s in json.loads(sb("ls") or "{}").get("spaces", []) for t in s.get("tabs", [])}
        alive = lambda: {t["address"]: t["state"] for t in json.loads(sb("hc", "ls")).get("terminals", [])}
        before_alive = alive()
        away()
        time.sleep(0.5)
        clean = grab("tabdrag-0")
        t = L["tabs"][2]
        sx, sy = at_tab(L, t)
        hold((sx, sy), (sx + 60, sy - 200), (R["x"] + 60, R["y"] - 150))
        d = dragging()
        check("tabdrag", "over the other pane: it would land in its row", d and (d.get("over") or {}).get("row") == "right", str(d))
        held = grab("tabdrag-held")
        s = SCALE
        rect = lambda x0, y0, x1, y1: tuple(int(v * s) for v in (x0, y0, x1, y1))
        gx0, gx1 = L["x"] + t["x"], L["x"] + t["x"] + t["w"]
        ghost = rect(gx0 + 4, L["y"] + L["band"], gx1 - 4, L["y"] + L["h"] - 4)
        sat = lambda im: max(max(p) - min(p) for p in (im.getpixel((i, j)) for i in range(im.width) for j in range(im.height)))
        def contrast(im):
            g = sorted(im.convert("L").tobytes())
            return g[-1] - g[len(g) // 2]
        a, b = clean.crop(ghost), held.crop(ghost)
        check("tabdrag", "the ghost: paler and greyer than the tab", b.tobytes() != a.tobytes() and contrast(b) < 0.5 * contrast(a) and sat(b) < sat(a),
              f"contrast {contrast(a)} -> {contrast(b)}, saturation {sat(a)} -> {sat(b)}")
        fx0, fy0 = R["x"] + 60 - d["grab"]["x"], R["y"] - 150 - d["grab"]["y"]
        follow = (fx0, fy0, fx0 + d["w"], fy0 + 26 * ZOOM)
        check("tabdrag", "a copy of the tab at the pointer", ImageChops.difference(clean.crop(rect(*follow)), held.crop(rect(*follow))).getbbox() is not None)
        index = d["over"]["index"]
        edge = R["tabs"][index - 1]["x"] + R["tabs"][index - 1]["w"] if index else 0
        bar = (R["x"] + edge - 4, R["y"] + R["band"], R["x"] + edge + 12, R["y"] + R["h"] - 4)
        check("tabdrag", "the bar, between that row's tabs", ImageChops.difference(clean.crop(rect(*bar)), held.crop(rect(*bar))).getbbox() is not None, str(bar))
        diff = ImageChops.difference(clean, held).convert("L").point(lambda v: 255 if v > 12 else 0)
        # (A row's y is right to half a pixel: the ghost's edge can end a screen pixel lower.)
        for box in [(gx0 - 8, L["y"], gx1 + 8, L["y"] + L["h"] + 1), (follow[0] - 2, follow[1] - 2, follow[2] + 2, follow[3] + 2), bar]:
            diff.paste(0, rect(*box))
        # The terminals' cursors go hollow while the layer has the keys (the
        # panes' first lines); the bar's figures and clock change by themselves.
        rest = diff.crop(rect(0, 110, W, R["y"] + R["h"])).getbbox()
        check("tabdrag", "nothing else changes while dragging", rest is None, f"{rest} (from y 110)")
        check("tabdrag", "no tab shifted, no pane resized", [(q["x"], q["w"]) for q in rows()["left"]["tabs"] + rows()["right"]["tabs"]] ==
              [(q["x"], q["w"]) for q in L["tabs"] + R["tabs"]] and rows()["right"]["w"] == R["w"], str(rows()))
        press_key("Escape")
        wait(lambda: dragging() is None and overlays() == [], 6)
        check("tabdrag", "Escape ends it", dragging() is None and overlays() == [], f"{dragging()} {overlays()}")
        release()
        time.sleep(1)
        same = lambda: keys_of("left") == [q["key"] for q in L["tabs"]] and keys_of("right") == [q["key"] for q in R["tabs"]]
        check("tabdrag", "Escape: nothing changed", same(), str(rows()))
        hold((sx, sy), (100, 300))
        check("tabdrag", "over the sidebar: no landing place", dragging() and dragging().get("over") is None, str(dragging()))
        drop()
        check("tabdrag", "dropped on the sidebar: nothing changed", same() and dragging() is None and overlays() == [], str(rows()))
        # The window fills the screen: smaller, so the pointer can leave it.
        if sb("display").strip() == "cage":
            print("SKIP  tabdrag outside the window: in cage the window fills the display", flush=True)
        else:
            resize_window(W - 120, H)
            small = rows()["left"]
            hold(at_tab(small, small["tabs"][2]), (W - 150, 300), (W - 40, 300))
            wait(lambda: dragging() is None and overlays() == [], 6)
            check("tabdrag", "outside the window: it goes back", dragging() is None and overlays() == [], f"{dragging()} {overlays()}")
            drop()
            check("tabdrag", "outside the window: nothing changed", same(), str(rows()))
            resize_window()
        L, R = rows()["left"], rows()["right"]
        t = L["tabs"][2]
        sx, sy = at_tab(L, t)

        term = lambda key: key[3:] if key.startswith("rt-") else None
        hold((sx, sy), at_tab(L, L["tabs"][0]))
        hold_over = (dragging() or {}).get("over")
        drop()
        want = [L["tabs"][i]["key"] for i in (0, 2, 1)]
        first = [L["tabs"][i]["key"] for i in (2, 0, 1)]
        got = wait(lambda: keys_of("left") in (want, first) and keys_of("left"), 3)
        check("tabdrag", "moved in the left row, where the bar was", got and got.index(t["key"]) == hold_over["index"], f"{hold_over} {keys_of('left')}")

        R = rows()["right"]
        L = rows()["left"]
        mine = next(q for q in L["tabs"] if q["key"] == t["key"])
        rt = R["tabs"][1]
        hold(at_tab(L, mine), (R["x"] + rt["x"] + 8, at_tab(R, rt)[1]))
        over = (dragging() or {}).get("over") or {}
        check("tabdrag", "over the other row: the bar before its second tab", over.get("row") == "right" and over.get("index") == 1, str(over))
        drop()
        got = wait(lambda: len(keys_of("right")) == 3 and keys_of("right"), 5) or []
        check("tabdrag", "moved to the right row, at the bar's place", len(got) == 3 and [got[0], got[2]] == [q["key"] for q in R["tabs"]] and len(keys_of("left")) == 2, f"{got} {keys_of('left')}")
        moved = got[1] if len(got) == 3 else None
        tid = term(moved) if moved else None
        check("tabdrag", "every terminal still runs", alive() == before_alive, f"{before_alive} -> {alive()}")
        pid = pid_of(tid) if tid else None
        sb("hc", "send", tid, "sleep 987654 &")
        R, L = rows()["right"], rows()["left"]
        mine = next(q for q in R["tabs"] if q["key"] == moved)
        hold(at_tab(R, mine), (L["x"] + 12, L["y"] - 100))
        over = (dragging() or {}).get("over") or {}
        check("tabdrag", "back over the left pane: before its first tab", over.get("row") == "left" and over.get("index") == 0, str(over))
        drop()
        got = wait(lambda: len(keys_of("left")) == 3 and keys_of("left"), 5) or []
        check("tabdrag", "moved to the left row, at the bar's place", got[:1] == [t["key"]] and len(keys_of("right")) == 2, f"{got} {keys_of('right')}")
        again = pid_of(tid) if tid else None
        jobs = sb("hc", "read", tid)
        check("tabdrag", "its terminal is the same process, its job still there", pid and pid == again, f"{pid} {again}")
        sb("hc", "send", tid, "kill %1")
        check("tabdrag", "every terminal still runs", alive() == before_alive, f"{before_alive} -> {alive()}")

        time.sleep(1)
        R, L = rows()["right"], rows()["left"]
        a, b = R["tabs"]
        hold(at_tab(R, b), (R["x"] + 6, at_tab(R, a)[1]))
        drop()
        check("tabdrag", "moved in the right row", wait(lambda: keys_of("right") == [b["key"], a["key"]], 3), str(keys_of("right")))
        click(*at_tab(L, L["tabs"][1]))
        away()
        shown = lambda: shared().get("orbit.sides", {}).get("last", {}).get(sid)
        check("tabdrag", "a click still shows a tab", wait(lambda: shown() == L["tabs"][1]["key"], 3), f"{shown()}")
        kept = sb("status")
        hold(at_tab(L, L["tabs"][0]), (100, 300))
        drop()
        one = json.loads(kept).get("focused_pane")
        two = json.loads(sb("status")).get("focused_pane")
        check("tabdrag", "the keys are where they were", one and one == two, f"{one} {two}")
        type_line("echo typed-here")
        time.sleep(1)
        seen = [q for q in alive() if "typed-here" in sb("hc", "read", q)]
        check("tabdrag", "and typing goes there", len(seen) == 1, str(seen))
    finally:
        release()
        if sid:
            do("space.close", {"id": sid, "confirmed": True})
        do("space.select", {"id": ids["shown"][0]})
        time.sleep(1)


def identity(ids):
    base = f"{ROOT}/repos"
    subprocess.run(["rm", "-rf", base])
    os.makedirs(base)
    g = lambda *a, cwd=None: subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    def repo(path, origin=None):
        os.makedirs(path)
        g("init", "-q", "-b", "main", cwd=path)
        g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "start", cwd=path)
        if origin:
            g("remote", "add", "origin", origin, cwd=path)
    repo(f"{base}/app", "git@github.com:me/app.git")
    repo(f"{base}/elsewhere/app-clone", "https://github.com/me/app")
    g("worktree", "add", "-q", "-b", "fix", f"{base}/app-fix", cwd=f"{base}/app")
    repo(f"{base}/notes")
    g("worktree", "add", "-q", "-b", "draft", f"{base}/notes-draft", cwd=f"{base}/notes")
    repo(f"{base}/other", "git@github.com:me/other.git")
    made = {}
    for name, folder in [("app here", "app"), ("app there", "elsewhere/app-clone"), ("app fix", "app-fix"),
                         ("notes", "notes"), ("notes draft", "notes-draft"), ("other", "other")]:
        # (One at a time: a lookup that ends drops those of spaces made since it
        # began, mods/orbit/identity.js.)
        sid = made[name] = do("space.new", {"name": name, "folder": f"{base}/{folder}"}).get("space")
        wait(lambda: sid in shared().get("orbit.git", {}), 5)
    look = lambda: shared().get("orbit.identity", {})
    have = lambda: all("origin" in (shared().get("orbit.git", {}).get(sid) or {}) for sid in made.values())
    check("identity", "every new space's repo looked up", wait(have, 15), json.dumps({k: shared().get("orbit.git", {}).get(v) for k, v in made.items()}))
    quiet(0.5)
    idt = {k: look().get(v) for k, v in made.items()}
    same = lambda a, b: idt[a] is not None and idt[a] == idt[b]
    check("identity", "same repo, another place (another machine): same colour and symbol", same("app here", "app there"), str(idt))
    check("identity", "a worktree and its main checkout: same", same("app here", "app fix"), str(idt))
    check("identity", "without an origin, a worktree and its main checkout: same", same("notes", "notes draft"), str(idt))
    check("identity", "another repo: its own", idt["other"] is not None and idt["other"] != idt["app here"], str(idt))
    for sid in made.values():
        do("space.close", {"id": sid, "confirmed": True})
    quiet()



class FakeGitHub:
    """GitHub's latest-release answer, served locally: `release` is what it
    answers (None: 404, as before the first release); `hits` the requests'
    headers."""
    def __init__(self):
        fake = self
        self.release, self.hits, self.downloads, self.tarballs = None, [], [], []
        self.refuse = False
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.startswith("/repos/Calonca/herdr-orbit-look/tarball/"):
                    # As GitHub's API: 415 to an Accept it refuses, else a
                    # redirect to the archive (codeload there).
                    accept = self.headers.get("Accept", "")
                    fake.tarballs.append(accept)
                    if fake.refuse or accept and not any(a.split(";")[0].strip() in ("*/*", "application/vnd.github+json", "application/json")
                                          for a in accept.split(",")):
                        self.send_response(415)
                        self.end_headers()
                        return
                    self.send_response(302)
                    self.send_header("Location", f"/archive/{self.path.rsplit('/', 1)[1]}.tar.gz")
                    self.end_headers()
                    return
                if self.path.startswith("/archive/"):
                    data = release_archive(self.path[len("/archive/"):-len(".tar.gz")])
                    fake.downloads.append(self.path)
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return
                fake.hits.append({k.lower(): v for k, v in self.headers.items()})
                body = json.dumps(fake.release or {"message": "Not Found"}).encode()
                self.send_response(200 if fake.release else 404)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *a):
                pass
        # The port the running sandbox asks (--reuse), else any.
        try:
            self.server = ThreadingHTTPServer(("127.0.0.1", kept().get("port", 0)), H)
        except OSError:
            self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.server.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}/repos/Calonca/herdr-orbit-look/releases/latest"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def answer(self, tag, bullets=("one", "two", "three", "four")):
        base = self.url.split("/repos/")[0]
        self.release = {"tag_name": tag, "draft": False, "prerelease": False, "html_url": "https://example.invalid",
                        "tarball_url": f"{base}/repos/Calonca/herdr-orbit-look/tarball/{tag}",
                        "body": f"## {tag}\n\n" + "\n".join(f"- **{b}.** detail {b}" for b in bullets)}


def release_archive(tag):
    """A release archive as GitHub's (one top folder): this repo's look,
    marked "// release <tag>" in orbit-status, stamped <tag>."""
    import io, shutil, tarfile, tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tree = f"{tmp}/Calonca-herdr-orbit-look-0000000"
        for sub in ("themes", "mods", "layouts"):
            shutil.copytree(f"{REPO}/{sub}", f"{tree}/{sub}", ignore=shutil.ignore_patterns("jsconfig.json", "*.d.ts", "__pycache__"))
        shutil.copy(f"{REPO}/keys.json", tree)
        with open(f"{tree}/mods/orbit-status/main.js", "a") as f:
            f.write(f"\n// release {tag}\n")
        subprocess.run([sys.executable, f"{REPO}/mods/orbit/update.py", "stamp", tree, "--version", tag.lstrip("v")], check=True)
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            tar.add(tree, arcname=os.path.basename(tree))
        return buf.getvalue()


def installed_ok():
    """The sandbox's look hashes as its VERSION records: (ok, version)."""
    r = subprocess.run([sys.executable, "-c", "import importlib.util,sys; s=importlib.util.spec_from_file_location('u', sys.argv[1]); "
                        "u=importlib.util.module_from_spec(s); s.loader.exec_module(u); print(u.installed(sys.argv[2])[0])",
                        f"{HOME}/mods/orbit/update.py", HOME], capture_output=True, text=True,
                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    return r.returncode == 0, (r.stdout.strip() or r.stderr.strip().splitlines()[-1:])


FAKE = FakeGitHub()
ENV["HERDR_ORBIT_UPDATE_TEST_ARCHIVE"] = FAKE.url.split("/repos/")[0] + "/"
INSTALLED = open(f"{REPO}/mods/orbit/VERSION").read().split("\n")[0].strip()
MAJOR, MINOR, PATCH = (int(v) for v in INSTALLED.split("."))


def card():
    return shared().get("orbit.probe.update")


def update_state():
    try:
        return json.load(open(f"{HOME}/data/orbit-updates/state.json"))
    except Exception:
        return {}


def check_now(tag=None, timeout=5):
    """The fake answers `tag`; the orbit mod looks now (orbit.update-check):
    whether it asked."""
    n = len(FAKE.hits)
    if tag:
        FAKE.answer(tag)
    sb("do", "orbit.update-check {}")
    if not wait(lambda: len(FAKE.hits) > n, timeout):
        return False
    want = FAKE.release and FAKE.release["tag_name"]
    wait(lambda: (update_state().get("latest") or {}).get("tag") == want, 5)
    quiet(0.3)
    return True


def card_point(r, what):
    """Where on the card (orbit-dialogs update.js' lengths) to click: "close",
    the first button ("first": update, undo, copy update prompt) or the
    second ("second": stop notifications)."""
    z = ZOOM
    if what == "close":
        return r["x"] + (280 - 1 - 16 - 10) * z, r["y"] + (14 + 10) * z
    if what == "second":
        return r["x"] + (1 + 16 + 16 + 74 + 6 + 40) * z, r["y"] + (r["h"] - 14 - 14) * z
    return r["x"] + (1 + 16 + 16 + 20) * z, r["y"] + (r["h"] - 14 - 14) * z


def clipboard():
    return sb("clipboard")


def set_updates(on):
    choose_options(update_notices=on)
    return True


def herdr_pill():
    """Herdr's update pill (its frame: 16 px from the right and the bottom,
    34 px tall), in logical window pixels: its top."""
    return H - (16 + 34) * ZOOM

BAR_FILE = f"{HOME}/orbit-bar.json"
BAR = ["sidebar", "spaces", "notices", "space", "cpu", "gpu", "ram", "disk", "clock"]
WIDGET = """import { View, div } from "gpui-kit";
import { spaces, shared, setShared, theme } from "herdr";
// tools/regress.py bar: a person's own bar widget, the name of the space in view.
export default class Widget extends View {
  render() {
    const s = spaces().find((x) => x.active);
    const say = { space: s?.name ?? null, machine: s?.machine ?? null };
    if (JSON.stringify(shared("regress.widget")) !== JSON.stringify(say)) setShared("regress.widget", say);
    return div().size_full().flex().items_center().px(14).text_color(theme().foreground).child(say.space ?? "");
  }
}
"""
UNPROBE = """import { View, div } from "gpui-kit";
import { setShared } from "herdr";
// tools/regress.py bar: forget where the bar's widgets were.
export default class Unprobe extends View {
  init() { setShared("orbit.probe.status", {}); }
  render() { return div(); }
}
"""


def bar(ids):
    def mod(name, text):
        os.makedirs(f"{HOME}/mods/{name}", exist_ok=True)
        open(f"{HOME}/mods/{name}/main.js", "w").write(text)
        open(f"{HOME}/mods/{name}/mod.json", "w").write('{ "place": "none" }\n')

    def write(text):
        open(BAR_FILE, "w").write(text if isinstance(text, str) else json.dumps(text, indent=2) + "\n")

    def blocks():
        """The bar's row in the layout file: [(id, px width)]."""
        def find(n):
            if n.get("id") == "bar":
                return n
            return next((f for f in map(find, n.get("children", [])) if f), None)
        try:
            row = find(json.load(open(f"{HOME}/layouts/orbit.json")))
        except Exception:
            return None
        return [(c["id"], (c.get("size") or {}).get("px")) for c in row["children"]] if row else None

    def bar_set(names, problem=None, timeout=8):
        """Until the status bar is told to draw `names`; `problem`: words its
        notice must have (None: no notice)."""
        def ok():
            got = shared().get("orbit.bar.set") or {}
            said = got.get("problem")
            return got.get("bar") == names and (said is None if problem is None else bool(said) and all(w in said for w in problem))
        return wait(ok, timeout)

    def places():
        """Where the bar's widgets are now, left to right: their probe keys."""
        tab = do("tab.new", {"mod": "regress-unprobe"}).get("tab")
        wait(lambda: shared().get("orbit.probe.status") == {})
        do("tab.close", {"id": tab, "confirmed": True})
        select(ids["shown"][0])
        p = sweep()
        return [k.split(":")[0] for k, v in sorted(p.items(), key=lambda kv: kv[1]["x"]) if not k.startswith("pin")]

    def squash(seq):
        return [k for i, k in enumerate(seq) if i == 0 or seq[i - 1] != k]

    mod("regress-widget", WIDGET)
    mod("regress-unprobe", UNPROBE)
    if os.path.exists(BAR_FILE):
        os.remove(BAR_FILE)
    time.sleep(0.5)
    select(ids["shown"][0])
    check("bar", "no file: the bar's own widgets, no notice", bar_set(BAR), json.dumps(shared().get("orbit.bar.set")))
    check("bar", "no file: only the status block in the bar's row", wait(lambda: blocks() == [("status", None)], 5), str(blocks()))
    was = squash(places())
    check("bar", "no file: sidebar, taskbar, cpu, (gpu,) ram, disk", [k for k in was if k != "gpu"] == ["sidebar", "task", "cpu", "ram", "disk"], str(was))

    write({"bar": ["cpu", "disk", "space", "spaces", "sidebar"]})
    check("bar", "\"bar\" written while running: taken in", bar_set(["cpu", "disk", "space", "spaces", "sidebar"]), json.dumps(shared().get("orbit.bar.set")))
    now = squash(places())
    check("bar", "ram left out, the others in the file's order", now == ["cpu", "disk", "task", "sidebar"], str(now))
    shot("bar-reordered")

    widget = {"widgets": [{"mod": "regress-widget", "width": 120}]}
    write(widget)
    check("bar", "only \"widgets\" (the old format): the bar's own widgets as they were", bar_set(BAR), json.dumps(shared().get("orbit.bar.set")))
    want = [("status", None), ("bar-w-regress-widget", 120)]
    check("bar", "the listed mod has a block after the bar's box, as wide as asked", wait(lambda: blocks() == want, 8), str(blocks()))
    check("bar", "the widget runs: it shows the space in view", wait(lambda: (shared().get("regress.widget") or {}).get("space") == "shown", 5), str(shared().get("regress.widget")))
    select(ids["working"][0])
    check("bar", "another space shown: the widget shows that one", wait(lambda: (shared().get("regress.widget") or {}).get("space") == "working", 5), str(shared().get("regress.widget")))
    select(ids["shown"][0])
    after = squash(places())
    check("bar", "the bar's own widgets where they were, in order", after == was, f"{after} was {was}")
    check("bar", "with the widget's block the look still hashes as installed", installed_ok() == (True, INSTALLED), str(installed_ok()))
    shot("bar-widget")

    write('{ "widgets": [')
    check("bar", "a broken file: the bar says so", bar_set(BAR, ["orbit-bar.json", "not valid JSON"]), json.dumps(shared().get("orbit.bar.set")))
    check("bar", "a broken file: the widget stays", blocks() == want, str(blocks()))
    shot("bar-broken")
    write({"bar": ["sidebar", "clok", "spaces"], "widgets": [{"mod": "regress-none"}, {"mod": "regress-widget", "width": 120}]})
    check("bar", "a wrong widget name and a mod that isn't there: both said, the rest shown",
          bar_set(["sidebar", "spaces"], ['"clok"', '"regress-none"']) and wait(lambda: blocks() == want, 5),
          f"{json.dumps(shared().get('orbit.bar.set'))} {blocks()}")

    write(widget)
    bar_set(BAR)
    text = open(BAR_FILE).read()
    kept_all = lambda: os.path.isfile(BAR_FILE) and open(BAR_FILE).read() == text and open(f"{HOME}/mods/regress-widget/main.js").read() == WIDGET
    r = subprocess.run([f"{REPO}/install.sh"], env={**os.environ, "HERDR_APP_HOME": HOME}, capture_output=True, text=True)
    quiet(1)
    check("bar", "install.sh again: the file and the mod's folder kept, the widget still in the bar",
          r.returncode == 0 and kept_all() and wait(lambda: blocks() == want, 8), f"{r.returncode} {r.stderr[-200:]} {blocks()}")
    tag = f"v{MAJOR}.{MINOR + 7}.0"
    updater = lambda *a: subprocess.run([sys.executable, f"{HOME}/mods/orbit/update.py", *a], capture_output=True, text=True,
                                        env={**ENV, "PYTHONDONTWRITEBYTECODE": "1"})
    r = updater("apply", HOME, f"{ENV['HERDR_ORBIT_UPDATE_TEST_ARCHIVE']}archive/{tag}.tar.gz", tag)
    check("bar", "update.py replaces the look", r.returncode == 0 and installed_ok() == (True, tag.lstrip("v")), f"{r.stdout} {r.stderr[-300:]} {installed_ok()}")
    check("bar", "the update: the file and the mod's folder kept", kept_all(), "")
    check("bar", "the update: the new copy puts the widget back in the bar", wait(lambda: blocks() == want, 15), str(blocks()))
    r = updater("undo", HOME)
    check("bar", "undo: the old copy back, the widget still in the bar",
          r.returncode == 0 and wait(lambda: installed_ok() == (True, INSTALLED), 10) and kept_all() and wait(lambda: blocks() == want, 15),
          f"{r.stdout} {installed_ok()} {blocks()}")

    os.remove(BAR_FILE)
    check("bar", "the file removed: the bar as it always was", bar_set(BAR) and wait(lambda: blocks() == [("status", None)], 8),
          f"{json.dumps(shared().get('orbit.bar.set'))} {blocks()}")
    quiet(1)


EMPTY = """import { View, div } from "gpui-kit";
// tools/regress.py blur: nothing but what is behind it.
export default class Empty extends View {
  render() { return div(); }
}
"""


def blur(ids):
    from PIL import Image, ImageStat
    subprocess.run(["rm", "-rf", f"{HOME}/data/orbit-blur"])
    os.makedirs(f"{HOME}/backgrounds", exist_ok=True)
    Image.effect_noise((800, 500), 120).convert("RGB").save(f"{HOME}/backgrounds/regress.png")
    os.makedirs(f"{HOME}/mods/regress-empty", exist_ok=True)
    open(f"{HOME}/mods/regress-empty/main.js", "w").write(EMPTY)
    open(f"{HOME}/mods/regress-empty/mod.json", "w").write('{ "place": "none" }\n')
    select(ids["shown"][0])
    tab = do("tab.new", {"mod": "regress-empty"}).get("tab")
    do('orbit.background {"picture":"backgrounds/regress.png"}')
    made = wait(lambda: (lambda b: b if b.get("image") == "backgrounds/regress.png" and b.get("blur") else None)(shared().get("orbit.look", {}).get("background", {})), 15)
    check("blur", "a picture of the person's own: a blurred copy made", made and os.path.isfile(f"{HOME}/{made['blur']}") and (made["width"], made["height"]) == (800, 500), str(made))
    quiet(1)
    img = grab("blur").convert("L")
    at = (shared().get("orbit.places") or {}).get("left-mid")
    s = img.width / W
    spread = lambda x0, y0, x1, y1: ImageStat.Stat(img.crop(tuple(int(v * s) for v in (x0, y0, x1, y1)))).stddev[0]
    inside = at and spread(at["x"] + at["width"] * .2, at["y"] + at["height"] * .3, at["x"] + at["width"] * .8, at["y"] + at["height"] * .7)
    outside = spread(0, 0, W, 8)
    check("blur", "a pane's background is the blurred copy, beside the sharp picture", at and inside < 8 and outside > 30, f"pane {inside} edge {outside:.1f} {at}")
    do('orbit.background {"picture":null}')
    if tab:
        do("tab.close", {"id": tab, "confirmed": True})
    os.remove(f"{HOME}/backgrounds/regress.png")
    quiet(1)


GLISK = """import { View, div } from "gpui-kit";
import { exec, shared, setShared } from "herdr";
// tools/regress.py glisk: a stand-in for glisk's mod, what orbit's glisk.js uses of it.
export default class Glisk extends View {
  init(_p, cx) {
    this.focus = cx.focus_handle();
    this.inputs = new Map();
    cx.spawn(async (cx) => { this.opts = await this.options({}); await this.refresh(cx); });
  }
  async options(p) { return p; }
  async refresh(cx) {
    const r = await exec(this.opts.glisk, [this.opts.data]);
    this.text = r.stdout.trim();
    setShared("regress.glisk", { ...(shared("regress.glisk") ?? {}), [this.opts.widget]: { text: this.text, params: this.opts.params ?? null } });
    cx.notify();
  }
  resized() {}
  expand() {}
  render() {
    return div().size_full().flex().flex_col().p(12).track_focus(this.focus).on_mouse_down("left", () => this.focus.focus())
      .on_key_down((e) => setShared("regress.glisk.key", e.key)).child(this.text ?? "");
  }
}
"""


def glisk(ids):
    user = f"{ROOT}/userhome"
    windows = f"{HOME}/orbit-windows.json"
    had = open(windows).read() if os.path.exists(windows) else None

    def put(path, text, mode=0o644):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(text)
        os.chmod(path, mode)

    shows = lambda name: ((shared().get("regress.glisk") or {}).get(name) or {}).get("text")
    subprocess.run(["rm", "-rf", f"{HOME}/mods/glisk"])
    select(ids["shown"][0])
    bar_text = json.dumps({"bar": ["sidebar", "spaces", "space", {"glisk": "~/w/one.glisk", "data": "~/w/one.txt", "width": 200, "every": 1}, "clock"],
                           "widgets": [{"glisk": "box.glisk", "data": "~/w/one.txt", "width": 150}]})
    windows_text = json.dumps({"windows": [{"title": "zz glisk tab", "glisk": "@tab", "data": "~/w/one.txt", "params": {"dir": "$folder"}}]})
    put(f"{user}/w/one.txt", "first")
    put(BAR_FILE, bar_text)
    put(windows, windows_text)
    entry = lambda: [n["glisk"] for n in (shared().get("orbit.bar.set") or {}).get("bar", []) if isinstance(n, dict)]
    check("glisk", "no glisk installed: the entry is taken in, no notice",
          wait(lambda: len(entry()) == 1 and not shared()["orbit.bar.set"]["problem"], 8), json.dumps(shared().get("orbit.bar.set")))
    time.sleep(2)
    shot("glisk-missing")

    put(f"{user}/.local/bin/glisk", '#!/bin/sh\ncat "$1"\n', 0o755)
    put(f"{HOME}/mods/glisk/mod.json", '{ "place": "none" }\n')
    put(f"{HOME}/mods/glisk/main.js", GLISK)
    one, box = f"{user}/w/one.glisk", f"{HOME}/box.glisk"
    check("glisk", "glisk installed while running: the widget in the bar shows its data", wait(lambda: shows(one) == "first", 25), str(shared().get("regress.glisk")))
    check("glisk", "the one in \"widgets\" too, in its box", wait(lambda: shows(box) == "first", 25), str(shared().get("regress.glisk")))
    put(f"{user}/w/one.txt", "second")
    check("glisk", "its data changed: read again", wait(lambda: shows(one) == "second", 8), str(shows(one)))
    shot("glisk-bar")

    do("orbit.window")
    time.sleep(1.5)
    x("type", "zz glisk", "sleep", 0.5, "key", "Return")
    check("glisk", "picked in the new-window list: the widget in a tab, its params filled",
          wait(lambda: shows("@tab") == "second", 10) and "$folder" not in json.dumps(shared()["regress.glisk"]["@tab"]), str(shared().get("regress.glisk")))
    x("key", "a")
    check("glisk", "the widget just shown has the keys", wait(lambda: shared().get("regress.glisk.key") == "a", 5), str(shared().get("regress.glisk.key")))
    shot("glisk-tab")

    check("glisk", "with the widgets shown the look still hashes as installed", installed_ok() == (True, INSTALLED), str(installed_ok()))
    r = subprocess.run([f"{REPO}/install.sh"], env={**os.environ, "HERDR_APP_HOME": HOME}, capture_output=True, text=True)
    put(f"{user}/w/one.txt", "third")
    check("glisk", "install.sh again: the files kept, the widget still shown",
          r.returncode == 0 and open(BAR_FILE).read() == bar_text and open(windows).read() == windows_text and wait(lambda: shows(one) == "third", 15),
          f"{r.returncode} {r.stderr[-200:]} {shows(one)}")

    tag = f"v{MAJOR}.{MINOR + 7}.0"
    updater = lambda *a: subprocess.run([sys.executable, f"{HOME}/mods/orbit/update.py", *a], capture_output=True, text=True,
                                        env={**ENV, "PYTHONDONTWRITEBYTECODE": "1"})
    r = updater("apply", HOME, f"{ENV['HERDR_ORBIT_UPDATE_TEST_ARCHIVE']}archive/{tag}.tar.gz", tag)
    put(f"{user}/w/one.txt", "fourth")
    check("glisk", "update.py: the look replaced, the files kept, the widget still shown",
          r.returncode == 0 and open(BAR_FILE).read() == bar_text and open(windows).read() == windows_text and wait(lambda: shows(one) == "fourth", 25),
          f"{r.stdout} {r.stderr[-200:]} {shows(one)}")
    r = updater("undo", HOME)
    check("glisk", "undo: the old copy back", r.returncode == 0 and wait(lambda: installed_ok() == (True, INSTALLED), 10), f"{r.stdout} {installed_ok()}")

    log = open(f"{ROOT}/app.log").read()
    check("glisk", "no command failed on the way (the keys asked of a view not there yet)", 'unknown command \\"orbit-glisk' not in log and 'unknown command "orbit-glisk' not in log, log[-300:])
    os.remove(BAR_FILE)
    bar_back = wait(lambda: not entry(), 8)
    time.sleep(1)
    img = grab("glisk-removed").convert("RGB")
    w, h = img.size
    red = sum(1 for r, g, b in img.crop((0, int(h * .85), w, h)).getdata() if r > 200 and g < 140 and b < 170 and r - g > 80)
    check("glisk", "the entry removed: the bar redraws without it, no error over it", bar_back and red < w, f"{red} red pixels")
    subprocess.run(["rm", "-rf", f"{HOME}/mods/glisk", f"{user}/.local/bin/glisk"])
    if had is not None:
        put(windows, had)
    tab = next((t["id"] for s in json.loads(sb("ls"))["spaces"] for t in s["tabs"] if t.get("name") == "zz glisk tab"), None)
    if tab:
        do("tab.close", {"id": tab, "confirmed": True})
    for m in [m for m in (shared().get("orbit.sides") or {}).get("mods", []) if m.get("title") == "zz glisk tab"]:
        sb("do", "orbit.close " + json.dumps({"space": m["space"], "side": "right", "id": m["id"]}))
    quiet(1)


def update(ids):
    newer = lambda d: f"v{MAJOR}.{MINOR + d}.0"
    ok, v = installed_ok()
    check("update", "after the other scenarios the look hashes as installed (the layout the orbit mod rewrote too)", ok and v == INSTALLED, f"{ok} {v}")
    src = open(f"{REPO}/mods/orbit-status/main.js").read()
    check("update", "the status bar has no update pill", "update ready" not in src and "updates()" not in src)
    select(ids["shown"][0])

    hit = check_now(f"v{INSTALLED}")
    check("update", "it asks the (fake) API", hit, f"{len(FAKE.hits)} requests")
    h = FAKE.hits[-1] if FAKE.hits else {}
    check("update", "a generic User-Agent, nothing else of the person's", h.get("user-agent") == "herdr-orbit-look"
          and not any(k in h for k in ("authorization", "cookie", "x-github-api-version")), json.dumps(h))
    check("update", f"the same release (v{INSTALLED}): no card", not card(), str(card()))
    check_now(f"v{MAJOR}.{max(0, MINOR - 1)}.0")
    check("update", "an older release: no card", not card(), str(card()))

    check_now(newer(1))
    r = wait(lambda: (card() or {}).get("tag") == newer(1) and card(), 5)
    check("update", f"a newer release ({newer(1)}): the card shows", r and r.get("tag") == newer(1) and "orbit-dialogs" in (overlays() or []),
          f"{r} {overlays()}")
    still("update-card")
    st = update_state()
    check("update", "its notes: all the bullets, plain", (st.get("latest") or {}).get("notes") == ["one. detail one", "two. detail two", "three. detail three", "four. detail four"], json.dumps(st))
    if r:
        bottom = r["y"] + r["h"] * ZOOM
        bar_top = bar_y() - 20 * ZOOM
        check("update", "above the status bar, at the right edge", bottom <= bar_top + 1 and r["x"] + 280 * ZOOM <= W, f"{r} bar top {bar_top}")
        check("update", "clear of Herdr's update pill", bottom <= herdr_pill() - 4, f"bottom {bottom} pill top {herdr_pill()}")

    os.makedirs(f"{HOME}/mods/regress-notify", exist_ok=True)
    open(f"{HOME}/mods/regress-notify/main.js", "w").write(NOTIFIER)
    open(f"{HOME}/mods/regress-notify/mod.json", "w").write('{ "place": "none" }')
    quiet(0.5)
    t = do("tab.new", {"mod": "regress-notify", "props": {"level": "info"}})
    moved = wait(lambda: card() and r and card()["y"] < r["y"] - 70 * ZOOM, 3)
    top_toast = H - (16 + 34 + 8 + 72) * ZOOM
    check("update", "a toast: the card moves up, clear of it", moved and card()["y"] + card()["h"] * ZOOM <= top_toast - 4,
          f"{card()} toast top {top_toast}")
    still("update-card-toast")
    if t.get("tab"):
        do("tab.close", {"id": t["tab"], "confirmed": True})
    back = wait(lambda: card() and r and abs(card()["y"] - r["y"]) < 2, 12)
    check("update", "the toast gone: the card back in its place", back, f"{card()} was {r}")

    choose_options(density="compact")
    wait(lambda: card() and r and abs(card()["y"] - r["y"]) > 1, 2)
    quiet()
    still("update-card-compact")
    c = card()
    check("update", "compact: still clear of Herdr's pill", c and c["y"] + c["h"] * ZOOM <= herdr_pill() - 4, f"{c} pill top {herdr_pill()}")
    choose_options(density="comfortable")
    c = wait(lambda: card() and r and abs(card()["y"] - r["y"]) < 2 and card(), 5)
    quiet()

    if c:
        click(*card_point(c, "close"))
    check("update", "× closes it", wait(lambda: "orbit-dialogs" not in (overlays() or []), 3), str(overlays()))
    check("update", "× remembers the release", wait(lambda: update_state().get("closed") == newer(1) and not card(), 6), json.dumps(update_state()))
    check_now()
    check("update", "the same release again: no card", not card(), str(card()))

    chosen = lambda: json.dumps([shared().get("orbit.settings"), options()], sort_keys=True)
    settings_before = chosen()
    check_now(newer(2))
    c = wait(lambda: (card() or {}).get("tag") == newer(2) and card(), 5)
    check("update", f"{newer(2)}: the card", c and c.get("tag") == newer(2), str(c))
    n = len(FAKE.downloads)
    if c:
        click(*card_point(c, "first"))
    done = wait(lambda: (card() or {}).get("mode") == "updated", 20)
    check("update", "\"update\" downloads the release once", len(FAKE.downloads) == n + 1, str(FAKE.downloads))
    quiet(0.5)
    still("update-updated")
    ok, v = installed_ok()
    check("update", "\"update\" replaces the look: the new version, as recorded", ok and v == newer(2).lstrip("v")
          and f"// release {newer(2)}" in open(f"{HOME}/mods/orbit-status/main.js").read(), f"{ok} {v}")
    check("update", "then the card says \"Updated to\"", done, str(card()))
    check("update", "one card only (the one from before the reload is gone)", wait(lambda: (overlays() or []).count("orbit-dialogs") == 1, 5), str(overlays()))
    check("update", "the settings stay", chosen() == settings_before, f"{chosen()} was {settings_before}")
    check("update", "the previous copy is kept", os.path.isfile(f"{HOME}/data/orbit-updates/previous/mods/orbit/VERSION"))
    check("update", "the status bar runs the new copy", wait(lambda: bar_y() is not None, 5), "")

    c = card()
    if c:
        click(*card_point(c, "first"))
    back = wait(lambda: installed_ok() == (True, INSTALLED), 20)
    check("update", "\"undo\" puts the old copy back", back and "// release" not in open(f"{HOME}/mods/orbit-status/main.js").read(), str(installed_ok()))
    quiet(1)
    check("update", "after undo: no card for that release", wait(lambda: not card(), 5), str(card()))
    shot("update-undone")

    path = f"{HOME}/mods/orbit-tabs/main.js"
    original = open(path).read()
    open(path, "a").write("\n// my own change\n")
    check_now(newer(3))
    c = wait(lambda: (card() or {}).get("tag") == newer(3) and card(), 5)
    n = len(FAKE.downloads)
    if c:
        click(*card_point(c, "first"))
    err = wait(lambda: (card() or {}).get("mode") == "error" and card(), 10)
    check("update", "a changed copy: the card says so, nothing replaced, nothing downloaded",
          err and installed_ok()[1] != newer(3).lstrip("v") and "// my own change" in open(path).read() and len(FAKE.downloads) == n,
          f"{card()} {installed_ok()} {FAKE.downloads}")
    still("update-changed")
    if err:
        click(*card_point(err, "first"))
    got = wait(lambda: newer(3) in clipboard() and clipboard(), 5) or clipboard()
    check("update", "\"copy update prompt\" copies the prompt", newer(3) in got and got.startswith("Read ~/.config/herdr-app/AGENTS.md")
          and "keep those changes" in got, repr(got))
    still("update-copied")
    open(path, "w").write(original)
    c = card()
    if c:
        click(*card_point(c, "close"))
    check("update", "× closes the error card", wait(lambda: not card(), 3), str(card()))

    check_now(newer(4))
    c = wait(lambda: (card() or {}).get("tag") == newer(4) and card(), 5)
    check("update", f"{newer(4)}: the card", c, str(card()))
    if c:
        click(*card_point(c, "second"))
    check("update", "\"stop notifications\": the card goes, the setting is off",
          wait(lambda: not card() and options().get("update_notices") is False, 4),
          f"{card()} {options()}")
    check("update", "off: no request", not check_now(newer(5), 2), f"{len(FAKE.hits)} requests")
    check("update", "off: still no card", not card(), str(card()))
    set_updates(True)
    check("update", "on again (Settings > Look): it asks, and the card is back", check_now() and wait(card, 3), str(card()))
    c = card()
    if c:
        click(*card_point(c, "close"))
    wait(lambda: not card(), 3)

    long = [f"{w} " + "a longer line of release notes that wraps over more than one row" for w in ("first", "second", "third", "fourth", "fifth")]
    FAKE.answer(newer(6), long)
    check_now()
    c = wait(lambda: (card() or {}).get("tag") == newer(6) and card(), 5)
    check("update", "long notes: all kept", (update_state().get("latest") or {}).get("notes") == [f"{l}. detail {l}" for l in long], json.dumps(update_state()))
    check("update", "long notes: six rows on the card, a taller card", c and c.get("lines") == 6 and c["h"] == 14 + 20 + 4 + 18 * 6 + 12 + 28 + 14, str(c))
    check("update", "long notes: still clear of Herdr's pill", c and c["y"] + c["h"] * ZOOM <= herdr_pill() - 4, f"{c} pill top {herdr_pill()}")
    still("update-long-notes")
    if c:
        for _ in range(6):
            click(c["x"] + 140 * ZOOM, c["y"] + (14 + 20 + 4 + 50) * ZOOM, 5)
        still("update-long-notes-scrolled")

    FAKE.refuse = True
    n = len(FAKE.downloads)
    if c:
        click(*card_point(c, "first"))
    err = wait(lambda: (card() or {}).get("mode") == "error" and card(), 15)
    FAKE.refuse = False
    check("update", "a refused download: an error card, nothing downloaded or replaced",
          err and len(FAKE.downloads) == n and installed_ok() == (True, INSTALLED), f"{card()} {FAKE.downloads} {installed_ok()}")
    check("update", "the error wraps over more than one row", err and err.get("lines", 0) >= 2, str(err))
    still("update-download-error")
    if err:
        click(*card_point(err, "second"))
    got = wait(lambda: newer(6) in clipboard() and clipboard(), 5) or clipboard()
    check("update", "a download error: \"copy update prompt\" copies the prompt", newer(6) in got and "failed" in got and "keep those changes" not in got, repr(got))
    still("update-download-copied")
    c = card()
    if c:
        click(*card_point(c, "close"))
    wait(lambda: not card(), 3)

    ok, v = installed_ok()
    check("update", "at the end: the look hashes as installed", ok and v == INSTALLED, f"{ok} {v}")


def update_pill(ids):
    """Herdr's own pill shows ("Updated to …", after a start on a new
    version): the card is above it. A restart of the window, so it's last."""
    nxt = f"v{MAJOR}.{MINOR + 9}.0"
    json.dump({"last_run": "0.0.1", "presented": []}, open(f"{HOME}/update-notes.json", "w"))
    sb("restart", check=True)
    quiet(1)
    for _ in range(4):
        if check_now(nxt):
            break
    c = wait(lambda: (card() or {}).get("tag") == nxt and card(), 8)
    quiet()
    still("update-pill")
    check("update", "Herdr's pill showing: the card above it", c and c["y"] + c["h"] * ZOOM <= herdr_pill() - 4, f"{c} pill top {herdr_pill()}")


def worktree_spaces():
    """A repo and two worktrees of it, a space each (made once)."""
    base = f"{ROOT}/wt"
    names = {s["name"]: s["id"] for s in json.loads(sb("ls") or "{}").get("spaces", [])}
    if all(n in names for n in ("wt repo", "wt feature", "wt second")):
        return names
    subprocess.run(["rm", "-rf", base])
    os.makedirs(f"{base}/repo")
    g = lambda *a, cwd=f"{base}/repo": subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    g("init", "-q", "-b", "main")
    g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "start")
    g("worktree", "add", "-q", "-b", "feature", f"{base}/feature")
    g("worktree", "add", "-q", "-b", "second", f"{base}/second")
    for sid in [v for k, v in names.items() if k.startswith("wt ")]:
        do("space.close", {"id": sid, "confirmed": True})
    for name, folder in [("wt repo", "repo"), ("wt feature", "feature"), ("wt second", "second")]:
        names[name] = do("space.new", {"name": name, "folder": f"{base}/{folder}"}).get("space")
        time.sleep(0.5)
    return names


def space_rows():
    """The sidebar's rows (orbit-spaces probe()): {name: {i, y, h, nested, ...}}, and the list's x and width."""
    p = shared().get("orbit.probe.spaces") or {}
    return {r["name"]: r for r in p.get("rows", [])}, p


def nested_after(rows, kid, main):
    """The worktree's row is indented, right under its repo's."""
    k, m = rows.get(kid), rows.get(main)
    return bool(k and m and k.get("nested") and not m.get("nested") and 0 < k["y"] - m["y"] <= m["h"] + 4)


def firstframe(ids):
    worktree_spaces()
    rows = lambda: space_rows()[0]
    check("firstframe", "the worktree indented under its repo", wait(lambda: nested_after(rows(), "wt feature", "wt repo"), 15), str(rows()))
    for other in ("main", "terminals"):
        do("layout.switch", {"name": other})
        if wait(lambda: shared().get("layout") == other, 4):
            break
    check("firstframe", "switched away from orbit", shared().get("layout") != "orbit", str(shared().get("layout")))
    time.sleep(1.5)
    t0 = time.time() * 1000
    do("layout.switch", {"name": "orbit"})
    shot("firstframe-switched")
    first = wait(lambda: (lambda f: f if f and f.get("n", 0) > t0 else None)(shared().get("orbit.probe.spaces.first")), 6)
    rows0 = {r["name"]: r for r in (first or {}).get("rows", [])}
    check("firstframe", "the first frame after the switch has the worktree indented",
          rows0.get("wt feature", {}).get("nested") is True and rows0.get("wt repo", {}).get("nested") is False, str(first))
    quiet()


def space_names():
    return [s["name"] for s in json.loads(sb("ls") or "{}").get("spaces", [])]


def spacedrag(ids):
    from PIL import ImageChops
    worktree_spaces()
    dragging = lambda: shared().get("orbit.spaces.drag")
    rows, p = space_rows()
    wait(lambda: nested_after(space_rows()[0], "wt feature", "wt repo"), 15)
    rows, p = space_rows()
    s = SCALE
    rect = lambda x0, y0, x1, y1: tuple(int(v * s) for v in (x0, y0, x1, y1))
    mid = lambda r: (int(p["x"] + 40), int(r["y"] + min(r["h"], 27 * ZOOM / 1.15) / 2))
    before = space_names()
    tops = sorted([r for r in rows.values() if not r["name"].startswith("wt ")], key=lambda r: r["y"])
    a, b = tops[0], tops[2]
    low = int(b["y"] + b["h"] * 0.8)
    away()
    time.sleep(0.5)
    clean = grab("spacedrag-0")
    ax, ay = mid(a)
    bx, by = mid(b)
    x("mousemove", ax, ay, "sleep", 0.3, "mousedown", 1, "sleep", 0.2, "mousemove", ax, ay + 3, "sleep", 0.3)
    check("spacedrag", "3 px: not picked up", dragging() is None and not overlays(), f"{dragging()} {overlays()}")
    x("mousemove", ax, ay + 9)
    wait(lambda: overlays() == ["orbit-spaces"], 6)
    time.sleep(0.6)
    x("mousemove", bx + 30, low)
    time.sleep(1)
    d = dragging()
    check("spacedrag", "low on another row: it would land under it", d and abs((d.get("over") or {}).get("y", -99) - (b["y"] + b["h"])) <= 3, str(d and d.get("over")))
    held = grab("spacedrag-held")
    os.makedirs(os.environ.get("LOOK_PICS", OUT), exist_ok=True)
    held.save(f"{os.environ.get('LOOK_PICS', OUT)}/spacedrag-held.png")
    def contrast(im):
        g = sorted(im.convert("L").tobytes())
        return g[-1] - g[len(g) // 2]
    ghost = rect(p["x"] + 30, a["y"] + 2, p["x"] + p["w"] - 30, a["y"] + a["h"] - 2)
    ca, cb = contrast(clean.crop(ghost)), contrast(held.crop(ghost))
    check("spacedrag", "the row it came from: a pale ghost", cb < 0.6 * ca, f"contrast {ca} -> {cb}")
    gx, gy = bx + 30 - d["grab"]["x"], low - d["grab"]["y"]
    follow = rect(gx + 4, gy + 2, gx + d["w"] - 4, gy + d["h"] - 2)
    check("spacedrag", "a copy of the row at the pointer", ImageChops.difference(clean.crop(follow), held.crop(follow)).getbbox() is not None)
    y = d["over"]["y"]
    bar = rect(d["x"] + 6, y - 2, d["x"] + d["w"] - 6, y + 2)
    check("spacedrag", "the bar where it would land", ImageChops.difference(clean.crop(bar), held.crop(bar)).getbbox() is not None, str(y))
    press_key("Escape")
    wait(lambda: dragging() is None and overlays() == [], 6)
    release()
    time.sleep(1)
    check("spacedrag", "Escape: nothing moved", dragging() is None and overlays() == [] and space_names() == before, f"{space_names()} {overlays()}")
    x("mousemove", ax, ay, "sleep", 0.3, "mousedown", 1, "sleep", 0.2, "mousemove", ax, ay + 9)
    wait(lambda: overlays() == ["orbit-spaces"], 6)
    time.sleep(0.6)
    x("mousemove", bx + 30, low)
    time.sleep(0.8)
    release()
    wait(lambda: dragging() is None and overlays() == [], 6)
    expect = [n for n in before if n != a["name"]]
    expect.insert(expect.index(b["name"]) + 1, a["name"])
    check("spacedrag", "dropped low on a row: it lands under it", wait(lambda: space_names() == expect, 4), f"{space_names()} wanted {expect}")
    quiet()
    rows, p = space_rows()
    r, t = rows["wt repo"], rows[space_names()[0]]
    before = space_names()
    rx, ry = mid(r)
    tx, ty = mid(t)
    x("mousemove", rx, ry, "sleep", 0.3, "mousedown", 1, "sleep", 0.2, "mousemove", rx, ry - 9)
    wait(lambda: overlays() == ["orbit-spaces"], 6)
    time.sleep(0.6)
    x("mousemove", tx + 30, ty)
    time.sleep(0.8)
    release()
    wait(lambda: dragging() is None and overlays() == [], 6)
    check("spacedrag", "a repo moved to the top", wait(lambda: space_names()[0] == "wt repo", 4), str(space_names()))
    check("spacedrag", "its worktree moves with it", wait(lambda: nested_after(space_rows()[0], "wt feature", "wt repo"), 4), str(space_rows()[0]))
    sel = space_rows()[0]["working"]
    sx, sy = mid(sel)
    x("mousemove", sx, sy, "sleep", 0.2, "click", 1)
    check("spacedrag", "a click without a move still shows the space", wait(lambda: status().get("space") == sel["id"], 3), str(status().get("space")))
    away()
    quiet()


def drag_to(name, to_y, hold=False):
    """Picks up that space's row and moves the pointer to `to_y` (window
    pixels, over the list); releases unless `hold`. The drag's state then."""
    rows, p = space_rows()
    r = rows[name]
    sx, sy = int(p["x"] + 40), int(r["y"] + min(r["h"], 27 * ZOOM / 1.15) / 2)
    x("mousemove", sx, sy, "sleep", 0.3, "mousedown", 1, "sleep", 0.2, "mousemove", sx, sy + (9 if to_y > sy else -9))
    wait(lambda: overlays() == ["orbit-spaces"], 6)
    time.sleep(0.5)
    x("mousemove", sx + 30, int(to_y))
    time.sleep(0.8)
    d = shared().get("orbit.spaces.drag")
    if not hold:
        release()
        wait(lambda: not shared().get("orbit.spaces.drag") and overlays() == [], 6)
        quiet()
    return d


def spacerules(ids):
    worktree_spaces()
    both = lambda: all(space_rows()[0].get(k, {}).get("nested") for k in ("wt feature", "wt second"))
    check("spacerules", "the repo with two worktrees under it", wait(both, 15), str(space_rows()[0]))
    rows, p = space_rows()
    repo, kids = rows["wt repo"], sorted([rows["wt feature"], rows["wt second"]], key=lambda r: r["y"])
    block_end = kids[-1]["y"] + kids[-1]["h"]
    between = (kids[0]["y"] + kids[0]["h"] + kids[1]["y"]) / 2
    top = next(n for n in space_names() if not n.startswith("wt "))
    d = drag_to(top, between, hold=True)
    y = (d or {}).get("over", {}) and d["over"]["y"]
    shot("spacerules-space-between-worktrees")
    check("spacerules", "a space over a repo's worktrees: the bar only before the repo or after its last worktree",
          d and d.get("over") and (y <= repo["y"] or y >= block_end - 1), f"bar {y}, repo {repo['y']}..{block_end}")
    release()
    wait(lambda: not shared().get("orbit.spaces.drag") and overlays() == [], 6)
    quiet()
    rows = space_rows()[0]
    check("spacerules", "dropped there: not among the worktrees, they stay under their repo",
          rows["wt feature"]["nested"] and rows["wt second"]["nested"]
          and not (min(rows["wt feature"]["y"], rows["wt second"]["y"]) < rows[top]["y"] < max(rows["wt feature"]["y"], rows["wt second"]["y"])),
          str(rows))
    rows, p = space_rows()
    first, second = sorted([rows["wt feature"], rows["wt second"]], key=lambda r: r["y"])
    far = min(r["y"] for r in rows.values()) + 4
    d = drag_to(second["name"], far, hold=True)
    over = (d or {}).get("over")
    shot("spacerules-worktree-outside")
    kid_top, kid_end = first["y"] - 3, second["y"] + second["h"] + 3
    check("spacerules", "a worktree dragged out of its repo: the bar stays among its repo's worktrees",
          over is not None and kid_top <= over["y"] <= kid_end, f"bar {over}, worktrees {kid_top}..{kid_end}")
    release()
    wait(lambda: not shared().get("orbit.spaces.drag") and overlays() == [], 6)
    quiet()
    names = space_names()
    rows = space_rows()[0]
    check("spacerules", "dropped: still a worktree of its repo, now first of them",
          rows[second["name"]]["nested"] and names.index(second["name"]) < names.index(first["name"]), f"{names} {rows}")
    do("layout.switch", {"name": "main"})
    wait(lambda: shared().get("layout") == "main", 4)
    time.sleep(1)
    do("layout.switch", {"name": "orbit"})
    wait(lambda: shared().get("layout") == "orbit", 4)
    time.sleep(2)
    rows = space_rows()[0]
    check("spacerules", "the worktrees' new order holds (after a layout switch)",
          rows[second["name"]]["y"] < rows[first["name"]]["y"] and rows[second["name"]]["nested"], str(rows))


PINS = """import { View, div } from "gpui-kit";
import { props, setShared } from "herdr";
// tools/regress.py overflow: these spaces pinned, the status bar's probe empty.
export default class Pins extends View {
  init() { setShared("orbit.probe.status", {}); setShared("orbit.pinned", props()?.ids ?? []); }
  render() { return div(); }
}
"""


def pins(helper, space_ids):
    """Pins those spaces, from a view opened in the `helper` space."""
    os.makedirs(f"{HOME}/mods/regress-pins", exist_ok=True)
    open(f"{HOME}/mods/regress-pins/main.js", "w").write(PINS)
    open(f"{HOME}/mods/regress-pins/mod.json", "w").write('{ "place": "none" }')
    time.sleep(0.5)
    tab = do("tab.new", {"space": helper, "mod": "regress-pins", "props": {"ids": space_ids}}).get("tab")
    wait(lambda: shared().get("orbit.pinned") == space_ids and not shared().get("orbit.probe.status"))
    time.sleep(1)
    do("tab.close", {"id": tab, "confirmed": True})
    quiet()


def inside(b, box):
    return b["x"] >= box["x"] - 1 and b["x"] + b["width"] <= box["x"] + box["width"] + 1


def overflow(ids):
    """Too many tabs in a row, too many cards in the taskbar: each scrolls."""
    for _ in range(4):
        if not overlays():
            break
        x("key", "Escape")
        wait(lambda: not overlays(), 0.5)
    overflow_tabs(ids)
    overflow_bar(ids)


def overflow_tabs(ids):
    S = "overflow"
    select(ids["shown"][0])
    one = wait(lambda: (lambda v: v if v and v.get("strip") else None)(rows()["left"]), 6)
    check(S, "a row that fits: no arrows, no scroll, the first tab at the pane's edge",
          one and one["strip"]["lead"] == 0 and one["strip"]["over"] == 0 and one["tabs"][0]["x"] == 0, str(one))
    sid = row_space("overflow", left=20)
    try:
        strip = lambda: (rows()["left"] or {}).get("strip") or {}
        seen = lambda t, s: t["x"] >= s["lead"] - 0.5 and t["x"] + t["w"] <= s["lead"] + s["width"] + 0.5
        shown = lambda: shared().get("orbit.sides", {}).get("last", {}).get(sid)
        shown_seen = lambda: (lambda r, k: r and any(t["key"] == k and seen(t, r["strip"]) for t in r["tabs"]))(rows()["left"], shown())
        r = wait(lambda: (lambda v: v if v and len(v["tabs"]) == 20 and (v.get("strip") or {}).get("over", 0) > 0 else None)(rows()["left"]), 12)
        check(S, "twenty tabs: the row scrolls, an arrow's place at each end", r and r["strip"]["lead"] > 0, str(r and r.get("strip")))
        if not r:
            return
        time.sleep(1)
        r = rows()["left"]
        check(S, "the shown tab is in view", shown_seen(), f"{shown()} {r['strip']}")
        y = at_tab(r, r["tabs"][0])[1]
        lead, width = r["strip"]["lead"], r["strip"]["width"]
        left_arrow, right_arrow, middle = (r["x"] + lead / 2, y), (r["x"] + lead * 1.5 + width, y), (int(r["x"] + lead + width / 2), int(y))
        click(*left_arrow)
        away()
        time.sleep(0.5)
        before, after = r["strip"]["scroll"], strip().get("scroll")
        widths = [t["w"] for t in r["tabs"]]
        check(S, "the left arrow scrolls back by about one tab", after is not None and 0 < before - after <= max(widths) + r["gap"] + 1,
              f"{before} -> {after}, tabs {max(widths)} wide")
        shot("overflow-tabs-middle")
        x("mousemove", "--window", win(), *middle)
        x(*["click", 4] * 40)
        time.sleep(0.5)
        check(S, "the wheel scrolls it to the start", strip().get("scroll") == 0, str(strip()))
        x("click", 7, "click", 7, "click", 7)
        time.sleep(0.5)
        check(S, "a sideways wheel scrolls it on", strip().get("scroll", 0) > 0, str(strip()))
        x(*["click", 6] * 40)
        away()
        time.sleep(0.5)
        check(S, "and back to the start", strip().get("scroll") == 0, str(strip()))
        shot("overflow-tabs-start")
        x("mousemove", "--window", win(), *[int(v) for v in right_arrow], "mousedown", 1, "sleep", 1.2, "mouseup", 1)
        away()
        time.sleep(0.5)
        check(S, "the right arrow held down goes on, several tabs", strip().get("scroll", 0) > 3 * (min(widths) + r["gap"]), str(strip()))
        x("mousemove", "--window", win(), *middle)
        x(*["click", 4] * 40)
        away()
        time.sleep(0.5)
        keys = keys_of("left")
        do("tab.select", {"id": keys[-2]})
        wait(lambda: shown() == keys[-2], 4)
        time.sleep(0.8)
        check(S, "a tab at the hidden end shown: it comes into view", shown() == keys[-2] and shown_seen(), f"{shown()} {strip()}")
        do("tab.select", {"id": keys[1]})
        wait(lambda: shown() == keys[1], 4)
        time.sleep(0.8)
        check(S, "and one at the other end", shown() == keys[1] and shown_seen(), f"{shown()} {strip()}")
        do("tab.select", {"id": keys[12]})
        time.sleep(0.8)
        resize_window(W - 300, H)
        r2 = wait(lambda: (lambda v: v if v and v["w"] < r["w"] - 100 else None)(rows()["left"]), 6)
        time.sleep(0.5)
        check(S, "a narrower window: the shown tab is still in view", r2 and shown_seen(), f"{shown()} {strip()}")
    finally:
        resize_window()
        do("space.close", {"id": sid, "confirmed": True})
        select(ids["shown"][0])


def overflow_bar(ids):
    S = "overflow"
    made = []
    helper = do("space.new", {"name": "overflow helper", "folder": "/tmp"}).get("space")
    time.sleep(1)
    bar = lambda: shared().get("orbit.probe.taskbar", {})
    state = lambda: bar().get("state") or {}
    card = lambda name: next((c for c in state().get("cards", []) if c["name"] == name), None)
    seen = lambda c: c and c["x"] >= -0.5 and c["x"] + c["w"] <= bar()["clip"]["width"] + 0.5
    arrows = lambda: (state().get("left"), state().get("right"))
    try:
        pins(helper, [])
        select(ids["shown"][0])
        cards()
        check(S, "a taskbar that fits: no arrows, no scroll", arrows() == (False, False) and not state().get("over"), str(state()))
        for i in range(14):
            made.append(do("space.new", {"name": f"overflow space {i:02}", "folder": "/tmp"}).get("space"))
            time.sleep(0.3)
        pins(helper, made)
        select(ids["shown"][0])
        time.sleep(0.5)
        _, p = cards()
        check(S, "fourteen pinned spaces: the taskbar scrolls, the shown space in view, the left arrow",
              state().get("over") and seen(card("shown")) and arrows()[0] is True, str(state()))
        if "taskbar-left" not in p or not card("shown"):
            return
        shot("overflow-bar")
        was = card("shown")["x"]
        click(*centre(p["taskbar-left"]))
        away()
        time.sleep(0.5)
        moved = card("shown")["x"] - was
        check(S, "the left arrow scrolls back by about one card", 0 < moved <= 200 * ZOOM + 10, f"moved {moved}")
        check(S, "now both arrows", arrows() == (True, True), str(arrows()))
        shot("overflow-bar-middle")
        middle = (int(bar()["clip"]["x"] + bar()["clip"]["width"] / 2), int(bar_y()))
        x("mousemove", "--window", win(), *middle)
        x(*["click", 4] * 60)
        away()
        time.sleep(0.5)
        check(S, "the wheel scrolls it to the start", state().get("scroll") == 0 and card("overflow space 00")["x"] == 0, str(state().get("scroll")))
        check(S, "at the start, only the right arrow", arrows() == (False, True), str(arrows()))
        shot("overflow-bar-start")
        select(made[-1])
        time.sleep(0.5)
        check(S, "a space at the hidden end shown: it comes into view", seen(card("overflow space 13")), str(card("overflow space 13")))
        x("mousemove", "--window", win(), *middle)
        x(*["click", 6] * 60)
        away()
        time.sleep(0.5)
        check(S, "a sideways wheel scrolls it back to the start", state().get("scroll") == 0, str(state().get("scroll")))
        _, p = cards()
        if "taskbar-right" in p:
            x("mousemove", "--window", win(), *[int(v) for v in centre(p["taskbar-right"])], "mousedown", 1, "sleep", 1.2, "mouseup", 1)
            away()
            time.sleep(0.5)
            gone = [i for i in range(14) if not seen(card(f"overflow space {i:02}"))]
            check(S, "the right arrow held down goes on, several cards", len([i for i in gone if i < 7]) >= 3, f"out of view: {gone}")
        x("mousemove", "--window", win(), *middle)
        x(*["click", 7] * 60)
        away()
        time.sleep(0.5)
        check(S, "at the end, only the left arrow", arrows() == (True, False), str(state()))
    finally:
        pins(helper, [])
        for sid in made + [helper]:
            do("space.close", {"id": sid, "confirmed": True})
        select(ids["shown"][0])


SCENARIOS = [("popup", popup), ("order", order), ("pin", pin), ("drag", drag), ("symbols", symbols), ("tabs", tabs), ("row", row), ("tabdrag", tabdrag), ("keys", keys), ("identity", identity), ("settings", settings), ("terminal", terminal), ("padding", padding), ("spacing", spacing), ("toast", toast), ("keep", keep), ("split", split), ("fold", fold), ("overflow", overflow), ("bar", bar), ("blur", blur), ("glisk", glisk), ("update", update), ("update-pill", update_pill), ("spacedrag", spacedrag), ("spacerules", spacerules), ("firstframe", firstframe)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-k", default="")
    ap.add_argument("--down", action="store_true")
    ap.add_argument("--reuse", action="store_true")
    a = ap.parse_args()
    ids = (a.reuse and reuse()) or setup()
    try:
        for name, f in SCENARIOS:
            if a.k in name:
                try:
                    f(ids)
                except Exception as e:
                    check(name, "ran", False, repr(e))
    finally:
        if a.down:
            sb("down")
    failed = [r for r in results if not r[2]]
    print(f"\n{len(results) - len(failed)} passed, {len(failed)} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
