"""Single source of truth for the mechanical design (all dimensions in mm).

Coordinate system "B" (bottom / wiring view): the chassis lies upside-down on
the bench with the FRONT panel towards you.
    xb : 0 at the left chassis edge as seen in this view, increasing right
    y  : 0 at the front face of the chassis, increasing towards the rear
    z  : 0 at the top plate (the deck the tubes stand on), increasing towards
         the open bottom
Seen from the TOP / FRONT of the finished amp, x_top = W - xb (mirror image).
"""
import math

IN = 25.4

# ---- chassis: Hammond 1444-32 (aluminium 17 x 10 x 3 in, 0.051 in wall) ----
W, D, H, T = 431.8, 254.0, 76.2, 1.3
ZC = H / 2            # control centre line on front / rear walls

# ---- wood ------------------------------------------------------------------
FASCIA_T = 3.2        # 1/8 in front fascia
DECK_T = 6.4          # 1/4 in top front deck
DECK_D = 114.0        # deck covers y = 0 .. 114
CHEEK_T = 19.0        # 3/4 in side cheeks
CHEEK_L = 270.0       # front-to-back
CHEEK_H = 96.0
CHEEK_SCREWS = [(30.0, 58.0), (127.0, 58.0), (224.0, 58.0)]   # (y, z) on each end wall

# ---- tubes (xb, y) ----------------------------------------------------------
TUBE_Y = 152.0
TUBES = {
    "V1": dict(x=44.0, y=TUBE_Y, kind="noval", type="12AX7", gap=180.0),
    "V2": dict(x=98.0, y=TUBE_Y, kind="noval", type="12AX7", gap=180.0),
    "V3": dict(x=152.0, y=TUBE_Y, kind="noval", type="12AX7", gap=180.0),
    "V4": dict(x=222.0, y=TUBE_Y, kind="octal", type="6V6GT", gap=270.0),
    "V5": dict(x=288.0, y=TUBE_Y, kind="octal", type="5Y3GT", gap=157.5),
}
NOVAL = dict(hole=19.05, pin_r=5.95, lug_r=9.0, mount=28.0, mount_hole=3.5, body=22.5)
OCTAL = dict(hole=30.2, pin_r=8.73, lug_r=13.0, mount=40.0, mount_hole=3.5, body=34.0)
# socket mounting-screw axis angle (deg clockwise from 'rear'), chosen to keep
# the ears clear of wiring
SOCKET_EAR_DEG = {"V1": 90, "V2": 90, "V3": 90, "V4": 90, "V5": 90}


def pin_xy(tube, n, r=None):
    """Pin position in B coordinates (bottom view: pins count CLOCKWISE)."""
    t = TUBES[tube]
    if t["kind"] == "noval":
        ang = t["gap"] + 36.0 * n
        rr = NOVAL["lug_r"] if r is None else r
    else:
        ang = t["gap"] + 22.5 + 45.0 * (n - 1)
        rr = OCTAL["lug_r"] if r is None else r
    a = math.radians(ang)
    # bottom view drawn with rear at the top: 'up' on the page = +y
    return t["x"] + rr * math.sin(a), t["y"] + rr * math.cos(a)


# ---- iron and can on the deck (xb, y = centre) ------------------------------
# T2: 4 feet, 2.12 in (across) x 1.75 in (front-back); one bundle of leads leaves the middle of each cover, between its two feet
OT = dict(x=142.0, y=215.0, core_w=63.5, depth=63.5, height=57.2, mount=53.8, mount_y=44.5, hole=4.8,
          name="MPS OT10SE HC87")
CHOKE = dict(x=250.0, y=215.0, core_w=57.0, depth=47.9, height=50.7, mount=71.4, overall=82.6, hole=4.8,
             name="Hammond 158M")
# T1 stands on the deck in an Antek CA-003 cover: 4.25 in dia x 2.1 in high on a 4.3 in square plate, four 0.2 in holes 3.5 in apart.
# The plate has two opposite curved lead slots, 43 to 49.5 mm from the centre (scaled from Antek's drawing, not dimensioned there);
# lead holes centred lead_r from the middle open fully under a slot and stay hidden by the plate.
PT = dict(x=371.2, y=193.4, dia=94.0, height=40.6, bolt_hole=6.5, cover=108.0, cover_h=53.3, plate=109.2, mount=88.9, mount_y=88.9,
          hole=4.8, lead_r=42.0, lead_hole=19.05, name="Antek AS-05TC250 in CA-003 cover")
