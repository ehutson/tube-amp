"""Realistic renderers for chassis-mounted parts and turret boards (wiring view)."""
import math

import amp_geom as G
import parts as P
import svg as S

SPAN_LABEL = {"R40": (1.5, 7.5), "R39": (-1.5, 7.5)}     # label placed by hand: mm across the part, or (du, dv) from its middle
NETNAME = {"B3": "B+3", "B3B": "B+4", "B4": "B+5", "B0": "B+0", "B1": "B+1", "B2": "B+2", "N25G": "N25"}
ALU = "#d9dde1"
ALU_EDGE = "#7b848c"
G10 = "#d9cf97"


def fmt_val(v):
    return v.replace("uF", "µF").replace("R", "Ω") if v.endswith("R") else v.replace("uF", "µF")


LABELS = []


def dtext(s, *a, **k):
    """deferred text: drawn by flush() after all wires so labels stay readable"""
    LABELS.append((a, k))


def flush(s):
    for a, k in LABELS:
        s.text(*a, **k)
    LABELS.clear()


class Reg(dict):
    """terminal registry: name -> (X, Y) page coordinates"""

    def turret(self, board, net, row, i=0):
        return self[f"{board}.{net}.{row}"][i]


def draw_board(s, mp, cols, L, mounts, tag, reg, title=None, annotate=True, nets=True, title_u=None):
    """mp(u, v) -> page coords.  Registers turrets as reg['<tag>.<net>.<T|B>'] = [..]."""
    x0, y0 = mp(0, G.BOARD_W)
    x1, y1 = mp(L, 0)
    s.rect(min(x0, x1) + 0.6, min(y0, y1) + 0.6, abs(x1 - x0), abs(y1 - y0), "#000", "none", 0, rx=1.2, extra='opacity="0.18"')
    s.rect(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0), G10, "#7d7440", 0.3, rx=1.2)
    # mounting screws
    for (u, v) in mounts:
        x, y = mp(u, v)
        s.circle(x, y, 3.2, s.radgrad([(0, "#f4f6f8"), (1, "#8f979e")]), "#4c545a", 0.2)
        s.line(x - 1.8, y - 1.8, x + 1.8, y + 1.8, "#3d4449", 0.5)
        s.line(x - 1.8, y + 1.8, x + 1.8, y - 1.8, "#3d4449", 0.5)
    # ground bus
    bt = G.bus_turrets(L)
    bx0, by = mp(bt[0], G.ROW_BUS)
    bx1, _ = mp(bt[-1], G.ROW_BUS)
    for u in bt:
        S.turret(s, *mp(u, G.ROW_BUS))
    s.line(bx0, by, bx1, by, "#6b4a1e", 1.7)
    s.line(bx0, by, bx1, by, "#d59a55", 1.25)
    s.line(bx0, by - 0.25, bx1, by - 0.25, "#f3cf9d", 0.3)
    reg[f"{tag}.BUS.L"] = (bx0, by)
    reg[f"{tag}.BUS.R"] = (bx1, by)
    reg[f"{tag}.BUSY"] = by
    # same-net links between adjacent turrets + ground drops
    prev = None
    for c in cols:
        for row, v in (("T", G.ROW_TOP), ("B", G.ROW_BOT)):
            net = c["top"] if row == "T" else c["bot"]
            if prev is not None:
                pnet = prev["top"] if row == "T" else prev["bot"]
                if pnet == net and net not in ("GND", None):
                    a, b = mp(prev["u"], v), mp(c["u"], v)
                    s.line(a[0], a[1], b[0], b[1], "#6b4a1e", 1.3)
                    s.line(a[0], a[1], b[0], b[1], "#d59a55", 0.9)
        if c["bot"] == "GND":
            a, b = mp(c["u"], G.ROW_BOT), mp(c["u"], G.ROW_BUS)
            s.line(a[0], a[1], b[0], b[1], "#6b4a1e", 1.3)
            s.line(a[0], a[1], b[0], b[1], "#d59a55", 0.9)
        prev = c
    # components
    for c in cols:
        pt, pb = mp(c["u"], G.ROW_TOP), mp(c["u"], G.ROW_BOT)
        if c["top"]:
            reg.setdefault(f"{tag}.{c['top']}.T", []).append(pt)
        if c["bot"]:
            reg.setdefault(f"{tag}.{c['bot']}.B", []).append(pb)
        if c["mid"]:
            reg.setdefault(f"{tag}.{c['mid']}.M", []).append(mp(c["u"], G.ROW_MID))
        n = len(c["parts"])
        for i, (ref, kind) in enumerate(c["parts"]):
            off = 0.0 if n == 1 else (-3.0 if i == 0 else 2.6)
            val = P.value(ref)
            if kind == "r":
                S.resistor(s, pt, pb, P.R[ref][1], ref, val, P.R[ref][2] if P.R[ref][2] in (0.5, 1, 2, 3) else 1, off=off)
            elif kind == "p":
                S.power_resistor(s, pt, pb, ref, "270Ω 5W")
            elif kind == "f":
                bl, bd = G.BODY[ref]
                S.film_cap(s, pt, pb, ref, val.replace("nF", "n"), bl, bd, off=off)
            elif kind == "m":
                S.mica_cap(s, pt, pb, ref, val.replace("pF", "p"))
            elif kind in ("e", "E"):
                bl, bd = G.BODY[ref]
                col = ("#2d4f86", "#7fa3d8", "#1c355e") if kind == "e" else ("#5f6a73", "#b4bec6", "#3b444b")
                S.elko(s, pt, pb, ref, val.replace("uF", "µ"), bl, bd, plus_at_start=True, color=col, off=off)
            if annotate:
                # reference + value beside the body, reading bottom-to-top
                lx = pt[0] - off            # the part runs down the page, so its local +y is page left
                small = kind in ("r", "m") or (kind == "e" and G.BODY[ref][1] < 9) or (kind == "f" and G.BODY[ref][1] <= 6.5)
                if kind == "r":
                    ly = (pt[1] + pb[1]) / 2 + (13.5 if n == 1 else 15.5)
                    s.text(lx, ly, f"{ref} {fmt_val(val)}", 1.75, "#222", rot=-90, anchor="middle", halo=G10)
                elif kind == "m":
                    s.text(lx, (pt[1] + pb[1]) / 2 + 12, ref, 1.75, "#222", rot=-90, halo=G10)
                elif small:
                    ly = (pt[1] + pb[1]) / 2 - (13.5 if kind == "e" else 15.0)
                    s.text(lx, ly, f"{ref}", 1.75, "#222", rot=-90, halo=G10)
        for p, net in ((pt, c["top"]), (pb, c["bot"])):
            if net:
                S.turret(s, *p)
                S.solder(s, p[0], p[1], 1.25)
    # parts strung between two turrets (along a row, or the arms of a Y on a centre turret)
    for ref, kind, a, b, _, _ in G.SPAN[id(cols)]:
        pa, pb = mp(*a), mp(*b)
        val = P.value(ref)
        if kind == "r":
            S.resistor(s, pa, pb, P.R[ref][1], ref, val, P.R[ref][2])
            if annotate:        # beside the body, reading along it
                ang = math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))
                ang = ang - 180 if ang > 90 else ang + 180 if ang <= -90 else ang
                if abs(abs(ang) - 90) < 1:
                    ang = -90
                d = SPAN_LABEL.get(ref, 3.4)
                if isinstance(d, tuple):
                    nx, ny, ang = d[0], -d[1] * (1 if mp(0, 1)[1] < mp(0, 0)[1] else -1), 0
                else:
                    nx, ny = -math.sin(math.radians(ang)) * d, math.cos(math.radians(ang)) * d
                dtext(s, (pa[0] + pb[0]) / 2 + nx, (pa[1] + pb[1]) / 2 + ny + 0.6, f"{ref} {fmt_val(val)}", 1.75, "#222", rot=ang, halo=G10)
        elif kind == "f":
            S.film_cap(s, pa, pb, ref, val.replace("nF", "n"), *G.BODY[ref])
        else:
            S.elko(s, pa, pb, ref, val.replace("uF", "µ"), *G.BODY[ref], plus_at_start=True, color=("#2d4f86", "#7fa3d8", "#1c355e"))
        for p in (pa, pb):
            S.turret(s, *p)
            S.solder(s, p[0], p[1], 1.25)
    # net names at the turrets
    if nets:
        seen = set()
        for c in cols:
            for row, v, dy in (("T", G.ROW_TOP, -3.0), ("B", G.ROW_BOT, 4.4), ("M", G.ROW_MID, -3.0)):
                net = {"T": c["top"], "B": c["bot"], "M": c["mid"]}[row]
                if net in ("GND", None) or (net, row, round(c["u"])) in seen:
                    continue
                x, y = mp(c["u"], v)
                ysign = 1 if mp(0, 1)[1] < mp(0, 0)[1] else -1
                dtext(s, x, y + dy * ysign, NETNAME.get(net, net), 1.55, "#7a1020", weight="bold", halo=G10)
    if title:
        tx, ty = mp(L / 2 if title_u is None else title_u, G.BOARD_W - 3.4)
        dtext(s, tx, ty + 0.8, title, 2.4, "#555", weight="bold", halo=G10)


