"""Photo-style 3D renders of the finished amp (Blender / Cycles), built from amp_geom.py.  1 Blender unit = 1 mm.

    uv venv --python 3.11 /tmp/bl && uv pip install --python /tmp/bl/bin/python bpy
    /tmp/bl/bin/python scripts/render_3d.py [front hero tubes rear] [--scale 100] [--spp 96] [--out docs/img] [--blend f.blend]

Positions and sizes come from amp_geom.py; shapes amp_geom does not describe (tube internals, knobs, end bells) are modelled
by eye from the kind of part in the BOM.  The walnut scan and the studio light are CC0 files from polyhaven.com, fetched once.
"""
import argparse
import math
import os
import sys
import urllib.request

import bpy
import bmesh  # only importable after bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import amp_geom as G  # noqa: E402

PH = "https://dl.polyhaven.org/file/ph-assets/"
ASSETS = {"wood.jpg": PH + "Textures/jpg/4k/black_walnut_veneer_02/black_walnut_veneer_02_diff_4k.jpg",
          "studio.hdr": PH + "HDRIs/hdr/2k/studio_small_09_2k.hdr"}
CACHE = os.path.expanduser("~/.cache/tube-amp-render")
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
PI = math.pi
FRONT_ROT, REAR_ROT = (PI / 2, 0, 0), (PI / 2, 0, PI)      # local z points out of the panel, local y points up
FOOT_H = 12.7
FLOOR = -(G.H + 1.3 + FOOT_H)
TUBE_H = {"V1": 50.0, "V2": 50.0, "V3": 50.0, "V4": 78.0, "V5": 82.0}      # above the deck, as in view_front


def X(xb):
    return G.W - xb


def asset(name):
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        req = urllib.request.Request(ASSETS[name], headers={"User-Agent": "render-script/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(path + ".part", "wb") as f:
            f.write(r.read())
        os.replace(path + ".part", path)
    return path


# ---- materials --------------------------------------------------------------
def mat(name, color=(0.8, 0.8, 0.8), metal=0.0, rough=0.5, **inputs):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in inputs.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m


def node(m, kind, links=(), **props):
    """links: {input name: socket or value}"""
    n = m.node_tree.nodes.new("ShaderNode" + kind)
    for k, v in props.items():
        setattr(n, k, v)
    for k, v in dict(links).items():
        if isinstance(v, bpy.types.NodeSocket):
            m.node_tree.links.new(v, n.inputs[k])
        else:
            n.inputs[k].default_value = v
    return n


def ramp(m, fac, stops):
    n = node(m, "ValToRGB", {"Fac": fac})
    e = n.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], (*[stops[0][1]] * 3, 1)
    e[1].position, e[1].color = stops[-1][0], (*[stops[-1][1]] * 3, 1)
    return n.outputs["Color"]


def bump(m, height, strength, dist):
    b = m.node_tree.nodes["Principled BSDF"]
    m.node_tree.links.new(node(m, "Bump", {"Height": height, "Strength": strength, "Distance": dist}).outputs[0], b.inputs["Normal"])


def noise_mat(m, scale, strength, dist, detail=4.0, rough=None):
    """fine surface texture; scale is per mm and may be anisotropic (brushed metal)"""
    tc = node(m, "TexCoord")
    mp = node(m, "Mapping", {"Vector": tc.outputs["Object"], "Scale": scale})
    n = node(m, "TexNoise", {"Vector": mp.outputs[0], "Scale": 1.0, "Detail": detail})
    bump(m, n.outputs[0], strength, dist)
    if rough:
        r = node(m, "MapRange", {"Value": n.outputs[0], "From Min": 0.3, "From Max": 0.7, "To Min": rough[0], "To Max": rough[1]})
        m.node_tree.links.new(r.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Roughness"])
    return m


def wood_mat():
    m = mat("walnut", rough=0.42, Coat_Weight=0.35, Coat_Roughness=0.22)
    b, ln = m.node_tree.nodes["Principled BSDF"], m.node_tree.links
    img = node(m, "TexImage", {"Vector": node(m, "UVMap").outputs[0]})
    img.image = bpy.data.images.load(asset("wood.jpg"))
    oiled = node(m, "Gamma", {"Color": img.outputs[0], "Gamma": 1.32})          # raw veneer scan -> oiled board
    hs = node(m, "HueSaturation", {"Color": oiled.outputs[0], "Saturation": 1.12, "Value": 0.95})
    ln.new(hs.outputs[0], b.inputs["Base Color"])
    bump(m, img.outputs[0], 0.25, 0.12)
    return m


def glass_mat():
    """clear glass that lets light straight through for shadow rays, so the inside of the tubes is lit without caustics"""
    m = mat("glass", (0.985, 0.995, 0.99), rough=0.0, Transmission_Weight=1.0, IOR=1.47)
    t = m.node_tree
    mix = node(m, "MixShader", {0: node(m, "LightPath").outputs["Is Shadow Ray"], 1: t.nodes["Principled BSDF"].outputs[0],
                                2: node(m, "BsdfTransparent").outputs[0]})
    t.links.new(mix.outputs[0], t.nodes["Material Output"].inputs["Surface"])
    return m


def flash_mat(name, z0, z1):
    """getter flash: silver mirror that fades out down the inside of the bulb between z1 and z0"""
    m = mat(name, (0.62, 0.60, 0.58), 1.0, 0.09)
    t = m.node_tree
    tc = node(m, "TexCoord")
    z = node(m, "SeparateXYZ", {0: tc.outputs["Object"]}).outputs["Z"]
    n = node(m, "TexNoise", {"Vector": tc.outputs["Object"], "Scale": 0.16, "Detail": 3.0}).outputs[0]
    wob = node(m, "Math", {0: n, 1: 7.0, 2: z}, operation="MULTIPLY_ADD").outputs[0]
    f = node(m, "MapRange", {"Value": wob, "From Min": z0 + 3.5, "From Max": z1 + 3.5}, interpolation_type="SMOOTHSTEP").outputs[0]
    mix = node(m, "MixShader", {0: f, 1: node(m, "BsdfTransparent").outputs[0], 2: t.nodes["Principled BSDF"].outputs[0]})
    t.links.new(mix.outputs[0], t.nodes["Material Output"].inputs["Surface"])
    return m


def glow_mat(name, color, strength):
    return mat(name, (0.05, 0.02, 0.01), Emission_Color=(*color, 1), Emission_Strength=strength)


# ---- geometry ----------------------------------------------------------------
def finish(bm, name, m, at=(0, 0, 0), rot=(0, 0, 0), sharp=35, flat=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location, ob.rotation_euler = at, rot
    me.materials.append(m)
    if not flat:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(sharp))
        ob.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


def inset(pts, d):
    """move every side of a counter-clockwise polygon inwards by d (mitred)"""
    out = []
    for i, p in enumerate(pts):
        a, b = Vector(pts[i - 1]), Vector(pts[(i + 1) % len(pts)])
        p = Vector(p)
        n0, n1 = [Vector((-e.y, e.x)).normalized() for e in (p - a, b - p)]
        q = p + (n0 + n1) * d / (1 + n0.dot(n1))
        out.append((q.x, q.y))
    return out


def prism(name, pts, z0, z1, r, m, segs=3, **kw):
    """polygon in local xy, extruded from z0 to z1; the z1 rim is rounded by r (r must be less than the corner radii)"""
    if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    loops = [(pts, z0)]
    for a in ([PI / 2 * i / segs for i in range(segs + 1)] if r else [0]):
        loops.append((inset(pts, r * (1 - math.cos(a))) if a else pts, z1 - r + r * math.sin(a)))
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for x, y in lp] for lp, z in loops]
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    return finish(bm, name, m, **kw)


