#!/usr/bin/env python3
"""Ties between files that must agree but can't import each other (the mods
are JavaScript, each importing only from its own folder; the updater is
Python; the installer is bash). Each test fails with what has to stay in
step with what, and what to do. tools/release.sh runs them.

  python3 tools/test_ties.py
"""
import ast, importlib.util, json, os, re, subprocess, sys, tempfile, unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jsread as J  # noqa: E402

REPO = J.REPO
spec = importlib.util.spec_from_file_location("orbit_update", os.path.join(REPO, "mods/orbit/update.py"))
U = importlib.util.module_from_spec(spec)
spec.loader.exec_module(U)


def read(rel):
    return open(os.path.join(REPO, rel), encoding="utf-8").read()


# ---------------------------------------------------------------- what shape() writes

LAYOUT_JS = "mods/orbit/layout.js"

# Functions shape() may call: none of them writes into the layout it is
# given. A new one fails the test until it's read and added here.
SHAPE_CALLS = {
    "lookOf": "the look from the settings",
    "options": "the layout's options (herdr's layoutOptions)",
    "glass": "a colour",
    "find": "a block of the layout by id (reads)",
    "spaces": "herdr's spaces",
    "sidesState": "shared orbit.sides",
    "rightChildren": "a new list for the right pane (from orbit.sides)",
    "panelViews": "the side panel's views (settings)",
    "viewId": "a view's block id",
    "put": "sets or deletes one key (the helper below)",
    "shared": "herdr's shared values (reads)",
}
# shape()'s helper that writes: put(node, key, value). Its body as tokens.
PUT = "const put = ( node , key , value ) => { if ( ! node ) return ; if ( value ) node [ key ] = value ; else delete node [ key ] ; } ;"
MUTATORS = {"push", "pop", "shift", "unshift", "splice", "sort", "reverse", "fill", "copyWithin", "assign", "defineProperty"}


