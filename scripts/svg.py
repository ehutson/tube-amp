"""Tiny SVG builder (units = mm) + realistic part renderers for layout drawings."""
import math
from xml.sax.saxutils import escape

FONT = "Helvetica, Arial, sans-serif"


class Svg:
    def __init__(self, w, h, bg="#ffffff", title=""):
        self.w, self.h, self.bg, self.title = w, h, bg, title
        self.defs, self.body = [], []
        self._ids = 0

    def uid(self, p="g"):
        self._ids += 1
        return f"{p}{self._ids}"

    def add(self, s):
        self.body.append(s)
        return self

    def tostring(self, view=None, size=None):
        vx, vy, vw, vh = view or (0, 0, self.w, self.h)
        sw, sh = size or (vw, vh)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw:.3f}mm" height="{sh:.3f}mm" '
                f'viewBox="{vx:.3f} {vy:.3f} {vw:.3f} {vh:.3f}" font-family="{FONT}">\n'
                f'<title>{escape(self.title)}</title>\n<defs>{"".join(self.defs)}</defs>\n'
                f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{self.bg}"/>\n'
                + "\n".join(self.body) + "\n</svg>\n")

    def save(self, path, **kw):
        with open(path, "w") as f:
            f.write(self.tostring(**kw))

    # ---- primitives ----
    def rect(self, x, y, w, h, fill="none", stroke="#000", sw=0.25, rx=0, extra="", dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        return self.add(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds} {extra}/>')

    def circle(self, x, y, r, fill="none", stroke="#000", sw=0.25, extra="", dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        return self.add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds} {extra}/>')

    def line(self, x1, y1, x2, y2, stroke="#000", sw=0.25, dash=None, cap="round", extra=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return self.add(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}"{d} {extra}/>')

    def path(self, d, fill="none", stroke="#000", sw=0.25, dash=None, extra=""):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        return self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{ds} {extra}/>')

    def poly(self, pts, fill="none", stroke="#000", sw=0.25, close=True, dash=None, extra=""):
        d = "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + (" Z" if close else "")
        return self.path(d, fill, stroke, sw, dash, extra)

    def text(self, x, y, s, size=2.5, fill="#000", anchor="middle", weight="normal", rot=0, extra="", halo=None):
        t = f' transform="rotate({rot:.2f} {x:.3f} {y:.3f})"' if rot else ""
        h = f' stroke="{halo}" stroke-width="{size*0.28:.2f}" paint-order="stroke" stroke-linejoin="round"' if halo else ""
        return self.add(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{t}{h} {extra}>{escape(str(s))}</text>')

    def group_open(self, transform="", extra=""):
        return self.add(f'<g transform="{transform}" {extra}>')

    def group_close(self):
        return self.add("</g>")

    def lingrad(self, stops, x1=0, y1=0, x2=0, y2=1):
        i = self.uid("lg")
        s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
        self.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>')
        return f"url(#{i})"

    def radgrad(self, stops, cx=0.5, cy=0.5, r=0.5):
        i = self.uid("rg")
        s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
        self.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>')
        return f"url(#{i})"

    # ---- dimensioning ----
    def dim_h(self, x1, x2, y, label=None, off=0, size=2.3, color="#b00020", ext_from=None):
        yy = y + off
        if ext_from is not None:
            self.line(x1, ext_from, x1, yy, color, 0.12)
            self.line(x2, ext_from, x2, yy, color, 0.12)
        self.line(x1, yy, x2, yy, color, 0.18)
        for x, s in ((x1, 1), (x2, -1)):
            self.poly([(x, yy), (x + s * 1.6, yy - 0.5), (x + s * 1.6, yy + 0.5)], fill=color, stroke="none")
        self.text((x1 + x2) / 2, yy - 0.7, label if label is not None else f"{abs(x2-x1):.1f}", size, color, halo="#fff")

    def dim_v(self, y1, y2, x, label=None, off=0, size=2.3, color="#b00020", ext_from=None):
        xx = x + off
        if ext_from is not None:
            self.line(ext_from, y1, xx, y1, color, 0.12)
            self.line(ext_from, y2, xx, y2, color, 0.12)
        self.line(xx, y1, xx, y2, color, 0.18)
        for y, s in ((y1, 1), (y2, -1)):
            self.poly([(xx, y), (xx - 0.5, y + s * 1.6), (xx + 0.5, y + s * 1.6)], fill=color, stroke="none")
        self.text(xx - 0.8, (y1 + y2) / 2, label if label is not None else f"{abs(y2-y1):.1f}", size, color, rot=-90, halo="#fff")

    def crosshair(self, x, y, r, color="#000", sw=0.15):
        self.line(x - r, y, x + r, y, color, sw)
        self.line(x, y - r, x, y + r, color, sw)


# ------------------------------------------------------------------ helpers
def polar(cx, cy, r, deg):
    """deg measured clockwise from 'up' on the page."""
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


E24 = "black brown red orange yellow green blue violet grey white".split()
BAND = dict(black="#111", brown="#7a4a21", red="#d21f1f", orange="#f08a1c", yellow="#f2d21b", green="#2a9a3a",
            blue="#2456c9", violet="#8a3fc2", grey="#8c8c8c", white="#f4f4f4", gold="#c9a227", silver="#bfc3c7")


def resistor_bands(ohms):
    """4-band code for E24 values."""
    if ohms < 10:
        d = round(ohms * 10)
        return [E24[d // 10], E24[d % 10], "gold", "gold"]
    exp = int(math.floor(math.log10(ohms))) - 1
    d = round(ohms / 10 ** exp)
    if d >= 100:
        d //= 10
        exp += 1
    return [E24[d // 10], E24[d % 10], E24[exp], "gold"]


def _axial_frame(s, p1, p2):
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    s.group_open(f"translate({x1:.3f} {y1:.3f}) rotate({ang:.3f})")
    return L, ang


def _label(s, L, ang, txt, size, fill="#111", dy=0.0, halo=None, off=0.0):
    # keep text upright; off = the body's sideways offset, which the flip must not mirror
    flip = ang > 90.01 or ang < -90.01 or abs(ang - 90) < 0.01
    if flip:
        s.add(f'<g transform="rotate(180 {L/2:.3f} 0)">')
    s.text(L / 2, dy + (-off if flip else off) + size * 0.36, txt, size, fill, weight="bold", halo=halo)
    if flip:
        s.add("</g>")


def lead(s, L, x0, x1):
    s.line(0, 0, x0, 0, "#8d9499", 0.9)
    s.line(0, 0, x0, 0, "#dfe4e8", 0.45)
    s.line(x1, 0, L, 0, "#8d9499", 0.9)
    s.line(x1, 0, L, 0, "#dfe4e8", 0.45)


def resistor(s, p1, p2, ohms, ref, val, watts=1.0, off=0.0):
    """Axial film resistor with colour bands. off = lateral body offset (for parallel parts)."""
    L, ang = _axial_frame(s, p1, p2)
    bl, bd = {0.5: (8.0, 2.7), 1.0: (8.0, 2.7), 2.0: (12.0, 3.9), 3.0: (19.5, 5.2), 5.0: (19.5, 5.2)}[watts]
    x0 = (L - bl) / 2
    if off:
        s.path(f"M0,0 C{x0*0.5:.2f},0 {x0*0.5:.2f},{off} {x0:.2f},{off} M{L},0 C{L-x0*0.5:.2f},0 {L-x0*0.5:.2f},{off} {L-x0:.2f},{off}", stroke="#b9bfc4", sw=0.8)
    else:
        lead(s, L, x0, L - x0)
    g = s.lingrad([(0, "#e9d3a1"), (0.35, "#f7e9c6"), (1, "#b79a62")])
    s.rect(x0, off - bd / 2, bl, bd, g, "#6d5a33", 0.15, rx=bd * 0.35)
    bands = resistor_bands(ohms)
    for i, b in enumerate(bands):
        bx = x0 + bl * (0.16 + 0.17 * i) if i < 3 else x0 + bl * 0.80
        s.rect(bx, off - bd / 2 + 0.08, bl * 0.085, bd - 0.16, BAND[b], "none", 0)
    s.group_close()
    return (ref, val)


def power_resistor(s, p1, p2, ref, val, bl=22.0, bd=9.5):
    L, ang = _axial_frame(s, p1, p2)
    x0 = (L - bl) / 2
    lead(s, L, x0, L - x0)
    g = s.lingrad([(0, "#f6f4ee"), (0.5, "#e4e1d6"), (1, "#bdb9ab")])
    s.rect(x0, -bd / 2, bl, bd, g, "#77736a", 0.2, rx=0.5)
    _label(s, L, ang, val, 2.3, "#222", dy=-1.2)
    _label(s, L, ang, ref, 2.0, "#444", dy=1.9)
    s.group_close()


def film_cap(s, p1, p2, ref, val, bl=18.0, bd=8.0, color=("#f3c623", "#ffe680", "#b8900f"), ink="#3a2c00", off=0.0):
    L, ang = _axial_frame(s, p1, p2)
    x0 = (L - bl) / 2
    if off:
        s.path(f"M0,0 C{x0*0.5:.2f},0 {x0*0.5:.2f},{off} {x0:.2f},{off} M{L},0 C{L-x0*0.5:.2f},0 {L-x0*0.5:.2f},{off} {L-x0:.2f},{off}", stroke="#b9bfc4", sw=0.8)
    else:
        lead(s, L, x0, L - x0)
    g = s.lingrad([(0, color[0]), (0.3, color[1]), (1, color[2])])
    s.rect(x0, off - bd / 2, bl, bd, g, "#6b5200", 0.15, rx=bd * 0.28)
    s.line(x0 + 1.4, off - bd / 2 + 0.3, x0 + 1.4, off + bd / 2 - 0.3, "#3a2c00", 0.35)
    fs = min(2.3, bd * 0.34)
    _label(s, L, ang, val, fs, ink, dy=-(fs * 0.55 if bd > 6 else 0), off=off)
    if bd > 6:
        _label(s, L, ang, ref, fs * 0.85, ink, dy=fs * 0.7, off=off)
    s.group_close()


def mica_cap(s, p1, p2, ref, val):
    L, ang = _axial_frame(s, p1, p2)
    bw, bh = 9.0, 6.0
    x0 = (L - bw) / 2
    lead(s, L, x0 + 1, L - x0 - 1)
    g = s.radgrad([(0, "#c9744a"), (1, "#7d3519")], 0.4, 0.35, 0.7)
    s.rect(x0, -bh / 2, bw, bh, g, "#4f1f0c", 0.15, rx=2.4)
    _label(s, L, ang, val, 1.9, "#fff3e6")
    s.group_close()


def elko(s, p1, p2, ref, val, bl=30.0, bd=16.0, plus_at_start=True, color=("#5f6a73", "#aeb8c0", "#3b444b"), off=0.0):
    """Axial electrolytic. Positive end has the crimp ring + '+' marks."""
    L, ang = _axial_frame(s, p1, p2)
    x0 = (L - bl) / 2
    if off:
        s.path(f"M0,0 C{x0*0.5:.2f},0 {x0*0.5:.2f},{off} {x0:.2f},{off} M{L},0 C{L-x0*0.5:.2f},0 {L-x0*0.5:.2f},{off} {L-x0:.2f},{off}", stroke="#b9bfc4", sw=0.8)
    else:
        lead(s, L, x0, L - x0)
    g = s.lingrad([(0, color[0]), (0.3, color[1]), (1, color[2])])
    s.rect(x0, off - bd / 2, bl, bd, g, "#20262b", 0.2, rx=min(1.2, bd * 0.15))
    px = x0 + (bl * 0.12 if plus_at_start else bl * 0.88)
    s.rect(px - bl * 0.03, off - bd / 2, bl * 0.06, bd, "#2a3137", "none", 0, extra='opacity="0.55"')
    ex = x0 + (0.6 if plus_at_start else bl - 0.6)
    fs = max(1.8, min(2.6, bd * 0.2))
    tx = x0 + (bl * 0.045 if plus_at_start else bl * 0.955)
    s.text(tx, off + fs * 0.35, "+", fs * 1.2, "#fff", weight="bold")
    mx = x0 + (bl * 0.955 if plus_at_start else bl * 0.045)
    s.text(mx, off + fs * 0.3, "–", fs * 1.1, "#111", weight="bold")
    if bd >= 9:
        _label(s, L, ang, val, fs, "#fff", dy=-fs * 0.6, off=off)
        _label(s, L, ang, ref, fs * 0.85, "#e8eef2", dy=fs * 0.75, off=off)
    else:
        _label(s, L, ang, val, min(fs, bd * 0.42), "#fff", off=off)
    s.group_close()


def diode(s, p1, p2, ref):
    L, ang = _axial_frame(s, p1, p2)
    bl, bd = 5.2, 2.7
    x0 = (L - bl) / 2
    lead(s, L, x0, L - x0)
    s.rect(x0, -bd / 2, bl, bd, "#1b1b1b", "#000", 0.1, rx=0.4)
    s.rect(x0 + bl * 0.76, -bd / 2, bl * 0.14, bd, "#d8d8d8", "none", 0)
    s.group_close()


def turret(s, x, y, r=1.6):
    g = s.radgrad([(0, "#fff3c4"), (0.55, "#d4a93a"), (1, "#8a6a17")], 0.35, 0.35, 0.75)
    s.circle(x, y, r, g, "#5e4810", 0.15)
    s.circle(x, y, r * 0.42, "#3a2f12", "#2a2209", 0.1)


def solder(s, x, y, r=1.9):
    g = s.radgrad([(0, "#ffffff"), (0.5, "#cfd4d8"), (1, "#7d858b")], 0.35, 0.3, 0.8)
    s.circle(x, y, r, g, "#5b6369", 0.12)


WIRE = dict(red="#d32222", black="#1c1c1c", green="#1e8f3a", yellow="#e8c81c", blue="#2459c7", white="#f2f2f2",
            brown="#7a4a21", orange="#ef8a1c", violet="#7b3fc0", grey="#8e8e8e", bare="#c98b4a", pink="#e77fa7",
            shield="#666")


def wire(s, pts, color="red", sw=1.3, dash=None, tension=0.5, under=False):
    """Smooth insulated wire through pts (Catmull-Rom -> cubic Bezier)."""
    col = WIRE.get(color, color)
    p = [pts[0]] + list(pts) + [pts[-1]]
    d = f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        d += f" C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
    if under:
        s.path(d, stroke=col, sw=sw * 0.8, dash="2.2 1.4", extra='opacity="0.85"')
        return
    edge = "#111" if color not in ("black",) else "#000"
    s.path(d, stroke=edge, sw=sw + 0.35, dash=dash)
    s.path(d, stroke=col, sw=sw, dash=dash)
    if color in ("black", "blue", "brown", "violet", "red", "green"):
        s.path(d, stroke="#ffffff", sw=sw * 0.18, dash=dash, extra='opacity="0.35"')


def twisted(s, pts, c1="green", c2="green", sw=1.1):
    """Twisted pair drawn as two interleaving wires along the polyline pts."""
    import itertools
    out1, out2 = [], []
    acc = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 1e-6:
            continue
        n = max(2, int(L / 1.2))
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        for i in range(n + 1):
            t = i / n
            ph = (acc + t * L) / 5.0 * math.pi * 2
            o = 0.75 * math.sin(ph)
            out1.append((x1 + ux * t * L - uy * o, y1 + uy * t * L + ux * o))
            out2.append((x1 + ux * t * L + uy * o, y1 + uy * t * L - ux * o))
        acc += L
    for pts_, c in ((out1, c1), (out2, c2)):
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts_)
        s.path(d, stroke="#111", sw=sw + 0.3)
        s.path(d, stroke=WIRE.get(c, c), sw=sw)


def route(s, pts, color="red", sw=1.3, r=3.0, under=False):
    """Harness-style wire: straight runs with rounded corners."""
    col = WIRE.get(color, color)
    pts = [p for i, p in enumerate(pts) if i == 0 or math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 1e-6]
    if len(pts) < 2:
        return
    d = f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        la, lc = math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(c[0] - b[0], c[1] - b[1])
        ra, rc = min(r, la / 2), min(r, lc / 2)
        p1 = (b[0] + (a[0] - b[0]) * ra / la, b[1] + (a[1] - b[1]) * ra / la)
        p2 = (b[0] + (c[0] - b[0]) * rc / lc, b[1] + (c[1] - b[1]) * rc / lc)
        d += f" L{p1[0]:.2f},{p1[1]:.2f} Q{b[0]:.2f},{b[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
    d += f" L{pts[-1][0]:.2f},{pts[-1][1]:.2f}"
    if under:
        s.path(d, stroke="#ffffff", sw=sw * 0.9 + 0.5, extra='opacity="0.55"')
        s.path(d, stroke=col, sw=sw * 0.85, dash="2.4 1.5")
        return
    s.path(d, stroke="#111" if color != "black" else "#000", sw=sw + 0.35)
    s.path(d, stroke=col, sw=sw)
    if color in ("black", "blue", "brown", "violet", "red", "green", "shield"):
        s.path(d, stroke="#ffffff", sw=sw * 0.18, extra='opacity="0.35"')