def box(name, x0, x1, y0, y1, z0, z1, r, m, segs=3, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if r:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
    return finish(bm, name, m, **kw)


def rrect(w, h, r, n=6, cx=0.0, cy=0.0):
    return [(cx + sx * (w / 2 - r) + r * math.cos(a0 + i * PI / 2 / n), cy + sy * (h / 2 - r) + r * math.sin(a0 + i * PI / 2 / n))
            for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)) for i in range(n + 1)]


def ngon(r, n=6, a0=0.0):
    return [(r * math.cos(a0 + 2 * PI * i / n), r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


def lathe(name, prof, m, segs=96, closed=False, **kw):
    """revolve [(r, z)] about local z"""
    bm = bmesh.new()
    rings = [[bm.verts.new((0, 0, z))] if r < 1e-6 else
             [bm.verts.new((r * math.cos(2 * PI * i / segs), r * math.sin(2 * PI * i / segs), z)) for i in range(segs)] for r, z in prof]
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for i in range(segs):
            j = (i + 1) % segs
            f = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            f = list(dict.fromkeys(f))
            if len(f) > 2:
                bm.faces.new(f)
    return finish(bm, name, m, **kw)


def disc(name, r, z0, z1, m, e=0.3, **kw):
    return lathe(name, [(0, z0), (r, z0), (r, z1 - e), (r - 0.3 * e, z1 - 0.3 * e), (r - e, z1), (0, z1)], m, **kw)


def ring(name, r0, r1, z0, z1, m, e=0.3, **kw):
    return lathe(name, [(r0, z0), (r1, z0), (r1, z1 - e), (r1 - e, z1), (r0 + e, z1), (r0, z1 - e)], m, closed=True, **kw)


def wire(name, pts, r, m, at=(0, 0, 0), smooth=True, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = "3D", r, 4, True, 16
    sp = cu.splines.new("BEZIER" if smooth else "POLY")
    if smooth:
        sp.bezier_points.add(len(pts) - 1)
        for p, c in zip(sp.bezier_points, pts):
            p.co, p.handle_left_type, p.handle_right_type = c, "AUTO", "AUTO"
    else:
        sp.points.add(len(pts) - 1)
        for p, c in zip(sp.points, pts):
            p.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.location = at
    cu.materials.append(m)
    return ob


def label(txt, size, m, at, rot, align="CENTER", bend=None):
    """printed legend; bend = cylinder radius to wrap it around local z (reads from the front, -y)"""
    cu = bpy.data.curves.new("t_" + txt, "FONT")
    cu.body, cu.size, cu.align_x, cu.font = txt, size, align, FONTS[0]
    ob = bpy.data.objects.new("t_" + txt, cu)
    bpy.context.collection.objects.link(ob)
    if bend:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.0], cuts=2)
        for v in bm.verts:
            a = v.co.x / bend
            v.co = Vector((bend * math.sin(a), -bend * math.cos(a), v.co.y))
        return finish(bm, "t_" + txt, m, at=at, rot=rot, flat=True)
    cu.materials.append(m)
    ob.location, ob.rotation_euler = at, rot
    return ob


def local(at, rot, p):
    """a point given in a part's local frame -> world"""
    v = Euler(rot).to_matrix() @ Vector(p)
    return (at[0] + v.x, at[1] + v.y, at[2] + v.z)


def screw(at, rot=(0, 0, 0), r=3.0, turn=0.4, washer=0.0):
    if washer:
        disc("washer", washer, 0, 0.8, M["zinc"], at=at, rot=rot, segs=48)
        at = local(at, rot, (0, 0, 0.8))
    h = r * 0.68
    lathe("screw", [(0, 0), (r, 0), (r, h * 0.35), (r * 0.9, h * 0.75), (r * 0.6, h), (0, h)], M["zinc"], segs=40, at=at, rot=rot, sharp=60)
    c, s, w, ln = math.cos(turn), math.sin(turn), r * 0.14, r * 0.56
    for ux, uy in ((c, s), (-s, c)):
        prism("cross", [(ux * a * ln - uy * b * w, uy * a * ln + ux * b * w) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))],
              h * 0.9, h + 0.03, 0, M["black"], at=at, rot=rot)


# ---- the amp -------------------------------------------------------------------
def wood(name, x0, x1, y0, y1, z0, z1, grain, off, ob=None, r=0.5):
    """a board; UVs treat the scan (1 m square, grain along u) as a solid with slightly tilted growth rings, so faces match at edges"""
    ob = ob or box(name, x0, x1, y0, y1, z0, z1, r, M["wood"])
    me = ob.data
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        x, y, z = me.vertices[lp.vertex_index].co
        u, v = {"deck": (x, y + 0.4 * z), "fascia": (x, z + 0.4 * y), "cheek": (y, z + 0.45 * x + 0.004 * (x - x0) ** 2)}[grain]
        uv.data[lp.index].uv = (u / 1000 + off[0], v / 1000 + off[1])
    return ob


def cheek(x_in, x_out, off):
    """rounded in side view (6 mm corners) with a 6 mm round-over on the outside face"""
    zt, zb = G.DECK_T + 8, G.DECK_T + 8 - G.CHEEK_H
    pts = rrect(G.CHEEK_L, G.CHEEK_H, 7.0, 8, G.D / 2, (zt + zb) / 2)
    sx = 1 if x_out > x_in else -1
    loops = [(x_in + sx * 0.6 * (1 - math.sin(a)), 0.6 * (1 - math.cos(a))) for a in (PI / 4 * i for i in (2, 1, 0))]
    loops += [(x_out - sx * 6 * (1 - math.sin(a)), 6 * (1 - math.cos(a))) for a in (PI / 20 * i for i in range(11))]
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for y, z in (inset(pts, d) if d else pts)] for x, d in loops]
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    wood("cheek", min(x_in, x_out), 0, 0, 0, 0, 0, "cheek", off, ob=finish(bm, "cheek", M["wood"], sharp=50))