# --------------------------------------------------------------- sockets
def socket(s, cx, cy, tube, reg, to_page):
    t = G.TUBES[tube]
    kind = t["kind"]
    geo = G.NOVAL if kind == "noval" else G.OCTAL
    n = 9 if kind == "noval" else 8
    # mounting ears (screws left/right)
    ear = geo["mount"] / 2
    for sx in (-1, 1):
        s.circle(cx + sx * ear, cy, 3.4, "#c9ced3", "#59626a", 0.2)
    s.rect(cx - ear, cy - 3.4, 2 * ear, 6.8, "#c9ced3", "#59626a", 0.2)
    for sx in (-1, 1):
        s.circle(cx + sx * ear, cy, 1.9, s.radgrad([(0, "#fff"), (1, "#8d959b")]), "#3d4449", 0.15)
        s.line(cx + sx * ear - 1.2, cy, cx + sx * ear + 1.2, cy, "#3d4449", 0.35)
    body = geo["body"] / 2
    s.circle(cx, cy, body, s.radgrad([(0, "#fbf6ea"), (0.8, "#e9dfc8"), (1, "#bfb394")]), "#6f6650", 0.25)
    s.circle(cx, cy, geo["pin_r"] * 0.45, "#cfc5aa", "#8a8068", 0.15)
    for i in range(1, n + 1):
        px, py = to_page(*G.pin_xy(tube, i, geo["pin_r"]))
        lx, ly = to_page(*G.pin_xy(tube, i, geo["lug_r"]))
        s.line(px, py, lx, ly, "#7b848c", 1.5)
        s.line(px, py, lx, ly, "#e3e8ec", 0.9)
        s.circle(lx, ly, 1.05, "#f3f5f7", "#59626a", 0.15)
        s.circle(lx, ly, 0.4, "#3c4349", "none", 0)
        tx, ty = to_page(*G.pin_xy(tube, i, geo["pin_r"] * 0.62 if kind == "octal" else geo["pin_r"] * 0.52))
        s.text(tx, ty + 0.6, str(i), 1.7 if kind == "octal" else 1.45, "#222", weight="bold")
        reg[f"{tube}.{i}"] = (lx, ly)
    if kind == "octal":
        kx, ky = to_page(*G.pin_xy(tube, 0.5, geo["pin_r"] * 0.3))
        s.rect(kx - 0.9, ky - 0.9, 1.8, 1.8, "#8a8068", "none", 0)


