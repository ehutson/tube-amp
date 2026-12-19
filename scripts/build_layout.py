"""Wiring / layout view (underside of chassis, walls folded flat) and 1:1 board drawings."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amp_geom as G  # noqa: E402
import layout_parts as LP  # noqa: E402
import parts as P  # noqa: E402
import svg as S  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")
os.makedirs(OUT, exist_ok=True)

OX, OY = 28.0, 34.0 + G.H


def pl(x, y):            # top plate (underside), B coordinates
    return OX + x, OY + (G.D - y)


def fw(x, z):            # front wall folded towards the viewer
    return OX + x, OY + G.D + z


def rw(x, z):            # rear wall folded away
    return OX + x, OY - z


def main_mp(u, v):
    return pl(G.MAIN_ORIGIN[0] + u, G.MAIN_ORIGIN[1] + v)


def power_mp(u, v):
    return pl(G.POWER_ORIGIN[0] + u, G.POWER_ORIGIN[1] + v)


def wiring_view(path):
    Wd, Hd = G.W + 2 * OX, G.D + 2 * G.H + 34 + 62
    s = S.Svg(Wd, Hd, "#ffffff", "Wiring layout - underside view")
    reg = LP.Reg()
    alu = s.lingrad([(0, "#e4e7ea"), (1, "#cdd2d7")])
    # chassis surfaces
    x0, y0 = pl(0, G.D)
    s.rect(x0, y0 - G.H, G.W, G.H, alu, LP.ALU_EDGE, 0.35)           # rear wall
    s.rect(x0, y0, G.W, G.D, alu, LP.ALU_EDGE, 0.35)                 # top plate underside
    s.rect(x0, y0 + G.D, G.W, G.H, alu, LP.ALU_EDGE, 0.35)           # front wall
    for yy in (y0, y0 + G.D):
        s.line(x0, yy, x0 + G.W, yy, "#7b848c", 0.3, dash="3 1.5")
    s.text(x0 + G.W / 2, y0 - G.H - 3, "REAR PANEL (inside face, folded flat)", 3.0, "#444", weight="bold")
    s.text(x0 + G.W / 2, y0 + G.D + G.H + 5.5, "FRONT PANEL (inside face, folded flat)", 3.0, "#444", weight="bold")
    s.text(x0 - 6, y0 + G.D / 2, "UNDERSIDE OF TOP PLATE", 3.0, "#444", weight="bold", rot=-90)
    s.text(OX, 9, "5 W SE 6V6 HEAD - WIRING LAYOUT", 5.0, "#111", anchor="start", weight="bold")
    s.text(OX, 15, "View: chassis upside-down, front panel towards you. Tube pins count CLOCKWISE in this view. "
           "Dashed wires run under the turret boards.", 2.8, "#333", anchor="start")
    s.text(OX, 19.5, "Left/right are mirrored relative to the finished amp seen from the front (V1 / INPUT are on the right of the finished amp).",
           2.8, "#333", anchor="start")

    # iron mounting nuts, grommets, toroid, can
    for d in (G.OT, G.CHOKE):
        for sx in (-1, 1):
            LP.nut(s, *pl(d["x"] + sx * d["mount"] / 2, d["y"]))
        cx, cy = pl(d["x"], d["y"])
        s.rect(cx - d["core_w"] / 2, cy - d["depth"] / 2, d["core_w"], d["depth"], "none", "#8b949b", 0.3, dash="2 1.5")
        s.text(cx, cy + d["depth"] / 2 - 3, ("T2 output transformer" if d is G.OT else "L1 choke") + " (on top side)", 2.2, "#6a737a")
    LP.grommet(s, *pl(*G.GROMMETS["OT_PRI"]), "T2 primary")
    LP.grommet(s, *pl(*G.GROMMETS["OT_SEC"]), "T2 secondary")
    LP.grommet(s, *pl(*G.GROMMETS["CHOKE"]), "L1 leads")
    LP.toroid(s, *pl(G.PT["x"], G.PT["y"]), reg)
    LP.can_cap(s, *pl(G.CAN["x"], G.CAN["y"]), reg)

    # boards
    LP.draw_board(s, main_mp, G.MAIN, G.MAIN_L, G.MAIN_MOUNTS, "M", reg, "MAIN BOARD", title_u=55.0)
    LP.draw_board(s, power_mp, G.POWER, G.POWER_L, G.POWER_MOUNTS, "W", reg, "POWER BOARD", title_u=80.0)

    # sockets
    for name, t in G.TUBES.items():
        cx, cy = pl(t["x"], t["y"])
        LP.socket(s, cx, cy, name, reg, pl)
        if t["kind"] == "noval":
            LP.tube_label(s, cx, cy - 28.3, name, 0)           # above the heater bus, clear of the lead dress
        elif name == "V4":
            LP.tube_label(s, cx - 35, cy - 12.0, name, 0)
        else:
            LP.tube_label(s, cx + 22, cy + 20, name, 0)

    # front wall parts
    for ref, d in G.FRONT.items():
        cx, cy = fw(d["x"], G.ZC)
        if d["kind"] == "pot":
            LP.pot(s, cx, cy, ref, reg, d["label"], d["value"])
        elif d["kind"] == "jack":
            LP.jack(s, cx, cy, ref, reg, d["label"], switched=True)
        elif d["kind"] == "mini":
            LP.mini_dpdt(s, cx, cy, ref, reg)
        elif d["kind"] == "pilot":
            LP.pilot(s, cx, cy, ref, reg)
        elif d["kind"] == "toggle":
            LP.toggle(s, cx, cy, ref, reg)
    # rear wall parts
    for ref, d in G.REAR.items():
        cx, cy = rw(d["x"], G.ZC)
        if d["kind"] == "jack":
            LP.jack(s, cx, cy, ref, reg, d["label"].replace("FX ", ""), switched=(ref == "J3"), flip=False)
        elif d["kind"] == "slide":
            LP.slide(s, cx, cy, ref, reg, d)
        elif d["kind"] == "fuse":
            LP.fuseholder(s, cx, cy, ref, reg)
        elif d["kind"] == "iec":
            LP.iec(s, cx, cy, ref, reg)
        elif d["kind"] == "earth":
            LP.earth_stud(s, cx, cy, reg)
    # cheek screws on the end walls are not visible in this view

    R = reg

    def tb(board, net, row, i=0):
        """turret position in B coordinates"""
        X, Y = reg.turret(board, net, row, i)
        return X - OX, G.D - (Y - OY)

    def W(color, *toks, sw=1.2, r=3.0):
        """routed wire; tokens are page points, 'U' toggles under-board (dashed)."""
        seg, under = [], False
        for tk in toks:
            if tk == "U":
                if len(seg) > 1:
                    S.route(s, seg, color, sw, r, under=under)
                seg = seg[-1:]
                under = not under
            else:
                seg.append(tk)
        if len(seg) > 1:
            S.route(s, seg, color, sw, r, under=under)

    def w(color, pts, sw=1.2):
        S.wire(s, pts, color, sw)

    def dot(p):
        S.solder(s, p[0], p[1], 1.0)

    def pigtail(a, b, to, t=0.35):
        """shield braid pigtail: from a point t of the way along the cable's first leg a->b, to the ground lug"""
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        W("black", p, to, sw=0.8)
        dot(p)
        dot(to)

    def lab(x, y, txt, size=1.8, col="#222", rot=0, anchor="middle", wt="bold"):
        X, Y = pl(x, y)
        LP.dtext(s, X, Y, txt, size, col, rot=rot, anchor=anchor, weight=wt, halo="#fff")

    BUSY = 40.0     # y of the ground bus (both boards)
    ptx, pty, ptr = R["PT"]

    def ptlead(deg, rr=1.0):
        return S.polar(ptx, pty, ptr * rr, deg)

    # lanes (y) in the channel between the sockets and the boards
    # (a wire whose turret is further right takes a lane further from the board, so its drop crosses fewer lanes)
    Y_K2B, Y_G2B, Y_SND, Y_K3A, Y_K3B, Y_A3B, Y_A3A, Y_B3, Y_K6, Y_N25 = 105.5, 108.5, 111.5, 114.5, 117.5, 120.5, 123.5, 126.5, 129.5, 132.5
    # power lanes under V5 and their verticals in the corridor between V4 and V5
    X_K6, X_CT, X_CK0, X_CK1, X_B2, X_BRN = 280.0, 283.0, 285.6, 288.2, 290.8, 293.4
    Y_CT, Y_CK0, Y_CK1, Y_B2, Y_BRN = 117.0, 121.0, 125.0, 129.0, 133.0
    GAPX = (G.MAIN_ORIGIN[0] + G.MAIN_L + G.POWER_ORIGIN[0]) / 2

    # ======================= power supply ==========================================
    # mains
    W("black", R["IEC.L"], rw(325.5, 8), pl(325.5, 247), pl(426.5, 247), pl(426.5, 6), fw(426.5, 32), R["SW1.A"], sw=1.4)
    W("black", R["SW1.B"], fw(423, 44), pl(423, 12), pl(423, 190), ptlead(90), sw=1.4)
    W("white", R["IEC.N"], rw(310.5, 12), pl(310.5, 243), pl(395, 243), ptlead(27), sw=1.4)
    W("green", R["IEC.E"], rw(318, 60), rw(352, 60), R["EARTH"], sw=1.6)
    W("violet", ptlead(12), pl(384, 250), rw(366, 14), rw(352, 30), R["EARTH"], sw=1.0)
    lab(418.5, 120, "mains: BLK+BLK = switched live, RED+RED = neutral (twist together)", 1.7, "#333", rot=-90, wt="normal")
    lab(400, 251, "PUR shield", 1.6, "#5b2a91", wt="normal")
    # HV secondary to rectifier
    w("white", [ptlead(262), pl(327, 176), R["V5.6"]])
    w("yellow", [ptlead(272), pl(318, 188), pl(307, 174), R["V5.4"]])
    ct = pl(322, 219)
    w("white", [ptlead(290), ct])
    w("yellow", [ptlead(298), ct])
    dot(ct)
    lab(321, 203, "HV centre tap", 1.6, "#333", anchor="end", wt="normal")
    lab(321, 200, "(WHT 1 + YEL 2)", 1.6, "#333", anchor="end", wt="normal")
    W("black", ct, pl(322, 239), pl(286.6, 239), rw(286.6, 20), R["F2.B"])
    # HV centre tap straight to C12's negative turret: the rectifier/reservoir loop shares no bus (Blencowe fig 14.10)
    c12g = tb("W", "GND", "B", 2)
    W("black", R["F2.A"], rw(X_CT, 28), pl(X_CT, Y_CT), pl(GAPX, Y_CT), pl(GAPX, 112), "U", pl(GAPX, 54), pl(c12g[0] - 2.5, 54), pl(*c12g))
    dot(pl(*c12g))
    # 5 V filament
    w("orange", [ptlead(234), pl(333, 150), R["V5.8"]])
    w("blue", [ptlead(224), pl(340, 138), pl(318, 135.5), R["V5.2"]])
    lab(352, 140, "5 V: ORG + BLU", 1.6, "#333", anchor="start", wt="normal")
    # B+0, choke, B+1
    b0, b1a, b1b = tb("W", "B0", "T"), tb("W", "B1", "T", 0), tb("W", "B1", "T", 1)
    w("red", [R["V5.8"], pl(334, 136), pl(b0[0] + 1.5, 112), pl(b0[0] + 1.0, b0[1] + 1)])
    ck = G.GROMMETS["CHOKE"]
    W("black", pl(*ck), pl(X_CK0, ck[1] - 3), pl(X_CK0, Y_CK0), pl(b0[0] - 2, Y_CK0), pl(b0[0] - 1.5, b0[1] + 1), sw=1.1)
    W("black", pl(*ck), pl(X_CK1, ck[1] + 2), pl(X_CK1, Y_CK1), pl(b1a[0] - 2, Y_CK1), pl(b1a[0] - 1.5, b1a[1] + 1), sw=1.1)
    otp = G.GROMMETS["OT_PRI"]
    W("brown", pl(*otp), pl(otp[0] + 6, 197), pl(X_BRN, 197), pl(X_BRN, Y_BRN), pl(b1b[0] - 2, Y_BRN), pl(b1b[0] - 1, b1b[1] + 1))
    lab(238, 199.5, "BRN = B+1", 1.6, "#5a3210", wt="normal")
    # B+2: power board -> screen resistor -> can
    b2 = tb("W", "B2", "B", 0)
    r28, r28j = R["V4.6"], pl(273, 161)      # pin 6 is unused in a 6V6: B+2 tie point for R28
    LP.small_res(s, R["V4.4"], r28, "R28", 470, watts=2, lab_off=(11, 3.4))
    W("red", pl(*b2), "U", pl(b2[0] - 4, 56), pl(b2[0] - 4, 112), "U", pl(b2[0] - 4, Y_B2), pl(X_B2, Y_B2), pl(X_B2, 161), r28j, r28)
    Y2 = 170.5
    W("red", r28, r28j, pl(273, Y2), pl(74, Y2), pl(74, 220.5), R["CAN.40"])
    dot(r28)
    # can droppers
    for a_, b_, ref, ohm in (("40", "20a", "R30", 2.2e3), ("20a", "20b", "R31", 2.2e3), ("20b", "20c", "R32", 4.7e3)):
        LP.small_res(s, R[f"CAN.{a_}"], R[f"CAN.{b_}"], ref, ohm, watts=2, label=False)
    for k in ("40", "20a", "20b", "20c"):
        dot(R[f"CAN.{k}"])
    lab(69, 212, "R30 2.2k", 1.6, "#111", rot=-90)
    lab(45, 196.5, "R31 2.2k", 1.6, "#111")
    lab(21.5, 212, "R32 4.7k", 1.6, "#111", rot=-90)
    # B+3 / B+4 / B+5 from the can to the stages
    X_B4, X_RET, X_B3, X_SND, X_K3A = 130.0, 139.0, 143.5, 147.0, 150.5
    b3 = tb("M", "B3", "B", 0)
    X_B3 = 215.0                    # comes down between V3 and V4 ...
    XU_B3 = b3[0] - 5.0             # ... and goes under the board through the clear strip below C10
    W("red", R["CAN.20a"], pl(66, 203.5), pl(66, 188), pl(X_B3, 188), pl(X_B3, Y_B3), pl(XU_B3, Y_B3), pl(XU_B3, 112), "U", pl(XU_B3, 58), pl(*b3))
    b4 = tb("M", "B3B", "B", 0)
    W("red", R["CAN.20b"], pl(36.5, 193), pl(X_B4, 193), pl(X_B4, 159.3), R["V2.6"])
    W("red", pl(X_B4, 159.3), pl(X_B4, 112), "U", pl(114.5, 104), pl(114.5, 56), pl(*b4))
    dot(pl(X_B4, 159.3))
    b5 = tb("M", "B4", "B", 0)
    W("red", R["CAN.20c"], pl(17, 220.5), pl(17, 116), pl(29.6, 116), pl(29.6, 112), "U", pl(29.6, 56), pl(*b5))
    lab(100, 190.2, "B+3", 1.5, "#a01818", wt="normal")
    lab(100, 195.2, "B+4", 1.5, "#a01818", wt="normal")
    lab(100, Y2 + 2.2, "B+2", 1.5, "#a01818", wt="normal")
    lab(19.5, 135, "B+5", 1.5, "#a01818", rot=-90, wt="normal")
    # grounds: can -> bus (18 AWG); FX sleeves -> bus at V3a's cathode (R19), beside the return cable (Blencowe fig 14.13)
    W("black", R["CAN.G"], pl(45, 228), pl(9, 228), pl(9, 31), pl(23.5, 31), (R["M.BUS.L"][0] + 0.5, R["M.BUSY"]), sw=1.7)
    w("black", [R["J2.S"], rw(31.5, 6), rw(66.5, 6), R["J3.S"]])
    r19g = tb("M", "GND", "B", 5)
    W("black", rw(66.5, 6), rw(71.5, 9), pl(71.5, 247), pl(135.5, 247), pl(135.5, 112), "U", pl(135.5, 53), pl(r19g[0] - 1.5, 53), pl(r19g[0] - 1.5, BUSY))
    dot(rw(66.5, 6))
    dot(pl(r19g[0] - 1.5, BUSY))
    W("black", R["M.BUS.R"], R["W.BUS.L"], sw=1.6)
    # heater elevation to pilot-lamp centre-tap resistors
    hel = tb("W", "HEL", "T", 1)
    hj = fw(372, 64)
    LP.small_res(s, R["PL1.A"], hj, "R37", 100, label=False)
    LP.small_res(s, R["PL1.B"], hj, "R38", 100, label=False)
    dot(hj)
    s.text(hj[0], hj[1] + 4.6, "R37 + R38 100Ω to HEL", 1.8, "#111", weight="bold", halo="#fff")
    W("orange", hj, fw(391, 64), pl(391, 22), pl(hel[0] + 4.5, 30), "U", pl(hel[0] + 4.5, 92), pl(*hel))

    # ======================= heaters ================================================
    # daisy chain: T1 BRN pair -> V4 2/7; separate GRN/WHT pairs V4 -> V3 -> V2 -> V1 and V4 -> pilot lamp.
    # each pair untwists just above a socket into two leads, one per heater pin. GRN -> 12AX7 pins 4/5 (V4 pin 2), WHT -> pin 9 (V4 pin 7),
    # so every 12AX7 heater is in the same phase.
    hy, hp = 176.0, 180.0                   # lanes: socket-to-socket pairs / T1 + pilot pairs
    HX = G.POWER_ORIGIN[0] + 44.0          # under-board lane between C12 and C13

    def v4_leads(c, e, dx, c7=None):
        w(c, [e, pl(243 + dx, 169), R["V4.2"]], sw=1.0)
        w(c7 or c, [e, pl(231 + dx, 170), pl(229 + dx, 147), pl(236, 139.5), R["V4.7"]], sw=1.0)

    S.twisted(s, [ptlead(206), pl(355, hp + 1), pl(256, hp)], "brown", "brown")
    v4_leads("brown", pl(256, hp), 1.5)
    lab(300, hp + 3.2, "6.3 V: BRN + BRN from T1 to V4", 1.6, "#5a3210", wt="normal")
    S.twisted(s, [pl(252, hy), pl(347, hy), pl(347, 138), pl(HX + 2, 118), pl(HX, 112)], "green", "white", sw=0.9)
    v4_leads("green", pl(252, hy), 3.0, "white")
    lab(300, hy - 3.2, "GRN/WHT pair V4 to pilot lamp", 1.6, "#14602b", wt="normal")
    S.twisted(s, [pl(236, hy), pl(186, hy)], "green", "white")
    v4_leads("green", pl(236, hy), 0.0, "white")
    for tube, x in (("V3", 172), ("V2", 110), ("V1", 48)):
        w("green", [R[f"{tube}.5"], R[f"{tube}.4"]], sw=0.9)
        # in from the right: pins 5 and 9 (9 straight across the socket, between pins 5 and 6)
        w("green", [pl(x + 14, hy), pl(x, 168), R[f"{tube}.5"]], sw=1.0)
        w("white", [pl(x + 14, hy), pl(x + 3.6, 167), pl(x + 3.6, 155), R[f"{tube}.9"]], sw=1.0)
        if tube != "V1":                    # out to the left: pins 4 and 9
            w("green", [pl(x - 14, hy), pl(x - 5.3, 168), R[f"{tube}.4"]], sw=1.0)
            w("white", [pl(x - 14, hy), pl(x + 1.6, 167), pl(x + 1.6, 155), R[f"{tube}.9"]], sw=1.0)
            S.twisted(s, [pl(x - 14, hy), pl(x - 48, hy)], "green", "white")
    lab(79, hy + 3.2, "GRN/WHT pairs: GRN 4+5, WHT 9", 1.6, "#14602b", wt="normal")
    S.twisted(s, [pl(HX, 34), pl(HX + 0.5, 12), fw(360, 8), fw(372, 20)], "green", "white", sw=0.9)
    W("green", pl(HX, 112), "U", pl(HX, 34), sw=1.6)
    W("green", fw(372, 20), fw(361, 24), fw(361, 49.2), R["PL1.A"], sw=1.0)
    W("white", fw(372, 20), fw(383, 24), fw(383, 49.2), R["PL1.B"], sw=1.0)
    w("green", [ptlead(180), pl(374, 139)], sw=1.0)
    lab(374, 135.5, "GRN (6.3 V tap) unused: insulate", 1.6, "#14602b", wt="normal")

    # ======================= V1 =======================================================
    w("blue", [R["V1.1"], pl(42, 122), pl(*tb("M", "A1A", "T", 1))])
    w("yellow", [R["V1.3"], pl(30, 150), pl(24, 124), pl(*tb("M", "K1A", "T"))])
    w("blue", [R["V1.6"], pl(63, 157), pl(64, 138), pl(61, 118), pl(*tb("M", "A1B", "T", 1))])
    w("yellow", [R["V1.8"], pl(72, 132), pl(*tb("M", "K1B", "T"))])
    r2 = pl(29.5, 158.5)
    LP.small_res(s, R["V1.2"], r2, "R2", 33e3, lab_off=(-4, -3.6))
    W("shield", R["J1.T"], fw(36, 62), fw(5, 62), pl(5, 166), pl(23, 166), r2, sw=2.0)
    pigtail(R["J1.T"], fw(36, 62), R["J1.S"])
    dot(r2)
    lab(2.2, 60, "shielded input cable", 1.6, "#444", rot=-90, wt="normal")
    r5 = pl(68.5, 160.5)
    LP.small_res(s, R["V1.7"], r5, "R5", 120e3, watts=1, lab_off=(3, -3.4))
    W("shield", R["P1.2"], fw(86, 64), fw(103, 64), pl(103, 6), pl(80, 6), pl(79.6, 6), pl(79.6, 34), "U", pl(79.6, 112), "U", pl(79.6, 166), pl(72, 166), r5, sw=2.0)
    pigtail(R["P1.2"], fw(86, 64), R["P1.1"])
    dot(r5)
    # ======================= V2: drive 2 (pins 1-3) + send follower (pins 6-8) ==========
    r10 = pl(90.5, 157.5)
    LP.small_res(s, R["V2.2"], r10, "R10", 47e3, lab_off=(-3, -3.6))
    w("violet", [pl(*tb("M", "N9", "T", 1)), pl(78, 120), pl(87, 142), r10])
    dot(r10)
    w("blue", [R["V2.1"], pl(108, 122), pl(*tb("M", "A2A", "T"))])
    w("yellow", [R["V2.3"], pl(95, 149), pl(99, 124), pl(*tb("M", "K2A", "T"))])
    k2b, g2b = tb("M", "K2B", "T", 0), tb("M", "G2B", "T", 0)
    W("yellow", R["V2.8"], pl(123.5, 145), pl(123.5, Y_K2B), pl(k2b[0], Y_K2B), pl(*k2b), r=2.0)
    W("shield", R["V2.7"], pl(127, 153), pl(127, Y_G2B), pl(g2b[0], Y_G2B), pl(*g2b), sw=2.0, r=2.0)
    lab(194.5, 113.0, "shielded: V2 pin 7 to G2B", 1.4, "#444", wt="normal")
    W("black", pl(g2b[0], 105.0), "U", pl(191.5, 102.0), pl(191.5, BUSY), sw=0.8)       # its shield pigtail, to the bus
    dot(pl(191.5, BUSY))
    # ======================= V3: return recovery (pins 1-3) + driver (pins 6-8) =========
    r17 = pl(152.5, 146.5)
    LP.small_res(s, R["V3.2"], r17, "R17", 10e3, lab_off=(-1.5, -3.4))
    W("shield", R["J3.T"], rw(75, 4), pl(75, 250), pl(X_RET, 250), pl(X_RET, 146.5), r17, sw=2.0)
    pigtail(R["J3.T"], rw(75, 4), R["J3.S"])
    dot(r17)
    lab(107, 252.3, "shielded return cable", 1.5, "#444", wt="normal")
    k3a, a3a = tb("M", "K3A", "T"), tb("M", "A3A", "T", 0)
    W("yellow", R["V3.3"], pl(158, 157.5), pl(X_K3A, 157.5), pl(X_K3A, Y_K3A), pl(k3a[0], Y_K3A), pl(*k3a), r=2.0)
    W("blue", R["V3.1"], pl(166.7, Y_A3A), pl(a3a[0], Y_A3A), pl(*a3a), r=2.0)
    k3b, a3b = tb("M", "K3B", "T"), tb("M", "A3B", "T", 0)
    W("yellow", R["V3.8"], pl(186, 143.5), pl(186, Y_K3B), pl(k3b[0], Y_K3B), pl(*k3b), r=2.0)
    W("blue", R["V3.6"], pl(181, 163.5), pl(194, 163.5), pl(194, Y_A3B), pl(a3b[0], Y_A3B), pl(*a3b), r=2.0)
    r21 = pl(190.5, 156.0)
    LP.small_res(s, R["V3.7"], r21, "R21", 10e3, label=False)
    lab(184.5, 158.6, "R21", 1.5, "#111")
    r24 = pl(190.5, 147.5)
    LP.small_res(s, R["V3.8"], r24, "R24", 22e3, label=False)
    lab(186.5, 150.2, "R24", 1.5, "#111")
    XM = 204.5     # MASTER wiper cable: under the board between the TAP turret and C22
    W("shield", R["P5.2"], fw(320, 66), fw(337, 66), pl(337, 22), pl(XM, 22), pl(XM, 34), "U", pl(XM, 112), "U", pl(XM, 156), r21, sw=2.0)
    pigtail(R["P5.2"], fw(320, 66), R["P5.1"])
    dot(r21)
    # ======================= V4 =======================================================
    r26 = pl(268.5, 142.0)
    LP.small_res(s, R["V4.5"], r26, "R26", 5.6e3, label=False)
    lab(266, 150.5, "R26 5.6k", 1.6, "#111", anchor="start")
    n25 = tb("M", "N25", "T")
    W("violet", pl(*n25), pl(n25[0], Y_N25), pl(r26[0] - OX, Y_N25), r26, r=1.5)
    dot(r26)
    k6 = tb("W", "K6", "T", 0)
    W("yellow", R["V4.8"], pl(232.5, 143), pl(232.5, Y_K6), pl(X_K6, Y_K6), pl(X_K6, 113), pl(k6[0], 113), pl(*k6), r=2.0)
    w("blue", [R["V4.3"], pl(251, 188), pl(224, 201), pl(*otp)])
    lab(232, 192.5, "BLU = plate", 1.6, "#1b3f97", wt="normal")

    # ======================= FX loop ===================================================
    snd = tb("M", "SEND", "T", 0)
    W("violet", pl(*snd), pl(snd[0], Y_SND), pl(X_SND, Y_SND), pl(X_SND, 246), pl(83.5, 246), rw(83.5, 20), R["J3.SW"])
    W("violet", R["J3.SW"], rw(88.5, 32.5), rw(88.5, 12), rw(40, 12), R["J2.T"], sw=1.0)
    LP.small_res(s, R["J3.T"], R["J3.S"], "R16", 1e6, label=False)
    X, Y = rw(75, 62)
    s.text(X, Y, "R16 1M across T-S", 1.7, "#111", weight="bold", halo="#fff")
    LP.small_res(s, R["J2.T"], R["J2.S"], "R15", 1.5e3, label=False)
    X, Y = rw(40, 62)
    s.text(X, Y, "R15 1.5k across T-S", 1.7, "#111", weight="bold", halo="#fff")
    X, Y = rw(57, 8.5)
    s.text(X, Y, "send normalled to return switch", 1.5, "#333", halo="#fff")

    # ======================= tone stack / pots ==========================================
    p1t = tb("M", "P1T", "B")
    W("violet", pl(*p1t), pl(p1t[0], 30), pl(71.5, 30), fw(71.5, 54.2), R["P1.3"])
    S.mica_cap(s, R["P1.3"], R["P1.2"], "C19", "47p")
    X, Y = fw(86, 70.5)
    s.text(X, Y, "C19 47pF across lugs 3-2", 1.7, "#111", weight="bold", halo="#fff")
    tst = tb("M", "TST", "B")
    W("violet", pl(*tst), pl(tst[0], 26), pl(255.5, 26), fw(255.5, 54.2), R["P2.3"])
    # TSB / TSM / SW2A / SW2B are bottom-row turrets: straight off the front edge of the board to the controls
    tsb = tb("M", "TSB", "B")
    W("blue", pl(*tsb), fw(tsb[0], 54.2), R["P3.1"])
    W("blue", pl(*tsb), pl(tsb[0] + 2.5, tsb[1] - 4), pl(tsb[0] + 2.5, 18), pl(284.5, 18), fw(284.5, 54.2), R["P2.1"])
    tsm = tb("M", "TSM", "B")
    W("green", pl(*tsm), pl(tsm[0], 10), pl(121.5, 10), fw(121.5, 54.2), R["P3.3"])
    W("bare", R["P3.3"], R["P3.2"], sw=0.9)
    W("green", R["P3.2"], fw(136, 66), fw(171.5, 66), fw(171.5, 54.2), R["P4.3"])
    W("bare", R["P4.3"], R["P4.2"], sw=0.9)
    W("green", R["P4.2"], fw(186, 62), fw(213, 62), fw(213, 38), R["SW2.2"])
    W("bare", R["SW2.2"], R["SW2.5"], sw=0.9)
    swb, swa = tb("M", "SW2B", "B"), tb("M", "SW2A", "B")
    W("pink", pl(*swb), pl(swb[0], 6), pl(225.3, 6), R["SW2.1"])
    W("orange", pl(*swa), pl(swa[0], 9.5), pl(230.7, 9.5), R["SW2.4"])
    # anti-pop bleeders on the switch lugs
    for ref, la, lb, sx in (("R36", "SW2.1", "SW2.2", -1), ("R35", "SW2.4", "SW2.5", 1)):
        a_, b_ = R[la], R[lb]
        xo = a_[0] + sx * 9.5
        s.path(f"M{a_[0]},{a_[1]} L{xo},{a_[1] - 4} M{b_[0]},{b_[1]} L{xo},{b_[1] + 5}", stroke="#aab1b7", sw=0.6)
        S.resistor(s, (xo, a_[1] - 4.5), (xo, b_[1] + 5.5), 3e6, ref, "3M", 1)
        s.text(xo + sx * 2.6, a_[1] + 8.5, f"{ref} 3M", 1.6, "#111", weight="bold", anchor="start" if sx > 0 else "end", halo="#fff")
    # tone-stack output: TREBLE wiper -> C22 on the board (shielded)
    tso = tb("M", "TSO", "B")
    W("shield", R["P2.2"], fw(270, 66), fw(241, 66), pl(241, 31), pl(tso[0], 31), pl(*tso), sw=2.0)
    lab(229, 33.3, "shielded: TREBLE wiper to C22; shield to the bus here", 1.4, "#444", wt="normal")
    W("black", pl(tso[0], 36.5), pl(tso[0] - 3.0, BUSY), sw=0.8)
    dot(pl(tso[0] - 3.0, BUSY))
    # recovery stage output -> MASTER
    p5t = tb("M", "P5T", "B")
    W("violet", pl(*p5t), pl(p5t[0], 35.5), pl(305.5, 35.5), fw(305.5, 54.2), R["P5.3"])
    # pot grounds
    W("black", R["P1.1"], fw(100.5, 54.2), pl(100.5, 34), pl(100.5, BUSY))
    W("black", R["P4.1"], fw(195.0, 54.2), pl(195.0, 34), pl(195.0, BUSY))
    # MASTER is V3b's grid reference: ground it at V3b's own cathode (R23), beside its shielded wiper cable
    r23g = tb("M", "GND", "B", 6)
    W("black", R["P5.1"], fw(334.5, 54.2), pl(334.5, 20), pl(r23g[0] + 1.5, 20), pl(r23g[0] + 1.5, BUSY))
    for x_ in (100.5, 195.0, r23g[0] + 1.5):
        dot(pl(x_, BUSY))
    # input jack
    LP.small_res(s, R["J1.T"], R["J1.S"], "R1", 1e6, label=False)
    X, Y = fw(36, 22.5)
    s.text(X, Y - 3.4, "R1 1M across T-S", 1.7, "#111", weight="bold", halo="#fff")
    W("black", R["J1.S"], fw(19, 42), fw(19, 12), pl(27, 6), pl(27, BUSY))
    dot(pl(27, BUSY))
    W("black", R["J1.SW"], fw(44.5, 48), fw(27.5, 48), R["J1.S"], sw=1.0)
    # soldered chassis bond: lug clamped between the front-left stand-off and the chassis (backs up the J1 bushing)
    bond = main_mp(*min(G.MAIN_MOUNTS))
    W("black", (R["M.BUS.L"][0] + 0.5, R["M.BUSY"]), bond, sw=1.4)
    dot(bond)
    lab(29, 33, "CHASSIS BOND: bus to a solder lug under this stand-off", 1.4, "#111", anchor="start")

    # ======================= speaker selector / jacks / NFB ================================
    ots = G.GROMMETS["OT_SEC"]
    # SW3 slide switch: slider up bridges lugs 1-2, centre 2-3, down 3-4 (each row).  A2 and B3 are the common.
    w("green", [pl(*ots), pl(192, 249), rw(178.8, 12), R["SW3.A1"]])
    w("yellow", [pl(*ots), pl(195, 250), rw(190, 12), rw(190, 34.5), R["SW3.B2"]])
    w("white", [pl(*ots), pl(198, 250), rw(194, 12), rw(194, 48.8), R["SW3.B4"]])
    lab(226, 244.5, "GRN 4Ω to A1, YEL 8Ω to B2, WHT 16Ω to B4,", 1.5, "#333", anchor="start", wt="normal")
    lab(226, 241.8, "BLK common to the jack sleeves, ORG unused (insulate)", 1.5, "#333", anchor="start", wt="normal")
    W("orange", R["SW3.A2"], R["SW3.B3"], sw=1.0)
    W("orange", R["SW3.A2"], rw(166, 34.5), rw(166, 16), rw(118, 16), R["J4.T"], sw=1.4)
    W("orange", rw(148, 16), R["J5.T"], sw=1.4)
    dot(rw(148, 16))
    X, Y = rw(142, 12.5)
    s.text(X, Y, "common (A2, linked to B3) to both tips", 1.5, "#333", halo="#fff")
    for j in ("J4", "J5"):
        x_ = G.REAR[j]["x"]
        W("bare", R[f"{j}.S"], rw(x_ - 12.5, 34), rw(x_ - 12.5, 58), sw=1.0, r=1.5)
    W("bare", rw(G.REAR["J4"]["x"] - 12.5, 58), rw(164, 58), sw=1.2)
    W("black", pl(*ots), pl(203, 249), rw(203, 62), rw(164, 62), rw(164, 58))
    # speaker common: grounded where the feedback is applied (V3b cathode, R23), run beside the NFB wire (Blencowe fig 14.18)
    W("black", rw(164, 58), rw(164, 70), rw(207.5, 70), pl(207.5, 246), pl(207.5, 138), pl(229, 138), pl(229, 112), "U", pl(229, BUSY + 4), pl(r23g[0] - 1.5, BUSY))
    dot(pl(r23g[0] - 1.5, BUSY))
    # safety load: keeps a load on the OT while SW3 is between positions or no speaker is plugged in
    W("bare", R["SW3.B4"], rw(185.2, 57), sw=1.0)
    LP.small_res(s, rw(185.2, 57), rw(164, 58), "R41", 470, watts=2, lab_off=(0, -2.6))
    # negative feedback: 8 ohm tap (yellow lead at SW3 B2) -> R24 on V3 pin 8
    W("pink", R["SW3.B2"], rw(185.2, 30), rw(198, 30), rw(198, 16), pl(202, 248), pl(202, 211), pl(197, 211), pl(197, 147.5), r24, r=2.0)
    dot(r24)
    lab(204.6, 229, "NFB (pink) from B2", 1.5, "#333", rot=-90, wt="normal")

    LP.flush(s)
    # legend
    ly = y0 + G.D + G.H + 14
    items = [("red", "B+ (HT)"), ("blue", "plates"), ("yellow", "cathodes"), ("violet", "signal / grids"),
             ("green", "tone-stack mid node / heaters (twisted with WHT)"), ("black", "ground"), ("shield", "shielded cable (shield grounded at one end only)")]
    x = OX
    for col, lab in items:
        S.wire(s, [(x, ly), (x + 14, ly)], col, 1.3 if col != "shield" else 2.2)
        s.text(x + 16, ly + 0.9, lab, 2.5, "#222", anchor="start")
        x += 22 + len(lab) * 1.35
    notes = [
        "Resistors shown on tube sockets / pots / jacks are soldered directly to those lugs (grid stoppers go right at the socket pin).",
        "Pot lugs are numbered 1 = counter-clockwise end, 2 = wiper, 3 = clockwise end (seen from the knob side).  "
        "All rear jacks sit in insulating shoulder washers; circuit ground meets the chassis only at the input end (J1 bushing + the soldered bond lug).",
        "Mains safety earth: IEC earth tab to its own ring terminal and bolt on the chassis - nothing else under that bolt except the transformer shield (purple).",
        "Shielded cables: the braid is grounded only where a thin black pigtail is drawn; at the other end trim it back and cover it with heat-shrink.",
    ]
    for i, n in enumerate(notes):
        s.text(OX, ly + 7 + i * 4.2, n, 2.5, "#333", anchor="start")
    s.save(path)
    return reg