def shape_writes():
    """{(where, key)} that layout.js shape(root, ...) writes or deletes, where
    is "root", a block id, or "<id>/*<suffix>" (that block's children whose
    id ends so). Raises Unreadable on any statement it can't place."""
    toks = J.lex_file(LAYOUT_JS)
    body = J.function_body(toks, "shape", LAYOUT_JS)
    texts = [t.text for t in body]
    where = lambda i: f"{LAYOUT_JS}:{body[i].line}"
    scope = []  # (depth, name, value): value ("nodes", [where...]) | ("values", [str...]) | ("children", [where...]) | None
    writes = set()
    depth = 0

    def lookup(name, i):
        for d, n, v in reversed(scope):
            if n == name:
                return v
        raise J.Unreadable(f"{where(i)}: shape() uses {name}, which the check doesn't know")

    def nodes(name, i):
        if name == "root":
            return ["root"]
        v = lookup(name, i)
        if not v or v[0] != "nodes":
            raise J.Unreadable(f"{where(i)}: shape() writes into {name}, which the check can't place in the layout")
        return v[1]

    def arg(i):
        """The block ids find(root, <arg>) can name; the arg is at body[i]."""
        t = body[i]
        if t.kind == "str":
            return [J.eval_string(t.text)], i + 1
        if t.kind == "ident":
            v = lookup(t.text, i)
            if v and v[0] == "values":
                return v[1], i + 1
        if t.kind == "tmpl":
            m = re.fullmatch(r"`\$\{(\w+)\}([\w-]*)`", t.text)
            if m:
                v = lookup(m.group(1), i)
                if v and v[0] == "values":
                    return [x + m.group(2) for x in v[1]], i + 1
        raise J.Unreadable(f"{where(i)}: find(root, {t.text}): the check can't tell which block that is")

    def find_call(i):
        """find ( root , ARG ) at body[i]: (ids, index after)."""
        if texts[i:i + 4] != ["find", "(", "root", ","]:
            return None, i
        ids, j = arg(i + 4)
        if texts[j] != ")":
            raise J.Unreadable(f"{where(i)}: find(root, ...) with more than one argument")
        return ids, j + 1

    i = 0
    while i < len(body):
        t, s = body[i], texts[i]
        if t.kind == "punct" and s in ("{", "}"):
            depth += 1 if s == "{" else -1
            scope[:] = [b for b in scope if b[0] <= depth]
            i += 1
            continue
        # The put helper: exactly as known.
        if texts[i:i + 3] == ["const", "put", "="]:
            end = i + len(PUT.split())
            if " ".join(texts[i:end]) != PUT:
                raise J.Unreadable(f"{where(i)}: shape()'s put helper changed: read it and update PUT in tools/test_ties.py")
            scope.append((depth, "put", None))
            i = end
            continue
        # for (const X of [literal]) {  /  for (const [A, B] of [literal]) {  /  for (const c of M.children ?? []) {
        if texts[i:i + 3] == ["for", "(", "const"]:
            close = J.match(body, i + 1, ")")
            inner = texts[i + 3:close]
            of = inner.index("of") if "of" in inner else -1
            names = [x for x in inner[:of] if re.fullmatch(r"\w+", x)]
            src = i + 3 + of + 1
            if body[src].text == "[":
                values, j = J.literal(body, src, where(i))
                if j != close:
                    raise J.Unreadable(f"{where(i)}: a for loop over more than a literal list")
                cols = [values] if len(names) == 1 else [[row[k] for row in values] for k in range(len(names))]
                for n, col in zip(names, cols):
                    scope.append((depth + 1, n, ("values", [str(x) for x in col])))
            elif len(names) == 1 and texts[src + 1:close] == [".", "children", "??", "[", "]"]:
                parent = nodes(texts[src], src)
                # Which children: the if right after the loop's brace.
                k = close + 2
                if texts[k:k + 2] != ["if", "("]:
                    raise J.Unreadable(f"{where(k)}: a loop over children without an `if (c.id.endsWith(...))` first")
                cond = texts[k + 2:J.match(body, k + 1, ")")]
                suffixes = re.findall(r'\b' + names[0] + r' \. id \. endsWith \( ("[^"]*") \)', " ".join(cond))
                rest = re.sub(r'\b' + names[0] + r' \. id \. endsWith \( "[^"]*" \)', "", " ".join(cond)).replace("||", "").strip()
                if not suffixes or rest:
                    raise J.Unreadable(f"{where(k)}: the loop's if isn't only c.id.endsWith(...) || ...")
                scope.append((depth + 1, names[0], ("nodes", [f"{p}/*{J.eval_string(x)}" for p in parent for x in suffixes])))
            else:
                raise J.Unreadable(f"{where(i)}: a for loop the check doesn't know")
            i = close + 1
            continue
        # const declarations (a list: const a = ..., b = ...;)
        if s in ("const", "let"):
            j = i + 1
            if texts[j] == "{":  # const { a, b } = L;
                close = J.match(body, j, "}")
                for n in texts[j + 1:close]:
                    if re.fullmatch(r"\w+", n):
                        scope.append((depth, n, None))
                i = close + 1
                continue
            while True:
                name = texts[j]
                if texts[j + 1] != "=":
                    raise J.Unreadable(f"{where(j)}: a declaration the check doesn't know")
                k = j + 2
                ids, _ = find_call(k)
                value = None
                if ids is not None:
                    value = ("nodes", ids)
                elif re.fullmatch(r"\w+", texts[k]) and texts[k + 1:k + 6] == ["?.", "children", "??", "[", "]"]:
                    value = ("children", nodes(texts[k], k))
                elif re.fullmatch(r"\w+", texts[k]) and texts[k + 1:k + 5] == [".", "find", "(", "("]:
                    m = re.match(r'\( \( c \) => c \. id \. endsWith \( ("[^"]*") \) \)', " ".join(texts[k + 3:k + 20]))
                    parent = lookup(texts[k], k)
                    if m and parent and parent[0] == "children":
                        value = ("nodes", [f"{p}/*{J.eval_string(m.group(1))}" for p in parent[1]])
                scope.append((depth, name, value))
                # On to the next declarator: a , or ; at this nesting.
                level = 0
                while not (level == 0 and texts[k] in (",", ";")):
                    level += texts[k] in ("(", "[", "{")
                    level -= texts[k] in (")", "]", "}")
                    k += 1
                if texts[k] == ";":
                    break
                j = k + 1
            # The right-hand sides are scanned below like any other code.
            i += 1
            continue
        # Calls: known functions only; no mutating methods.
        if t.kind == "ident" and i + 1 < len(body) and texts[i + 1] == "(":
            prev = texts[i - 1] if i else ""
            if prev in (".", "?."):
                if s in MUTATORS:
                    raise J.Unreadable(f"{where(i)}: shape() calls .{s}(): the check can't tell what that changes; write the key instead")
            elif s not in ("if", "for", "while", "switch", "catch", "return", "typeof") and s not in SHAPE_CALLS and s not in ("Math", "Array", "Number", "String", "Object", "JSON", "Boolean"):
                raise J.Unreadable(f"{where(i)}: shape() calls {s}(), which the check hasn't read: if it writes nothing into the layout, add it to SHAPE_CALLS in tools/test_ties.py")
            if s == "put":
                ids, j = find_call(i + 2)
                if ids is None:
                    ids, j = nodes(texts[i + 2], i + 2), i + 3
                if texts[j] != "," or body[j + 1].kind != "str":
                    raise J.Unreadable(f"{where(i)}: put(...) without a string key")
                writes |= {(n, J.eval_string(body[j + 1].text)) for n in ids}
        if s == "Object" and texts[i + 1:i + 2] == ["."] and texts[i + 2] in MUTATORS:
            raise J.Unreadable(f"{where(i)}: shape() calls Object.{texts[i + 2]}: write the keys one by one instead")
        if s == "delete":
            if not (re.fullmatch(r"\w+", texts[i + 1]) and texts[i + 2] == "." and texts[i + 4] in (";", "}")):
                raise J.Unreadable(f"{where(i)}: a delete the check doesn't know")
            writes |= {(n, texts[i + 3]) for n in nodes(texts[i + 1], i + 1)}
        if t.kind == "punct" and s in ("++", "--"):
            raise J.Unreadable(f"{where(i)}: {s} in shape(): the check can't place it")
        if t.kind == "punct" and (s == "=" or (s.endswith("=") and s not in ("==", "===", "!=", "!==", "<=", ">=", "=>"))):
            # a write: OBJ.key = ...  (a plain name = ... is a variable)
            lhs = texts[max(0, i - 4):i]
            if texts[i - 1] == "]":
                raise J.Unreadable(f"{where(i)}: shape() writes a computed key (x[k] = ...): the check can't place it")
            if i >= 2 and texts[i - 2] in (".", "?."):
                if texts[i - 4] in (".", "?.", "]"):
                    raise J.Unreadable(f"{where(i)}: shape() writes {' '.join(lhs)} =: only <name>.<key> = is read")
                writes |= {(n, texts[i - 1]) for n in nodes(texts[i - 3], i - 3)}
        i += 1
    return writes