def tube_label(s, cx, cy, tube, dy):
    t = G.TUBES[tube]
    dtext(s, cx, cy + dy, f"{tube}  {t['type']}", 2.6, "#111", weight="bold", halo="#fff")


# --------------------------------------------------------------- wall parts
def pot(s, cx, cy, ref, reg, label, value):
    """rear view of a 24 mm pot, lugs towards +Y (open bottom)."""
    for i, dx in ((3, -7.6), (2, 0.0), (1, 7.6)):
        s.rect(cx + dx - 1.4, cy + 8, 2.8, 10.5, "#d6dbdf", "#5c656c", 0.2, rx=0.5)
        s.circle(cx + dx, cy + 16.2, 0.75, "#444b50", "none", 0)
        s.text(cx + dx, cy + 21.6, str(i), 1.9, "#111", weight="bold")
        reg[f"{ref}.{i}"] = (cx + dx, cy + 16.2)
    s.rect(cx - 10.5, cy + 5, 21, 5.5, "#6b3d1e", "#3d2210", 0.2, rx=0.6)
    g = s.radgrad([(0, "#f5f7f8"), (0.7, "#c5ccd1"), (1, "#8f989e")], 0.4, 0.35, 0.75)
    s.circle(cx, cy, 12.05, g, "#555e65", 0.25)
    s.circle(cx, cy, 4.2, "none", "#8f989e", 0.25)
    s.text(cx, cy - 2.2, ref, 2.6, "#111", weight="bold")
    s.text(cx, cy + 1.2, value, 2.1, "#222")
    s.text(cx, cy + 4.2, label, 1.9, "#555")
    reg[f"{ref}.case"] = (cx, cy - 12.0)