def cabinet():
    W, D, H = G.W, G.D, G.H
    box("chassis", 0, W, 0, D, -H, 0, 1.6, M["alu"], segs=4)
    box("bottom", 1, W - 1, 1, D - 1, -H - 1.3, -H, 0.3, M["alu"])
    wood("deck", 0.15, W - 0.15, 0, G.DECK_D, 0, G.DECK_T, "deck", (0.11, 0.30), r=1.2)
    wood("fascia", 0.15, W - 0.15, -G.FASCIA_T, -0.05, -H - 1.3, G.DECK_T, "fascia", (0.32, 0.72))
    cheek(0, -G.CHEEK_T, (0.05, 0.55))
    cheek(W, W + G.CHEEK_T, (0.45, 0.02))
    for x in (30, W - 30):
        for y in (30, D - 30):
            lathe("foot", [(0, 0), (8.0, 0), (7.0, -FOOT_H + 1), (6.2, -FOOT_H), (0, -FOOT_H)], M["rubber"], at=(x, y, -H - 1.3))


def bulb(R, z0, z1, neck, tip=0.0, n=14, flat=0.62):
    """bulb profile from the bottom centre to the top centre: rounded foot at z0, straight wall, elliptical dome up to z1"""
    p = [(0, z0), (neck, z0)] + [(neck + (R - neck) * math.sin(a), z0 + (R - neck) * 1.3 * (1 - math.cos(a)))
                                 for a in (PI / 2 * i / 6 for i in range(1, 7))]
    dome = R * flat
    p += [(R * math.cos(a), z1 - dome + dome * math.sin(a)) for a in (PI / 2 * i / n for i in range(n))]
    if tip:
        p = [q for q in p if q[0] > 2.6 or q[1] < z1 - dome]
        p += [(2.0, z1 + 0.3), (1.5, z1 + tip * 0.45), (0.9, z1 + tip * 0.85), (0.4, z1 + tip)]
    return p + [(0, z1 + tip)]


def envelope(R, z0, z1, neck, tip, at, wall=0.9, **kw):
    lathe("glass", bulb(R, z0, z1, neck, tip, **kw), M["glass"], at=at, sharp=80)
    # the inner wall is a second surface facing the vacuum: flipped so Cycles sees a real glass wall
    ob = lathe("glass_in", bulb(R - wall, z0 + wall, z1 - wall, neck - wall, 0, **kw), M["glass"], at=at, sharp=80)
    ob.data.flip_normals()
    return bulb(R - wall - 0.08, z0 + wall, z1 - wall - 0.08, neck - wall, 0, **kw)


def flash(prof, zcut, at, m):
    lathe("getter_flash", [p for p in prof if p[1] >= zcut], m, at=at, sharp=80)


def rod(x, y, z0, z1, r, m, at):
    disc("rod", r, z0, z1, m, e=r * 0.3, segs=16, at=(at[0] + x, at[1] + y, at[2]))


def plate_box(cx, cy, w, d, z0, z1, m, at, r, ribs=(), wing=0.0):
    """pressed sheet-metal anode: rounded box, seam wings left and right, horizontal ribs"""
    prism("anode", rrect(w, d, r, 5, cx, cy), z0, z1, 0.15, m, at=at)
    if wing:
        box("wing", cx - w / 2 - wing, cx + w / 2 + wing, cy - 0.35, cy + 0.35, z0 + 0.6, z1 - 0.6, 0.12, m, at=at)
    for z in ribs:
        prism("rib", rrect(w + 0.7, d + 0.7, r + 0.35, 5, cx, cy), z - 0.6, z + 0.6, 0.35, m, at=at)


def mica(r, z, at, notch=10):
    prism("mica", [(r * (1.0 if i % 2 else 0.93) * math.cos(PI * i / notch), r * (1.0 if i % 2 else 0.93) * math.sin(PI * i / notch))
                   for i in range(2 * notch)], z, z + 0.35, 0, M["mica"], at=at)


def noval_tube(at, h, turn):
    """12AX7 (JJ ECC83S: short grey plates, two triodes side by side)"""
    disc("socket", 9.4, -2, 0.6, M["black"], at=at)
    z0 = 2.2
    prof = envelope(11.0, z0, h - 4.0, 8.6, 4.0, at)
    c, s = math.cos(turn), math.sin(turn)

    def R(x, y):
        return c * x - s * y, s * x + c * y
    for i in range(9):
        a = PI / 2 + 2 * PI * (i + 1) / 10
        rod(5.95 * math.cos(a), 5.95 * math.sin(a), -1, 7.6, 0.5, M["nickel"], at)
        wire("lead", [(5.95 * math.cos(a), 5.95 * math.sin(a), 7.4), (4.6 * math.cos(a), 4.6 * math.sin(a), 9.2), (4.0 * math.cos(a), 4.0 * math.sin(a), 11.4)],
             0.28, M["nickel"], at)
    mica(9.7, 11.4, at)
    mica(9.7, 31.6, at)
    tw = (0, 0, turn)
    for sx in (-1, 1):
        px, py = R(sx * 4.35, 0)
        prism("anode", rrect(5.6, 7.4, 1.7, 5), 13.2, 30.2, 0.15, M["anode_grey"], at=(at[0] + px, at[1] + py, at[2]), rot=tw)
        for y in (-1, 1):
            box("wing", -0.3, 0.3, y * 3.6 - 1.1, y * 3.6 + 1.1, 13.8, 29.6, 0.1, M["anode_grey"], at=(at[0] + px, at[1] + py, at[2]), rot=tw)
        for z in (17.0, 21.7, 26.4):
            prism("rib", rrect(6.2, 8.0, 1.9, 5), z - 0.5, z + 0.5, 0.3, M["anode_grey"], at=(at[0] + px, at[1] + py, at[2]), rot=tw)
        rod(px, py, 11.8, 33.2, 0.75, M["cathode"], at)
        rod(px, py, 33.2, 33.9, 0.6, M["heat"], at)
        wire("heater", [(px - 0.5, py, 11.6), (px - 0.6, py, 9.6), (px + 0.1, py, 8.4), (px + 0.6, py, 9.6), (px + 0.5, py, 11.6)], 0.26, M["heat"], at)
        for g in (-1, 1):
            gx, gy = R(sx * 4.35, g * 1.9)
            rod(gx, gy, 11.8, 34.4, 0.32, M["copper"], at)
            gx, gy = R(sx * 4.35, g * 4.6)
            rod(gx, gy, 11.0, 32.6, 0.42, M["nickel"], at)
    wire("getter_post", [(0, 0, 31.8), (0, 0, 35.5), (0, 0.6, 37.6)], 0.3, M["nickel"], at)
    wire("getter", [(3.2 * math.cos(a), 3.2 * math.sin(a), 37.8) for a in (2 * PI * i / 12 for i in range(12))], 0.45, M["nickel"], at, cyclic=True)
    flash(prof, 33.0, at, M["flash_s"])
    label("ECC83S", 3.1, M["print"], (at[0], at[1], at[2] + 25.0), (0, 0, -0.25), bend=11.05)