def digest_leaves_out():
    """What update.py layout_digest leaves out, in shape_writes()'s terms."""
    out = {("root", k) for k in U.LAYOUT_ROOT_WRITES}
    out |= {(n, k) for n, ks in U.LAYOUT_NODE_WRITES.items() for k in ks}
    out |= {(f, "children") for f in U.LAYOUT_FRAMES}
    out |= {(f"{f}/*{s}", "size") for f in U.LAYOUT_FRAMES for s in U.LAYOUT_FRAME_SIZED}
    out.add((U.LAYOUT_VIEWS_STACK, "children"))
    out.add((U.LAYOUT_BAR, "children"))
    return out


# What shape() writes that stays in the hash: written as the layout ships
# them, so a copy the mod wrote matches (tools/test_update.py
# test_layout_side_blocks_as_shipped checks the shipped layout has them so).
AS_SHIPPED = {(f"{p}-mid/*-{s}", k) for p in ("left", "right", "panel") for s in ("s1", "s2") for k in ("size", "content")}


# What update.py leaves out of the hash that shape() doesn't write.
NOT_SHAPE = {
    ("left", "active"): "the orbit mod picks the left stack's child with layout.select (main.js, actions.js), not in shape(); "
                        "left out in case Herdr saves the pick in the file (AGENTS.md says picks go to layouts/.state/)",
}
OPTION_SET = "set by the layout's options; written by orbit mods up to 0.6.0 (an update can race the old one)"
NOT_SHAPE.update({w: OPTION_SET for w in [
    ("root", "padding"), ("root", "terminal_opacity"), ("root", "terminal_padding"), ("body", "gap"), ("body", "padding"),
    ("work", "gap"), ("orbit", "size"), ("status", "size"), ("sidebar-footer", "size"), ("sidebar", "radius"),
    *[(f"{f}/*{s}", "size") for f in ("left-frame", "right-frame", "panel") for s in ("-cap", "-tabs")]]})