PT_LEADS = {"PRI": (PT["x"] + PT["lead_r"], PT["y"]), "SEC": (PT["x"] - PT["lead_r"], PT["y"])}      # mains side next to the end wall
CAN = dict(x=45.0, y=212.0, dia=40.0, height=50.0, hole=41.3, clamp=50.8, clamp_hole=4.0,
           name="JJ 40/20/20/20 uF 500 V")
CHOKE_LEAD = 18.0     # both 158M leads leave the same coil side, about this far in front of the bolt line
GROMMETS = {  # 1/2 in holes with rubber grommets, straight below the lead exits (primary at the front, secondary at the rear)
    "OT_PRI": (OT["x"], OT["y"] - OT["mount_y"] / 2), "OT_SEC": (OT["x"], OT["y"] + OT["mount_y"] / 2),
    "CHOKE": (CHOKE["x"], CHOKE["y"] - CHOKE_LEAD),
}
GROMMET_HOLE = 12.7


def iron_mounts(d):
    """bolt centres (xb, y) of a transformer or choke: two ears, or four feet if it has a mount_y"""
    ys = (-d["mount_y"] / 2, d["mount_y"] / 2) if "mount_y" in d else (0.0,)
    return [(d["x"] + sx * d["mount"] / 2, d["y"] + dy) for dy in ys for sx in (-1, 1)]

# ---- front wall (xb, z) -----------------------------------------------------
FRONT = {
    "J1": dict(x=36.0, hole=9.5, label="INPUT", kind="jack"),
    "P1": dict(x=86.0, hole=9.5, label="GAIN", kind="pot", value="1M A"),
    "P3": dict(x=136.0, hole=9.5, label="BASS", kind="pot", value="250k A"),
    "P4": dict(x=186.0, hole=9.5, label="MIDDLE", kind="pot", value="25k B"),
    "SW2": dict(x=228.0, hole=6.4, label="SHIFT", kind="mini"),
    "P2": dict(x=270.0, hole=9.5, label="TREBLE", kind="pot", value="250k A"),
    "P5": dict(x=320.0, hole=9.5, label="MASTER", kind="pot", value="1M A"),
    "PL1": dict(x=372.0, hole=17.5, label="", kind="pilot"),
    "SW1": dict(x=406.0, hole=12.0, label="POWER", kind="toggle"),
}
# ---- rear wall (xb, z) ------------------------------------------------------
REAR = {
    "J2": dict(x=40.0, hole=11.2, label="FX SEND", kind="jack"),
    "J3": dict(x=75.0, hole=11.2, label="FX RETURN", kind="jack"),
    "J4": dict(x=118.0, hole=11.2, label="SPEAKER", kind="jack"),
    "J5": dict(x=148.0, hole=11.2, label="SPEAKER", kind="jack"),
    # Switchcraft 11D1049X DP3T slide switch, slider vertical: 0.234 x 0.768 in slot, #4-40 screws 1.406 in apart,
    # 1.66 in flange, lugs 0.281 in pitch, rows 0.250 in apart, about 16 mm deep behind the panel
    "SW3": dict(x=182.0, slot=(5.94, 19.5), screw=35.71, screw_hole=3.2, pitch=7.14, row=6.35, throw=6.35,
                label="IMPEDANCE", kind="slide"),
    "F2": dict(x=280.0, hole=12.7, label="HT FUSE T250mA", kind="fuse"),
    "IEC": dict(x=318.0, cut_w=27.5, cut_h=31.5, screw=36.0, screw_hole=3.2, label="MAINS 120 V~  FUSE T1A", kind="iec"),
    "EARTH": dict(x=352.0, hole=4.4, label="", kind="earth"),
}

