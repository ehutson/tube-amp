"""Tiny KiCad 9/10 schematic writer (enough for a single flat sheet)."""
import copy
import os
import uuid

import sexp

# first existing directory wins; set KICAD_SYMBOLS if yours is elsewhere (e.g. an extracted AppImage)
KLIB = next((d for d in (os.environ.get("KICAD_SYMBOLS", ""), "/usr/share/kicad/symbols/",
                         "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/",
                         "/Volumes/KiCad/KiCad/KiCad.app/Contents/SharedSupport/symbols/") if os.path.isdir(d)), "")
V10_ONLY = {"show_name", "do_not_autoplace", "in_pos_files", "duplicate_pin_numbers_are_jumpers", "embedded_fonts"}
NS = uuid.UUID("5a1f0e2c-7c1b-4f1e-9b57-6f6d3a1c2b00")


def rawuid(*key):
    return str(uuid.uuid5(NS, "/".join(str(k) for k in key)))


def uid(*key):
    return '"' + rawuid(*key) + '"'


def q(s):
    return '"' + str(s).replace(chr(92), chr(92) * 2).replace('"', chr(92) + '"').replace(chr(10), chr(92) + 'n') + '"'


def strip_new(node):
    """Convert KiCad 10 library syntax to the KiCad 9 file format."""
    if not isinstance(node, list):
        return node
    out = [strip_new(n) for n in node if not (isinstance(n, list) and n and n[0] in V10_ONLY)]
    if out and out[0] == "property" and ["hide", "yes"] in out:
        out.remove(["hide", "yes"])
        for n in out:
            if isinstance(n, list) and n and n[0] == "effects":
                n.append(["hide", "yes"])
    return out


def fetch(lib, name, new_name=None, pin_map=None, swap_units=None, ref=None):
    """Copy a symbol from the KiCad libraries, optionally renaming / renumbering."""
    sym = strip_new(copy.deepcopy(sexp.lib_symbol(os.path.join(KLIB, lib + ".kicad_sym"), name)))
    new_name = new_name or name
    sym = [n for n in sym if not (isinstance(n, list) and n and n[0] == "extends")]
    sym[1] = q(new_name)
    for n in sym:
        if isinstance(n, list) and n[0] == "symbol":
            base, u, st = n[1].strip('"').rsplit("_", 2)
            if swap_units and int(u) in swap_units:
                u = str(swap_units[int(u)])
            n[1] = q(f"{new_name}_{u}_{st}")
            if pin_map:
                for p in sexp.find(n, "pin"):
                    num = sexp.find(p, "number")[0]
                    old = num[1].strip('"')
                    if old in pin_map:
                        num[1] = q(pin_map[old])
        if isinstance(n, list) and n[0] == "property" and n[1] == '"Value"':
            n[2] = q(new_name)
        if ref and isinstance(n, list) and n[0] == "property" and n[1] == '"Reference"':
            n[2] = q(ref)
    return sym


def prop(name, val, x=0, y=0, hide=False, size=1.27):
    eff = ["effects", ["font", ["size", str(size), str(size)]]]
    if hide:
        eff.append(["hide", "yes"])
    return ["property", q(name), q(val), ["at", f"{x:g}", f"{y:g}", "0"], eff]


def box_symbol(name, ref, pins, w=20.32, top=None, bot=None, title=None, body=None):
    """pins: [(number, name, side 'L'|'R'|'B', coord)] coord = y for L/R, x for B (lib coords, y up)."""
    ys = [c for _, _, s, c in pins if s in "LR"] or [0]
    top = top if top is not None else max(ys) + 2.54
    bot = bot if bot is not None else min(ys) - 2.54
    g = ["symbol", q(f"{name}_0_1"),
         ["rectangle", ["start", f"{-w/2:g}", f"{top:g}"], ["end", f"{w/2:g}", f"{bot:g}"],
          ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]]
    for b in body or []:
        g.append(b)
    pn = ["symbol", q(f"{name}_1_1")]
    for num, nm, side, c in pins:
        if side == "L":
            at = ["at", f"{-w/2 - 2.54:g}", f"{c:g}", "0"]
        elif side == "R":
            at = ["at", f"{w/2 + 2.54:g}", f"{c:g}", "180"]
        else:
            at = ["at", f"{c:g}", f"{bot - 2.54:g}", "90"]
        pn.append(["pin", "passive", "line", at, ["length", "2.54"],
                   ["name", q(nm), ["effects", ["font", ["size", "1.0", "1.0"]]]],
                   ["number", q(num), ["effects", ["font", ["size", "1.0", "1.0"]]]]])
    return ["symbol", q(name), ["pin_names", ["offset", "0.6"]], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
            prop("Reference", ref, 0, top + 1.5), prop("Value", title or name, 0, bot - 1.5),
            prop("Footprint", "", hide=True), prop("Datasheet", "", hide=True), prop("Description", title or name, hide=True),
            g, pn]