class LayoutWrites(unittest.TestCase):
    def test_reader_sees_writes(self):
        # The reader finds shape()'s writes at all.
        self.assertIn(("root", "background"), shape_writes())

    def test_written_is_left_out(self):
        extra = shape_writes() - digest_leaves_out() - AS_SHIPPED
        if extra:
            self.fail(
                "layout.js shape() writes " + ", ".join(f"{w}.{k}" for w, k in sorted(extra)) + " into layouts/orbit.json, "
                "and update.py layout_digest doesn't leave that out of the look's hash. Every installed copy the orbit "
                "mod rewrote would count as changed, and its update button would refuse. Add it to the LAYOUT_* lists "
                "in mods/orbit/update.py (and to mod_writes in tools/test_update.py test_layout_what_the_mod_writes); "
                "or, if it's written exactly as the layout ships it, to AS_SHIPPED in tools/test_ties.py.")

    def test_left_out_is_written(self):
        stale = digest_leaves_out() - shape_writes() - set(NOT_SHAPE)
        if stale:
            self.fail(
                "update.py layout_digest leaves " + ", ".join(f"{w}.{k}" for w, k in sorted(stale)) + " out of the look's "
                "hash, but layout.js shape() no longer writes it, so a hand edit there goes unnoticed by the update "
                "button. Take it out of the LAYOUT_* lists in mods/orbit/update.py; if something else still writes it "
                "(an older orbit mod, Herdr), list it in NOT_SHAPE in tools/test_ties.py with who.")

    def test_exceptions_still_apply(self):
        self.assertLessEqual(set(NOT_SHAPE), digest_leaves_out() - shape_writes(),
                             "NOT_SHAPE in tools/test_ties.py names something shape() now writes or update.py no longer leaves out: take it out")

    def test_as_shipped_is_written(self):
        self.assertLessEqual(AS_SHIPPED, shape_writes(),
                             "AS_SHIPPED in tools/test_ties.py names writes shape() no longer makes: take them out")


# ---------------------------------------------------------------- repeated values