# ---- turret boards ----------------------------------------------------------
BOARD_W = 76.2
ROW_TOP, ROW_MID, ROW_BOT, ROW_BUS = 64.0, 39.0, 14.0, 5.0     # v coordinates of turret rows (MID: centre turret of the TAP Y)
ROW_V = {"T": ROW_TOP, "M": ROW_MID, "B": ROW_BOT}
STANDOFF = 12.7
TURRET_DRILL = 2.6       # swage turrets S-HTUR-SG-3S (0.102 in shank) in 3 mm G-10: drill #37 / 2.6 mm
MOUNT_DRILL = 3.7        # #6 clearance

# column = (parts, top net, bottom net, width[, centre net]).  part = (ref, kind).  A net of None means no turret
# in that row; the optional centre net puts a turret mid-way between the rows.
# ("gap", w) leaves room for a stand-off, ("sp", w) is plain spacing.
# Off-board wires leave from the row nearest their destination (top row = tube sockets, bottom row = front panel).
MAIN_COLS = [
    ([("R4", "r"), ("C1", "e")], "K1A", "GND", 12),
    ([("C2", "f")], "A1A", "P1T", 10),
    ([("R3", "r")], "A1A", "B4", 8),
    ([("R6", "r")], "A1B", "B4", 8),
    ([("C4", "f")], "A1B", "N8", 10),
    ([("R8", "r")], "N9", "N8", 8),
    ([("R9", "r")], "N9", "GND", 8),
    ([("R7", "r"), ("C3", "e")], "K1B", "GND", 12),
    ("gap", 7),
    # V2a (drive 2) and the tone stack it drives; R20 lies along the top row from A2A to TSS
    ([("R12", "r")], "K2A", "GND", 7),
    ([("R11", "r")], "A2A", "B3B", 7),
    ([("C7", "m")], "A2A", "TST", 9),
    ("sp", 4),
    ([("C9", "f")], "TSS", "TSM", 10),
    ([("C8", "f")], "TSS", "TSB", 14),
    ([("C21", "f")], "TSS", "SW2B", 11),
    ([("C20", "f")], "TSS", "SW2A", 10),
    # V2b cathode follower (FX send buffer, after the tone stack); R40, R39 and R13 form a Y on the centre TAP turret
    ([("R14", "r")], "SEND", "N14", 7),
    ([("C5", "f")], "K2B", "N14", 14),
    ("sp", 1.5),
    ([], None, "GND", 7, "TAP"),
    ("sp", 3.5),
    ([("C22", "f")], "G2B", "TSO", 10),
    ("gap", 7),
    # V3a return recovery -> MASTER, V3b driver; C10 lies along the top row from N25 to A3B
    # (every top-row turret that takes a tube wire stays left of xb 280, clear of the power wiring beside V4)
    ([("R19", "r")], "K3A", "GND", 7),
    ([("R23", "r")], "K3B", "GND", 7),
    ([("R25", "r")], "N25", "GND", 7),
    ("sp", 13),
    ([("R22", "r")], "A3B", "B3", 7),
    ([("R18", "r")], "A3A", "B3", 7),
    ([("C6", "f")], "A3A", "P5T", 11),
]
POWER_COLS = [
    ([("R27", "r")], "K6", "GND", 9),
    ([("C11", "e")], "K6", "GND", 9),
    ([("C12", "E")], "B0", "GND", 20),
    ([("C13", "E")], "B1", "GND", 24),
    ([("R29", "r")], "B1", "B2", 8),
    ([("R33", "r")], "HEL", "B2", 8),
    ([("R34", "r")], "HEL", "GND", 8),
    ([("C18", "e")], "HEL", "GND", 10),
]
# parts strung between two turrets other than a column's top and bottom: (ref, kind, row a, net a, row b, net b),
# rows T / M / B, turret a to the left of (or above) turret b; the nearest such pair is used
MAIN_SPAN = [("R20", "r", "T", "A2A", "T", "TSS"), ("C10", "f", "T", "N25", "T", "A3B"),
             ("R40", "r", "T", "K2B", "M", "TAP"), ("R39", "r", "M", "TAP", "T", "G2B"), ("R13", "r", "M", "TAP", "B", "GND")]
POWER_SPAN = []
MAIN_ORIGIN = (11.0, 35.0)      # (xb, y) of the board's front-left corner in the B view
MARGIN = 6.0
POWER_GAP = 5.0