def jack(s, cx, cy, ref, reg, label, switched=False, flip=False, long_label=None):
    """Open-frame 1/4 in jack seen from inside the chassis. flip=True puts lugs towards -Y."""
    d = -1 if flip else 1
    s.circle(cx, cy, 9.5, s.radgrad([(0, "#f7f8f9"), (1, "#a3abb1")]), "#555e65", 0.25)
    s.circle(cx, cy, 5.2, "#e9ecee", "#737c83", 0.2)
    s.circle(cx, cy, 3.2, "#2c3136", "#111", 0.2)
    # tip spring
    s.rect(cx - 1.3, cy + (2 if d > 0 else -14), 2.6, 12, "#d9b56a", "#7a6020", 0.2, rx=0.6)
    lugs = [("S", -8.5, 4.0), ("T", 0.0, 13.2)] + ([("SW", 8.5, 5.5)] if switched else [])
    for name, dx, dy in lugs:
        x, y = cx + dx, cy + d * dy
        s.rect(x - 1.6, y - 2.2, 3.2, 4.4, "#d6dbdf", "#5c656c", 0.2, rx=0.5)
        s.circle(x, y, 0.7, "#444b50", "none", 0)
        dtext(s, x + (0 if name == "T" else (-3.4 if dx < 0 else 3.6)), y + (d * 4.6 if name == "T" else 0.7) + (0.5 if name == "T" and d > 0 else 0), name, 1.7, "#111", weight="bold", halo="#fff")
        reg[f"{ref}.{name}"] = (x, y)
    dtext(s, cx, cy - d * 11.5 + 0.8, f"{ref} {label}", 2.2, "#111", weight="bold", halo="#fff")


def mini_dpdt(s, cx, cy, ref, reg):
    s.rect(cx - 6.6, cy - 6.4, 13.2, 12.8, s.lingrad([(0, "#3f6fb5"), (1, "#274a80")]), "#1b2f52", 0.25, rx=0.8)
    k = 0
    for col, dx in enumerate((-2.7, 2.7)):
        for row, dy in enumerate((-4.2, 0.0, 4.2)):
            k = col * 3 + row + 1
            x, y = cx + dx, cy + dy
            s.rect(x - 1.1, y - 0.7, 2.2, 1.4, "#e8ecef", "#5c656c", 0.15)
            reg[f"{ref}.{k}"] = (x, y)
            dtext(s, cx + (-8.6 if col == 0 else 8.6), y + 0.6, str(k), 1.6, "#111", weight="bold", halo="#fff")
    dtext(s, cx, cy - 8.2, f"{ref} SHIFT", 2.1, "#111", weight="bold", halo="#fff")


def slide(s, cx, cy, ref, reg, d):
    """DP3T slide switch on the folded rear wall, seen from inside.  Lug 1 is at the TOP of the panel, which is the
    end nearest the top plate (lower on the page).  Rows A (left) and B (right)."""
    p, r = d["pitch"], d["row"]
    s.rect(cx - 7.0, cy - 21.1, 14.0, 42.2, "#c9ced3", "#59626a", 0.2, rx=2)
    s.rect(cx - 6.7, cy - 14.0, 13.4, 28.0, s.lingrad([(0, "#4a4f55"), (1, "#23272b")]), "#111", 0.25, rx=0.8)
    for sz in (-1, 1):
        s.circle(cx, cy + sz * d["screw"] / 2, 1.6, "#8b949b", "#333", 0.2)
    for col, dx in (("A", -r / 2), ("B", r / 2)):
        for k in range(1, 5):
            x, y = cx + dx, cy + (2.5 - k) * p
            s.rect(x - 1.2, y - 1.4, 2.4, 2.8, "#e3c27a", "#7a6020", 0.2)
            reg[f"{ref}.{col}{k}"] = (x, y)
            dtext(s, x + (-3.6 if col == "A" else 3.6), y + 0.6, f"{col}{k}", 1.4, "#111", weight="bold", halo="#fff")
    dtext(s, cx + 9.5, cy - 15.0, f"{ref} IMPEDANCE", 2.1, "#111", weight="bold", halo="#fff", anchor="start")
    dtext(s, cx + 9.5, cy - 12.4, "(slide)", 1.6, "#111", halo="#fff", anchor="start")
    dtext(s, cx, cy + 25.2, "slider toward top plate = 4\u03a9", 1.4, "#333", halo="#fff")