class RepeatedValues(unittest.TestCase):
    def test_glisk_copies(self):
        # A mod can't import another's files: these are the same file in each.
        for name, mods in (("gliskentry.js", ("orbit", "orbit-add")), ("glisk.js", ("orbit-glisk", "orbit-status")),
                           ("iconkey.js", ("orbit", "orbit-add", "orbit-glisk")),
                           ("drawing.js", ("orbit-add", "orbit-tabs"))):
            texts = {read(f"mods/{m}/{name}") for m in mods}
            self.assertEqual(len(texts), 1, f"{name} differs between " + ", ".join(f"mods/{m}" for m in mods) + ": copy the one changed over the other")

    def test_archives_allowed(self):
        archives = J.const(J.lex_file("mods/orbit/updates.js"), "ARCHIVES", "mods/orbit/updates.js")
        allowed = [f"https://{host}{path}" for host, path in U.ALLOWED.items()]
        self.assertEqual(sorted(archives), sorted(allowed),
                         "Where a release archive may come from is said twice: ARCHIVES in mods/orbit/updates.js (the "
                         "card offers an update only from there) and ALLOWED in mods/orbit/update.py (the download "
                         "and every redirect are checked against it). Change both the same way.")

    def install_items(self):
        """install.sh's items(), run in bash on a test tree, and that tree."""
        text = read("install.sh")
        m = re.search(r"^items\(\) \{\n(.*?)^\}\n", text, re.S | re.M)
        self.assertTrue(m, "install.sh has no items() { ... } function: tools/test_ties.py reads it")
        tree = tempfile.mkdtemp(prefix="orbit-ties-")
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", tree]))
        for rel in ["themes/b.json", "themes/a.json", "themes/notes.txt", "mods/orbit-z/main.js", "mods/orbit/main.js",
                    "mods/stray.js", "layouts/orbit.json", "layouts/orbit.svg", "layouts/a.svg", "layouts/x.png"]:
            os.makedirs(os.path.dirname(os.path.join(tree, rel)), exist_ok=True)
            open(os.path.join(tree, rel), "w").close()
        out = subprocess.run(["bash", "-c", f"set -euo pipefail\n{m.group(0)}\nitems", "items"],
                             env={"repo": tree, "PATH": os.environ.get("PATH", ""), "LC_ALL": "C"},
                             capture_output=True, text=True, check=True).stdout.split()
        return out, tree

    def test_install_order(self):
        items, tree = self.install_items()
        msg = ("install.sh items() and update.py (tree_items, ORDER) list the look's files the same way: what install.sh "
               "copies is what the update replaces and hashes, themes first (a mod or layout naming one finds it). "
               "Change both the same way.")
        self.assertEqual(sorted(items), sorted(U.tree_items(tree)), msg)
        top = lambda i: next(n for n, p in enumerate(U.ORDER) if i.startswith(p))
        self.assertEqual(items, sorted(items, key=top), msg)
        self.assertEqual([p for n, p in enumerate(U.ORDER)], [p for p in dict.fromkeys(i.split("/")[0] + "/" for i in items)], msg)

    def test_install_diff_skips(self):
        lines = [l for l in read("install.sh").splitlines() if re.search(r"\bdiff -rq\b", l)]
        self.assertEqual(len(lines), 1, "install.sh should have one `diff -rq` (its unchanged-copy check): tools/test_ties.py reads it")
        excludes = {x.strip('"') for x in re.findall(r"-x (\"[^\"]+\"|\S+)", lines[0])}
        # Hidden files: the hash skips them; install's diff doesn't need to
        # (the repo has none, so at worst a folder is copied again).
        hashed_out = set(U.SKIP_NAMES) | {"*.d.ts", os.path.basename(U.VERSION), ".glisk"}
        self.assertEqual(excludes, hashed_out,
                         "What install.sh's diff ignores when it compares an installed folder (-x ...) and what update.py "
                         "leaves out of the hash (SKIP_NAMES, *.d.ts, VERSION) are the files Herdr or the look write "
                         "into mod folders. Change both the same way.")
        for x in excludes - {"VERSION"}:
            self.assertTrue(U.skipped(x.replace("*", "x")), f"update.py skipped() doesn't skip {x}")

    def test_regress_padding(self):
        tree = ast.parse(read("tools/regress.py"))
        found = [n.value for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "PADDING" for t in n.targets)]
        self.assertEqual(len(found), 1, "tools/regress.py should have one PADDING = {...}: tools/test_ties.py reads it")
        padding = {k: list(v) for k, v in ast.literal_eval(found[0]).items()}
        densities = J.const(J.lex_file(LAYOUT_JS), "DENSITIES", LAYOUT_JS)
        self.assertEqual(padding, {k: d["padding"] for k, d in densities.items()},
                         "PADDING in tools/regress.py (the padding its screenshot check expects) is a copy of each "
                         "density's padding in DENSITIES in mods/orbit/layout.js. Change it with them.")

    def test_corners_reach(self):
        reach = J.const(J.lex_file("mods/orbit-edge/main.js"), "REACH", "mods/orbit-edge/main.js")
        nodes, walk = {}, [json.loads(read("layouts/orbit.json"))]
        while walk:
            n = walk.pop()
            nodes[n["id"]] = n
            walk += n.get("children", [])
        for pane in ("left", "right", "panel"):
            self.assertEqual(nodes[f"{pane}-corners"]["padding"], [reach, 0],
                             "orbit-edge draws a pane's corners REACH above where its corners block's padding in "
                             "layouts/orbit.json puts it. Change them together.")

    def test_start_is_default(self):
        start = J.const(J.lex_file("mods/orbit-tabs/look.js"), "START", "mods/orbit-tabs/look.js")
        densities = J.const(J.lex_file(LAYOUT_JS), "DENSITIES", LAYOUT_JS)
        default = densities["default"]
        same = {k: start[k] for k in default if k in start}
        self.assertEqual(same, {k: default[k] for k in same},
                         "START in look.js (the look every mod draws with until the orbit mod shares its own) is the "
                         "default density of DENSITIES in mods/orbit/layout.js, the one the look starts with. Change them together "
                         "(look.js in the mods that draw: START is the same code in each).")
        self.assertEqual(start.get("small"), min(4, default["radius"]), "START.small is min(4, radius) (layout.js lookOf)")


