# 5 W single-ended 6V6 guitar amp head

A hand-wired, turret-board practice head for a 2×12 cabinet: three 12AX7s, one 6V6GT, a 5Y3GT rectifier, a tube-buffered
effects loop, and a wood-wrapped chassis with the tubes on show. Designed around an Antek AS-05TC250 power
transformer and an MPS OT10SE (HC87) output transformer.

![front view](docs/img/view_front.png)

| | |
|---|---|
| Output (simulated, 120 V mains, 8 Ω) | 2.8 W at 5 % THD, 3.9 W at 10 %, 5.2 W flat-out |
| Tubes | 3 × 12AX7, 6V6GT (cathode bias, 9.75 W plate), 5Y3GT |
| Controls | Gain, Bass, Middle, mid-scoop Shift (375 / 565 / 895 Hz), Treble, Master |
| Effects loop | After the tone stack, ahead of the master. Send about 1 V peak maximum from a 1.5 kΩ cathode-follower source; 1 MΩ return, clean to 2 V peak |
| Speaker outputs | 4 / 8 / 16 Ω slide switch feeding two paralleled jacks (for one or two cabinets) |
| B+ | 263 V at the reservoir, 254 V after the 10 H choke |
| Chassis | Hammond 1444-32 (17 × 10 × 3 in); finished head about 470 × 270 × 180 mm including tubes and feet |
| Parts cost | about $585 excluding the power and output transformers and the power switch (see `docs/BOM.md`) |

## Where things are

| Path | Contents |
|---|---|
| `docs/DESIGN.md` | Why every part has the value it has: transformer budget, power-supply maths, load lines, gain structure, tone stack |
| `docs/BUILD.md` | Metalwork, woodwork, board assembly, wire list, first power-up procedure and voltage chart |
| `docs/BOM.md`, `docs/bom.csv` | Sourced bill of materials with part numbers, prices and links |
| `drawings/` | Schematic, wiring layout, board layouts, 1:1 drilling and cutting templates (SVG, PDF, US-Letter tiled PDF) |
| `kicad/` | KiCad schematic (`amp.kicad_sch`), symbol library and netlist. Opens in KiCad 9 or 10 |
| `sim/` | ngspice deck (`amp.cir`), tube models (`tubes.lib`), and the scripts that produced every plot |
| `scripts/` | Generators for all drawings, the schematic and the BOM. `amp_geom.py` and `parts.py` are the single source of truth |

## Regenerating

```
brew install librsvg ngspice            # macOS;  Debian/Ubuntu: apt install librsvg2-bin ngspice
python3 scripts/build_all.py            # drawings, PDFs, previews
python3 scripts/build_all.py --kicad    # also the KiCad schematic and its exports (needs kicad-cli)
python3 scripts/build_bom.py            # docs/BOM.md and docs/bom.csv
python3 sim/make_plots.py               # analysis plots (needs numpy + matplotlib)
cd sim && ngspice -b amp.cir            # run the SPICE deck directly
python3 scripts/check_netlist.py        # schematic netlist == simulated circuit?
```

`--kicad` reads KiCad's stock symbol libraries: set `KICAD_SYMBOLS` to their directory if it is not in a standard place
(for the Linux AppImage, extract it and point at `share/kicad/symbols/`).

Change a position in `scripts/amp_geom.py` or a value in `scripts/parts.py` (and `sim/simlib.py`) and every drawing follows.

## Status

Designed and simulated, **not yet built**. The schematic passes KiCad ERC and its netlist matches the simulated circuit (`scripts/check_netlist.py`);
the board layouts were checked against the same netlist. A handful of mechanical dimensions and prices could not be
verified from manufacturer data and are listed in `docs/BUILD.md` §2 and `docs/BOM.md`. Read the safety section of the build
guide before starting: this amplifier contains lethal voltages.