def transformer(name, ref, left, right, xpin, title):
    """Transformer drawn like KiCad's Device:Transformer_* symbols (coils either side of a two-line core).
    left / right: windings, each a top-to-bottom list of (pin, name, y) taps; consecutive taps are joined by
    coil turns 2.54 high.  A one-tap winding is a bare lead: name containing 'shield' runs to the core."""
    g = ["symbol", q(f"{name}_0_1")]
    ys = [y for side in (left, right) for w in side for _, _, y in w]
    top, bot = max(ys) + 2.54, min(ys) - 2.54
    for dx in (-0.508, 0.508):
        g.append(line([(dx, top), (dx, bot)]))
    pn = ["symbol", q(f"{name}_1_1")]
    for side, sx in ((left, -1), (right, 1)):
        cx = sx * 2.54
        for w in side:
            for (_, _, y0), (_, _, y1) in zip(w, w[1:]):
                y = y0
                while y > y1 + 0.01:
                    g.append(["arc", ["start", f"{cx:g}", f"{y:g}"], ["mid", f"{cx - sx * 1.27:g}", f"{y - 1.27:g}"],
                              ["end", f"{cx:g}", f"{y - 2.54:g}"], ["stroke", ["width", "0"], ["type", "default"]], ["fill", ["type", "none"]]])
                    y -= 2.54
            for num, nm, y in w:
                end = sx * 0.508 if "shield" in nm else cx
                pn.append(["pin", "passive", "line", ["at", f"{sx * xpin:g}", f"{y:g}", "0" if sx < 0 else "180"],
                           ["length", f"{xpin - abs(end):g}"],
                           ["name", q(nm), ["effects", ["font", ["size", "1.0", "1.0"]]]],
                           ["number", q(num), ["effects", ["font", ["size", "1.0", "1.0"]]]]])
    return ["symbol", q(name), ["pin_names", ["offset", "0"]], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
            prop("Reference", ref, 0, top + 1.5), prop("Value", title, 0, bot - 1.5),
            prop("Footprint", "", hide=True), prop("Datasheet", "", hide=True), prop("Description", title, hide=True), g, pn]


def line(pts, width=0.254):
    return ["polyline", ["pts"] + [["xy", f"{x:g}", f"{y:g}"] for x, y in pts], ["stroke", ["width", str(width)], ["type", "default"]],
            ["fill", ["type", "none"]]]


def circle(x, y, r, width=0.254, fill="none"):
    return ["circle", ["center", f"{x:g}", f"{y:g}"], ["radius", f"{r:g}"], ["stroke", ["width", str(width)], ["type", "default"]],
            ["fill", ["type", fill]]]


def pin(num, name, x, y, ang, length=2.54, hide_name=True):
    return ["pin", "passive", "line", ["at", f"{x:g}", f"{y:g}", str(ang)], ["length", f"{length:g}"],
            ["name", q(name), ["effects", ["font", ["size", "1.0", "1.0"]]]],
            ["number", q(num), ["effects", ["font", ["size", "1.0", "1.0"]]]]]


ROT = {0: (1, 0, 0, -1), 90: (0, -1, -1, 0), 180: (-1, 0, 0, 1), 270: (0, 1, 1, 0)}