def gap_patch(g):
    out = {"root": {"padding": [0, g] if g else None}, "body": {"gap": g or None, "padding": [g, 0] if g else None},
           "work": {"gap": g or None}, "orbit": {"size": {"px": max(4, g)}}, "bar": {"gap": g or None}}
    if not g:
        out["sidebar"] = {"radius": None}
    return out


class Options(unittest.TestCase):
    def setUp(self):
        self.options = json.loads(read("layouts/orbit.json"))["options"]
        self.densities = J.const(J.lex_file(LAYOUT_JS), "DENSITIES", LAYOUT_JS)
        self.line = J.const(J.lex_file("mods/orbit/look.js"), "LINE", "mods/orbit/look.js")

    def test_densities(self):
        o = self.options["density"]
        self.assertEqual([c["value"] for c in o["choices"]], list(self.densities),
                         "The density option's choices are DENSITIES' names, in order (mods/orbit/layout.js)")
        for name, d in self.densities.items():
            want = gap_patch(d["gap"])
            want["root"]["terminal_padding"] = d["padding"]
            want["bar"]["size"] = {"px": d["status"]}
            want.update({"sidebar-footer": {"size": {"px": d["footer"]}},
                         "sidebar": {"radius": d["radius"]}})
            for p in ("left", "right", "panel"):
                want[f"{p}-tabs"] = {"size": {"px": d["header"] + self.line}}
            self.assertEqual(o["set"][name], want,
                             f"The {name} density in layouts/orbit.json (options.density.set) and in DENSITIES in "
                             "mods/orbit/layout.js differ: the mods would draw for other sizes than Herdr lays out. "
                             "Change them together.")

    def test_gap_and_corners(self):
        gap = self.options["gap"]
        for c in gap["choices"]:
            v = c["value"]
            if v == "auto":
                self.assertNotIn(v, gap["set"], "gap auto sets nothing: the density's gap stays")
            else:
                self.assertEqual(gap["set"][v], gap_patch(0 if v == "none" else int(v)), f"gap {v}")
        corners = self.options["corners"]
        for c in corners["choices"]:
            v = c["value"]
            if v == "auto":
                self.assertNotIn(v, corners["set"], "corners auto sets nothing: the density's radius stays")
            else:
                self.assertEqual(corners["set"][v], {"sidebar": {"radius": int(v)}}, f"corners {v}")
        order = list(self.options)
        self.assertLess(order.index("density"), order.index("corners"), "density first: corners and gap win over it")
        self.assertLess(order.index("corners"), order.index("gap"), "gap after corners: no gap squares the sidebar")

    def test_file_is_the_default(self):
        """A Herdr that ignores `set` lays the file out as it is: the default
        density's sizes, as the mods draw them then."""
        layout = json.loads(read("layouts/orbit.json"))
        nodes, walk = {}, [layout]
        while walk:
            n = walk.pop()
            nodes[n["id"]] = n
            walk += n.get("children", [])
        default = self.options["density"]["default"]
        for nid, fields in self.options["density"]["set"][default].items():
            for k, v in fields.items():
                self.assertEqual(nodes[nid].get(k), v, f"layouts/orbit.json {nid}.{k} isn't the default density's")


