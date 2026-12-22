"""Write docs/BOM.md and docs/bom.csv from parts.py + the sourcing table below.

Prices / stock were read on 2026-11-10.  AP = amplifiedparts.com (same SKUs as
Antique Electronic Supply / tubesandmore.com).  'v' = verified on the vendor
page that day, 'u' = part number from a datasheet or search snippet, price not
confirmed.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as P  # noqa: E402

AP = "https://www.amplifiedparts.com/products/"
# (section, refs, qty, description, vendor, sku, unit_price, pack_note, status, url)
ROWS = [
    ("Tubes", "V1 V2 V3", 3, "12AX7 / ECC83 (JJ ECC83S)", "AP", "JJ 12AX7/ECC83", 17.95, "", "v", AP + "12ax7-ecc83-jj-electronics-vacuum-tube"),
    ("Tubes", "V4", 1, "6V6GT (JJ 6V6S, 14 W plate)", "AP", "JJ 6V6S", 23.79, "", "v", AP + "6v6-jj-electronic-matched-vacuum-tube"),
    ("Tubes", "V5", 1, "5Y3GT rectifier (JJ 5Y3S, directly heated)", "AP", "JJ 5Y3S", 22.79, "", "v", AP + "5y3-s-jj-electronics-rectifier-vacuum-tube"),
    ("Magnetics", "T1", 0, "Antek AS-05TC250 toroid (already owned)", "Antek", "AS-05TC250", 32.00, "owned - not in total", "v", "https://www.antekinc.com/as-05tc250-50va-250vx2-transformer/"),
    ("Magnetics", "T1", 0, "Antek CA-003 cover for T1, 4.25 in dia x 2.1 in, with base plate, centre screw and nylon insulator (supplied by the builder)", "Antek", "CA-003", 0.0, "owned - not in total", "v", "https://www.antekinc.com/content/cae-xxx.pdf"),
    ("Magnetics", "T2", 0, "MPS OT10SE HC87 SE output transformer, 5k / 7k : 4/8/16, 12 VA, 60 mA (supplied by the builder)", "MPS", "OT10SE HC87", 0.0, "owned - not in total", "v", "https://www.ebay.com/itm/158155178124"),
    ("Magnetics", "L1", 1, "Hammond 158M choke 10 H 100 mA", "AP", "Hammond 158M", 29.79, "", "v", AP + "filter-choke-hammond-open-bracket"),
    ("Chassis", "-", 1, "Hammond 1444-32 aluminium chassis 17 x 10 x 3 in", "DigiKey", "HM273-ND (1444-32)", 53.80, "", "u", "https://www.digikey.com/en/products/detail/hammond-manufacturing/1444-32/248002"),
    ("Chassis", "-", 1, "Hammond 1434-30 bottom plate 17 x 10 in", "DigiKey / Mouser", "1434-30", 15.00, "price estimated", "u", "https://www.hammfg.com/electronics/small-case/chassis/1444"),
    ("Chassis", "-", 1, "Rubber feet 5/8 x 1/2 in, set of 4", "AP", "P-H2082S", 6.95, "pack of 4", "v", AP + "foot-rubber-58-x-12-steel-washer-insert"),
    ("Sockets", "V1-V3", 3, "Belton 9-pin micalex socket, bottom mount", "AP", "P-ST9-601", 2.95, "", "v", AP + "socket-belton-9-pin-miniature-micalex-chassis-mount"),
    ("Sockets", "V4 V5", 2, "Belton octal micalex socket", "AP", "P-ST8-209MIP", 3.59, "", "v", AP + "socket-belton-8-pin-octal-micalex-chassis-mount"),
    ("Controls", "P1 P5", 2, "CTS 450 pot 1M audio, 3/8 in bushing, solid shaft", "AP", "R-VC1MA-M", 5.25, "", "v", AP + "potentiometer-cts-audio-solid-shaft"),
    ("Controls", "P2 P3", 2, "CTS 450 pot 250k audio", "AP", "R-VC250KA-M", 5.25, "", "v", AP + "potentiometer-cts-audio-solid-shaft"),
    ("Controls", "P4", 1, "CTS 450 pot 25k linear", "AP", "R-VC25KL-M", 5.25, "", "v", AP + "potentiometer-cts-linear-solid-shaft"),
    ("Controls", "SW1", 0, "DPST toggle, mains-rated: at least 3 A at 125 VAC (supplied by the builder)", "any", "-", 0.0, "owned - not in total", "u", ""),
    ("Controls", "SW2", 1, "Carling 2M1-DP6 mini toggle DPDT ON-ON-ON", "AP", "P-H542", 5.69, "", "v", AP + "mini-toggle-switch-carling-dpdt-solder-lug-0"),
    ("Controls", "SW3", 1, "Switchcraft 11D1049X slide switch DP3T on-on-on, 3 A 125 VAC (impedance 4/8/16 ohm)", "AP", "Switchcraft 11D1049X", 15.00, "price estimated", "u", AP + "slide-switch-switchcraft-dptt-3-position"),
    ("Controls", "PL1", 1, "Fender-style pilot lamp holder", "AP", "P-L124-P", 7.89, "", "v", AP + "dial-lamp-fender-style-premium-pilot-assembly"),
    ("Controls", "PL1", 1, "Jewel, amber", "AP", "P-L117", 3.39, "", "v", AP + "jewel-fender-style-lamps-bulbs"),
    ("Controls", "PL1", 1, "#47 lamp 6.3 V 0.15 A", "AP", "P-47", 4.85, "pack of 10", "v", AP + "dial-lamp-47-t-3-14-63v-015a-bayonet-base"),
    ("Controls", "-", 5, "Chicken-head knob, set screw, 1/4 in shaft", "AP", "P-K300", 1.35, "", "v", AP + "knob-chicken-head-set-screw-brass-inset"),
    ("Jacks", "J1", 1, "Switchcraft L12A (long bushing, shunt)", "AP", "W-SC-L12A", 3.45, "", "v", AP + "jack-switchcraft-12a-mono-open-frame-shunt-tip"),
    ("Jacks", "J3", 1, "Switchcraft 12A (shunt)", "AP", "W-SC-12A", 3.29, "", "v", AP + "jack-switchcraft-12a-mono-open-frame-shunt-tip"),
    ("Jacks", "J2 J4 J5", 3, "Switchcraft 11 mono jack", "AP", "W-SC-11", 2.59, "", "v", AP + "jack-switchcraft-11-mono-open-frame-open-circuit"),
    ("Jacks", "J2-J5", 4, "Switchcraft S1029 insulating shoulder washer", "AP", "W-SC-S1029", 0.89, "", "v", AP + "washer-switchcraft-s1029-shoulder-insulating-panels"),
    ("Jacks", "J2-J5", 4, "Switchcraft S1028 flat insulating washer", "AP", "W-SC-S1028", 0.89, "price assumed = S1029", "u", AP + "washer-switchcraft-s1029-shoulder-insulating-panels"),
    ("Mains", "J7", 1, "Schurter 6200.2300 IEC C14 inlet with 5x20 fuse drawer", "Mouser", "693-6200.2300", 4.38, "", "u", "https://www.schurter.com/en/datasheet/typ_6200.pdf"),
    ("Mains", "F1", 1, "Fuse 1 A slow 5x20 250 V", "AP", "F-ZGMD-S1", 6.75, "pack of 5", "v", AP + "fuse-slow-blow-250v-miniature-gmd-type-5mm-x-20mm"),
    ("Mains", "F2", 2, "Fuse 250 mA slow 5x20 250 V (Littelfuse 218 series)", "DigiKey / Mouser", "0218.250MXP", 1.00, "price approx.", "u", "https://www.digikey.com/en/products/detail/littelfuse-inc/0218-250MXP/777586"),
    ("Mains", "F2", 1, "Panel fuse holder 5x20 (Schurter FEF)", "DigiKey / Mouser", "0031.1081", 4.00, "price approx.", "u", "https://www.schurter.com/en/datasheet/typ_FEF.pdf"),
    ("Mains", "-", 1, "IEC power cord, 18 AWG, 8 ft", "AP", "S-W123", 7.75, "", "v", AP + "cord-power-18-awg-3-conductor-detachable-black-iec"),
    ("Capacitors", "C12", 1, "22 uF 500 V axial (F&T), 17.8 x 37.8 mm", "AP", "C-ET22-500-FT", 4.65, "", "v", AP + "capacitor-ft-500v-type-axial-lead"),
    ("Capacitors", "C13", 1, "47 uF 500 V axial (F&T), 20.8 x 35.8 mm", "AP", "C-ET47-500-FT", 8.45, "", "v", AP + "capacitor-ft-500v-type-axial-lead"),
    ("Capacitors", "C14-C17", 1, "JJ can 40/20/20/20 uF 500 V, 40 mm dia", "AP", "C-EC40-20X3-500", 20.45, "", "v", AP + "capacitor-jj-electronics-500v-40202020-f-electrolytic"),
    ("Capacitors", "C14-C17", 1, "Can clamp 1.5 in", "AP", "S-H128", 3.95, "", "v", AP + "capacitor-clamp-15-diameter-vertical-mounting"),
    ("Capacitors", "C1", 1, "22 uF 50 V axial", "AP", "C-ET22-50", 0.59, "", "v", AP + "capacitor-50v-axial-lead-electrolytic"),
    ("Capacitors", "C3", 1, "1 uF 50 V axial", "AP", "C-ET1-50", 0.45, "", "v", AP + "capacitor-50v-axial-lead-electrolytic"),
    ("Capacitors", "C11", 1, "47 uF 63 V axial (Vishay BC 021)", "AP", "C-BC-47-63", 3.95, "", "v", AP + "capacitor-vishay-bc-electrolytic-021-asm-series-axial-lead"),
    ("Capacitors", "C18", 1, "22 uF 160 V axial", "AP", "C-ET22-160", 0.95, "", "v", AP + "capacitor-160v-axial-lead-electrolytic"),
    ("Capacitors", "C2", 1, "4.7 nF 630 V film", "AP", "C-TD0047-630", 0.65, "", "v", AP + "capacitor-630v-metal-film-tubular"),
    ("Capacitors", "C4 C9 C22", 3, "10 nF 630 V film", "AP", "C-TD01-630", 0.69, "", "v", AP + "capacitor-630v-metal-film-tubular"),
    ("Capacitors", "C20", 1, "15 nF 630 V film", "AP", "C-TD015-630", 0.69, "", "v", AP + "capacitor-630v-metal-film-tubular"),
    ("Capacitors", "C6 C10", 2, "22 nF 630 V film", "AP", "C-TD022-630", 0.69, "", "v", AP + "capacitor-630v-metal-film-tubular"),
    ("Capacitors", "C21", 1, "33 nF 630 V film", "AP", "C-TD033-630", 0.69, "", "v", AP + "capacitor-630v-metal-film-tubular"),
    ("Capacitors", "C5 C8", 2, "100 nF 630 V film", "AP", "C-TD1-630", 0.85, "", "v", AP + "capacitor-630v-metal-film-tubular"),
    ("Capacitors", "C7", 1, "250 pF 500 V silver mica", "AP", "C-SM250", 0.95, "", "v", AP + "capacitor-500v-silver-mica-5"),
    ("Capacitors", "C19", 1, "47 pF 500 V silver mica", "AP", "C-SM47", 0.75, "", "v", AP + "capacitor-500v-silver-mica-5"),
]
PR01 = AP + "resistor-pr01-vishay-bc-1-watt-power-metal-film"
PR02 = AP + "resistor-pr02-vishay-bc-2-watt-power-metal-film"
CODE = {"100R": "100", "820R": "820", "1k": "1K", "1.5k": "1D5K", "1.8k": "1D8K", "2.7k": "2D7K", "4.7k": "4D7K", "5.6k": "5D6K", "10k": "10K", "22k": "22K",
        "33k": "33K", "47k": "47K", "100k": "100K", "220k": "220K", "470k": "470K", "1M": "1M", "2.2k": "2D2K", "470R": "470"}


OWNED = {"91k", "120k", "3M"}   # values taken from the builder's stock in place of 100k / 10M


def resistor_rows():
    groups = {}
    for ref, (v, ohms, w, rating, fn, loc) in P.R.items():
        groups.setdefault((v, max(w, 1)), []).append(ref)
    rows = []
    for (v, w), refs in sorted(groups.items(), key=lambda kv: P.R[kv[1][0]][1]):
        n = len(refs)
        if v in OWNED:
            rows.append(("Resistors", " ".join(refs), 0, f"{v} 1 W metal film - {n} used (already owned)", "-", "-", 0.0, "owned - not in total", "v", ""))
        elif w == 3:
            rows.append(("Resistors", " ".join(refs), n, f"{v} 3 W Vishay PR03", "AP", "R-PR03-270", 3.15, "", "v", AP + "resistor-pr03-vishay-bc-3-watt-power-metal-film"))
        elif w == 2:
            rows.append(("Resistors", " ".join(refs), n, f"{v} 2 W Vishay PR02 (500 V)", "AP", f"R-PR02-{CODE[v]}", 2.50, "", "v", PR02))
        else:
            packs = -(-n // 5)
            rows.append(("Resistors", " ".join(refs), packs, f"{v} 1 W Vishay PR01 metal film - {n} used (pack of 5)", "AP", f"R-PR01-{CODE[v]}", 2.05, "pack of 5", "v", PR01))
    return rows


HW = [
    ("Boards", "-", 1, "3 mm (1/8 in) G-10 / FR-4 sheet, at least 300 x 160 mm (AP blank black G-10 11-7/8 x 7-1/16 in)", "AP", "blank G-10 3 mm", 12.00, "SKU / price not captured", "u", AP + "turrets-0172-long-brass-premium-package-10"),
    ("Boards", "-", 8, "Swage turrets for 3 mm board, pack of 10 (76 used)", "AP", "S-HTUR-SG-3S", 2.29, "pack of 10", "v", AP + "turrets-double-plated-brass-swage-mount-fits-3mm-boards"),
    ("Boards", "-", 1, "Turret staking punch + anvil set", "AP", "S-T-STAKE-SET", 13.95, "", "v", AP + "staking-tool-eyelets-and-turrets"),
    ("Boards", "-", 3, "6-32 x 1/2 in aluminium stand-offs F-F, pack of 4 (10 used)", "AP", "S-H172", 2.55, "pack of 4", "v", AP + "standoffs-6-32-female-aluminum"),
    ("Hardware", "-", 4, "6-32 x 1/4 in pan-head screws, pack of 5 (20 used: stand-offs both ends)", "AP", "S-HS632-14", 0.85, "pack of 5", "v", AP + "screw-6-32-phillips-pan-head-machine-zinc"),
    ("Hardware", "-", 1, "4-40 x 3/8 in screws, pack of 5 (SW3, 2 used)", "AP", "S-HS440-38", 0.85, "pack of 5", "v", AP + "screw-4-40-phillips-pan-head-machine-zinc"),
    ("Hardware", "-", 2, "8-32 x 1/2 in pan-head screws, pack of 5 (cheeks, 6 used; no longer than 1/2 in)", "AP", "-", 1.45, "price approx.", "u", AP + "screw-8-32-phillips-pan-head-machine-zinc"),
    ("Hardware", "-", 0, "From metric kit: 12x M3 x 10 + nuts (sockets, can clamp); 11x M4 x 10 + nuts and 8 extra M4 washers (4 T1 cover plate, 4 T2, 2 L1, 1 earth); M4 toothed lock washer on the earth bolt", "-", "-", 0.0, "owned - not in total", "v", ""),
    ("Hardware", "-", 1, "M3 x 8 screws + nuts for IEC inlet", "AP", "S-HS-M3-8 / S-HHN-M3", 1.65, "packs of 5", "v", AP + "screw-m3-phillips-pan-head-machine"),
    ("Hardware", "-", 1, "#8 locking solder lugs, pack of 10 (earth + grounds)", "AP", "S-H113", 1.95, "pack of 10", "v", AP + "solder-lug-6-or-8-hole-locking"),
    ("Hardware", "-", 1, "Rubber grommets 3/8 in ID for 1/2 in hole, pack of 5", "AP", "P-GROM-38", 2.85, "pack of 5", "v", AP + "grommet-rubber-chassis-holes"),
    ("Wire", "-", 1, "22 AWG 600 V PVC hook-up wire, 9 colours x 10 ft", "AP", "S-W22V9C", 14.95, "", "v", AP + "wire-22-awg-stranded-core-pvc-600v-variety-pack"),
    ("Wire", "-", 1, "18 AWG 600 V stranded hook-up wire, about 2 m each of black, white and green (mains, safety earth, can ground, speaker)", "any", "UL1015 18 AWG", 10.00, "price approx.", "u", ""),
    ("Wire", "-", 4, "20 AWG tinned bus wire, per ft (ground bus, links)", "AP", "S-W3817", 0.65, "per ft", "v", AP + "wire-bus-20-awg-solid-tinned-copper"),
    ("Wire", "-", 1, "Single-conductor shielded cable, 2 m (RG-174 or similar) for the 6 shielded runs", "any", "RG-174/U", 6.00, "price approx.", "u", ""),
    ("Hardware", "-", 1, "Slit nylon grommet edging for 1-1.5 mm panel, about 0.2 m (the two T1 lead holes)", "any", "-", 4.00, "price approx.", "u", ""),
    ("Wire", "-", 1, "Heat-shrink assortment, cable ties", "any", "-", 5.00, "price approx.", "u", ""),
    ("Wood", "fascia", 1, "1/8 x 4 x 24 in thin board (walnut shown; padauk / bubinga also listed)", "Ocooch Hardwoods", "184wal", 5.53, "", "v", "https://ocoochhardwoods.com/detail/?i=184wal"),
    ("Wood", "deck", 1, "1/4 x 6 x 24 in board (6 in width needed for the 114 mm deck)", "Ocooch Hardwoods", "1/4 x 6 x 24", 8.00, "6 in width price approx.", "u", "https://ocoochhardwoods.com/scroll-saw-lumber/"),
    ("Wood", "cheeks", 1, "3/4 x 4 x 24 in board (two 270 x 96 mm cheeks)", "Ocooch Hardwoods", "344wal", 9.75, "", "v", "https://ocoochhardwoods.com/detail/?i=344wal"),
    ("Wood", "cheeks", 1, "E-Z LOK 400-008 brass threaded inserts 8-32, pack of 25 (6 used)", "Woodcraft", "400-008", 12.99, "pack of 25", "u", "https://www.woodcraft.com/products/e-z-lok-e-z-knife-8-32-brass-threaded-insert-25-piece"),
]


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
    rows = ROWS + resistor_rows() + HW
    total = sum(r[2] * r[6] for r in rows)
    unv = sum(r[2] * r[6] for r in rows if r[8] == "u")
    with open(os.path.join(out, "bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Section", "Refs", "Qty to buy", "Description", "Vendor", "SKU / MPN", "Unit USD", "Note", "Price verified", "URL"])
        for r in rows:
            w.writerow([r[0], r[1], r[2], r[3], r[4], r[5], f"{r[6]:.2f}", r[7], "yes" if r[8] == "v" else "no", r[9]])
    md = ["# Bill of materials", "",
          "Prices and stock read on 2026-11-10. **AP** = [amplifiedparts.com](https://www.amplifiedparts.com) (same SKUs as Antique Electronic Supply). "
          "Lines marked *no* under *Verified* carry a manufacturer part number taken from a datasheet or search snippet; "
          "their prices are estimates and are included in the total.", "",
          f"**Estimated total: ${total:,.0f}** (of which ${unv:,.0f} is from unverified prices), excluding the power and output transformers you already own, "
          "shipping, tax, solder and finish.", ""]
    sec = None
    for r in rows:
        if r[0] != sec:
            sec = r[0]
            md += ["", f"## {sec}", "", "| Refs | Buy | Description | Vendor | SKU / MPN | Unit $ | Note | Verified |", "|---|---|---|---|---|---|---|---|"]
        sku = f"[{r[5]}]({r[9]})" if r[9] else r[5]
        md.append(f"| {r[1]} | {r[2]} | {r[3]} | {r[4]} | {sku} | {r[6]:.2f} | {r[7]} | {'yes' if r[8] == 'v' else 'no'} |")
    md += ["", "## Every electrical part by reference", "", "| Ref | Value | Rating / type | Function | Where it mounts |", "|---|---|---|---|---|"]
    for ref, (v, ohms, w, rating, fn, loc) in P.R.items():
        md.append(f"| {ref} | {v} | {rating or (str(w) + ' W')} | {fn} | {loc} |")
    for ref, (v, volt, typ, fn, loc) in P.C.items():
        md.append(f"| {ref} | {v} | {volt} {typ} | {fn} | {loc} |")
    for ref, (v, fn, loc) in P.OTHER.items():
        md.append(f"| {ref} | {v} | | {fn} | {loc} |")
    md += ["", "## Substitutions and sourcing notes", "",
           "- **C20 / C21** were designed as 12 nF / 27 nF; neither exists as a 630 V axial part at the vendor, so the stocked values 15 nF / 33 nF are used "
           "(simulated scoop positions 375 / 565 / 895 Hz).",
           "- **SW3** is the Switchcraft 11D1049X DP3T slide switch (Mustang type; data sheet in docs/w-sc-w11.pdf: 3 A 125 VAC, 0.234 x 0.768 in slot, "
           "#4-40 threaded flange holes 1.406 in apart, two rows of four lugs). Each row's slider bridges lugs 1-2, 2-3 or 3-4; wired as 4 ohm A1-A2, "
           "8 ohm B2-B3, 16 ohm B3-B4 with A2 linked to B3 (lug 1 = top of the panel). The AP page could not be read automatically, so the price is an estimate - "
           "confirm the bridging with a continuity meter before soldering.",
           "- **R5 120k, R13 120k, R20 91k, R35 / R36 3M** replace the original 100k / 100k / 100k / 10M so the build uses resistors already in stock "
           "(all 1 W metal film). R5 can be 91k-120k; R35 / R36 anything from 1M to 10M (2x 3M in series for 6M). See DESIGN.md for the simulated effect. "
           "Keep 100k on the five plate loads (R3, R6, R11, R18, R22).",
           "- **R27** 270 ohm is not offered in 5 W cement; the 3 W PR03 part dissipates 0.5 W here.",
           "- **F2** 250 mA slow and its panel holder are not stocked at AP - order the Littelfuse / Schurter parts from DigiKey or Mouser together with the chassis and IEC inlet.",
           "- **Film caps**: the AP C-TD '630 V metal film tubular' series is listed as tubular; if you prefer a known axial series, Mallory 150 (C-MD...-630) has every value except 15 nF "
           "(use Orange Drop 715P 0.015).",
           "- **Tubes**: any 12AX7 / 6V6GT / 5Y3GT works. The Sovtek 5Y3GT is an indirectly heated type and is reported to give a higher B+ than a true 5Y3 - "
           "re-check the 6V6 dissipation if you use it (see BUILD.md).",
           "- **Turrets**: the drill size on the board templates (2.6 mm, #37) is for S-HTUR-SG-3S (0.102 in shank). If you buy different turrets, drill to suit them.",
           "- **Wood**: the listed walnut is plain black walnut. Bubinga and padauk are listed at the same supplier in the same sizes; figured or exotic stock "
           "(cocobolo, zebrawood) was not found in thin sizes and would need to be resawn.", ""]
    open(os.path.join(out, "BOM.md"), "w").write("\n".join(md))
    print(f"BOM lines: {len(rows)}  total ${total:.2f}  unverified ${unv:.2f}")


if __name__ == "__main__":
    main()