def layout_board(cols):
    """-> (length, [dict(u, top, bot, parts)], gaps[u])"""
    u = MARGIN
    out, gaps = [], []
    for c in cols:
        if c[0] in ("gap", "sp"):
            if c[0] == "gap":
                gaps.append(u + c[1] / 2)
            u += c[1]
            continue
        parts, top, bot, w = c[:4]
        out.append(dict(u=u + w / 2, top=top, bot=bot, mid=c[4] if len(c) > 4 else None, parts=parts, w=w))
        u += w
    return u + MARGIN, out, gaps


def place_span(cols, span):
    """-> [(ref, kind, (u, v) a, (u, v) b, net a, net b)]"""
    key = {"T": "top", "M": "mid", "B": "bot"}
    out = []
    for ref, kind, ra, na, rb, nb in span:
        pairs = [(math.hypot(b["u"] - a["u"], ROW_V[rb] - ROW_V[ra]), a["u"], b["u"]) for a in cols for b in cols
                 if a[key[ra]] == na and b[key[rb]] == nb and a["u"] <= b["u"] and (a is not b or ra != rb)]
        _, ua, ub = min(pairs)
        out.append((ref, kind, (ua, ROW_V[ra]), (ub, ROW_V[rb]), na, nb))
    return out


MAIN_L, MAIN, MAIN_GAPS = layout_board(MAIN_COLS)
POWER_L, POWER, POWER_GAPS = layout_board(POWER_COLS)
POWER_ORIGIN = (MAIN_ORIGIN[0] + MAIN_L + POWER_GAP, MAIN_ORIGIN[1])
SPAN = {id(MAIN): place_span(MAIN, MAIN_SPAN), id(POWER): place_span(POWER, POWER_SPAN)}     # keyed by the column list


def board_parts(cols):
    """-> [(ref, {net, net})] for every part on a board, in a column or strung between turrets"""
    return [(ref, {c["top"], c["bot"]}) for c in cols for ref, _ in c["parts"]] + [(s[0], {s[4], s[5]}) for s in SPAN[id(cols)]]


def board_mounts(L, gaps):
    pts = [(4.5, 9.0), (4.5, BOARD_W - 7.0), (L - 4.5, 9.0), (L - 4.5, BOARD_W - 7.0)]
    pts += [(g, BOARD_W / 2) for g in gaps]
    return pts


MAIN_MOUNTS = board_mounts(MAIN_L, MAIN_GAPS)
POWER_MOUNTS = board_mounts(POWER_L, POWER_GAPS)


def bus_turrets(L):
    n = max(2, int(round((L - 2 * MARGIN - 12) / 45.0)) + 1)
    return [MARGIN + 6 + i * (L - 2 * MARGIN - 12) / (n - 1) for i in range(n)]


# ---- part body sizes used by the layout drawings (length, diameter) ---------
BODY = {
    # film caps: 630 V metallised polyester tubular, axial (AP C-TD series sizes)
    "C2": (14.5, 7.0), "C4": (14.2, 5.3), "C5": (23.9, 7.9), "C8": (23.9, 7.9), "C9": (14.2, 5.3),
    "C10": (14.0, 6.9), "C6": (14.0, 6.9), "C22": (14.2, 5.3), "C20": (14.0, 5.8), "C21": (14.0, 7.6),
    # electrolytics (axial)
    "C1": (12.7, 6.1), "C3": (13.0, 6.2), "C11": (18.0, 6.5), "C18": (16.5, 9.9),
    "C12": (37.8, 17.8), "C13": (35.8, 20.8),
}


def describe():
    print(f"main board  {MAIN_L:.1f} x {BOARD_W} mm ({MAIN_L/IN:.2f} x 3.00 in), {len(MAIN)} columns")
    print(f"power board {POWER_L:.1f} x {BOARD_W} mm ({POWER_L/IN:.2f} x 3.00 in), {len(POWER)} columns")
    print(f"main  xb {MAIN_ORIGIN[0]:.1f} .. {MAIN_ORIGIN[0]+MAIN_L:.1f}")
    print(f"power xb {POWER_ORIGIN[0]:.1f} .. {POWER_ORIGIN[0]+POWER_L:.1f}  (inner wall at {W-T:.1f})")


if __name__ == "__main__":
    describe()