def toggle(s, cx, cy, ref, reg):
    """DPST power switch: left pole = live, right pole = neutral; upper lugs to T1, lower lugs from the inlet"""
    s.rect(cx - 10, cy - 13, 20, 26, s.lingrad([(0, "#4a4f55"), (1, "#23272b")]), "#111", 0.25, rx=1)
    s.rect(cx - 0.15, cy - 12, 0.3, 24, "#aeb4b9")      # divider between the poles
    for pole, dx in (("L", -5.0), ("N", 5.0)):
        for end, dy in (("OUT", -6.0), ("IN", 6.0)):
            s.rect(cx + dx - 2.0, cy + dy - 1.3, 4.0, 2.6, "#d9b56a", "#7a6020", 0.2)
            reg[f"{ref}.{pole}_{end}"] = (cx + dx, cy + dy)
        s.text(cx + dx, cy + 0.7, "LIVE" if pole == "L" else "NEUT", 1.7, "#fff", weight="bold")
    dtext(s, cx, cy + 23.5, f"{ref} POWER (DPST)", 2.1, "#111", weight="bold", halo="#fff")


def pilot(s, cx, cy, ref, reg):
    s.circle(cx, cy, 8.7, s.radgrad([(0, "#f7f8f9"), (1, "#a3abb1")]), "#555e65", 0.25)
    s.circle(cx, cy, 5.0, "#d9b56a", "#7a6020", 0.2)
    for name, dx in (("A", -6.5), ("B", 6.5)):
        s.rect(cx + dx - 1.4, cy + 6, 2.8, 7, "#d6dbdf", "#5c656c", 0.2, rx=0.5)
        reg[f"{ref}.{name}"] = (cx + dx, cy + 11.2)
    dtext(s, cx, cy - 10.3, f"{ref} PILOT #47", 2.1, "#111", weight="bold", halo="#fff")


def iec(s, cx, cy, ref, reg):
    s.rect(cx - 13.75, cy - 15.75, 27.5, 31.5, s.lingrad([(0, "#3a3e43"), (1, "#1c1f22")]), "#000", 0.25, rx=1.5)
    for sx in (-18, 18):
        s.circle(cx + sx, cy, 2.4, "#c9ced3", "#59626a", 0.2)
    s.rect(cx - 13.75, cy - 15.75, 27.5, 9, "#55595e", "#111", 0.15, rx=1)
    s.text(cx, cy - 10.0, "FUSE F1 T1A", 1.8, "#fff", weight="bold")
    for name, dx, dy in (("N", -7.5, 9.5), ("E", 0, 1.5), ("L", 7.5, 9.5)):
        x, y = cx + dx, cy + dy
        s.rect(x - 1.6, y - 3.2, 3.2, 6.4, "#e3c27a", "#7a6020", 0.2)
        s.text(x, y - 4.2, name, 1.8, "#fff", weight="bold")
        reg[f"{ref}.{name}"] = (x, y + 1.2)
    dtext(s, cx, cy + 20.5, "IEC C14 INLET", 2.1, "#111", weight="bold", halo="#fff")


def fuseholder(s, cx, cy, ref, reg):
    s.circle(cx, cy, 7.5, s.radgrad([(0, "#4a4f55"), (1, "#1c1f22")]), "#000", 0.25)
    for name, dx, dy in (("A", 0, 0), ("B", 6.6, 6.6)):
        s.rect(cx + dx - 1.5, cy + dy - 1.5, 3, 3, "#e3c27a", "#7a6020", 0.2)
        reg[f"{ref}.{name}"] = (cx + dx, cy + dy)
    dtext(s, cx, cy + 12.2, f"{ref} HT FUSE", 2.0, "#111", weight="bold", halo="#fff")


def earth_stud(s, cx, cy, reg):
    s.circle(cx, cy, 4.6, "#e7d36a", "#7a6a10", 0.25)
    s.poly([S.polar(cx, cy, 3.3, a) for a in range(0, 360, 60)], s.radgrad([(0, "#fff"), (1, "#8d959b")]), "#3d4449", 0.2)
    dtext(s, cx, cy + 8.0, "EARTH", 2.0, "#0a6b22", weight="bold", halo="#fff")
    reg["EARTH"] = (cx, cy)


