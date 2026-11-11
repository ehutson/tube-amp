"""Regenerate every drawing: SVG -> full-size PDF, US-Letter tiled PDF and PNG previews.

    python3 scripts/build_all.py            # drawings only
    python3 scripts/build_all.py --kicad    # also regenerate + export the KiCad schematic (needs kicad-cli)

Requires rsvg-convert (brew install librsvg).
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_layout  # noqa: E402
import build_mech  # noqa: E402

DRAW = os.path.join(HERE, "..", "drawings")
IMG = os.path.join(HERE, "..", "docs", "img")
PAGE_W, PAGE_H = 215.9, 279.4         # US Letter
WIN_W, WIN_H = 190.0, 250.0           # printable window per tile
STEP_W, STEP_H = 180.0, 240.0         # 10 mm overlap
TILED = ["chassis_top_template", "chassis_front_template", "chassis_rear_template", "chassis_end_template",
         "board_main_drill", "board_power_drill", "board_main_layout", "board_power_layout", "wood_parts"]
PREVIEW = {"wiring_layout": 3000, "board_main_layout": 2600, "board_power_layout": 1400, "view_top": 2000, "view_front": 2000,
           "chassis_top_template": 2400, "chassis_front_template": 2200, "chassis_rear_template": 2200, "board_main_drill": 2400,
           "board_power_drill": 1400, "wood_parts": 2000, "chassis_end_template": 1600}


def run(*cmd):
    subprocess.run(cmd, check=True)


def tile(svg_path, pdf_path):
    txt = open(svg_path).read()
    m = re.search(r'<svg[^>]*viewBox="([\d.\- ]+)"[^>]*>', txt)
    vx, vy, vw, vh = [float(v) for v in m.group(1).split()]
    inner = txt[m.end():txt.rindex("</svg>")]
    nx = max(1, int(-(-(vw - (WIN_W - STEP_W)) // STEP_W)))
    ny = max(1, int(-(-(vh - (WIN_H - STEP_H)) // STEP_H)))
    tmp = tempfile.mkdtemp()
    files = []
    name = os.path.basename(svg_path)[:-4]
    ox, oy = (PAGE_W - WIN_W) / 2, (PAGE_H - WIN_H) / 2 + 2
    for j in range(ny):
        for i in range(nx):
            tx, ty = vx + i * STEP_W, vy + j * STEP_H
            marks = ""
            for (x, y) in ((ox, oy), (ox + WIN_W, oy), (ox, oy + WIN_H), (ox + WIN_W, oy + WIN_H)):
                marks += (f'<line x1="{x-4}" y1="{y}" x2="{x+4}" y2="{y}" stroke="#000" stroke-width="0.15"/>'
                          f'<line x1="{x}" y1="{y-4}" x2="{x}" y2="{y+4}" stroke="#000" stroke-width="0.15"/>')
            page = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE_W}mm" height="{PAGE_H}mm" viewBox="0 0 {PAGE_W} {PAGE_H}" '
                    f'font-family="Helvetica, Arial, sans-serif"><rect width="{PAGE_W}" height="{PAGE_H}" fill="#fff"/>'
                    f'<svg x="{ox}" y="{oy}" width="{WIN_W}" height="{WIN_H}" viewBox="{tx} {ty} {WIN_W} {WIN_H}">{inner}</svg>'
                    f'<rect x="{ox}" y="{oy}" width="{WIN_W}" height="{WIN_H}" fill="none" stroke="#888" stroke-width="0.15" stroke-dasharray="2 1"/>'
                    f'{marks}<text x="{ox}" y="{oy - 5}" font-size="3">{name} - tile row {j+1}/{ny}, column {i+1}/{nx} - print at 100 %, '
                    f'overlap neighbouring tiles by 10 mm (align the dashed frames)</text>'
                    f'<line x1="{ox}" y1="{oy + WIN_H + 6}" x2="{ox + 100}" y2="{oy + WIN_H + 6}" stroke="#000" stroke-width="0.3"/>'
                    f'<text x="{ox + 103}" y="{oy + WIN_H + 7}" font-size="2.6">= 100 mm</text></svg>')
            f = os.path.join(tmp, f"{j:02d}_{i:02d}.svg")
            open(f, "w").write(page)
            files.append(f)
    run("rsvg-convert", "-f", "pdf", "-o", pdf_path, *files)
    shutil.rmtree(tmp)
    return nx * ny


def main():
    build_layout.wiring_view(os.path.join(DRAW, "wiring_layout.svg"))
    import amp_geom as G
    build_layout.board_drawing(os.path.join(DRAW, "board_main_layout.svg"), G.MAIN, G.MAIN_L, G.MAIN_MOUNTS, "MAIN BOARD")
    build_layout.board_drawing(os.path.join(DRAW, "board_power_layout.svg"), G.POWER, G.POWER_L, G.POWER_MOUNTS, "POWER BOARD")
    build_mech.build()
    if "--kicad" in sys.argv:
        import build_schematic
        run(sys.executable, os.path.join(HERE, "build_schematic.py"))
        kc = shutil.which("kicad-cli") or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
        if not os.path.exists(kc):
            kc = "/Volumes/KiCad/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
        kdir = os.path.join(HERE, "..", "kicad")
        sch = os.path.join(kdir, "amp.kicad_sch")
        run(kc, "sch", "export", "pdf", sch, "-o", os.path.join(DRAW, "schematic.pdf"))
        tmp = tempfile.mkdtemp()
        run(kc, "sch", "export", "svg", sch, "-o", tmp)
        shutil.copy(os.path.join(tmp, "amp.svg"), os.path.join(DRAW, "schematic.svg"))
        run(kc, "sch", "export", "netlist", sch, "-o", os.path.join(kdir, "amp.net"))
        npath = os.path.join(kdir, "amp.net")       # keep the local checkout path out of the exported netlist
        txt = open(npath).read().replace(os.path.abspath(kdir) + os.sep, "")
        open(npath, "w").write(txt)
    os.makedirs(IMG, exist_ok=True)
    for svg in sorted(glob.glob(os.path.join(DRAW, "*.svg"))):
        name = os.path.basename(svg)[:-4]
        if name != "schematic":
            run("rsvg-convert", "-f", "pdf", "-o", os.path.join(DRAW, name + ".pdf"), svg)
        if name in TILED:
            n = tile(svg, os.path.join(DRAW, name + "_letter_tiles.pdf"))
            print(f"{name}: {n} letter tiles")
        if name in PREVIEW:
            run("rsvg-convert", "-w", str(PREVIEW[name]), "-b", "white", "-o", os.path.join(IMG, name + ".png"), svg)
    if os.path.exists(os.path.join(DRAW, "schematic.svg")):
        run("rsvg-convert", "-w", "3400", "-b", "white", "-o", os.path.join(IMG, "schematic.png"), os.path.join(DRAW, "schematic.svg"))


if __name__ == "__main__":
    main()