def octal_socket(at):
    steel = M["nickel"]
    pts = [(18.4 * math.cos(a), 18.4 * math.sin(a)) for a in [math.asin(5 / 18.4) + (PI - 2 * math.asin(5 / 18.4)) * i / 24 for i in range(25)]]
    ear = [(-24 + 5 * math.sin(-a), 5 * math.cos(a)) for a in [PI * i / 10 for i in range(11)]]
    half = [(x, y) for x, y in pts] + ear
    prism("socket_ring", half + [(-x, -y) for x, y in pts] + [(-x, -y) for x, y in ear], 0, 1.0, 0.3, steel, at=at)
    disc("socket", 15.6, 0, 2.0, M["black"], at=at)


def octal_base(at, R=16.2):
    lathe("base", [(0, 2), (R - 0.8, 2), (R, 2.8), (R, 13.2), (R - 0.5, 14.0), (R - 0.4, 15.6), (R - 1.0, 16.4), (R - 2.2, 16.6), (R - 2.6, 13), (0, 13)],
          M["bakelite"], at=at)


def octal_tube(at, h, kind):
    octal_socket(at)
    octal_base(at)
    prof = envelope(16.5, 13.6, h, 12.0, 0, at, flat=0.60)
    for i in range(8):
        a = PI / 8 + PI / 4 * i
        wire("lead", [(5 * math.cos(a), 5 * math.sin(a), 15), (6 * math.cos(a), 6 * math.sin(a), 18.5), (8.4 * math.cos(a), 7.2 * math.sin(a), 23)],
             0.42, M["nickel"], at)
    lathe("stem", [(0, 14), (8.5, 14.2), (6.5, 16), (6.0, 18.5), (0, 19)], M["glass"], at=at, sharp=80)
    zt = h - 18.5
    mica(14.8, 22.6, at, 14)
    mica(14.8, zt, at, 14)
    if kind == "6V6GT":
        plate_box(0, 0, 19.0, 12.6, 25.2, zt - 2, M["anode_dark"], at, 4.6, ribs=(29.0, zt - 6), wing=2.8)
        for sx in (-1, 1):
            for x in (3.0,):
                box("rib_v", sx * x - 0.5, sx * x + 0.5, -6.75, 6.75, 30.5, zt - 7.5, 0.35, M["anode_dark"], at=at)
            rod(sx * 11.4, 0, 20, zt + 2, 0.6, M["nickel"], at)
            for y in (-1, 1):
                rod(sx * 4.4, y * 1.6, 22, zt + 3.0, 0.42, M["copper"], at)
            prism("grid_fin", rrect(3.6, 7.0, 0.6, 3, sx * 6.2, 0), zt + 2.6, zt + 3.1, 0, M["anode_dark"], at=at)
        prism("cathode", rrect(4.4, 1.5, 0.7, 4), 22, zt + 1.6, 0, M["cathode"], at=at)
        prism("cathode_top", rrect(3.8, 1.1, 0.5, 4), zt + 1.6, zt + 2.3, 0, M["heat"], at=at)
        for x in (-1.2, 0.2, 1.4):
            wire("heater", [(x - 0.4, 0, 22), (x - 0.4, 0, 20.4), (x, 0, 19.6), (x + 0.4, 0, 20.4), (x + 0.4, 0, 22)], 0.28, M["heat"], at)
    else:
        for sx in (-1, 1):
            plate_box(sx * 6.4, 0, 9.6, 7.0, 25.2, zt - 2.4, M["anode_grey"], at, 2.4, ribs=(30, 36.5, 43, 49.5), wing=0.7)
            for a, b in ((-1, 1),):                                               # directly heated: an inverted V of ribbon on a spring hook
                fx = sx * 6.4
                wire("filament", [(fx + a * 2.2, 0, 20.4), (fx + a * 2.0, 0, 25), (fx, 0, zt + 3.4), (fx + b * 2.0, 0, 25), (fx + b * 2.2, 0, 20.4)],
                     0.42, M["heat"], at, smooth=False)
                wire("hook", [(fx, 0, zt + 3.4), (fx, 0, zt + 5.0), (fx * 0.6, 1.6, zt + 5.4), (fx * 0.35, 2.0, zt + 0.3)], 0.25, M["nickel"], at)
            for y in (-1, 1):
                rod(sx * 12.2, 0, 20, zt + 1.5, 0.6, M["nickel"], at)
    for sx in (-1, 1):
        wire("getter_post", [(sx * 8.5, 5.5, zt), (sx * 8.5, 5.5, zt + 5), (sx * 7, 4.5, zt + 7.4)], 0.35, M["nickel"], at)
        wire("getter", [(sx * 6 + 3.4 * math.cos(a), 2.5 + 3.4 * math.sin(a), zt + 7.6) for a in (PI / 6 * i for i in range(12))], 0.5, M["nickel"], at, cyclic=True)
    flash(prof, zt + 1.0, at, M["flash_" + kind])
    txt = {"6V6GT": "6V6S", "5Y3GT": "5Y3S"}[kind]
    label(txt, 4.6, M["print"], (at[0], at[1], at[2] + zt - 7.5), (0, 0, -0.25), bend=16.56)


def tubes():
    for i, (name, t) in enumerate(G.TUBES.items()):
        at = (X(t["x"]), t["y"], 0)
        geo = G.NOVAL if t["kind"] == "noval" else G.OCTAL
        for sx in (-1, 1):
            screw((at[0] + sx * geo["mount"] / 2, at[1], 0 if t["kind"] == "noval" else 1.0), r=2.8, turn=0.5 * i + sx)
        if t["kind"] == "noval":
            noval_tube(at, TUBE_H[name], (0.10, -0.2, 0.25)[i])
        else:
            octal_tube(at, TUBE_H[name], t["type"])


