"""1:1 drilling / cutting templates, wood patterns and exterior views.

Every template is drawn as seen from the OUTSIDE of the surface you mark out,
at true size (1 SVG unit = 1 mm).  build_all.py converts them to PDF.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amp_geom as G  # noqa: E402
import svg as S  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
RED = "#b00020"

NUMBER_DRILL = {2.6: "#37", 3.7: "#27 or 5/32\""}  # where a wire-gauge bit fits better than any 64th


def imp(d):
    """Shop bit for a metric hole: smallest 1/64 in not more than 0.1 mm under size, or a number drill."""
    if d in NUMBER_DRILL:
        return NUMBER_DRILL[d]
    n = math.ceil((d - 0.1) / 25.4 * 64)
    whole, n = divmod(n, 64)
    g = math.gcd(n, 64)
    frac = f"{n // g}/{64 // g}" if n else ""
    return (f"{whole}-{frac}" if whole and frac else str(whole) if whole else frac) + '"'


def drill(d):
    return f"{d:g} ({imp(d)})"


def hole(s, x, y, d, label=None, lab_dx=0.0, lab_dy=None, fill="#ffffff"):
    s.circle(x, y, d / 2, fill, "#000", 0.2)
    r = max(d / 2 + 1.5, 3.0)
    s.crosshair(x, y, r, "#000", 0.12)
    if label:
        s.text(x + lab_dx, y + (lab_dy if lab_dy is not None else -(d / 2 + 2.0)), label, 2.0, RED, weight="bold", halo="#fff")


def scale_bar(s, x, y):
    s.line(x, y, x + 100, y, "#000", 0.3)
    for i in range(0, 101, 10):
        s.line(x + i, y - (2.5 if i % 50 == 0 else 1.5), x + i, y, "#000", 0.2)
    s.text(x + 50, y + 4, "SCALE CHECK: this bar must measure exactly 100 mm (3.937 in). Print at 100 % / 'actual size'.", 2.6, "#000")


def title(s, x, y, t, sub=None):
    s.text(x, y, t, 4.6, "#111", anchor="start", weight="bold")
    if sub:
        for i, line in enumerate(sub if isinstance(sub, list) else [sub]):
            s.text(x, y + 5.5 + i * 4.0, line, 2.7, "#333", anchor="start")


def coord_table(s, x, y, rows, head=("Hole", "X mm", "Y mm", "Dia mm (drill)", "For")):
    cw = [20, 16, 16, 34, 62]
    s.rect(x, y, sum(cw), 5, "#eceff1", "#555", 0.2)
    cx = x
    for h, w in zip(head, cw):
        s.text(cx + 1.2, y + 3.6, h, 2.3, "#111", anchor="start", weight="bold")
        cx += w
    for i, r in enumerate(rows):
        yy = y + 5 + i * 4.2
        s.rect(x, yy, sum(cw), 4.2, "#fff" if i % 2 else "#f7f8f9", "#999", 0.1)
        cx = x
        for v, w in zip(r, cw):
            s.text(cx + 1.2, yy + 3.1, v, 2.2, "#111", anchor="start")
            cx += w
    return y + 5 + len(rows) * 4.2


def top_holes():
    """[(name, xb, y, dia, purpose)] on the top plate, B coordinates."""
    hs = []
    for name, t in G.TUBES.items():
        geo = G.NOVAL if t["kind"] == "noval" else G.OCTAL
        hs.append((name, t["x"], t["y"], geo["hole"], f"{t['type']} socket"))
        for i, sx in enumerate((-1, 1)):
            hs.append((f"{name}{'ab'[i]}", t["x"] + sx * geo["mount"] / 2, t["y"], geo["mount_hole"], "socket screw M3 x 10 (mark from socket)"))
    for nm, d, what in (("T1", G.PT, "CA-003 plate, bolt M4 x 10 (mark from plate)"), ("T2", G.OT, "T2 foot, bolt M4 x 10 (mark from T2)"), ("L1", G.CHOKE, "choke bolt M4 x 10")):
        for i, (x, y) in enumerate(G.iron_mounts(d)):
            hs.append((f"{nm}{'abcd'[i]}", x, y, d["hole"], what))
    hs.append(("T1", G.PT["x"], G.PT["y"], G.PT["bolt_hole"], "T1 centre screw (match the cover kit's)"))
    for k, what in (("PRI", "G4"), ("SEC", "G5")):
        hs.append((what, *G.PT_LEADS[k], G.PT["lead_hole"], "T1 " + {"PRI": "mains", "SEC": "secondary"}[k] + " leads, under the plate slot"))
    hs.append(("CAN", G.CAN["x"], G.CAN["y"], G.CAN["hole"], "can capacitor (check against the can)"))
    for i, sx in enumerate((-1, 1)):
        hs.append((f"CAN{'ab'[i]}", G.CAN["x"] + sx * G.CAN["clamp"] / 2, G.CAN["y"], G.CAN["clamp_hole"], "can clamp screw M3 x 10 (mark from clamp)"))
    gh = 12.7
    for k, (x, y) in G.GROMMETS.items():
        hs.append(({"OT_PRI": "G1", "OT_SEC": "G2", "CHOKE": "G3"}[k], x, y, gh, "grommet: " + {"OT_PRI": "T2 primary, under T2", "OT_SEC": "T2 secondary, under T2", "CHOKE": "L1 leads, under L1"}[k]))
    for i, (u, v) in enumerate(G.MAIN_MOUNTS):
        hs.append((f"M{i+1}", G.MAIN_ORIGIN[0] + u, G.MAIN_ORIGIN[1] + v, G.MOUNT_DRILL, "main board stand-off 6-32 x 1/4"))
    for i, (u, v) in enumerate(G.POWER_MOUNTS):
        hs.append((f"W{i+1}", G.POWER_ORIGIN[0] + u, G.POWER_ORIGIN[1] + v, G.MOUNT_DRILL, "power board stand-off 6-32 x 1/4"))
    return hs


def top_template(path):
    m = 20
    s = S.Svg(G.W + 2 * m + 190, G.D + 2 * m + 26, "#fff", "Top plate drilling template")
    ox, oy = m, m + 22
    title(s, m, 9, "TOP PLATE - DRILLING TEMPLATE (seen from ABOVE, outside)  1:1",
          ["Hammond 1444-32, 431.8 x 254.0 mm.  FRONT edge is at the bottom of this sheet.  X is measured from the LEFT edge, "
           "Y from the FRONT edge, as seen from above.",
           "Tape the print to the chassis, centre-punch through the crosshairs, drill pilot holes 3 mm (1/8 in) first. "
           "Large holes: step drill, chassis punch (3/4 in, 1-3/16 in) or hole saw (1-5/8 in)."])

    def P(xb, y):
        return ox + (G.W - xb), oy + (G.D - y)
    s.rect(ox, oy, G.W, G.D, "#f4f5f6", "#000", 0.35)
    # wood deck zone
    s.rect(ox, oy + G.D - G.DECK_D, G.W, G.DECK_D, "#f3e6d3", "#a07a4a", 0.2, dash="3 1.5")
    s.text(ox + G.W / 2, oy + G.D - 6, "covered by the wood front deck (stand-off screw heads are hidden here)   -   FRONT", 2.8, "#8a6030")
    s.text(ox + G.W / 2, oy + 5, "REAR", 2.8, "#555")
    # outlines of parts (reference only)
    for d, nm in ((G.OT, "T2 OUTPUT TRANSFORMER"), (G.CHOKE, "L1 CHOKE")):
        cx, cy = P(d["x"], d["y"])
        if "overall" in d:
            s.rect(cx - d["overall"] / 2, cy - 9, d["overall"], 18, "none", "#888", 0.15, dash="2 1")
        s.rect(cx - d["core_w"] / 2, cy - d["depth"] / 2, d["core_w"], d["depth"], "none", "#888", 0.15, dash="2 1")
        s.text(cx, cy - 4, nm, 2.0, "#888")
    cx, cy = P(G.PT["x"], G.PT["y"])
    s.rect(cx - G.PT["plate"] / 2, cy - G.PT["plate"] / 2, G.PT["plate"], G.PT["plate"], "none", "#888", 0.15, dash="2 1", rx=5)
    s.circle(cx, cy, G.PT["cover"] / 2, "none", "#888", 0.15, dash="2 1")
    s.text(cx, cy + 12, "T1 in CA-003 cover", 2.0, "#888")
    rows = []
    for name, xb, y, d, what in top_holes():
        x, yy = P(xb, y)
        hole(s, x, yy, d, name)
        rows.append((name, f"{G.W - xb:.1f}", f"{y:.1f}", drill(d), what))
    for name, t in G.TUBES.items():
        x, yy = P(t["x"], t["y"])
        s.text(x, yy + 1, name, 2.6, "#555")
    rows.sort(key=lambda r: (r[4], float(r[1])))
    coord_table(s, ox + G.W + 10, oy, rows)
    scale_bar(s, ox, oy + G.D + 8)
    s.save(path)
    return s


def wall_template(path, which):
    m = 20
    s = S.Svg(G.W + 2 * m, G.H + 2 * m + 78, "#fff", f"{which} panel template")
    ox, oy = m, m + 22
    front = which == "FRONT"
    title(s, m, 9, f"{which} PANEL - DRILLING TEMPLATE (seen from OUTSIDE)  1:1",
          ["431.8 x 76.2 mm.  The TOP edge of the sheet is the top plate edge.  X from the LEFT edge as seen from outside, "
           "Z down from the top edge.  All centres are on the centre line Z = 38.1 mm unless noted."])
    s.rect(ox, oy, G.W, G.H, "#f4f5f6", "#000", 0.35)
    s.line(ox, oy + G.ZC, ox + G.W, oy + G.ZC, "#888", 0.12, dash="4 1.5 1 1.5")
    rows = []
    items = G.FRONT if front else G.REAR
    for ref, d in items.items():
        x = ox + ((G.W - d["x"]) if front else d["x"])
        y = oy + G.ZC
        xv = (G.W - d["x"]) if front else d["x"]
        if d["kind"] == "iec":
            cw, ch = d["cut_w"], d["cut_h"]
            s.rect(x - cw / 2, y - ch / 2, cw, ch, "#fff", "#000", 0.2, rx=1.5)
            s.crosshair(x, y, 6)
            s.text(x, y - ch / 2 - 2, f"IEC cut-out {cw} x {ch} ({cw/25.4:.3f} x {ch/25.4:.3f} in)", 2.0, RED, weight="bold", halo="#fff")
            for sx in (-1, 1):
                hole(s, x + sx * d["screw"] / 2, y, d["screw_hole"])
            rows.append(("IEC", f"{xv:.1f}", f"{G.ZC:.1f}", f"{cw} x {ch} cut-out, R1.5", "Schurter 6200.2300 inlet"))
            rows.append(("IEC a/b", f"{xv - 18:.1f} / {xv + 18:.1f}", f"{G.ZC:.1f}", drill(d["screw_hole"]), "M3 x 8 screws + nuts (36 mm centres)"))
            continue
        if d["kind"] == "slide":          # vertical slot, screw holes above and below
            sw, sh = d["slot"]
            s.rect(x - sw / 2, y - sh / 2, sw, sh, "#fff", "#000", 0.2, rx=0.5)
            s.crosshair(x, y, 4)
            for sz in (-1, 1):
                hole(s, x, y + sz * d["screw"] / 2, d["screw_hole"])
            s.rect(x - 7.0, y - 21.1, 14.0, 42.2, "none", "#999", 0.12, dash="1.5 1")
            s.text(x + 5.5, y - sh / 2 - 3, ref, 2.0, RED, weight="bold", halo="#fff", anchor="start")
            for t, dz in (("4 Ω", -d["throw"]), ("8 Ω", 0), ("16 Ω", d["throw"])):
                s.text(x - 8, y + dz + 0.7, t, 2.0, "#555", anchor="end")
            s.text(x, y + 26.5, d["label"], 2.2, "#555")
            rows.append((ref, f"{xv:.1f}", f"{G.ZC:.1f}", f"slot {sw} x {sh} ({sw/25.4:.3f} x {sh/25.4:.3f} in)", "Switchcraft 11D1049X slide switch, slider vertical"))
            rows.append((f"{ref} a/b", f"{xv:.1f}", f"{G.ZC - d['screw'] / 2:.1f} / {G.ZC + d['screw'] / 2:.1f}", drill(d["screw_hole"]),
                         "4-40 x 3/8 screws into the switch flange"))
            continue
        hole(s, x, y, d["hole"], ref)
        if d.get("label"):
            s.text(x, y + d["hole"] / 2 + 5.5, d["label"], 2.2, "#555")
        note = {"pot": "CTS 450 pot", "jack": "Switchcraft jack" + ("" if front else " in S1029 shoulder washer"),
                "mini": "Carling 2M1 mini toggle", "pilot": "Fender-style pilot lamp", "toggle": "DPST power toggle (match its bushing)",
                "fuse": "Schurter FEF fuse holder (12.7 with 12.0 flat)", "earth": "safety-earth bolt M4 x 10 + toothed washer"}[d["kind"]]
        rows.append((ref, f"{xv:.1f}", f"{G.ZC:.1f}", drill(d["hole"]), note))
    rows.sort(key=lambda r: float(r[1].split()[0]))
    coord_table(s, ox, oy + G.H + 16, rows, head=("Hole", "X mm", "Z mm", "Dia mm (drill)", "For"))
    scale_bar(s, ox + 180, oy + G.H + 22)
    if front:
        s.text(ox + 180, oy + G.H + 36, "The same hole pattern is used for the 1/8 in wood fascia - see wood_parts.", 2.6, "#333", anchor="start")
        s.text(ox + 180, oy + G.H + 41, "Snap off (or file flat) the anti-rotation tabs of the pots.", 2.6, "#333", anchor="start")
    else:
        s.text(ox + 180, oy + G.H + 36, "Jack holes are 7/16 in so the S1029 shoulder washers isolate the jacks from the chassis.", 2.6, "#333", anchor="start")
        s.text(ox + 180, oy + G.H + 41, "SW3: drill 15/64 in (5.95 mm) at both slot ends, cut out between and file to 5.95 x 19.5 mm (0.234 x 0.768 in). Dashed = switch flange. Slider up = 4 Ω.", 2.6, "#333", anchor="start")
    s.save(path)
    return s


def end_template(path):
    m = 20
    s = S.Svg(G.D + 2 * m + 20, G.H + 2 * m + 46, "#fff", "End wall template")
    ox, oy = m, m + 22
    title(s, m, 9, "END WALLS (both) - CHEEK SCREW HOLES  1:1",
          ["254.0 x 76.2 mm, seen from outside.  The pattern is symmetrical front-to-back, so it serves both ends.",
           "Clearance holes 4.4 mm (11/64 in) for 8-32 x 1/2 in machine screws that pull the wood cheeks against the chassis (brass inserts in the wood)."])
    s.rect(ox, oy, G.D, G.H, "#f4f5f6", "#000", 0.35)
    for i, (y, z) in enumerate(G.CHEEK_SCREWS):
        hole(s, ox + y, oy + z, 4.4, f"E{i+1}  X {y:.0f} / Z {z:.0f}")
    s.text(ox + G.D / 2, oy + 6, "TOP PLATE EDGE", 2.4, "#555")
    scale_bar(s, ox, oy + G.H + 10)
    s.save(path)
    return s


def board_template(path, cols, L, mounts, name):
    m = 18
    s = S.Svg(L + 2 * m, G.BOARD_W + 2 * m + 44, "#fff", f"{name} drilling template")
    ox, oy = m, m + 20
    title(s, m, 9, f"{name} - DRILLING TEMPLATE  1:1",
          [f"{L:.1f} x {G.BOARD_W:.1f} mm ({L/G.IN:.2f} x 3.00 in), 3 mm (1/8 in) G-10.  Component side up; top edge faces the tube sockets.",
           f"o = turret, drill {G.TURRET_DRILL} mm ({imp(G.TURRET_DRILL)}) - test-fit one turret in scrap first      + in square = stand-off, drill {G.MOUNT_DRILL} mm ({imp(G.MOUNT_DRILL)}) for 6-32 x 1/4 in screws"])

    def P(u, v):
        return ox + u, oy + (G.BOARD_W - v)
    s.rect(ox, oy, L, G.BOARD_W, "#fbfaf2", "#000", 0.35)
    n = 0
    xs = []
    for c in cols:
        for v, net in ((G.ROW_TOP, c["top"]), (G.ROW_MID, c["mid"]), (G.ROW_BOT, c["bot"])):
            if not net:
                continue
            x, y = P(c["u"], v)
            s.circle(x, y, G.TURRET_DRILL / 2, "#fff", "#000", 0.2)
            s.crosshair(x, y, 2.6)
            n += 1
        xs.append(c["u"])
        x, y = P(c["u"], G.BOARD_W)
        s.text(x, oy - 1.2, f"{c['u']:.1f}", 1.7, RED, rot=-90, anchor="start")
        s.text(x, P(0, (G.ROW_TOP + G.ROW_BOT) / 2)[1] + 0.6, "+".join(p[0] for p in c["parts"]), 1.7, "#777", rot=-90)
    for u in G.bus_turrets(L):
        x, y = P(u, G.ROW_BUS)
        s.circle(x, y, G.TURRET_DRILL / 2, "#fff", "#000", 0.2)
        s.crosshair(x, y, 2.6)
        s.text(x, y + 5.2, f"{u:.1f}", 1.7, RED)
        n += 1
    for (u, v) in mounts:
        x, y = P(u, v)
        s.rect(x - 3.2, y - 3.2, 6.4, 6.4, "none", "#000", 0.15)
        s.circle(x, y, G.MOUNT_DRILL / 2, "#fff", "#000", 0.2)
        s.crosshair(x, y, 4.2)
        s.text(x, y - 4.4, f"{u:.1f}, {v:.1f}", 1.7, RED, halo="#fbfaf2")
    for v, lab in ((G.ROW_TOP, "top row"), (G.ROW_MID, "centre turrets"), (G.ROW_BOT, "bottom row"), (G.ROW_BUS, "ground bus")):
        x, y = P(L, v)
        s.line(ox, y, ox + L, y, "#999", 0.1, dash="1 1")
        s.text(x + 1.5, y + 0.8, f"{v:.1f}", 2.0, RED, anchor="start")
    s.text(ox + L + 1.5, oy - 1.5, "v (mm from", 1.7, "#555", anchor="start")
    s.text(ox, oy + G.BOARD_W + 9.5, f"u = mm from the left edge (red figures along the top).  v = mm up from the bottom edge.  {n} turrets, {len(mounts)} stand-off holes.", 2.5, "#333", anchor="start")
    scale_bar(s, ox, oy + G.BOARD_W + 17)
    s.save(path)
    return s, n


# ------------------------------------------------------------------ wood
def wood(s, x, y, w, h, base="#6b3f22", light="#8a5730", grain="#4a2a14", seed=1, vertical=False, rx=0):
    g = s.lingrad([(0, light), (0.5, base), (1, light)], 0, 0, 0 if vertical else 1, 1 if vertical else 0)
    cid = s.uid("clip")
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>')
    s.rect(x, y, w, h, g, "#2f1a0b", 0.3, rx=rx)
    s.add(f'<g clip-path="url(#{cid})" opacity="0.55">')
    import random
    rnd = random.Random(seed)
    n = int((h if not vertical else w) / 2.2)
    for i in range(n):
        if not vertical:
            yy = y + (i + rnd.random()) * h / n
            amp, ph, wl = rnd.uniform(0.3, 1.6), rnd.uniform(0, 6.3), rnd.uniform(60, 180)
            d = "M" + " L".join(f"{x + t:.1f},{yy + amp * math.sin(t / wl * 6.283 + ph):.2f}" for t in range(0, int(w) + 8, 8))
        else:
            xx = x + (i + rnd.random()) * w / n
            amp, ph, wl = rnd.uniform(0.3, 1.6), rnd.uniform(0, 6.3), rnd.uniform(60, 180)
            d = "M" + " L".join(f"{xx + amp * math.sin(t / wl * 6.283 + ph):.2f},{y + t:.1f}" for t in range(0, int(h) + 8, 8))
        s.path(d, stroke=grain if rnd.random() > 0.3 else "#a8743f", sw=rnd.uniform(0.15, 0.5))
    s.add("</g>")


def wood_parts(path):
    m = 20
    fas_h = G.H + 1.3 + G.DECK_T
    s = S.Svg(G.W + 2 * m, fas_h + G.DECK_D + G.CHEEK_H + 4 * 26 + 40, "#fff", "Wood parts")
    title(s, m, 9, "WOOD PARTS - CUTTING / DRILLING PATTERNS  1:1",
          ["Grain runs along the long dimension.  Finish all faces (oil / shellac / lacquer) before assembly; "
           "keep finish out of the insert holes."])
    # --- fascia
    ox, oy = m, 34
    s.text(ox, oy - 3, f"A. FRONT FASCIA  431.8 x {fas_h:.1f} x 3.2 mm (1/8 in) - seen from the FRONT.  Holes line up with the chassis front panel.",
           2.9, "#111", anchor="start", weight="bold")
    s.rect(ox, oy, G.W, fas_h, "#f3e6d3", "#000", 0.35)
    zc = G.DECK_T + G.ZC
    s.line(ox, oy + zc, ox + G.W, oy + zc, "#888", 0.12, dash="4 1.5 1 1.5")
    s.line(ox, oy + G.DECK_T, ox + G.W, oy + G.DECK_T, "#a07a4a", 0.15, dash="2 1")
    s.text(ox + 3, oy + G.DECK_T - 1.2, "chassis top edge (deck thickness above this line)", 2.0, "#8a6030", anchor="start")
    for ref, d in G.FRONT.items():
        x = ox + (G.W - d["x"])
        dia = d["hole"] + (0.5 if d["kind"] in ("pot", "jack") else 0.3)
        hole(s, x, oy + zc, dia, f"{ref} Ø{dia:g} ({imp(dia)})")
        s.text(x, oy + zc + dia / 2 + 5.2, f"X {G.W - d['x']:.1f}", 2.0, "#555")
    s.dim_v(oy, oy + zc, ox + G.W + 6, f"{zc:.1f}")
    # --- deck
    oy2 = oy + fas_h + 26
    s.text(ox, oy2 - 3, f"B. TOP FRONT DECK  431.8 x {G.DECK_D:.0f} x 6.4 mm (1/4 in) - UNDERSIDE shown.  9 mm x 3 mm deep (3/8 in Forstner x 1/8 in) relief pockets clear the 6-32 x 1/4 in stand-off screw heads.",
           2.9, "#111", anchor="start", weight="bold")
    s.rect(ox, oy2, G.W, G.DECK_D, "#f3e6d3", "#000", 0.35)
    s.text(ox + G.W / 2, oy2 + G.DECK_D - 3, "FRONT EDGE (flush with the fascia face)", 2.4, "#8a6030")
    s.text(ox + G.W / 2, oy2 + 5, "REAR EDGE - chamfer / round over, faces the tubes", 2.4, "#8a6030")
    # underside view = same orientation as the B view (x = xb), front at the bottom
    for i, (u, v) in enumerate(G.MAIN_MOUNTS + G.POWER_MOUNTS):
        org = G.MAIN_ORIGIN if i < len(G.MAIN_MOUNTS) else G.POWER_ORIGIN
        xb, y = org[0] + u, org[1] + v
        hole(s, ox + xb, oy2 + (G.DECK_D - (y + G.FASCIA_T * 0)), 9.0, f"{xb:.1f} / {y:.1f}")
    s.text(ox, oy2 + G.DECK_D + 5, "Pocket positions: X from the left edge of this (underside) view / Y from the front edge.  The deck front edge sits flush with the chassis front face; "
           "the fascia covers its end grain.", 2.5, "#333", anchor="start")
    # --- cheeks
    oy3 = oy2 + G.DECK_D + 30
    s.text(ox, oy3 - 3, f"C. SIDE CHEEKS (2 off, mirror pair)  {G.CHEEK_L:.0f} x {G.CHEEK_H:.0f} x 19 mm (3/4 in) - INSIDE face shown.  "
           "Drill 6.4 mm (1/4 in) x 12 mm (1/2 in) deep for E-Z LOK 400-008 #8-32 brass inserts (8-32 x 1/2 in screws).", 2.9, "#111", anchor="start", weight="bold")
    s.rect(ox, oy3, G.CHEEK_L, G.CHEEK_H, "#f3e6d3", "#000", 0.35, rx=6)
    fx, tz = 8.0, G.DECK_T + 8.0     # chassis front face / top plate relative to the cheek's front / top edges
    s.rect(ox + fx, oy3 + tz, G.D, G.H + 1.3, "none", "#888", 0.15, dash="2 1")
    s.text(ox + fx + G.D / 2, oy3 + tz + 8, "chassis end wall outline (254 x 77.5)", 2.2, "#888")
    for i, (y, z) in enumerate(G.CHEEK_SCREWS):
        hole(s, ox + fx + y, oy3 + tz + z, 6.4, f"{fx + y:.0f} / {tz + z:.1f}")
    s.dim_h(ox, ox + fx, oy3 + G.CHEEK_H + 5, f"{fx:.0f}")
    s.dim_v(oy3, oy3 + tz, ox + G.CHEEK_L + 6, f"{tz:.1f}")
    s.text(ox + G.CHEEK_L + 14, oy3 + 12, "Front edge of the cheek is at the LEFT.", 2.5, "#333", anchor="start")
    s.text(ox + G.CHEEK_L + 14, oy3 + 17, "Insert positions: mm from the front edge /", 2.5, "#333", anchor="start")
    s.text(ox + G.CHEEK_L + 14, oy3 + 22, "mm from the top edge.", 2.5, "#333", anchor="start")
    s.text(ox + G.CHEEK_L + 14, oy3 + 30, "Cheeks stand 8 mm proud of the deck and", 2.5, "#333", anchor="start")
    s.text(ox + G.CHEEK_L + 14, oy3 + 35, "4.8 mm proud of the fascia; 6 mm round-over", 2.5, "#333", anchor="start")
    s.text(ox + G.CHEEK_L + 14, oy3 + 40, "on the outer edges.  Shape the top edge to taste.", 2.5, "#333", anchor="start")
    scale_bar(s, ox, oy3 + G.CHEEK_H + 16)
    s.save(path)
    return s


# ------------------------------------------------------------------ exterior views
def glass(s, cx, cy, r, tint="#cfd8dc"):
    g = s.radgrad([(0, "#ffffff"), (0.35, "#e9eef0"), (0.8, tint), (1, "#8d9aa0")], 0.35, 0.35, 0.8)
    s.circle(cx + 1.2, cy + 1.6, r + 1.2, "#000", "none", 0, extra='opacity="0.18"')
    s.circle(cx, cy, r, g, "#5d6a70", 0.3)
    s.circle(cx, cy, r * 0.55, s.radgrad([(0, "#f6b26b"), (0.6, "#8b8f92"), (1, "#5f6569")], 0.5, 0.5, 0.6), "#555", 0.2, extra='opacity="0.85"')
    s.circle(cx - r * 0.35, cy - r * 0.35, r * 0.18, "#fff", "none", 0, extra='opacity="0.7"')


def top_view(path):
    m = 26
    ch = G.CHEEK_T
    s = S.Svg(G.W + 2 * ch + 2 * m, G.CHEEK_L + 2 * m + 20, "#ffffff", "Top view")
    ox, oy = m + ch, m + 16 + 8   # chassis origin (left edge, REAR edge) on the page

    def P(xb, y):
        return ox + (G.W - xb), oy + (G.D - y)
    title(s, m, 10, "FINISHED HEAD - TOP VIEW", "Front is at the bottom.  1:1 - can be used to check transformer and tube positions against the real parts.")
    alu = s.lingrad([(0, "#eef0f2"), (0.5, "#d9dde0"), (1, "#c6cbd0")], 0, 0, 1, 1)
    s.rect(ox, oy, G.W, G.D, alu, "#7b848c", 0.3)
    # brushed lines
    for i in range(0, int(G.D), 3):
        s.line(ox, oy + i + 0.7, ox + G.W, oy + i + 0.7, "#ffffff", 0.15, extra='opacity="0.35"')
    # deck + cheeks
    wood(s, ox, oy + G.D - G.DECK_D, G.W, G.DECK_D + G.FASCIA_T, seed=3)
    for xx, sd in ((ox - ch, 5), (ox + G.W, 7)):
        wood(s, xx, oy - 8, ch, G.CHEEK_L, seed=sd, vertical=True, rx=3)
    # iron (the lead holes are hidden underneath)
    cx, cy = P(G.OT["x"], G.OT["y"])
    ow, od = G.OT["core_w"], G.OT["depth"]
    s.rect(cx - ow / 2, cy - od / 2, ow, od, s.lingrad([(0, "#c9ced2"), (0.5, "#eef0f2"), (1, "#a4abb1")]), "#4c545a", 0.3, rx=5)
    s.rect(cx - ow / 2, cy - 12.7, ow, 25.4, s.lingrad([(0, "#3a3e43"), (0.5, "#565b61"), (1, "#24272a")], 0, 0, 1, 0), "#111", 0.3)
    s.text(cx, cy + 1, "T2 OT10SE", 2.8, "#e8e8e8", weight="bold")
    for d, nm in ((G.CHOKE, "L1 158M"),):
        cx, cy = P(d["x"], d["y"])
        s.rect(cx - d["overall"] / 2, cy - 8, d["overall"], 16, "#2c2f33", "#111", 0.3, rx=7)
        for sx in (-1, 1):
            s.circle(cx + sx * d["mount"] / 2, cy, 3.4, s.radgrad([(0, "#fff"), (1, "#8d959b")]), "#333", 0.2)
        s.rect(cx - d["core_w"] / 2 + 6, cy - d["depth"] / 2, d["core_w"] - 12, d["depth"], s.lingrad([(0, "#b7772f"), (0.5, "#d99a4e"), (1, "#8f5a1f")]), "#4d2f0d", 0.25, rx=4)
        s.rect(cx - d["core_w"] / 2, cy - d["depth"] / 2 + 9, d["core_w"], d["depth"] - 18, s.lingrad([(0, "#3a3e43"), (0.5, "#565b61"), (1, "#24272a")], 0, 0, 1, 0), "#111", 0.3, rx=1.5)
        s.text(cx, cy + 1, nm, 2.8, "#e8e8e8", weight="bold")
    # can
    cx, cy = P(G.CAN["x"], G.CAN["y"])
    for sx in (-1, 1):
        s.rect(cx + sx * 25.4 - 5, cy - 4, 10, 8, "#c5cacf", "#59626a", 0.2, rx=1.5)
        s.circle(cx + sx * 25.4, cy, 2, "#eee", "#333", 0.2)
    s.circle(cx, cy, 22.2, "#c5cacf", "#59626a", 0.3)
    s.circle(cx, cy, 20, s.radgrad([(0, "#6aa0e0"), (0.7, "#2f62a8"), (1, "#173a6b")], 0.4, 0.35, 0.7), "#0f2748", 0.3)
    s.text(cx, cy + 1, "C14-17", 2.6, "#fff", weight="bold")
    # toroid bolt
    cx, cy = P(G.PT["x"], G.PT["y"])
    s.rect(cx - G.PT["plate"] / 2, cy - G.PT["plate"] / 2, G.PT["plate"], G.PT["plate"], "#26282a", "#000", 0.3, rx=6)
    for xb, y in G.iron_mounts(G.PT):
        s.circle(*P(xb, y), 3.4, s.radgrad([(0, "#fff"), (1, "#8d959b")]), "#333", 0.2)
    s.circle(cx, cy, G.PT["cover"] / 2, s.radgrad([(0, "#6a6e72"), (0.75, "#2e3134"), (1, "#151617")], 0.4, 0.35, 0.75), "#000", 0.3)
    s.poly([S.polar(cx, cy, 5.5, a) for a in range(0, 360, 60)], "#1a1b1c", "#000", 0.2)
    s.text(cx, cy + 14, "T1 (CA-003)", 2.8, "#d8d8d8", weight="bold")
    # tubes
    for name, t in G.TUBES.items():
        cx, cy = P(t["x"], t["y"])
        r = 11 if t["kind"] == "noval" else 16.6
        geo = G.NOVAL if t["kind"] == "noval" else G.OCTAL
        if t["kind"] == "octal":
            s.rect(cx - geo["mount"] / 2 - 4, cy - 5, geo["mount"] + 8, 10, "#c5cacf", "#59626a", 0.2, rx=4)
        for sx in (-1, 1):
            s.circle(cx + sx * geo["mount"] / 2, cy, 1.7, "#eee", "#333", 0.2)
        glass(s, cx, cy, r)
        s.text(cx, cy + r + 5, f"{name} {t['type']}", 2.6, "#222", weight="bold", halo="#dfe2e5")
    # knobs seen from above
    for ref, d in G.FRONT.items():
        cx = ox + (G.W - d["x"])
        y0 = oy + G.D + G.FASCIA_T
        if d["kind"] == "pot":
            s.rect(cx - 9.5, y0, 19, 13.5, s.lingrad([(0, "#f1e7cf"), (1, "#c9b98f")], 0, 0, 1, 0), "#5b5035", 0.25, rx=2)
        elif d["kind"] == "pilot":
            s.rect(cx - 8, y0, 16, 8, "#d8a02a", "#7a5a10", 0.25, rx=3)
        elif d["kind"] in ("toggle", "mini"):
            s.rect(cx - 1.6, y0, 3.2, 11 if d["kind"] == "toggle" else 9, "#d5d9dd", "#555", 0.2, rx=1)
        s.text(cx, y0 + 19.5, d["label"] or "PILOT", 2.3, "#333", weight="bold")
    s.dim_h(ox - ch, ox + G.W + ch, oy - 14, f"{G.W + 2*ch:.0f} mm overall ({(G.W + 2*ch)/G.IN:.1f} in)")
    s.save(path)
    return s


def front_view(path):
    m = 26
    ch = G.CHEEK_T
    tall = 110
    s = S.Svg(G.W + 2 * ch + 2 * m, tall + G.CHEEK_H + 2 * m + 26, "#ffffff", "Front view")
    ox = m + ch
    deck_y = m + 16 + tall            # page y of the chassis top plate
    title(s, m, 10, "FINISHED HEAD - FRONT VIEW", "1:1.  Knob positions = hole positions on the front panel template.")
    # iron behind
    for d, col in ((G.OT, "#2c2f33"), (G.CHOKE, "#2c2f33")):
        cx = ox + (G.W - d["x"])
        s.rect(cx - d["core_w"] / 2, deck_y - d["height"], d["core_w"], d["height"], s.lingrad([(0, "#4a4f55"), (1, "#1f2225")]), "#111", 0.3, rx=2)
        s.rect(cx - d.get("overall", d["core_w"]) / 2, deck_y - 3, d.get("overall", d["core_w"]), 3, "#2c2f33", "#111", 0.2)
    cx = ox + (G.W - G.CAN["x"])
    s.rect(cx - 20, deck_y - 50, 40, 50, s.lingrad([(0, "#173a6b"), (0.4, "#4c86d0"), (1, "#173a6b")], 0, 0, 1, 0), "#0f2748", 0.3, rx=3)
    cx, cr = ox + (G.W - G.PT["x"]), G.PT["cover"] / 2
    s.rect(cx - cr, deck_y - G.PT["cover_h"], 2 * cr, G.PT["cover_h"], s.lingrad([(0, "#151617"), (0.35, "#5a5e62"), (1, "#151617")], 0, 0, 1, 0), "#000", 0.3, rx=8)
    s.rect(cx - 5, deck_y - G.PT["cover_h"] - 8, 10, 8, "#1a1b1c", "#000", 0.2, rx=2)
    # tubes
    for name, t in G.TUBES.items():
        cx = ox + (G.W - t["x"])
        if t["kind"] == "noval":
            w_, h_ = 22.0, 50.0
        else:
            w_, h_ = (33.0, 78.0) if name == "V4" else (33.0, 82.0)
        g = s.lingrad([(0, "#9fb0b8"), (0.25, "#eef4f6"), (0.6, "#dfe8ec"), (1, "#8fa0a8")], 0, 0, 1, 0)
        base = 0 if t["kind"] == "noval" else 16
        if base:
            s.rect(cx - 16, deck_y - base, 32, base, s.lingrad([(0, "#3b2a1c"), (0.4, "#6a4b33"), (1, "#2b1d12")], 0, 0, 1, 0), "#1a110a", 0.3, rx=1)
        s.path(f"M{cx - w_/2},{deck_y - base} L{cx - w_/2},{deck_y - h_ + w_/2} Q{cx - w_/2},{deck_y - h_} {cx},{deck_y - h_ - (3 if t['kind']=='noval' else 0)} "
               f"Q{cx + w_/2},{deck_y - h_} {cx + w_/2},{deck_y - h_ + w_/2} L{cx + w_/2},{deck_y - base} Z", g, "#5d6a70", 0.3, extra='opacity="0.92"')
        pw = w_ * 0.55
        s.rect(cx - pw / 2, deck_y - base - h_ * 0.62, pw, h_ * 0.45, s.lingrad([(0, "#6d7377"), (0.5, "#a4abb0"), (1, "#5c6165")], 0, 0, 1, 0), "#3c4043", 0.2, rx=1.5, extra='opacity="0.9"')
        s.rect(cx - 1.2, deck_y - base - h_ * 0.5, 2.4, h_ * 0.3, "#ff9a3c", "none", 0, extra='opacity="0.8"')
        s.text(cx, deck_y - max(h_, G.OT["height"]) - 6, name, 2.6, "#333", weight="bold")
    # chassis hidden behind fascia; fascia + deck edge + cheeks
    fas_h = G.H + 1.3 + G.DECK_T
    wood(s, ox, deck_y - G.DECK_T, G.W, fas_h, seed=11)
    for xx, sd in ((ox - ch, 13), (ox + G.W, 17)):
        wood(s, xx, deck_y - G.DECK_T - 8, ch, G.CHEEK_H, seed=sd, vertical=True, rx=3)
    zc = deck_y + G.ZC
    for ref, d in G.FRONT.items():
        cx = ox + (G.W - d["x"])
        if d["kind"] == "pot":
            s.circle(cx + 0.8, zc + 1.0, 10.5, "#000", "none", 0, extra='opacity="0.3"')
            s.circle(cx, zc, 9.5, s.radgrad([(0, "#fffbe9"), (0.8, "#e6d9b4"), (1, "#b9a878")], 0.4, 0.35, 0.8), "#5b5035", 0.3)
            s.poly([(cx - 3.2, zc + 6), (cx, zc - 17), (cx + 3.2, zc + 6)], s.lingrad([(0, "#fffbe9"), (1, "#d6c79c")], 0, 0, 1, 0), "#5b5035", 0.3)
            s.circle(cx, zc - 13.5, 0.7, "#5b5035", "none", 0)
        elif d["kind"] == "jack":
            s.poly([S.polar(cx, zc, 7.6, a) for a in range(0, 360, 60)], s.radgrad([(0, "#fff"), (1, "#9aa2a8")]), "#444", 0.25)
            s.circle(cx, zc, 4.8, "#e5e8ea", "#555", 0.2)
            s.circle(cx, zc, 3.2, "#111", "#000", 0.2)
        elif d["kind"] == "pilot":
            s.circle(cx, zc, 9.6, s.radgrad([(0, "#fff"), (1, "#9aa2a8")]), "#444", 0.25)
            s.circle(cx, zc, 7.2, s.radgrad([(0, "#ffe9a8"), (0.5, "#f2a81d"), (1, "#a8610a")], 0.4, 0.35, 0.7), "#6b3c05", 0.25)
        elif d["kind"] in ("toggle", "mini"):
            r = 6.5 if d["kind"] == "toggle" else 4.2
            s.poly([S.polar(cx, zc, r, a) for a in range(0, 360, 60)], s.radgrad([(0, "#fff"), (1, "#9aa2a8")]), "#444", 0.25)
            s.rect(cx - 1.7, zc - (13 if d["kind"] == "toggle" else 9), 3.4, 13 if d["kind"] == "toggle" else 9, s.lingrad([(0, "#f4f6f7"), (1, "#a9b0b5")], 0, 0, 1, 0), "#555", 0.2, rx=1.6)
        if d["label"]:
            s.text(cx, zc + 24, d["label"], 3.0, "#f1e3c8", weight="bold")
    if True:
        cx = ox + (G.W - G.FRONT["SW2"]["x"])
        s.text(cx - 9, zc - 6.5, "HI", 1.9, "#f1e3c8", weight="bold")
        s.text(cx - 9, zc + 0.8, "MID", 1.9, "#f1e3c8", weight="bold")
        s.text(cx - 9, zc + 8.0, "LO", 1.9, "#f1e3c8", weight="bold")
    # feet
    for xx in (ox + 30, ox + G.W - 30):
        s.rect(xx - 8, deck_y + G.H + 1.3, 16, 12.7, "#1c1c1c", "#000", 0.2, rx=2)
    s.dim_v(deck_y - G.DECK_T - 8, deck_y + G.H + 1.3 + 12.7, ox + G.W + ch + 10, f"{G.CHEEK_H + 4.2 + 12.7 - 8 + 0:.0f}")
    s.dim_h(ox - ch, ox + G.W + ch, deck_y + G.H + 24, f"{G.W + 2*ch:.0f} mm")
    s.save(path)
    return s


def build():
    made = {}
    made["chassis_top_template"] = top_template(os.path.join(OUT, "chassis_top_template.svg"))
    made["chassis_front_template"] = wall_template(os.path.join(OUT, "chassis_front_template.svg"), "FRONT")
    made["chassis_rear_template"] = wall_template(os.path.join(OUT, "chassis_rear_template.svg"), "REAR")
    made["chassis_end_template"] = end_template(os.path.join(OUT, "chassis_end_template.svg"))
    made["board_main_drill"], n1 = board_template(os.path.join(OUT, "board_main_drill.svg"), G.MAIN, G.MAIN_L, G.MAIN_MOUNTS, "MAIN BOARD")
    made["board_power_drill"], n2 = board_template(os.path.join(OUT, "board_power_drill.svg"), G.POWER, G.POWER_L, G.POWER_MOUNTS, "POWER BOARD")
    made["wood_parts"] = wood_parts(os.path.join(OUT, "wood_parts.svg"))
    made["view_top"] = top_view(os.path.join(OUT, "view_top.svg"))
    made["view_front"] = front_view(os.path.join(OUT, "view_front.svg"))
    print("turrets:", n1, "+", n2, "=", n1 + n2)
    return made


if __name__ == "__main__":
    assert [imp(d) for d in (2.6, 3.0, 3.5, 6.5, 12.0, 19.05, 30.2, 41.3)] == \
        ["#37", '1/8"', '9/64"', '17/64"', '15/32"', '3/4"', '1-3/16"', '1-5/8"']
    build()