def power_tx(s, pl, reg):
    """underside of the covered toroid: plate outline, centre bolt, four plate bolts and the two lead holes"""
    d = G.PT
    cx, cy = pl(d["x"], d["y"])
    s.rect(cx - d["plate"] / 2, cy - d["plate"] / 2, d["plate"], d["plate"], "none", "#8b949b", 0.3, dash="2 1.5", rx=4)
    s.circle(cx, cy, d["cover"] / 2, "none", "#8b949b", 0.3, dash="2 1.5")
    s.text(cx, cy - 14, "T1 power transformer (on top side)", 2.4, "#6a737a")
    s.text(cx, cy - 10.5, "Antek AS-05TC250 in CA-003 cover", 2.0, "#6a737a")
    nut(s, cx, cy, 5.5)
    for xy in G.iron_mounts(d):
        nut(s, *pl(*xy))
    for k, xy in G.PT_LEADS.items():
        x, y = pl(*xy)
        s.circle(x, y, d["lead_hole"] / 2, "#2a2a2a", "#000", 0.2)
        s.circle(x, y, d["lead_hole"] / 2 - 1.8, "#5b5b5b", "#000", 0.15)
        reg[f"PT.{k}"] = (x, y)


def can_cap(s, cx, cy, reg):
    r = 20.0
    s.circle(cx, cy, r + 2.2, "#c9ced3", "#59626a", 0.25)   # clamp ring
    for dx in (-25.4, 25.4):
        s.rect(cx + dx - 4.5, cy - 3.5, 9, 7, "#c9ced3", "#59626a", 0.2, rx=1)
        s.circle(cx + dx, cy, 1.9, s.radgrad([(0, "#fff"), (1, "#8d959b")]), "#3d4449", 0.15)
    s.circle(cx, cy, r, s.radgrad([(0, "#5b4a3a"), (1, "#2f261d")]), "#16110c", 0.25)
    lug = {"40": (8.5, -8.5), "20a": (8.5, 8.5), "20b": (-8.5, 8.5), "20c": (-8.5, -8.5)}
    names = {"40": "40µ B+2", "20a": "20µ B+3", "20b": "20µ B+4", "20c": "20µ B+5"}
    for k, (dx, dy) in lug.items():
        x, y = cx + dx, cy + dy
        s.rect(x - 1.8, y - 1.8, 3.6, 3.6, "#e8ecef", "#5c656c", 0.2, rx=0.5)
        s.circle(x, y, 0.7, "#444b50", "none", 0)
        reg[f"CAN.{k}"] = (x, y)
        s.text(x + (-1 if dx < 0 else 1) * 0.0, y + (-3.0 if dy < 0 else 4.6), names[k], 1.55, "#fff", weight="bold")
    s.rect(cx - 1.6, cy - 1.6, 3.2, 3.2, "#d9b56a", "#7a6020", 0.2)
    reg["CAN.G"] = (cx, cy)
    s.text(cx, cy + 0.6 - 3.6, "", 1.5)
    s.text(cx - 13.5, cy + 0.6, "–", 2.2, "#fff", weight="bold")
    dtext(s, cx, cy - r - 4.2, "C14-C17 CAN 40/20/20/20µF 500V", 2.2, "#111", weight="bold", halo="#fff")


def grommet(s, cx, cy, label=None):
    s.circle(cx, cy, 6.4, "#2a2a2a", "#000", 0.2)
    s.circle(cx, cy, 3.4, "#5b5b5b", "#000", 0.15)
    if label:
        dtext(s, cx, cy - 8.0, label, 2.0, "#111", weight="bold", halo="#fff")


def nut(s, cx, cy, r=4.0):
    s.poly([S.polar(cx, cy, r, a) for a in range(0, 360, 60)], s.radgrad([(0, "#fff"), (1, "#8d959b")]), "#3d4449", 0.2)
    s.circle(cx, cy, r * 0.42, "#59626a", "#2b3035", 0.15)


def small_res(s, p1, p2, ref, ohms, watts=0.5, label=True, lab_off=(0, 0), halo="#fff"):
    S.resistor(s, p1, p2, ohms, ref, P.value(ref), watts)
    if label:
        mx, my = (p1[0] + p2[0]) / 2 + lab_off[0], (p1[1] + p2[1]) / 2 + lab_off[1]
        dtext(s, mx, my, f"{ref} {fmt_val(P.value(ref))}", 1.8, "#111", weight="bold", halo=halo)