def board_drawing(path, cols, L, mounts, title):
    m = 22.0
    s = S.Svg(L + 2 * m, G.BOARD_W + 2 * m + 18, "#ffffff", title)

    def mp(u, v):
        return m + u, m + 8 + (G.BOARD_W - v)
    reg = LP.Reg()
    LP.draw_board(s, mp, cols, L, mounts, "X", reg)
    LP.flush(s)
    s.text(m, 9, title + "  -  component side, scale 1:1", 4.0, "#111", anchor="start", weight="bold")
    s.text(m, 14.5, "Top edge faces the tube sockets, bottom edge (ground bus) faces the front panel.  "
           f"Board {L:.0f} x {G.BOARD_W:.1f} mm ({L/G.IN:.2f} x 3.00 in), 3 mm G-10.", 2.6, "#333", anchor="start")
    s.dim_h(m, m + L, m + 8 + G.BOARD_W + 7, f"{L:.1f} mm")
    s.dim_v(m + 8, m + 8 + G.BOARD_W, m - 6, f"{G.BOARD_W:.1f} mm")
    s.save(path)


if __name__ == "__main__":
    wiring_view(os.path.join(OUT, "wiring_layout.svg"))
    board_drawing(os.path.join(OUT, "board_main_layout.svg"), G.MAIN, G.MAIN_L, G.MAIN_MOUNTS, "MAIN BOARD")
    board_drawing(os.path.join(OUT, "board_power_layout.svg"), G.POWER, G.POWER_L, G.POWER_MOUNTS, "POWER BOARD")
    G.describe()
