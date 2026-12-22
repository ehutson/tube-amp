"""Generate kicad/amp.kicad_sch (+ symbol library and project file)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kicad_gen as K  # noqa: E402
import parts as P  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kicad")
os.makedirs(OUT, exist_ok=True)


def val(ref):
    v = P.value(ref)
    if ref in P.R:
        w = P.R[ref][2]
        return v + (f" {w:g}W" if w >= 2 else "")
    if ref in P.C:
        return f"{v} {P.C[ref][1].replace(' ', '')}"
    return v


def build():
    s = K.Sheet("amp", "5 W single-ended 6V6 guitar amplifier head", "A3", "1.0",
                comments=("3x 12AX7, 6V6GT, 5Y3GT - buffered FX loop after the tone stack, ahead of the master",
                          "Voltages are simulated values at 120 V mains (see docs/DESIGN.md)"))
    # ---------------- symbol library ------------------------------------------------
    for lib, name in (("Device", "R_US"), ("Device", "C"), ("Device", "C_Polarized_US"), ("Device", "R_Potentiometer_US"),
                      ("Device", "L_Iron"), ("Device", "Fuse"), ("Device", "Lamp"),
                      ("Connector_Audio", "AudioJack2"), ("Connector_Audio", "AudioJack2_SwitchT"), ("Switch", "SW_DPST_x2"),
                      ("Switch", "SW_DPDT_x2"), ("Connector", "IEC_60320_C14_Receptacle"),
                      ("power", "GND"), ("power", "Earth"), ("power", "PWR_FLAG")):
        s.add_lib(K.fetch(lib, name), libname=lib)
    s.add_lib(K.fetch("Valve", "ECC81", "12AX7", swap_units={1: 2, 2: 1}, ref="V"))
    s.add_lib(K.fetch("Valve", "EL84", "6V6GT", pin_map={"2": "5", "3": "8", "7": "3", "9": "4", "4": "2", "5": "7"}, ref="V"))
    # 5Y3GT
    g = ["symbol", K.q("5Y3GT_0_1"), K.circle(0, 0, 7.62),
         K.line([(-7.62, 2.54), (-2.54, 2.54)]), K.line([(-2.54, 4.06), (-2.54, 1.02)], 0.5),
         K.line([(-7.62, -2.54), (-2.54, -2.54)]), K.line([(-2.54, -1.02), (-2.54, -4.06)], 0.5),
         K.line([(-2.54, -7.62), (-2.54, -6.35), (1.27, 0), (2.54, -6.35), (2.54, -7.62)])]
    pn = ["symbol", K.q("5Y3GT_1_1"), K.pin("4", "A1", -10.16, 2.54, 0), K.pin("6", "A2", -10.16, -2.54, 0),
          K.pin("2", "F", -2.54, -10.16, 90), K.pin("8", "F/K", 2.54, -10.16, 90)]
    s.add_lib(["symbol", K.q("5Y3GT"), ["pin_names", ["offset", "0"], ["hide", "yes"]], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
               K.prop("Reference", "V", 3.81, 8.89), K.prop("Value", "5Y3GT", 3.81, 6.35), K.prop("Footprint", "", hide=True),
               K.prop("Datasheet", "", hide=True), K.prop("Description", "Full-wave directly heated rectifier", hide=True), g, pn])
    # no standard KiCad symbol has these winding sets, so they are drawn the way Device:Transformer_* are
    s.add_lib(K.transformer("PT_AS-05TC250", "T", [
        [("1", "BLK 115V", 5.08), ("3", "RED 0", 0)], [("4", "RED 0", -10.16), ("2", "BLK 115V", -15.24)], [("5", "PUR shield", -20.32)]], [
        [("6", "YEL 250V", 12.7), ("8", "WHT 0", 7.62)], [("9", "YEL 0", 2.54), ("7", "WHT 250V", -2.54)],
        [("10", "BRN 6.3V", -7.62), ("11", "BRN 6.3V", -12.7)], [("13", "BLU 0", -17.78), ("14", "ORG 5V", -22.86), ("12", "GRN 6.3V", -27.94)]],
        17.78, "Antek AS-05TC250"))
    ot = K.transformer("OT_OT10SE", "T", [[("7", "BLU 7k n/c", 7.62), ("1", "BRN 5k", 5.08), ("2", "RED", -5.08)]], [
        [("3", "ORG 16R", 7.62), ("4", "YEL 8R", 2.54), ("5", "GRN 4R", -2.54), ("6", "BLK COM", -7.62)]],
        13.97, "MPS OT10SE 5k")
    # phase dots from the maker's drawing (RED and BLK): BRN on the plate puts YEL in phase with it, as the feedback needs
    ot[-2] += [K.circle(-1.27, -6.35, 0.4, fill="outline"), K.circle(1.27, -8.89, 0.4, fill="outline")]
    s.add_lib(ot)
    # Switchcraft 11D1049X slide switch drawn as the single-pole selector it is wired as (A2 is linked to B3)
    s.add_lib(K.fetch("Switch", "SW_SP3T", "SW_SP3T_11D1049X", pin_map={"1": "B4", "2": "B2", "4": "A1", "3": "A2"}))

    def R(ref, x, y, rot=0, **kw):
        if rot == 0:
            p = s.place("R_US", ref, val(ref), x, y, 0, ref_at=(2.0, -1.2), val_at=(2.0, 1.4), **kw)
        else:
            p = s.place("R_US", ref, val(ref), x, y, 90, ref_at=(0, -2.3, "center"), val_at=(0, 3.3, "center"), **kw)
        return p["1"], p["2"]      # rot 0: top, bottom ; rot 90: left, right

    def C(ref, x, y, rot=0, pol=False, ra=None, va=None):
        lib = "C_Polarized_US" if pol else "C"
        if rot == 0:
            p = s.place(lib, ref, val(ref), x, y, 0, ref_at=(2.3, -1.4), val_at=(2.3, 1.6))
        else:
            p = s.place(lib, ref, val(ref), x, y, 90, ref_at=ra or (0, -3.3, "center"), val_at=va or (0, 4.3, "center"))
        return p["1"], p["2"]

    def triode(tube, unit, x, y, ra, rk, ck=None, bplus=None, stopper=None, follower=False):
        t = s.place("12AX7", tube, "12AX7", x, y, 0, unit=unit, ref_at=(4.5, -7.0), val_at=(4.5, -4.8))
        A, Gp, Kp = t["A"], t["G"], t["K"]
        out = {"A": A, "G": Gp, "K": Kp}
        if ra:
            top, bot = R(ra, x, y - 20.32)
            s.wire(bot, A)
            s.wire(top, (x, y - 27.94))
            s.label(bplus, (x, y - 27.94), 90)
            out["out"] = (x, y - 12.7)
        if rk:
            top, bot = R(rk, Kp[0], y + 17.78)
            s.wire(Kp, top)
            s.wire(bot, (Kp[0], y + 24.13))
            s.gnd((Kp[0], y + 24.13))
            if ck:
                c1, c2 = C(ck, x + 5.08, y + 17.78, pol=True)
                s.wire((Kp[0], y + 12.7), (x + 5.08, y + 12.7), c1)
                s.wire(c2, (x + 5.08, y + 22.86), (Kp[0], y + 22.86))
        if stopper:
            a, b = R(stopper, x - 15.24, y, 90)
            s.wire(b, Gp)
            out["in"] = a
        else:
            out["in"] = Gp
        return out

    Y1, Y2 = 76.2, 165.1
    # ================= row 1 : input, V1, V2, send =================================
    j1 = s.place("AudioJack2_SwitchT", "J1", "INPUT", 25.4, Y1, 0, ref_at=(-2.5, -8.2, "center"), val_at=(-2.5, -6.0, "center"))
    v1a = triode("V1", 1, 66.04, Y1, "R3", "R4", "C1", "B+5", "R2")
    s.wire(j1["T"], v1a["in"])
    r1a, r1b = R("R1", 38.1, 82.55)
    s.wire((38.1, Y1), r1a)
    s.gnd(r1b)
    s.wire(j1["TN"], (33.02, 78.74), (33.02, 86.36))
    s.gnd((33.02, 86.36))
    s.wire(j1["S"], (33.02, 73.66), (33.02, 68.58))
    s.gnd((33.02, 68.58), rot=180)
    s.text("Circuit GND meets the chassis (safety earth) here only:\nJ1 bushing + soldered bond lug at the input end of the bus", 14, 99.5, 1.2)
    # coupling + gain pot
    c2a, c2b = C("C2", 78.74, Y1 - 12.7, 90)
    s.wire(v1a["out"], c2a)
    p1 = s.place("R_Potentiometer_US", "P1", "GAIN 1M A", 91.44, 71.12, 0, mirror="x", ref_at=(-2.2, -0.6, "right"), val_at=(-2.2, 1.8, "right"))
    s.wire(c2b, (91.44, 63.5), p1["3"])
    s.wire(p1["1"], (91.44, 77.47))
    s.gnd((91.44, 77.47))
    c19a, c19b = C("C19", 100.33, 67.31)
    s.wire((91.44, 63.5), c19a)
    s.wire(p1["2"], c19b)
    v1b = triode("V1", 2, 127.0, Y1, "R6", "R7", "C3", "B+5", "R5")
    s.wire(c19b, (105.41, 71.12), (105.41, Y1), v1b["in"])
    c4a, c4b = C("C4", 139.7, Y1 - 12.7, 90)
    s.wire(v1b["out"], c4a)
    r8a, r8b = R("R8", 151.13, Y1 - 12.7, 90)
    s.wire(c4b, r8a)
    r9a, r9b = R("R9", 160.02, 69.85)
    s.wire(r8b, (160.02, 63.5), r9a)
    s.gnd(r9b)
    v2a = triode("V2", 1, 187.96, Y1, "R11", "R12", None, "B+4", "R10")
    s.wire((160.02, 63.5), (165.1, 63.5), (165.1, Y1), v2a["in"])
    # ---- tone stack, driven from the V2a plate ----
    DX, DY = 121.92, -88.9

    def T(x, y):
        return (round(x + DX, 2), round(y + DY, 2))
    A = v2a["out"]                       # (187.96, 63.5)
    s.wire(A, T(78.74, 152.4), T(78.74, 144.78))
    c7a, c7b = C("C7", *T(88.9, 144.78), 90)
    s.wire(T(78.74, 144.78), c7a)
    r20a, r20b = R("R20", *T(88.9, 160.02), 90)
    s.wire(T(78.74, 152.4), T(78.74, 160.02), r20a)
    TSSX = 97.79
    s.wire(r20b, T(TSSX, 160.02))
    c8a, c8b = C("C8", *T(107.95, 160.02), 90)
    s.wire(T(TSSX, 160.02), c8a)
    c9a, c9b = C("C9", *T(107.95, 175.26), 90)
    c20a, c20b = C("C20", *T(107.95, 195.58), 90, ra=(-3.5, -3.0, "right"), va=(3.5, -3.0))
    c21a, c21b = C("C21", *T(107.95, 203.2), 90, ra=(-3.5, 4.3, "right"), va=(3.5, 4.3))
    s.wire(T(TSSX, 160.02), T(TSSX, 175.26), T(TSSX, 195.58), T(TSSX, 203.2), c21a)
    s.wire(T(TSSX, 175.26), c9a)
    s.wire(T(TSSX, 195.58), c20a)
    p2 = s.place("R_Potentiometer_US", "P2", "TREBLE 250k A", *T(124.46, 152.4), 0, mirror="x", ref_at=(-2.2, -0.6, "right"), val_at=(-2.2, 1.8, "right"))
    s.wire(c7b, T(124.46, 144.78), p2["3"])
    s.wire(c8b, T(124.46, 160.02), p2["1"])
    p3 = s.place("R_Potentiometer_US", "P3", "BASS 250k A", *T(124.46, 167.64), 0, ref_at=(-2.2, -0.6, "right"), val_at=(-2.2, 1.8, "right"))
    s.wire(T(124.46, 160.02), p3["1"])
    s.wire(p3["2"], T(130.81, 167.64), T(130.81, 171.45), p3["3"])
    s.wire(p3["3"], T(124.46, 175.26))
    s.wire(c9b, T(124.46, 175.26))
    p4 = s.place("R_Potentiometer_US", "P4", "MIDDLE 25k B", *T(124.46, 182.88), 0, mirror="x", ref_at=(-2.2, -0.6, "right"), val_at=(-2.2, 1.8, "right"))
    s.wire(T(124.46, 175.26), p4["3"])
    s.wire(p4["2"], T(130.81, 182.88), T(130.81, 179.07), p4["3"])
    s.wire(p4["1"], T(124.46, 189.23))
    s.gnd(T(124.46, 189.23))
    # shift switch
    TSMX = 154.94
    s.wire(T(124.46, 175.26), T(TSMX, 175.26), T(TSMX, 189.23), T(TSMX, 195.58), T(TSMX, 203.2), T(TSMX, 209.55))
    sw2b = s.place("SW_DPDT_x2", "SW2", "SHIFT", *T(142.24, 198.12), 0, unit=2, mirror="y", ref_at=(7.62, 2.2), hide_val=True)
    sw2a = s.place("SW_DPDT_x2", "SW2", "SHIFT", *T(142.24, 205.74), 0, unit=1, mirror="y", ref_at=(7.62, 2.2), hide_val=True)
    s.wire(c20b, sw2b["4"])
    s.wire(c21b, sw2a["1"])
    s.wire(sw2b["5"], T(TSMX, 198.12))
    s.wire(sw2a["2"], T(TSMX, 205.74))
    s.nc(sw2b["6"])
    s.nc(sw2a["3"])
    r35a, r35b = R("R35", *T(142.24, 189.23), 90)
    s.wire(T(127.0, 195.58), T(127.0, 189.23), r35a)
    s.wire(r35b, T(TSMX, 189.23))
    r36 = s.place("R_US", "R36", val("R36"), *T(142.24, 212.09), 90, ref_at=(-9.0, 0.5, "right"), val_at=(0, 3.3, "center"))
    r36a, r36b = r36["1"], r36["2"]
    s.wire(T(129.54, 203.2), T(129.54, 212.09), r36a)
    s.wire(r36b, T(TSMX, 212.09), T(TSMX, 209.55))
    s.text("SHIFT (Carling 2M1-DP6): HI = 2-3 / 5-6 (C9 only, dip ~895 Hz)\nMID = 2-3 / 5-4 (+C20, ~565 Hz)   LO = 2-1 / 5-4 (+C20+C21, ~375 Hz)", 284, 102.5, 1.2)
    s.text("TONE STACK (driven by V2a, ahead of the loop)", 206, 50.5, 1.4, bold=True)
    # ---- AC-coupled cathode follower V2b: FX send buffer ----
    c22a, c22b = C("C22", 289.56, 63.5, 90)
    s.wire(p2["2"], c22a)
    v2b = s.place("12AX7", "V2", "12AX7", 309.88, 63.5, 0, unit=2, ref_at=(4.5, -7.0), val_at=(4.5, -4.8))
    GX = 297.18
    s.wire(c22b, (GX, 63.5), v2b["G"])
    s.wire(v2b["A"], (309.88, 48.26))
    s.label("B+4", (309.88, 48.26), 90)
    KX = v2b["K"][0]
    r39a, r39b = R("R39", GX, 72.39)
    s.wire((GX, 63.5), r39a)
    r40a, r40b = R("R40", KX, 78.74)
    s.wire(v2b["K"], (KX, 72.39), r40a)
    r13a, r13b = R("R13", KX, 92.71)
    s.wire(r40b, (KX, 85.09), r13a)
    s.wire(r39b, (GX, 85.09), (KX, 85.09))
    s.gnd(r13b)
    c5a, c5b = C("C5", 322.58, 72.39, 90)
    s.wire((KX, 72.39), c5a)
    r14a, r14b = R("R14", 335.28, 72.39, 90)
    s.wire(c5b, r14a)
    r15a, r15b = R("R15", 344.17, 80.01)
    s.wire(r14b, (344.17, 72.39), r15a)
    s.gnd(r15b)
    j2 = s.place("AudioJack2", "J2", "FX SEND", 367.03, 72.39, 180, ref_at=(2.5, -5.6, "center"), val_at=(2.5, -3.4, "center"))
    s.wire((344.17, 72.39), j2["T"])
    s.wire(j2["S"], (j2["S"][0], 80.01))
    s.gnd((j2["S"][0], 80.01))
    s.label("SEND", (349.25, 72.39), 0)
    s.text("FX SEND: about 1 V pk max, 1.5 k source impedance\n(after the tone stack, ahead of MASTER)", 330, 60.5, 1.2)

    # ================= row 2 : return, V3, tone stack, master, power stage ============
    j3 = s.place("AudioJack2_SwitchT", "J3", "FX RETURN", 25.4, Y2, 0, ref_at=(-2.5, -8.2, "center"), val_at=(-2.5, -6.0, "center"))
    v3a = triode("V3", 1, 66.04, Y2, "R18", "R19", None, "B+3", "R17")
    s.wire(j3["T"], v3a["in"])
    r16a, r16b = R("R16", 38.1, Y2 + 6.35)
    s.wire((38.1, Y2), r16a)
    s.gnd(r16b)
    s.wire(j3["S"], (33.02, Y2 - 2.54), (33.02, Y2 - 7.62))
    s.gnd((33.02, Y2 - 7.62), rot=180)
    s.wire(j3["TN"], (33.02, Y2 + 2.54), (33.02, Y2 + 15.24), (30.48, Y2 + 15.24))
    s.label("SEND", (30.48, Y2 + 15.24), 180, "right")
    c6a, c6b = C("C6", 78.74, 152.4, 90)
    s.wire(v3a["out"], c6a)
    s.text("RETURN: V3a is unbypassed (gain ~20) and makes up the send divider.\nMASTER follows the loop, so it does not change the send level.", 84, 143.0, 1.2)
    # master
    p5 = s.place("R_Potentiometer_US", "P5", "MASTER 1M A", 170.18, 156.21, 0, mirror="x", ref_at=(-2.2, -0.6, "right"), val_at=(-2.2, 1.8, "right"))
    s.wire(c6b, (170.18, 152.4))
    s.wire(p5["1"], (170.18, 162.56))
    s.gnd((170.18, 162.56))
    v3b = triode("V3", 2, 200.66, Y2, "R22", "R23", None, "B+3", "R21")
    s.wire(p5["2"], (179.07, 156.21), (179.07, Y2), v3b["in"])
    r24a, r24b = R("R24", 187.96, 177.8, 90)
    s.wire(r24b, (198.12, 177.8))
    s.wire(r24a, (181.61, 177.8))
    s.label("NFB", (181.61, 177.8), 180, "right")
    c10a, c10b = C("C10", 213.36, 152.4, 90)
    s.wire(v3b["out"], c10a)
    r25a, r25b = R("R25", 222.25, 160.02)
    s.wire(c10b, (222.25, 152.4), r25a)
    s.gnd(r25b)
    r26a, r26b = R("R26", 232.41, 152.4, 90)
    s.wire((222.25, 152.4), r26a)
    v4 = s.place("6V6GT", "V4", "6V6GT", 248.92, 151.13, 0, unit=1, ref_at=(5.5, -9.5), val_at=(5.5, -7.3))
    s.wire(r26b, v4["5"])
    r27a, r27b = R("R27", 246.38, 167.64)
    s.wire(v4["8"], r27a)
    s.wire(r27b, (246.38, 175.26))
    s.gnd((246.38, 175.26))
    c11a, c11b = C("C11", 255.27, 167.64, pol=True)
    s.wire((246.38, 162.56), (255.27, 162.56), c11a)
    s.wire(c11b, (255.27, 172.72), (246.38, 172.72))
    r28a, r28b = R("R28", 264.16, 149.86, 90)
    s.wire(v4["4"], r28a)
    s.wire(r28b, (270.51, 149.86), (270.51, 157.48))
    s.label("B+2", (270.51, 157.48), 270)
    t2 = s.place("OT_OT10SE", "T2", "MPS OT10SE 5k:4/8/16", 292.1, 139.7, 0, ref_at=(0, -12.5, "center"), val_at=(0, 18.5, "center"))
    s.wire(v4["3"], (248.92, 134.62), t2["1"])
    s.wire(t2["2"], (275.59, 144.78), (275.59, 157.48))
    s.label("B+1", (275.59, 157.48), 270)
    sw3 = s.place("SW_SP3T_11D1049X", "SW3", "IMPEDANCE", 322.58, 137.16, 0, mirror="y", ref_at=(0, -5.5, "center"), val_at=(0, -8.0, "center"))
    s.wire(t2["3"], (309.88, 132.08), (309.88, 134.62), sw3["B4"])
    s.wire(t2["4"], sw3["B2"])
    s.wire(t2["5"], (309.88, 142.24), (309.88, 139.7), sw3["A1"])
    jx = 355.6
    j4 = s.place("AudioJack2", "J4", "SPEAKER", jx, 134.62, 180, ref_at=(9.5, -0.6), val_at=(9.5, 1.8))
    j5 = s.place("AudioJack2", "J5", "SPEAKER", jx, 147.32, 180, ref_at=(9.5, -0.6), val_at=(9.5, 1.8))
    cx_ = 340.36
    s.wire(sw3["A2"], (cx_, 137.16), (cx_, 134.62), j4["T"])
    s.wire((cx_, 137.16), (cx_, 147.32), j5["T"])
    s.text("11D1049X lugs: A2 linked to B3;\nA3, A4, B1 unused", 314, 145.5, 1.0)
    bx = jx - 10.16
    for j in (j4, j5):
        s.wire(j["S"], (bx, j["S"][1]))
    s.wire((bx, j4["S"][1]), (bx, j5["S"][1]), (bx, 160.02))
    s.wire(t2["6"], (304.8, 147.32), (304.8, 160.02), (bx, 160.02))
    s.wire((bx, 160.02), (bx, 162.56))
    s.gnd((bx, 162.56))
    s.nc(t2["7"])
    # safety load across the whole secondary: the OT is never unloaded (SW3 between positions, no speaker plugged in)
    r41 = s.place("R_US", "R41", val("R41"), 309.88, 121.92, 0, ref_at=(-2.0, -1.2, "right"), val_at=(-2.0, 1.4, "right"))
    s.wire(r41["2"], (309.88, 132.08))
    s.gnd(r41["1"], rot=180)
    s.wire((312.42, 137.16), (312.42, 119.38))
    s.label("NFB", (312.42, 119.38), 90)
    s.text("SW3 (slide, up = 4R) selects the tap; J4 and J5 are in parallel (two cabinets:\nset SW3 to half the impedance of each cabinet).", 318, 168.5, 1.2)

    # ================= row 3 : power supply ============================================
    YR = 236.22
    j7 = s.place("IEC_60320_C14_Receptacle", "J7", "IEC C14", 25.4, 254.0, 0, ref_at=(0, -9.6, "center"), val_at=(0, 10.6, "center"))
    f1 = s.place("Fuse", "F1", "T1A", 43.18, 248.92, 90, ref_at=(0, -2.6, "center"), val_at=(0, 3.4, "center"))
    # SW1 is a DPST: one pole in the live, the other in the neutral
    sw1 = s.place("SW_DPST_x2", "SW1", "POWER", 57.15, 248.92, 0, unit=1, ref_at=(0, -4.2, "center"), val_at=(0, 3.0, "center"))
    sw1n = s.place("SW_DPST_x2", "SW1", "POWER", 57.15, 259.08, 0, unit=2, ref_at=(0, -4.2, "center"), val_at=(0, 3.0, "center"))
    t1 = s.place("PT_AS-05TC250", "T1", "Antek AS-05TC250", 88.9, 254.0, 0, ref_at=(-14, -17.2, "center"), val_at=(1, -17.2, "center"))
    s.wire(j7["L"], (36.83, 248.92), f1["1"])
    s.place("PWR_FLAG", "#FLG03", "PWR_FLAG", 36.83, 248.92, hide_val=True)     # IEC L / N pins are power inputs
    s.place("PWR_FLAG", "#FLG04", "PWR_FLAG", 39.37, 259.08, rot=180, hide_val=True)
    s.wire(f1["2"], sw1["1"])
    s.wire(sw1["2"], t1["1"])
    s.wire((68.58, 248.92), (68.58, 269.24), t1["2"])
    s.wire(t1["3"], t1["4"])
    s.wire(j7["N"], (39.37, 259.08), sw1n["3"])
    s.wire(sw1n["4"], (71.12, 259.08))
    s.wire(j7["PE"], (36.83, 254.0), (36.83, 274.32), t1["5"])
    s.wire((45.72, 274.32), (45.72, 276.86))
    s.place("Earth", "#PWR901", "Earth", 45.72, 276.86, hide_val=True)
    s.place("PWR_FLAG", "#FLG01", "PWR_FLAG", 36.83, 274.32, hide_val=True)
    s.text("120 V~ 60 Hz\nprimaries in parallel", 47, 243.0, 1.2)
    s.text("safety earth: own bolt on chassis", 30, 284.5, 1.2)
    # rectifier
    v5 = s.place("5Y3GT", "V5", "5Y3GT", 124.46, 243.84, 0, ref_at=(4.0, -9.5), val_at=(4.0, -7.3))
    s.wire(t1["6"], v5["4"])
    s.wire(t1["8"], t1["9"])
    s.wire(t1["9"], (116.84, 251.46))
    f2 = s.place("Fuse", "F2", "T250mA", 116.84, 261.62, 0, ref_at=(2.2, -1.0), val_at=(2.2, 1.4))
    s.wire((116.84, 251.46), f2["1"])
    s.wire(f2["2"], (116.84, 267.97))
    s.gnd((116.84, 267.97))
    s.wire(t1["7"], (109.22, 256.54))
    s.label("HT2", (109.22, 256.54), 0)
    s.wire(v5["6"], (111.76, 246.38))
    s.label("HT2", (111.76, 246.38), 180, just="right")
    s.wire(t1["10"], (109.22, 261.62))
    s.label("H1", (109.22, 261.62), 0)
    s.wire(t1["11"], (109.22, 266.7))
    s.label("H2", (109.22, 266.7), 0)
    s.nc(t1["12"])
    s.wire(t1["13"], (121.92, 271.78), v5["2"])
    s.wire(t1["14"], (127.0, 276.86), v5["8"])
    s.text("5 V 2 A", 108, 280.5, 1.2)
    s.text("250-0-250 V", 104, 237.5, 1.2)
    # B+ chain
    s.wire((127.0, 264.16), (134.62, 264.16), (134.62, YR), (142.24, YR))
    nodes = [("B+0", 142.24, "C12"), ("B+1", 165.1, "C13"), ("B+2", 187.96, "C14"), ("B+3", 210.82, "C15"), ("B+4", 233.68, "C16"), ("B+5", 256.54, "C17")]
    volts = {"B+0": "263 V", "B+1": "254 V", "B+2": "246 V", "B+3": "237 V", "B+4": "230 V", "B+5": "223 V"}
    for name, x, cref in nodes:
        c1, c2 = C(cref, x, 243.84, pol=True)
        s.wire((x, YR), c1)
        s.gnd(c2)
        s.wire((x, YR), (x, 231.14))
        s.label(name, (x, 231.14), 90)
        s.text(volts[name], x + 1.5, 229.5, 1.2)
    l1 = s.place("L_Iron", "L1", "10H 100mA (158M)", 153.67, YR, 90, ref_at=(0, -3.2, "center"), val_at=(0, 3.8, "center"))
    s.wire((142.24, YR), l1["1"])
    s.wire(l1["2"], (165.1, YR))
    prev = 165.1
    for ref, x in (("R29", 176.53), ("R30", 199.39), ("R31", 222.25), ("R32", 245.11)):
        a, b = R(ref, x, YR, 90)
        s.wire((prev, YR), a)
        prev = x + 11.43
        s.wire(b, (prev, YR))
    s.text("C14-C17 = JJ 40/20/20/20 uF can", 190, 254.5, 1.2)
    # heater elevation
    ex = 279.4
    DY = -60.96
    r33a, r33b = R("R33", ex, 241.3 + DY)
    s.wire(r33a, (ex, 233.68 + DY))
    s.label("B+2", (ex, 233.68 + DY), 90)
    r34a, r34b = R("R34", ex, 256.54 + DY)
    s.wire(r33b, (ex, 248.92 + DY), r34a)
    s.wire(r34b, (ex, 262.89 + DY))
    s.gnd((ex, 262.89 + DY))
    c18a, c18b = C("C18", 288.29, 256.54 + DY, pol=True)
    s.wire((ex, 248.92 + DY), (288.29, 248.92 + DY), c18a)
    s.wire(c18b, (288.29, 261.62 + DY), (ex, 261.62 + DY))
    s.wire((288.29, 248.92 + DY), (293.37, 248.92 + DY))
    s.label("HEL", (293.37, 248.92 + DY), 0)
    s.text("heater elevation ~ +43 V", 272, 270.5 + DY, 1.2)
    # heaters
    H1Y, H2Y, HX0 = 266.7 + DY, 271.78 + DY, 304.8
    s.wire((HX0, H1Y), (388.62, H1Y))
    s.wire((HX0, H2Y), (383.54, H2Y))
    s.label("H1", (HX0, H1Y), 180, "right")
    s.label("H2", (HX0, H2Y), 180, "right")
    r37a, r37b = R("R37", 309.88, 259.08 + DY)
    r38a, r38b = R("R38", 317.5, 259.08 + DY)
    s.wire(r37b, (309.88, H1Y))
    s.wire(r38b, (317.5, H2Y))
    s.wire(r37a, (309.88, 252.73 + DY), (317.5, 252.73 + DY), r38a)
    s.wire((309.88, 252.73 + DY), (304.8, 252.73 + DY))
    s.label("HEL", (304.8, 252.73 + DY), 180, "right")
    for tube, x in (("V1", 330.2), ("V2", 342.9), ("V3", 355.6)):
        h = s.place("12AX7", tube, "12AX7", x, 248.92 + DY, 0, unit=3, ref_at=(-1.6, -3.5), val_at=(0, 0), hide_val=True)
        s.wire(h["4"], (x - 2.54, H1Y))
        s.wire(h["5"], (x + 2.54, H1Y))
        s.wire(h["9"], (x, H2Y))
    h = s.place("6V6GT", "V4", "6V6GT", 368.3, 250.19 + DY, 0, unit=2, ref_at=(-1.6, -4.7), val_at=(0, 0), hide_val=True)
    s.wire(h["2"], (368.3 - 2.54, H1Y))
    s.wire(h["7"], (368.3 + 2.54, H2Y))
    pl = s.place("Lamp", "PL1", "#47", 383.54, 276.86 + DY, 0, ref_at=(3.2, -1.0), val_at=(3.2, 1.4))
    s.wire(pl["2"], (383.54, H2Y))
    s.wire(pl["1"], (383.54, 283.21 + DY), (388.62, 283.21 + DY), (388.62, H1Y))
    s.place("PWR_FLAG", "#FLG03", "PWR_FLAG", 388.62, H1Y, hide_val=True)
    s.place("PWR_FLAG", "#FLG04", "PWR_FLAG", 383.54, H2Y, hide_val=True)
    s.text("6.3 V 2 A winding: 1.5 A load", 330, 240.5 + DY, 1.2)
    s.text("HEATERS", 304, 240.5 + DY, 1.4, bold=True)
    s.text("POWER SUPPLY", 20, 232, 1.4, bold=True)
    s.place("PWR_FLAG", "#FLG02", "PWR_FLAG", 116.84, 267.97, rot=0, hide_val=True)
    # DC voltage annotations (simulated)
    for txt, x, y in (("153 V", 67.5, 62.5), ("1.1 V", 58, 91), ("159 V", 128.5, 62.5), ("1.2 V", 119, 91),
                      ("136 V", 189.5, 62.5), ("0.8 V", 180, 91), ("97 V", 313, 70.2),
                      ("182 V", 67.5, 151.4), ("1.5 V", 58, 180), ("159 V", 202, 151.4), ("1.1 V", 199.5, 181.5),
                      ("249 V", 250.5, 133.6), ("12 V  43 mA", 233.5, 161.5), ("245 V", 258, 147.5)):
        s.text(txt, x, y, 1.1, color=(160, 0, 30))
    s.text("INPUT STAGE", 55, 44, 1.4, bold=True)
    s.text("DRIVE 1", 120, 44, 1.4, bold=True)
    s.text("DRIVE 2 / TONE DRIVER", 180, 44, 1.4, bold=True)
    s.text("SEND FOLLOWER", 318, 44, 1.4, bold=True)
    s.text("RETURN RECOVERY", 50, 133, 1.4, bold=True)
    s.text("DRIVER", 195, 133, 1.4, bold=True)
    s.text("POWER STAGE  ~3 W clean / 5 W max", 222, 130.5, 1.4, bold=True)
    return s


if __name__ == "__main__":
    s = build()
    with open(os.path.join(OUT, "amp.kicad_sch"), "w") as f:
        f.write(s.dump())
    with open(os.path.join(OUT, "amp.kicad_sym"), "w") as f:
        f.write(s.lib_file())
    with open(os.path.join(OUT, "sym-lib-table"), "w") as f:
        f.write('(sym_lib_table\n  (version 7)\n  (lib (name "amp")(type "KiCad")(uri "${KIPRJMOD}/amp.kicad_sym")(options "")(descr "Symbols for the 5 W SE amp"))\n)\n')
    pro = os.path.join(OUT, "amp.kicad_pro")
    if not os.path.exists(pro):
        with open(pro, "w") as f:
            json.dump({"meta": {"filename": "amp.kicad_pro", "version": 3}, "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
                       "sheets": [[s.root, "Root"]], "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []}, "text_variables": {}}, f, indent=2)
    print("wrote", len(s.items), "items,", len(s.wires), "wires")