def iron():
    # T1: Antek cover on its square plate, raised by two washers a corner
    d = G.PT
    at = (X(d["x"]), d["y"], 2.0)
    prism("t1_plate", rrect(d["plate"], d["plate"], 6), 0, 1.5, 0.4, M["powder"], at=at)
    R, h, c = d["cover"] / 2, d["cover_h"], 9.0
    lathe("t1_cover", [(R, 1.5)] + [(R - c + c * math.cos(a), h - c + c * math.sin(a)) for a in (PI / 2 * i / 10 for i in range(11))] + [(9.0, h), (8.2, h - 0.6), (0, h - 0.6)],
          M["powder"], segs=160, at=at)
    disc("t1_nylon", 7.6, h - 0.6, h + 1.6, M["nylon"], at=at)
    top = (at[0], at[1], at[2] + h + 1.6)
    prism("acorn_hex", ngon(5.8, 6, 0.3), 0, 4.2, 0.5, M["chrome"], at=top)
    lathe("acorn", [(4.9, 4.0)] + [(4.9 * math.cos(a), 4.2 + 4.4 * math.sin(a)) for a in (PI / 2 * i / 10 for i in range(11))], M["chrome"], at=top)
    for i, (xb, y) in enumerate(G.iron_mounts(d)):
        lathe("t1_spacer", [(0, 0), (4.5, 0), (4.5, 2), (0, 2)], M["zinc"], at=(X(xb), y, 0))
        screw((X(xb), y, 3.5), r=3.8, turn=i * 0.7, washer=4.6)

    # T2: laminations between two end bells, four feet
    d = G.OT
    at = (X(d["x"]), d["y"], 0)
    w, h, dep, stack = d["core_w"], d["height"], d["depth"], 25.4
    box("t2_core", -w / 2, w / 2, -stack / 2, stack / 2, 0.8, h, 0.4, M["lam"], at=at)
    for sy in (-1, 1):
        rot = FRONT_ROT if sy < 0 else REAR_ROT
        o = (at[0], at[1] + sy * stack / 2, 0)
        prism("t2_flange", rrect(w, h - 0.8, 3.0, 5, 0, h / 2 + 0.4), 0, 1.3, 0.5, M["bell"], at=o, rot=rot)
        prism("t2_bell", rrect(w - 15, h - 13, 7, 8, 0, h / 2 + 1.0), 1.0, dep / 2 - stack / 2, 6.5, M["bell"], segs=8, at=o, rot=rot)
        for sx in (-1, 1):
            fx = sx * d["mount"] / 2
            prism("t2_foot", rrect(10.5, dep / 2 - stack / 2, 2.5, 5, fx, sy * (stack / 2 + dep / 2) / 2), 0, 1.4, 0.3, M["bell"], at=at)
            screw((at[0] + fx, at[1] + sy * d["mount_y"] / 2, 1.4), r=3.6, turn=sx + sy * 0.3, washer=4.4)
            for z in (13.0, h - 6.0):
                if sy < 0:
                    prism("t2_bolt", ngon(3.1, 6, 0.4 * z), 1.3, 3.7, 0.4, M["zinc"], at=(o[0] + sx * (w / 2 - 5.0), o[1], z), rot=rot)
                else:
                    screw((o[0] + sx * (w / 2 - 5.0), o[1] + 1.3, z), rot, r=3.0, turn=z)

    # L1: open-frame choke in a channel strap
    d = G.CHOKE
    at = (X(d["x"]), d["y"], 0)
    w, h, dep = d["core_w"], d["height"], d["depth"]
    st = dep - 18
    box("l1_core", -w / 2 + 1.4, w / 2 - 1.4, -st / 2, st / 2, 1.0, h - 1.4, 0.4, M["lam"], at=at)
    box("l1_coil", -w / 2 + 10.5, w / 2 - 10.5, -dep / 2, dep / 2, 7.5, h - 9.0, 3.6, M["kraft"], segs=6, at=at)
    for sy in (-1, 1):                                                                 # bobbin cheeks
        for z in (6.6, h - 9.0):
            box("l1_bobbin", -w / 2 + 9.6, w / 2 - 9.6, sy * (st / 2 + dep / 2) / 2 - (dep - st) / 4 + 0.4, sy * (st / 2 + dep / 2) / 2 + (dep - st) / 4 - 0.2,
                z, z + 1.0, 0.2, M["bobbin"], at=at)
    b = st - 3
    box("l1_top", -w / 2, w / 2, -b / 2, b / 2, h - 1.4, h, 0.6, M["strap"], at=at)
    for sx in (-1, 1):
        box("l1_side", sx * w / 2 - 0.7, sx * w / 2 + 0.7, -b / 2, b / 2, 0, h - 0.3, 0.5, M["strap"], at=at)
        prism("l1_ear", rrect((d["overall"] - w) / 2 + 2, 16, 6.0, 8, sx * ((d["overall"] + w) / 4 - 1), 0), 0, 1.4, 0.35, M["strap"], at=at)
        screw((at[0] + sx * d["mount"] / 2, at[1], 1.4), r=3.6, turn=sx * 0.6, washer=4.4)
        lx = sx * 2.4
        wire("l1_lead", [(lx * 2.6, -dep / 2 + 1.5, 9.5), (lx * 2.4, -dep / 2 - 4.5, 7.5), (lx * 1.5, -G.CHOKE_LEAD - 6.5, 3.2), (lx, -G.CHOKE_LEAD - 1.0, 0.8), (lx, -G.CHOKE_LEAD + 1, -5)],
             1.05, M["lead"], at)
    lathe("grommet", [(4.5 + 1.9 * math.cos(a), 0.9 + 1.3 * math.sin(a)) for a in (2 * PI * i / 12 for i in range(12))], M["rubber"], closed=True,
          at=(at[0], at[1] - G.CHOKE_LEAD, 0))

    # C14-C17: can in its clamp
    d = G.CAN
    at = (X(d["x"]), d["y"], 0)
    R, h = d["dia"] / 2, d["height"]
    lathe("can_sleeve", [(R, 0), (R, h - 1.6), (R - 0.5, h - 0.5), (R - 1.6, h), (R - 3.4, h), (R - 3.6, h - 0.4)], M["sleeve"], at=at)
    lathe("can_top", [(R - 3.3, h - 0.5), (R - 5.5, h - 0.7), (R - 6, h - 1.6), (0, h - 1.6)], M["canalu"], at=at)
    ring("can_clamp", R, R + 0.9, 1, 13.5, M["zinc"], at=at)
    for sx in (-1, 1):
        prism("clamp_foot", rrect(11, 9, 2, 4, sx * (d["clamp"] / 2 + 0.2), 0), 0, 1.0, 0.25, M["zinc"], at=at)
        box("clamp_riser", sx * (R + 0.9) - 0.5, sx * (R + 0.9) + 0.5, -4.5, 4.5, 0.2, 10, 0.3, M["zinc"], at=at)
        screw((at[0] + sx * d["clamp"] / 2, at[1], 1.0), r=2.8, turn=sx)
    for y, s_, t_ in ((33.5, 4.4, "40/20/20/20 uF".replace("u", "\u00b5")), (27.5, 4.4, "500 VDC")):
        for rz in (0.0, PI):
            label(t_, s_, M["print"], (at[0], at[1], y), (0, 0, rz), bend=R + 0.06)