# ---------------------------------------------------------------- commands


def handled_commands():
    """The orbit.<name> commands mods/orbit/main.js handles: the names its
    command() and paneCommand() compare `name` with."""
    rel = "mods/orbit/main.js"
    toks = J.lex_file(rel)
    out = set()
    for fn in ("command", "paneCommand"):
        body = J.function_body(toks, fn, rel)
        texts = [t.text for t in body]
        for i, t in enumerate(body):
            if t.text == "name" and t.kind == "ident":
                before, after = texts[i - 1] if i else "", texts[i + 1] if i + 1 < len(texts) else ""
                if after == "===" and body[i + 2].kind == "str":
                    out.add(J.eval_string(body[i + 2].text))
                elif before == "(" and texts[i - 2] == "test" and body[i - 4].kind == "regex":
                    rx = body[i - 4].text
                    if rx != "/^tab[1-9]$/":
                        raise J.Unreadable(f"{rel}:{t.line}: a command pattern the check doesn't know: {rx}")
                    out |= {f"tab{n}" for n in range(1, 10)}
                elif after in ("==", "!=", "!==") or before in ("===", "==", "switch"):
                    raise J.Unreadable(f"{rel}:{t.line}: name compared in a way the check doesn't read: use name === \"...\"")
    return out


class Commands(unittest.TestCase):
    def test_keys_are_handled(self):
        keys = json.loads(read("keys.json"))
        bound = {c.split(".", 1)[1] for sec in keys.values() for c in sec.values() if c.startswith("orbit.")}
        self.assertTrue(bound, "keys.json binds no orbit.<command>")
        missing = bound - handled_commands()
        self.assertFalse(missing, "keys.json binds " + ", ".join(f"orbit.{c}" for c in sorted(missing)) + ", which "
                         "mods/orbit/main.js doesn't handle (command() and paneCommand() compare the name with "
                         "name === \"...\"): the key would do nothing. Handle it there or fix the binding.")

    def test_handled_are_reachable(self):
        keys = json.loads(read("keys.json"))
        bound = {c.split(".", 1)[1] for sec in keys.values() for c in sec.values() if c.startswith("orbit.")}
        readme = read("README.md")
        m = re.search(r"They are commands of the `orbit` mod.*?\n\n", readme, re.S)
        self.assertTrue(m, "README.md lost its paragraph \"They are commands of the `orbit` mod ...\": tools/test_ties.py reads it")
        listed = set(re.findall(r"`orbit\.([\w-]+)`", m.group(0)))
        unlisted = handled_commands() - bound - listed
        self.assertFalse(unlisted, "mods/orbit/main.js handles " + ", ".join(f"orbit.{c}" for c in sorted(unlisted)) +
                         ", which has no key in keys.json and isn't in README.md's list of the other commands "
                         "(\"They are commands of the `orbit` mod ...\"): nobody can find it. Add it to one of them.")
        gone = listed - handled_commands()
        self.assertFalse(gone, "README.md lists " + ", ".join(f"orbit.{c}" for c in sorted(gone)) +
                         " as an orbit command, but mods/orbit/main.js doesn't handle it.")


if __name__ == "__main__":
    unittest.main(verbosity=1)