class Sheet:
    def __init__(self, project, title, paper="A3", rev="1.0", date="2026-11-10", comments=()):
        self.project, self.title, self.paper, self.rev, self.date, self.comments = project, title, paper, rev, date, comments
        self.root = rawuid("root", project)
        self.libs, self.items, self.wires, self.juncs = {}, [], [], set()
        self.lib_of = {}
        self.npwr = 0
        self.placed = {}

    def add_lib(self, sym, libname="amp"):
        name = sym[1].strip('"')
        sym = copy.deepcopy(sym)
        sym[1] = q(f"{libname}:{name}")
        self.libs[name] = sym
        self.lib_of[name] = libname
        return name

    def lib_file(self):
        out = ["kicad_symbol_lib", ["version", "20241209"], ["generator", q("amp_generator")], ["generator_version", q("9.0")]]
        for name, sym in self.libs.items():
            if self.lib_of[name] != "amp":      # standard KiCad symbols are linked, not copied
                continue
            s = copy.deepcopy(sym)
            s[1] = q(name)
            out.append(s)
        return sexp.dump(out) + "\n"

    def place(self, lib, ref, value, x, y, rot=0, unit=1, mirror=None, ref_at=None, val_at=None, hide_val=False, hide_ref=False, extra=None):
        sym = self.libs[lib]
        pins = sexp.pins(sym)
        a, b, c, d = ROT[rot]
        pos = {}
        allpins = pins.get(unit, []) + pins.get(0, [])
        for num, nm, px, py, _ in allpins:
            sx, sy = a * px + b * py, c * px + d * py
            if mirror == "x":
                sy = -sy
            elif mirror == "y":
                sx = -sx
            P = (round(x + sx, 3), round(y + sy, 3))
            pos[num] = P
            if nm and nm not in pos:
                pos[nm] = P
        ra = ref_at or (2.54, -1.9)
        va = val_at or (2.54, 1.9)
        key = f"{ref}:{unit}"
        it = ["symbol", ["lib_id", q(f"{self.lib_of[lib]}:{lib}")], ["at", f"{x:g}", f"{y:g}", str(rot)]]
        if mirror:
            it.append(["mirror", mirror])
        it += [["unit", str(unit)], ["exclude_from_sim", "no"], ["in_bom", "yes" if not ref.startswith("#") else "no"], ["on_board", "yes"], ["dnp", "no"],
               ["uuid", uid("sym", key)]]

        def pr(name, val, dx, dy, hide=False, just="left"):
            eff = ["effects", ["font", ["size", "1.27", "1.27"]]]
            if just != "center":
                eff.append(["justify", just])
            if hide:
                eff.append(["hide", "yes"])
            return ["property", q(name), q(val), ["at", f"{x + dx:g}", f"{y + dy:g}", "90" if rot in (90, 270) else "0"], eff]
        it.append(pr("Reference", ref, ra[0], ra[1], hide=hide_ref or ref.startswith("#"), just=ra[2] if len(ra) > 2 else "left"))
        it.append(pr("Value", value, va[0], va[1], hide=hide_val, just=va[2] if len(va) > 2 else "left"))
        it.append(pr("Footprint", "", 0, 0, True))
        it.append(pr("Datasheet", "", 0, 0, True))
        it.append(pr("Description", "", 0, 0, True))
        for k, v in (extra or {}).items():
            it.append(pr(k, v, 0, 0, True))
        for num, *_ in allpins:
            it.append(["pin", q(num), ["uuid", uid("pin", key, num)]])
        it.append(["instances", ["project", q(self.project), ["path", q("/" + self.root), ["reference", q(ref)], ["unit", str(unit)]]]])
        self.items.append(it)
        self.placed[key] = pos
        return pos

    def gnd(self, p, lib="GND", rot=0):
        self.npwr += 1
        self.place(lib, f"#PWR{self.npwr:03d}", lib, p[0], p[1], rot=rot, val_at=(0, 3.6 if rot == 0 else -3.6, "center"), hide_val=(lib != "GND" and lib != "Earth") or True)

    def wire(self, *pts):
        pts = [(round(p[0], 3), round(p[1], 3)) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                assert a[0] == b[0] or a[1] == b[1], f"non-orthogonal wire {a} {b}"
                self.wires.append((a, b))

    def hv(self, a, b):
        self.wire(a, (b[0], a[1]), b)

    def vh(self, a, b):
        self.wire(a, (a[0], b[1]), b)

    def label(self, name, p, rot=0, just="left"):
        self.items.append(["label", q(name), ["at", f"{p[0]:g}", f"{p[1]:g}", str(rot)],
                           ["effects", ["font", ["size", "1.27", "1.27"], ["bold", "yes"]], ["justify", just, "bottom"]],
                           ["uuid", uid("label", name, p)]])

    def glabel(self, name, p, rot=0, shape="passive"):
        just = {0: "left", 180: "right", 90: "left", 270: "right"}[rot]
        self.items.append(["global_label", q(name), ["shape", shape], ["at", f"{p[0]:g}", f"{p[1]:g}", str(rot)],
                           ["effects", ["font", ["size", "1.27", "1.27"], ["bold", "yes"]], ["justify", just]],
                           ["uuid", uid("glabel", name, p)],
                           ["property", q("Intersheetrefs"), q("${INTERSHEET_REFS}"), ["at", "0", "0", "0"],
                            ["effects", ["font", ["size", "1.27", "1.27"]], ["hide", "yes"]]]])

    def nc(self, p):
        self.items.append(["no_connect", ["at", f"{p[0]:g}", f"{p[1]:g}"], ["uuid", uid("nc", p)]])

    def text(self, s, x, y, size=1.5, bold=False, just="left", color=None):
        font = ["font", ["size", str(size), str(size)]]
        if bold:
            font.append(["bold", "yes"])
        if color:
            font.append(["color"] + [str(c) for c in color] + ["1"])
        self.items.append(["text", q(s), ["exclude_from_sim", "no"], ["at", f"{x:g}", f"{y:g}", "0"],
                           ["effects", font, ["justify", just, "bottom"]], ["uuid", uid("text", s, x, y)]])

    def box(self, x0, y0, x1, y1, dash=True):
        self.items.append(["rectangle", ["start", f"{x0:g}", f"{y0:g}"], ["end", f"{x1:g}", f"{y1:g}"],
                           ["stroke", ["width", "0.15"], ["type", "dash" if dash else "default"]], ["fill", ["type", "none"]],
                           ["uuid", uid("box", x0, y0, x1, y1)]])

    def _junctions(self):
        ends = {}
        for a, b in self.wires:
            for p in (a, b):
                ends[p] = ends.get(p, 0) + 1
        pinpts = {}
        for pos in self.placed.values():
            for p in set(pos.values()):
                pinpts[p] = pinpts.get(p, 0) + 1
        out = set()
        for p, n in ends.items():
            cnt = n + pinpts.get(p, 0)
            interior = False
            for a, b in self.wires:
                if p != a and p != b:
                    if a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1]):
                        interior = True
                    if a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]):
                        interior = True
            if cnt >= 3 or interior:
                out.add(p)
        return out

    def dump(self):
        root = ["kicad_sch", ["version", "20250114"], ["generator", q("eeschema")], ["generator_version", q("9.0")],
                ["uuid", q(self.root)], ["paper", q(self.paper)],
                ["title_block", ["title", q(self.title)], ["date", q(self.date)], ["rev", q(self.rev)]]
                + [["comment", str(i + 1), q(c)] for i, c in enumerate(self.comments)],
                ["lib_symbols"] + list(self.libs.values())]
        for p in sorted(self._junctions()):
            root.append(["junction", ["at", f"{p[0]:g}", f"{p[1]:g}"], ["diameter", "0"], ["color", "0", "0", "0", "0"], ["uuid", uid("j", p)]])
        for a, b in self.wires:
            root.append(["wire", ["pts", ["xy", f"{a[0]:g}", f"{a[1]:g}"], ["xy", f"{b[0]:g}", f"{b[1]:g}"]],
                         ["stroke", ["width", "0"], ["type", "default"]], ["uuid", uid("w", a, b)]])
        root += self.items
        root.append(["sheet_instances", ["path", q("/"), ["page", q("1")]]])
        root.append(["embedded_fonts", "no"])
        return sexp.dump(root) + "\n"