def nut(at, rot, af, h, m="chrome", turn=0.2, bore=0.0):
    prism("nut", ngon(af / 2 / math.cos(PI / 6), 6, turn), 0, h, 0.45, M[m], at=at, rot=rot)


def jack(at, rot, turn, insulated=False):
    if insulated:
        disc("jack_ins", 8.6, 0, 1.4, M["fibre"], at=at, rot=rot)
        at = local(at, rot, (0, 0, 1.4))
    ring("jack_washer", 4.6, 7.8, 0, 0.8, M["chrome"], at=at, rot=rot)
    a1 = local(at, rot, (0, 0, 0.8))
    nut(a1, rot, 12.7, 2.4, turn=turn)
    ring("jack_bush", 3.25, 4.7, 2.0, 5.2, M["chrome"], at=a1, rot=rot)
    disc("jack_dark", 3.3, 2.0, 2.5, M["void"], at=a1, rot=rot)


def toggle(at, rot, big, tilt):
    af, k = (14.3, 1.0) if big else (8.0, 0.66)
    ring("tg_washer", 5.9 * k, 8.4 * k, 0, 0.7, M["chrome"], at=at, rot=rot)
    nut(local(at, rot, (0, 0, 0.7)), rot, af, 2.3, turn=0.35)
    ring("tg_bush", 3.0 * k, 5.9 * k, 0, 7.5 * k, M["chrome"], at=at, rot=rot)
    L = 17.5 if big else 11.5
    prof = [(1.5, 0), (1.55, L * 0.25), (2.6, L * 0.8), (2.75, L * 0.9), (2.3, L * 0.98), (1.2, L), (0, L + 0.05)]
    base = local(at, rot, (0, 0, 5.0 * k))
    lathe("tg_bat", [(r * (1 if big else 0.62), z) for r, z in prof], M["zinc"], at=base, rot=(rot[0] - tilt, 0, rot[2]), sharp=60)


def knob(at, rot, angle):
    """chicken-head: round skirt with a pointer blade; angle clockwise from straight up"""
    r3 = (Euler(rot).to_matrix() @ Euler((0, 0, -angle)).to_matrix()).to_euler()
    lathe("knob_skirt", [(0, 0.4), (9.2, 0.4), (9.5, 0.9), (9.4, 4.2), (8.8, 5.2), (7.6, 5.7), (0, 5.9)], M["cream"], at=at, rot=r3)
    side = [(1.0, 16.8), (1.8, 13.5), (2.9, 9.0), (4.3, 4.5), (5.3, 0.5), (5.2, -3.0), (4.4, -6.2), (3.4, -9.0), (2.2, -10.6)]
    out = []                                                                           # smooth the half outline (Catmull-Rom)
    for i in range(len(side) - 1):
        p = [side[max(i - 1, 0)], side[i], side[i + 1], side[min(i + 2, len(side) - 1)]]
        out += [tuple(0.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * t + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t
                             + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t ** 3) for k in (0, 1)) for t in (0, 0.25, 0.5, 0.75)]
    out.append(side[-1])
    prism("knob_blade", out + [(-x, y) for x, y in reversed(out)], 1.2, 14.0, 0.9, M["cream"], segs=5, at=at, rot=r3, sharp=60)
    box("knob_mark", -0.35, 0.35, 6.5, 15.2, 13.9, 14.06, 0, M["mark"], at=at, rot=r3)


def front_panel():
    y, z = -G.FASCIA_T, -G.ZC
    setting = {"P1": 25, "P3": -30, "P4": 5, "P2": 40, "P5": -65}
    for ref, d in G.FRONT.items():
        at = (X(d["x"]), y, z)
        k = d["kind"]
        if k == "pot":
            knob(at, FRONT_ROT, math.radians(setting[ref]))
        elif k == "jack":
            jack(at, FRONT_ROT, 0.15)
        elif k in ("toggle", "mini"):
            toggle(at, FRONT_ROT, k == "toggle", 0.42 if k == "toggle" else 0.38)
        elif k == "pilot":
            lathe("bezel", [(8.0, 1.5), (8.0, 5.0), (8.6, 5.6), (9.4, 5.2), (9.9, 3.6), (10.6, 1.2), (10.8, 0), (8.0, 0)], M["chrome"], closed=True, at=at, rot=FRONT_ROT)
            disc("lamp_cup", 7.9, 0.1, 0.5, M["amber"], at=at, rot=FRONT_ROT)
            disc("lamp", 2.6, 0.5, 1.2, M["lamp"], at=at, rot=FRONT_ROT)
            jewel(at)
        if d["label"]:
            label(d["label"], 4.1, M["legend"], (at[0], y - 0.03, z - 24), FRONT_ROT)
    x2 = X(G.FRONT["SW2"]["x"])
    for t, dz in (("HI", 6.5), ("MID", -0.8), ("LO", -8.0)):
        label(t, 2.6, M["legend"], (x2 - 9, y - 0.03, z + dz - 0.2), FRONT_ROT)


def jewel(at):
    n, bm = 8, bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * PI * (i + o) / n), r * math.sin(2 * PI * (i + o) / n), h)) for i in range(n)]
             for r, h, o in ((7.9, 1.4, 0), (7.9, 3.4, 0), (6.3, 7.0, 0.5), (3.4, 9.2, 0))]
    top = bm.verts.new((0, 0, 10.0))
    bm.faces.new(rings[0])
    for i in range(n):
        j = (i + 1) % n
        a, b, c, d = rings
        bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new((b[i], b[j], c[i]))
        bm.faces.new((c[i], b[j], c[j]))
        bm.faces.new((c[i], c[j], d[j]))
        bm.faces.new((c[i], d[j], d[i]))
        bm.faces.new((d[i], d[j], top))
    finish(bm, "jewel", M["jewel"], at=at, rot=FRONT_ROT, flat=True)


def rear_panel(cord):
    y, z = G.D, -G.ZC
    ink, rot = M["ink"], REAR_ROT
    for i, (ref, d) in enumerate(G.REAR.items()):
        at = (X(d["x"]), y, z)
        k = d["kind"]
        below = 13.0
        if k == "jack":
            jack(at, rot, 0.3 * i, insulated=True)
        elif k == "slide":
            sw, sh = d["slot"]
            prism("sw_slot", rrect(sw, sh, 0.8, 3), 0, 0.05, 0, M["void"], at=at, rot=rot)
            box("sw_slider", -sw / 2 + 0.4, sw / 2 - 0.4, -3.2, 3.2, 0, 3.6, 0.4, M["black"], at=at, rot=rot)       # middle = 8 ohm
            for s_ in (-1, 1):
                screw((at[0], y, z + s_ * d["screw"] / 2), rot, r=2.8, turn=0.3 * s_)
            for t, dz in (("4 \u03a9", d["throw"]), ("8 \u03a9", 0), ("16 \u03a9", -d["throw"])):
                label(t, 3.0, ink, (at[0] + 8, y + 0.03, z + dz - 1.0), rot, align="RIGHT")
            below = 26.5
        elif k == "fuse":
            lathe("fuse", [(0, 0), (8.0, 0), (8.0, 1.6), (7.4, 2.2), (6.2, 2.4), (6.0, 9.5), (5.4, 10.2), (0, 10.2)], M["black"], at=at, rot=rot)
            box("fuse_slot", -4, 4, -0.7, 0.7, 10.1, 10.25, 0, M["void"], at=at, rot=rot)
        elif k == "iec":
            prism("iec_flange", rrect(46, 34.5, 5, 6), 0, 3.0, 0.8, M["black"], at=at, rot=rot)
            hexa = [(-12.2, -5.0), (12.2, -5.0), (12.2, 7.4), (8.4, 11.6), (-8.4, 11.6), (-12.2, 7.4)]
            prism("iec_well", hexa, 3.0, 3.06, 0, M["void"], at=at, rot=rot)
            for px, py in ((0, 6.4), (-7, 2.2), (7, 2.2)):
                box("iec_pin", px - 1.0, px + 1.0, py - 2.2, py + 2.2, 3.0, 3.4, 0.2, M["nickel"], at=at, rot=rot)
            box("iec_fuse", -11.5, 11.5, -15.2, -8.0, 3.0, 4.2, 0.5, M["black2"], at=at, rot=rot)
            for s_ in (-1, 1):
                screw((at[0] + s_ * d["screw"] / 2, y + 3.0, z), rot, r=2.8, turn=s_)
            below = 24.0
        elif k == "earth":
            screw(at, rot, r=3.6, turn=0.2, washer=4.6)
        for n, t in enumerate(d["label"].split("  ")):
            if t:
                label(t, 3.2, ink, (at[0], y + 0.03, z - below - n * 4.4 - 1.5), rot)
    if cord:
        x = X(G.REAR["IEC"]["x"])
        box("plug", x - 11, x + 11, y + 4, y + 36, z - 5.5, z + 12, 3, M["rubber"])
        wire("cord", [(x, y + 34, z + 3), (x - 4, y + 75, z - 6), (x - 30, y + 150, FLOOR + 4), (x - 160, y + 240, FLOOR + 3.6), (x - 420, y + 250, FLOOR + 3.6),
                      (x - 1500, y + 420, FLOOR + 3.6)], 3.6, M["rubber"])


# ---- studio --------------------------------------------------------------------
def light(at, target, w, h, radiance, color=(1, 1, 1)):
    li = bpy.data.lights.new("softbox", "AREA")
    li.shape, li.size, li.size_y, li.color, li.energy = "RECTANGLE", w, h, color, radiance * PI * w * h
    ob = bpy.data.objects.new("softbox", li)
    bpy.context.collection.objects.link(ob)
    ob.location = at
    ob.rotation_euler = (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


def studio(flip):
    """seamless backdrop, dim HDRI for reflections, softboxes; flip = camera looks at the rear"""
    s = -1 if flip else 1
    c = Vector((G.W / 2, G.D / 2, 0))
    r, back, n = 700.0, 1100.0, 24
    prof = [(-6000.0, 0.0)] + [(back + r * math.sin(a), r - r * math.cos(a)) for a in (PI / 2 * i / n for i in range(n + 1))] + [(back + r, 5000.0)]
    bm = bmesh.new()
    rows = [[bm.verts.new((x, c.y + s * y, FLOOR + z)) for x in (-6000, 6500)] for y, z in prof]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    finish(bm, "backdrop", M["backdrop"], sharp=60)

    def P(x, y, z):
        return (c.x + s * x, c.y + s * y, z)
    light(P(-900, -500, 950), P(0, 0, 0), 800, 800, 8.5, (1.0, 0.965, 0.92))                 # key: big, front left, high
    light(P(950, 350, 650), P(0, 0, 0), 260, 900, 7.0, (0.90, 0.95, 1.0))                   # rim strip, behind right
    light(P(0, 500, 1100), P(0, 60, 0), 1100, 350, 3.4)                                     # overhead, rakes the deck and glass
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    env = t.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(asset("studio.hdr"))
    mp, tc = t.nodes.new("ShaderNodeMapping"), t.nodes.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(200) + (PI if flip else 0))
    t.links.new(tc.outputs["Generated"], mp.inputs[0])
    t.links.new(mp.outputs[0], env.inputs[0])
    t.links.new(env.outputs[0], t.nodes["Background"].inputs[0])
    t.nodes["Background"].inputs[1].default_value = 0.45


def camera(loc, target, lens, fstop, focus):
    cd = bpy.data.cameras.new("cam")
    ob = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens, cd.clip_start, cd.clip_end = lens, 1, 30000
    cd.dof.use_dof = True
    fwd = (Vector(target) - Vector(loc)).normalized()
    cd.dof.focus_distance = (Vector(focus) - Vector(loc)).dot(fwd)
    cd.dof.aperture_fstop = fstop / 1000                                                   # Blender takes 1 unit = 1 m
    bpy.context.scene.camera = ob


SHOTS = {  # camera position, aim, focal length, f-stop, focus point, pixels
    "front": ((880, -1180, 470), (212, 95, -14), 85, 16, (250, 0, 0), (2400, 1350)),
    "hero": ((-330, -1230, 270), (212, 80, -8), 85, 14, (190, 20, 0), (2400, 1350)),
    "tubes": ((-30, -330, 235), (232, 172, 27), 80, 13, (200, 150, 35), (2400, 1500)),
    "rear": ((-420, 1420, 440), (222, 150, -12), 85, 16, (215, 254, 0), (2400, 1350)),
}
M, FONTS = {}, []


def materials(on):
    M.update(
        wood=wood_mat(), glass=glass_mat(),
        alu=noise_mat(mat("aluminium", (0.80, 0.81, 0.82), 1.0, 0.33, Anisotropic=0.4), (0.012, 3.0, 3.0), 0.10, 0.02, rough=(0.26, 0.40)),
        powder=noise_mat(mat("powder coat", (0.012, 0.012, 0.013), 0.0, 0.42), (1.4, 1.4, 1.4), 0.22, 0.12),
        lam=noise_mat(mat("laminations", (0.035, 0.036, 0.04), 0.7, 0.45), (0.02, 2.2, 0.02), 0.8, 0.25, detail=2),
        bell=noise_mat(mat("end bell", (0.56, 0.57, 0.58), 1.0, 0.36), (0.5, 0.5, 0.5), 0.05, 0.05),
        strap=noise_mat(mat("strap", (0.10, 0.105, 0.115), 0.9, 0.42), (0.6, 0.6, 0.6), 0.1, 0.05),
        kraft=noise_mat(mat("coil wrap", (0.42, 0.20, 0.055), 0.0, 0.38, Coat_Weight=0.4), (0.03, 0.03, 0.5), 0.5, 0.25),
        bobbin=mat("bobbin", (0.65, 0.58, 0.42), rough=0.6),
        zinc=mat("zinc", (0.70, 0.71, 0.73), 1.0, 0.24), chrome=mat("chrome", (0.86, 0.87, 0.88), 1.0, 0.07),
        nickel=mat("nickel", (0.62, 0.60, 0.57), 1.0, 0.28), copper=mat("copper", (0.80, 0.42, 0.24), 1.0, 0.28),
        anode_grey=noise_mat(mat("anode grey", (0.20, 0.205, 0.215), 0.6, 0.48), (0.8, 0.8, 0.8), 0.15, 0.06),
        anode_dark=noise_mat(mat("anode dark", (0.055, 0.056, 0.060), 0.4, 0.5), (0.8, 0.8, 0.8), 0.15, 0.06),
        mica=mat("mica", (0.78, 0.76, 0.70), rough=0.25, Alpha=0.75), cathode=mat("cathode", (0.75, 0.74, 0.72), rough=0.6),
        flash_s=flash_mat("flash_s", 34.0, 40.0), flash_6V6GT=flash_mat("flash_6v6", 63.0, 69.5), flash_5Y3GT=flash_mat("flash_5y3", 69.0, 75.0),
        rubber=mat("rubber", (0.018, 0.018, 0.018), rough=0.6), black=mat("black", (0.016, 0.016, 0.017), rough=0.35),
        black2=mat("black2", (0.03, 0.03, 0.032), rough=0.3), void=mat("void", (0.002, 0.002, 0.002), rough=0.9),
        bakelite=mat("bakelite", (0.010, 0.009, 0.009), rough=0.20), fibre=mat("fibre", (0.03, 0.028, 0.027), rough=0.6),
        cream=mat("cream", (0.78, 0.67, 0.45), rough=0.27, Subsurface_Weight=0.15, Subsurface_Radius=(1.5, 1.0, 0.6), Coat_Weight=0.3),
        mark=mat("mark", (0.05, 0.035, 0.02), rough=0.5), nylon=mat("nylon", (0.80, 0.78, 0.70), rough=0.4),
        sleeve=mat("sleeve", (0.018, 0.075, 0.27), rough=0.24, Coat_Weight=0.5), canalu=mat("can top", (0.80, 0.80, 0.81), 1.0, 0.3),
        lead=mat("lead", (0.02, 0.02, 0.02), rough=0.35), legend=mat("legend", (0.86, 0.76, 0.56), rough=0.5),
        ink=mat("ink", (0.015, 0.015, 0.017), rough=0.5), print=mat("print", (0.85, 0.85, 0.83), rough=0.5),
        backdrop=noise_mat(mat("backdrop", (0.105, 0.098, 0.092), rough=0.55), (0.02, 0.02, 0.02), 0.03, 1.0),
        heat=glow_mat("heat", (1.0, 0.27, 0.045), 26 * on),
        lamp=glow_mat("lamp", (1.0, 0.55, 0.18), 16 * on), amber=glow_mat("amber", (1.0, 0.30, 0.02), 0.22 * on),
        jewel=mat("jewel", (1.0, 0.42, 0.03), rough=0.03, Transmission_Weight=1.0, IOR=1.5),
    )


def check():
    """the model must have the documented envelope and nothing may sink through the floor"""
    bpy.context.view_layer.update()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for ob in bpy.data.objects:
        if ob.type == "MESH" and not ob.name.startswith(("backdrop", "plug")):
            for c in ob.bound_box:
                for i, v in enumerate(ob.matrix_world @ Vector(c)):
                    lo[i], hi[i] = min(lo[i], v), max(hi[i], v)
    assert abs(hi[0] - lo[0] - (G.W + 2 * G.CHEEK_T)) < 0.1, (lo, hi)
    assert abs(hi[2] - max(TUBE_H.values())) < 0.5 and abs(lo[2] - FLOOR) < 0.1, (lo, hi)
    assert abs(hi[1] - (G.D + 12)) < 4, (lo, hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shots", nargs="*", default=[])
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--spp", type=int, default=96)
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "docs", "img"))
    ap.add_argument("--blend")
    a = ap.parse_args()
    for shot in a.shots or SHOTS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        FONTS[:] = [bpy.data.fonts.load(FONT)]
        rear = shot == "rear"                       # seen from behind the amp is unplugged and off; otherwise it is running
        materials(0 if rear else 1)
        cabinet()
        tubes()
        iron()
        front_panel()
        rear_panel(cord=not rear)
        check()
        studio(rear)
        loc, target, lens, fstop, focus, size = SHOTS[shot]
        camera(loc, target, lens, fstop, focus)
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        cy = sc.cycles
        cy.device, cy.samples, cy.use_denoising, cy.denoiser = "CPU", a.spp, True, "OPENIMAGEDENOISE"
        cy.use_adaptive_sampling, cy.adaptive_threshold = True, 0.02
        cy.max_bounces, cy.transmission_bounces, cy.transparent_max_bounces, cy.glossy_bounces = 20, 16, 24, 6
        cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive = 6.0, False, False
        if a.threads:
            sc.render.threads_mode, sc.render.threads = "FIXED", a.threads
        sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = *size, a.scale
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.abspath(os.path.join(a.out, f"render_{shot}.png"))
        if a.blend:
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
        bpy.ops.render.render(write_still=True)
        print("wrote", sc.render.filepath, flush=True)


if __name__ == "__main__":
    main()
