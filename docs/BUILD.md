# Build guide

## 0. Safety

This amplifier contains up to **380 V DC** and mains voltage. The filter capacitors stay charged after the plug is pulled.

- Unplug, wait five minutes, then measure B+0 (C12 positive) to chassis before touching anything. It must read under 10 V.
  R33/R34 bleed the supply, but never rely on a bleeder you have not measured.
- Work with one hand when the amp is live. Clip the meter's black lead to the chassis first.
- Never run the amp without a speaker (or an 8 Ω 10 W dummy load) connected, and never turn the impedance selector while playing:
  it breaks the circuit between positions. R41 is only a backstop for the moment when that happens by accident.
- Sleeve every mains and high-voltage tag with heat-shrink once it is soldered: the IEC inlet tabs, all four SW1 terminals and both
  F2 holder tags. They sit where a hand or a probe goes first.
- The tubes are exposed and run hot enough to burn (the 6V6 and 5Y3 exceed 150 °C). Keep the head where children, pets and
  curtains cannot reach it.
- If you have not built a mains-powered project before, have someone who has check the mains and earth wiring before first
  power-up.

## 1. Drawings

Everything is in `drawings/` as SVG (source), PDF (true size on one large page) and, for templates,
`*_letter_tiles.pdf` (US Letter pages with 10 mm overlap). Print at 100 % and check the 100 mm scale bar on every sheet.

| File | What it is |
|---|---|
| `schematic.pdf` | Schematic (KiCad source in `kicad/`) |
| `wiring_layout.pdf` | Underside wiring view: boards, sockets, pots, jacks, every wire |
| `board_main_layout.pdf`, `board_power_layout.pdf` | Board component placement, 1:1 |
| `board_main_drill.pdf`, `board_power_drill.pdf` | Board drilling templates, 1:1 |
| `chassis_top_template.pdf` | Top plate holes, seen from above, with coordinate table |
| `chassis_front_template.pdf`, `chassis_rear_template.pdf`, `chassis_end_template.pdf` | Panel holes, seen from outside |
| `wood_parts.pdf` | Fascia, deck and cheek patterns |
| `view_top.pdf`, `view_front.pdf` | Finished appearance, 1:1 |

![wiring](img/wiring_layout.png)

Orientation: the wiring view shows the chassis upside-down with the front panel towards you, so it is the mirror image of the
finished amp seen from the front. V1 and the INPUT jack are on the left of the wiring view and on the **right** of the finished amp.
The chassis templates are drawn from the outside, so they are already the right way round for marking out.

## 2. Check these against the real parts before cutting

These dimensions could not be confirmed from manufacturer drawings:

| Item | Template assumes | Check |
|---|---|---|
| 9-pin socket screw spacing | 28 mm (1.10 in), 3.5 mm (9/64 in) holes | Belton lists 28 mm and 1-1/8 in in different places. Mark the two screw holes through the socket. |
| Octal socket hole | 30.2 mm (1-3/16 in) | Listing says 1-3/16 to 1-1/4 in. Test in scrap or open the hole gradually. |
| Can capacitor hole and clamp screws | 41.3 mm (1-5/8 in) hole, 4.0 mm (5/32 in) clamp holes 50.8 mm (2 in) apart | Measure the JJ can (nominal 40 mm) and mark the clamp holes from the clamp. |
| T1 cover (Antek CA-003) plate and centre screw | four 4.8 mm (3/16 in) holes 88.9 mm (3.5 in) apart; 6.5 mm (17/64 in) centre hole | The 3.5 in spacing is Antek's; the screw size is not on the drawing. Use the cover kit's screw and drill to suit it. Check that T1 on its pads fits under the cover (Antek lists the CA-003 for the AS-05 series). |
| T1 lead holes G4 and G5 | 19 mm (3/4 in), 42 mm (1.65 in) either side of the centre, under the plate's two curved slots | The slots are scaled from Antek's drawing. Lay the plate in place with the slots at the left and right, and mark the holes through them. The hole must stay under the plate. |
| T2 (MPS OT10SE HC87) feet and lead holes | four feet 53.8 × 44.5 mm (2.12 × 1.75 in) apart; one 12.7 mm (1/2 in) lead hole centred between each pair of feet, on the bolt line | Spacing is from the seller's listing; the exact lead exit is not on any drawing. Stand T2 on the plate and mark the feet and both lead exits from it. Primary side (red / brown / blue) to the front. |
| T2 lead colours and phase | red / brown / blue primary, black / green / yellow / orange secondary | From the maker's drawing of the standard OT10SE. With an ohmmeter, confirm that red-brown-blue are one winding, black-green-yellow-orange the other, and that red-blue reads more than red-brown. |
| L1 (Hammond 158M) lead hole | 12.7 mm (1/2 in) hole 18 mm (0.71 in) in front of the bolt line | Both leads leave the same side of the coil: turn that side to the front and mark the hole under it. |
| Grommets under T2 and L1 | the lip stands about 2 mm above the plate | Check that T2 and L1 still sit flat. If a grommet fouls, use a thinner one; never run the leads through a bare hole. |
| Chassis bottom flange | about 10 mm lip all round | Affects only how you get the boards in; they go in at an angle. |
| Turret drill size | 2.6 mm (#37) for S-HTUR-SG-3S | Drill one hole in an offcut and stake a turret before drilling the boards. |
| SW3 impedance switch | Switchcraft 11D1049X DP3T slide, mounted with the slider vertical: 5.95 × 19.5 mm (0.234 × 0.768 in) slot, two #4-40 screws 35.7 mm apart on the slot axis, 42 mm × 14 mm flange, about 16 mm deep. Two rows (A, B) of four lugs, numbered 1–4 from the top of the panel | Dimensions are from the data sheet (docs/w-sc-w11.pdf). The lugs are not numbered on the part. In each row the slider bridges lugs 1–2 (slider up), 2–3 (centre) or 3–4 (down); confirm this with a continuity meter before soldering. |
| SW1 power switch (DPST) | 12 mm (15/32 in) hole; body up to about 20 mm wide and 30 mm deep including its lugs; at least 3 A at 125 VAC | The bushing must be at least 9 mm (3/8 in) long to pass the 4.5 mm panel and take its nut. Measure the bushing and body: the power board starts 35 mm behind the front panel. |
| SW1 terminals | two separate poles side by side, each with one lug above the other | With a meter, find the two pairs that close when the switch is ON. Each pair is one pole. **Live and neutral must be on different poles**, or switching on shorts the mains. |
| SW2 terminal numbering | Carling 2M1-DP6: 1-2-3 one pole, 4-5-6 the other, 2 and 5 common | Confirm with a meter which outer terminal connects in which lever position, before lettering the panel. The drawings assume the usual toggle action: lever up joins 2–3 and 5–6 (HI), centre 2–3 and 5–4 (MID), down 2–1 and 5–4 (LO). |

## 3. Tools

Step drill (to 1-1/4 in / 32 mm) or chassis punches (3/4 in, 1-3/16 in), and these drill bits:

| Metric | US bit | Used for |
|---|---|---|
| 2.6 mm | #37 | turrets |
| 3.0 / 3.2 mm | 1/8 in | pilots, IEC and SW3 screws |
| 3.5 mm | 9/64 in | tube socket screws |
| 3.7 mm | #27 (or 5/32 in) | board stand-offs |
| 4.0 mm | 5/32 in | can clamp screws |
| 4.4 mm | 11/64 in | earth bolt, end-wall cheek screws |
| 4.8 mm | 3/16 in | T1 cover plate, T2 feet and L1 bolts |
| 5.95 mm | 15/64 in | SW3 slot ends |
| 6.4 mm | 1/4 in | SW2, cheek inserts |
| 6.5 mm | 17/64 in | T1 centre screw (match the cover kit's) |
| 9.5 mm | 3/8 in | pots, J1 |
| 11.2 mm | 7/16 in | rear jacks |
| 12 mm | 15/32 in | SW1, F2 (before filing the flat) |
| 12.7 mm | 1/2 in | grommets |
| 17.5 mm | 11/16 in | pilot lamp |

1-5/8 in (41 mm) hole saw, nibbler or jigsaw and file for the IEC cut-out, a small flat file for the SW3 slot, centre punch, deburring tool, turret staking tool,
40–60 W temperature-controlled iron, multimeter rated for 600 V DC, a "dim bulb" tester (60 W incandescent lamp in series with the mains)
or a variac, and an 8 Ω 10 W resistor as a dummy load.

## 4. Metalwork

0. **Headphone hum test, before drilling any T1, T2, L1 or lead hole.** Stand T1 without its cover on the top plate where it will go (its leads would be crushed under the cover until the holes exist, and the cover can only lower the hum).
   Wire only its primary to the mains, fused and insulated: black + black to live, red + red to neutral. Insulate every secondary lead end separately, they carry up to 500 V. Then switch it on. Clip headphones or a small speaker across T2's black and orange
   (16 Ω) leads and slide and rotate T2 over its marked position on the top plate: listen for the orientation with the least hum.
   T2's core axis should end up at right angles to T1's (the toroid's axis is vertical). The leads of
   T2 and L1 drop straight through the plate, so their lead holes move with them: if the best spot or angle differs from the template,
   mark the feet and lead holes from the part and check that they clear what is underneath. Repeat for L1 with headphones across its leads.
   Unplug T1 before going on.
1. Tape the top template to the chassis, front edge to front edge. Centre-punch every crosshair. Do the same for the front, rear and
   both end panels.
2. Drill 3 mm (1/8 in) pilots everywhere, then open each hole to size (sizes are on the templates and in their tables). Large holes: tube
   sockets and T1 lead holes 19 mm (3/4 in), octal sockets 30.2 mm (1-3/16 in), can 41.3 mm (1-5/8 in), grommets 12.7 mm (1/2 in).
3. Cut the IEC opening (27.5 × 31.5 mm, 1.083 × 1.240 in) and drill its two M3 holes 3.2 mm (1/8 in), 36 mm (1.417 in) apart.
4. SW3: drill 15/64 in (5.95 mm) at each end of the 19.5 mm (0.768 in) slot, cut out between them and file straight until the knob slides
   freely end to end. Drill the two 3.2 mm (1/8 in) screw holes 17.9 mm (0.703 in) above and below the slot centre.
5. F2's holder wants a 12.7 mm (1/2 in) hole with a flat (12.0 mm, 0.472 in across). Drill 12 mm (15/32 in) and file to fit so it cannot rotate.
6. Deburr both sides. Scrape or sand the inside surface bare around the input jack hole, the earth bolt hole and the main
   board's stand-off hole nearest the input jack (the chassis bond lug sits there) so they make metal-to-metal contact.
7. Fit grommets in G1–G3 and slit nylon edging round G4 and G5.

## 5. Woodwork

Patterns are on `wood_parts.pdf`.

- **Fascia** (3.2 mm): drill using the front panel pattern; holes are 0.3–0.5 mm oversize (25/64 in for pots and J1, 17/64 in SW2, 31/64 in SW1, 45/64 in or 23/32 in pilot lamp). Finish it, then bond it to the chassis
  front with contact adhesive or high-bond tape. The pot, jack, lamp and switch nuts clamp it as well. Dry-transfer or engraved
  legends go on before the final clear coat.
- **Deck** (6.4 mm): drill the ten 9 mm × 3 mm (3/8 in Forstner, 1/8 in deep) relief pockets in its underside for the stand-off screw heads. Chamfer or round the
  rear edge (the one facing the tubes). Bond it after the boards are in and tested, so the screws stay accessible until then.
- **Cheeks** (19 mm): fit three #8-32 brass inserts in each (6.4 mm / 1/4 in holes, 12 mm / 1/2 in deep), pull them up with #8-32 × 1/2 in screws from inside the chassis ends.
  Longer screws bottom in the hole, and a 1 in screw comes out through the outside face.
- Snap off the pots' anti-rotation tabs; the nut and a star washer hold them.

## 6. Turret boards

1. Cut two boards from 3 mm G-10: main 276.0 × 76.2 mm, power 108.0 × 76.2 mm.
2. Tape on the drilling templates, centre-punch, drill turret holes 2.6 mm (#37) and stand-off holes 3.7 mm (#27 or 5/32 in). Main board: 57 turrets,
   6 stand-offs. Power board: 19 turrets, 4 stand-offs.
3. Stake the turrets from the component side.
4. Run the ground bus (bare 20 AWG, doubled, or 18 AWG) along the lower row of bus turrets on each board.
5. Fit the bare links between adjacent turrets that share a net (shown as copper-coloured links on the layout), and the ground
   drops from each grounded bottom-row turret to the bus.
6. Fit the under-board wires **before** mounting the boards, leaving 150 mm tails where they leave the board: every dashed wire
   in the wiring view. The boards themselves have no links underneath.
7. Load the components as drawn. Electrolytic polarity: positive (the grooved end, marked +) to the **upper** row on every board
   capacitor (C1, C3, C11, C12, C13, C18).
   On the main board two parts lie along the upper row between neighbouring turrets instead of across the board (R20 and C10),
   and one turret sits in the centre of the board with three resistors meeting on it in a Y: TAP, with R40 up to K2B, R39 up
   to G2B and R13 down to ground.

![main board](img/board_main_layout.png)

![power board](img/board_power_layout.png)

Parts that are **not** on the boards:

| Part | Where |
|---|---|
| R1 1 M | across J1 tip and sleeve lugs |
| R2 33 k, R5 120 k | on V1 pins 2 and 7 (the other end is the free joint to the shielded cable) |
| R10 47 k | on V2 pin 2 |
| R15 1.5 k | across J2 tip and sleeve |
| R16 1 M | across J3 tip and sleeve |
| R17 10 k, R21 10 k | on V3 pins 2 and 7 (free ends to the shielded cables) |
| R24 22 k | on V3 pin 8; its free end takes the feedback wire from SW3 lug B2 |
| R26 5.6 k | on V4 pin 5; its free end takes the wire from the N25 turret |
| R28 470 Ω 2 W | on V4, from pin 4 to pin 6. Pin 6 has no connection inside a 6V6 and is the B+2 tie point: wires 13 and 14 land there. Do not leave this joint hanging in the air. |
| R41 470 Ω 2 W | SW3 lug B4 (16 Ω, with the orange lead) to the bare link joining the J4 / J5 sleeves |
| R30, R31, R32 | across the can capacitor lugs |
| R35, R36 3 M | on SW2, each from an outer terminal to its common |
| R37, R38 100 Ω | pilot lamp lugs to the HEL wire |
| C19 47 pF | P1 lug 3 to lug 2 |

## 7. Assembly order

1. Sockets (orientation below), can clamp and can, grommets, output transformer and choke (leads through the grommets), earth bolt.
2. Rear panel: jacks J2–J5 in their insulating shoulder washers (check with a meter that each sleeve is isolated from the chassis),
   impedance switch SW3 (slider vertical, two #4-40 × 3/8 in screws from the outside into its threaded flange), fuse holder, IEC inlet.
   It is easiest to wire SW3 before it goes into the panel: the A2–B3 link, the three output-transformer leads and the common wire.
3. Heater wiring first: a tightly twisted pair from socket to socket, pressed into the corner behind the sockets.
4. T1 and its CA-003 cover, on top of the deck:
   - Bolt the base plate down with its slots over G4 and G5, with two M4 washers under each corner so it clears the edging. Scrape the paint
     off around one corner hole, both faces, and use a toothed washer there: the plate must be earthed to the chassis.
   - Slide heat-shrink or sleeving over the leads in small groups where they pass the slot, because its edge is bare steel. Mains leads (black, red,
     purple) go down G4 next to the end wall, all the others down G5. No lead shows from above.
   - Stand T1 on its rubber pads with the centre screw up from below, then washer and nut. Fit the cover with the **nylon insulator** and the acorn nut.
   - **The centre screw must not touch the cover.** Screw, cover and plate would form a shorted turn and burn out the transformer. To check, put paper
     under the cover's rim and measure from the screw to the cover: open circuit. Then take the paper out.
   - **The cover must be earthed.** It is bare-hand metal over a mains winding, and its paint insulates. Scrape the rim and the plate where they meet, then
     measure from the cover (a scraped spot inside the rim) to the earth bolt: under 0.5 Ω and steady. If it is not, bolt a ring lug to the inside of
     the cover and run a green wire down G4 to the chassis (its own bolt).
5. Boards on 1/2 in stand-offs. Under the foot of the main board's front stand-off nearest the input jack (bottom-left in the
   wiring view), clamp a locking solder lug between the stand-off and the bare chassis: this is the chassis bond (wire 24a).
6. Front panel parts, then the wiring in the order of the list in §9.

### Socket orientation (seen from below, as in the wiring view)

| Socket | Orientation | Pins towards the board |
|---|---|---|
| V1, V2, V3 (9-pin) | gap between pins 1 and 9 towards the front panel | 1 and 9 at the front, 4 and 5 at the rear |
| V4 (octal) | key towards the left (towards V3) | 5 and 8 towards the front, 3 and 4 towards the rear |
| V5 (octal) | key towards the front-right; pins 2 and 8 towards the front | 4 and 6 towards the rear |

Pin use: 12AX7: 1/2/3 = plate/grid/cathode of the first triode, 6/7/8 of the second, heater 4+5 (joined) and 9.
6V6GT: 2 and 7 heater, 3 plate, 4 screen, 5 grid, 8 cathode. 5Y3GT: 2 and 8 filament (8 is also the B+ output), 4 and 6 plates.

## 8. Power transformer leads

| Lead | Goes to |
|---|---|
| BLACK + BLACK | power switch SW1, live pole, output lug |
| RED + RED | power switch SW1, neutral pole, output lug |
| PURPLE | safety-earth bolt |
| YELLOW (winding 1) | V5 pin 4 |
| WHITE (winding 2) | V5 pin 6 |
| WHITE (winding 1) + YELLOW (winding 2), joined | fuse F2, then directly to C12's negative turret (not to the bus) |
| BROWN + BROWN | heater pair (V4 pins 2 and 7, then on to V3, V2, V1, and to the pilot lamp) |
| BLUE | V5 pin 2 |
| ORANGE | V5 pin 8 |
| GREEN | not used: cut short, cover with two layers of heat-shrink. It belongs to the rectifier filament winding, so it is **at B+** |

Identify the two high-voltage windings with an ohmmeter first (each yellow/white pair reads about 136 Ω; there is no continuity
between pairs). The series connection must be yellow-to-white. Test it in §10 step 2 before the rectifier goes in.

## 9. Wire list

Colours are those used in the wiring view. "Shielded" = single-conductor shielded cable, shield connected at the first-named end only
and insulated at the other.

| # | From | To | Wire |
|---|---|---|---|
| 1 | IEC L | SW1 live pole, input lug | black 18 AWG. Twist #1, #1a, #2 and #3 together along the end wall |
| 1a | IEC N | SW1 neutral pole, input lug | white 18 AWG |
| 2 | SW1 live pole, output lug | T1 black + black, through G4 | T1 leads; if short, splice both onto one black wire, two layers of heat-shrink |
| 3 | SW1 neutral pole, output lug | T1 red + red, through G4 | T1 leads (these reds are switched mains neutral, not B+); if short, splice both onto one white wire, two layers of heat-shrink |
| 4 | IEC E | earth bolt (ring lug, star washer, own nut) | green, 18 AWG |
| 5 | T1 purple | earth bolt | – |
| 6 | T1 HV, 5 V, heater leads | as in §8 | transformer leads |
| 7 | F2 | C12 negative turret (power board), under the board; nothing else joins this wire, so the rectifier's charging pulses stay in the T1–V5–C12 loop | black |
| 8 | V5 pin 8 | C12 + (B+0) | red |
| 9 | L1 lead 1 | C12 + (B+0) | choke lead (as short as 5 in / 127 mm): splice on 22 AWG, two layers of heat-shrink |
| 10 | L1 lead 2 | C13 + (B+1) | as #9 |
| 11 | T2 red | B+1 turret (R29 top) | OT lead. The run is about 330 mm and the lead about 250 mm: splice on red 22 AWG, two layers of heat-shrink |
| 12 | T2 brown (5 k) | V4 pin 3 | OT lead. The maker's drawing calls red the plate lead; here they are deliberately swapped so that the feedback is negative |
| 12a | T2 blue (7 k) | not used: cut short, cover with two layers of heat-shrink and tie it down. It swings to about 500 V | – |
| 13 | B+2 turret (R29 bottom, under board) | V4 pin 6 (R28 tie point) | red |
| 14 | V4 pin 6 | can 40 µF lug | red |
| 15 | can 20 µF lug "B+3" | B+3 turret (R22 lower); the wire comes down between V3 and V4 and goes under the board below C10 | red |
| 16 | can 20 µF lug "B+4" | V2 pin 6, and on to R11 lower turret (under board) | red |
| 17 | can 20 µF lug "B+5" | R3 lower turret (under board) | red |
| 18 | can ground lug | ground bus, input end | black, **18 AWG**: it carries the return current of the screen supply (C14) and three preamp filters. Nothing else lands on the can lug |
| 19 | J2 sleeve, linked to J3 sleeve | ground bus beside R19's ground turret (main board, V3a cathode); run it alongside the shielded return cable (#34) and under the board. Not to the can lug | black |
| 20 | main-board bus | power-board bus | bare / black, short |
| 21 | HEL turret (R33/R34/C18, under board) | junction of R37 + R38 at the pilot lamp | orange |
| 22 | heater pairs | V4 2/7 to V3, V2, V1 (4+5 and 9), and V4 2/7 to the pilot lamp lugs | green + white twisted pair: GRN to 12AX7 4+5 and V4 pin 2, WHT to 12AX7 pin 9 and V4 pin 7 (keeps every heater in phase) |
| 23 | J1 tip | R2 at V1 pin 2 | shielded; shield to J1 sleeve |
| 24 | J1 sleeve + switch lug | ground bus, input end | black |
| 24a | ground bus, input end | chassis bond lug under the stand-off beside it | black 18–20 AWG, as short as possible, soldered at both ends |
| 25 | V1 pin 1 / 3 / 6 / 8 | A1A / K1A / A1B / K1B turrets | blue / yellow / blue / yellow |
| 26 | P1T turret (C2 lower) | P1 lug 3 | violet |
| 27 | P1 lug 2 | R5 at V1 pin 7 | shielded; shield to P1 lug 1 |
| 28 | P1 lug 1 | ground bus | black |
| 29 | N9 turret | R10 at V2 pin 2 | violet |
| 30 | V2 pin 1 / 3 | A2A / K2A turrets | blue / yellow |
| 31 | V2 pin 8 | K2B turret (C5 upper) | yellow |
| 32 | V2 pin 7 | G2B turret (C22 upper) | shielded; shield pigtail at the board end, under the board to the ground bus |
| 33 | SEND turret (R14 upper) | J3 switch lug, and on to J2 tip | violet |
| 34 | J3 tip | R17 at V3 pin 2 | shielded; shield to J3 sleeve |
| 35 | V3 pin 1 / 3 / 6 / 8 | A3A / K3A / A3B / K3B turrets | blue / yellow / blue / yellow |
| 36 | TST turret (C7 lower) | P2 lug 3 | violet |
| 37 | TSB turret (C8 lower) | P2 lug 1 and P3 lug 1 | blue |
| 38 | TSM turret (C9 lower) | P3 lug 3 (linked to lug 2), on to P4 lug 3 (linked to lug 2), on to SW2 terminals 2 and 5 | green |
| 39 | SW2A turret (C20 lower) | SW2 terminal 4 | orange |
| 40 | SW2B turret (C21 lower) | SW2 terminal 1 | pink |
| 41 | P4 lug 1 | ground bus | black |
| 42 | P2 lug 2 (TREBLE wiper) | TSO turret (C22 lower) | shielded; shield to the ground bus beside the turret |
| 43 | P5T turret (C6 lower) | P5 lug 3 | violet |
| 44 | P5 lug 2 | R21 at V3 pin 7 (under the board) | shielded; shield to P5 lug 1 |
| 45 | P5 lug 1 | ground bus beside R23's ground turret (main board, V3b cathode), run alongside the MASTER cable | black |
| 46 | N25 turret (R25 upper) | free end of R26 at V4 pin 5 | violet |
| 47 | V4 pin 8 | K6 turret (R27 / C11 upper) | yellow |
| 48 | T2 green / yellow / orange | SW3 lugs A1 / B2 / B4 (4 / 8 / 16 Ω) | OT leads |
| 49 | SW3 lug A2 (common) | J4 tip, and on to J5 tip; a short link joins A2 to B3 | 18–20 AWG (orange in the drawing) |
| 50 | T2 black | J4 + J5 sleeves (linked with bare wire) | OT lead |
| 51 | J4 / J5 sleeve link | ground bus beside R23's ground turret (main board), where the feedback is applied; run it alongside the NFB wire (#52) and under the board between R19 and R23 | black |
| 52 | SW3 lug B2 (together with the yellow lead) | free end of R24 at V3 pin 8 | pink in the drawing |

Label every T1 and T2 lead before wiring: both have red, brown, blue, green, yellow and orange or black leads with different jobs (T1 red is mains
neutral, T1 orange and blue are at B+).

Lead dress: keep the brown T2 plate lead and the speaker leads away from V1 and the input cable; cross signal wires over the heater
pair at right angles; keep grid wires short and close to the chassis; keep the feedback wire (#52) clear of R21 and the MASTER cable where they meet at V3.

## 10. First power-up

Use the dim-bulb tester (or a variac) for steps 2–5. Meter black lead on the chassis.

**Leave the feedback wire (#52) off R24 until step 9**, with its end insulated. If the output transformer's phase were the wrong way round the
feedback would be positive and the amp would howl at any MASTER setting, 0 included, which would also spoil the voltage readings.

1. **No tubes, not plugged in.** Earth pin of the mains plug to chassis, and to the T1 cover: under 0.5 Ω. Each mains pin to chassis: open circuit.
   Between the live and neutral pins: open circuit with SW1 off, about 11 Ω with it on (T1's two primaries in parallel). **Under 1 Ω with it on means
   live and neutral share a pole: do not plug in.** With SW1 off, neither pin may connect to T1's black or red leads.
   B+0 to chassis: rises towards about 270 kΩ as the meter charges the capacitors (not a short). Speaker jack sleeves to chassis:
   under 1 Ω (via the bus and the bond at the input end). OT secondary: SW3 lug A2 to a speaker sleeve
   reads under 1 Ω in each detent (the winding; R41 is in parallel with it).
2. **No tubes, power on.** Lamp lights. AC between V5 pins 4 and 6: about 520 V; each to chassis: about 260 V. If you read near zero
   between pins 4 and 6, the two HV windings are in opposition: swap the yellow and white of one winding at the centre-tap joint.
   AC between V5 pins 2 and 8: 5.2–5.6 V unloaded. Heaters: 6.6–7.2 V unloaded at any socket (pins 4/5 to 9), pilot lamp lit.
3. **5Y3 only.** B+0 rises to about 360–380 V DC (no load). All B+ nodes follow. HEL about 60 V. Switch off and watch the bleeder
   bring B+0 down; under 10 V within a few minutes.
4. **All tubes, speaker or dummy load connected, SW3 set to match it (8 Ω for the dummy load), MASTER and GAIN at 0.** The lamp glows dimly then fades. No hum bar, no smoke.
5. Remove the dim bulb. Measure:

| Point | Expected (120 V mains) | Acceptable |
|---|---|---|
| B+0 (C12 +) | 263 V | 240–290 V |
| B+1 (C13 +) | 254 V | 230–280 V |
| B+2 (can 40 µF) | 246 V | 225–270 V |
| B+3 / B+4 / B+5 | 237 / 230 / 223 V | ±10 % |
| V4 pin 3 (plate) | 249 V | 225–275 V |
| V4 pin 4 (screen) | 245 V | 225–270 V |
| V4 pin 8 (cathode) | 11.7 V | 10.5–13.5 V |
| V1 pin 1 / pin 3 | 153 V / 1.07 V | ±15 % |
| V1 pin 6 / pin 8 | 159 V / 1.17 V | ±15 % |
| V2 pin 1 / pin 3 | 136 V / 0.77 V | ±15 % |
| V2 pin 6 (follower plate) | 230 V (= B+4) | ±10 % |
| V2 pin 8 (follower cathode) | 97 V | ±20 % |
| V2 pin 7 (follower grid; the meter loads it, expect a low reading) | 97 V | – |
| V3 pin 1 / pin 3 | 182 V / 1.48 V | ±15 % |
| V3 pin 6 / pin 8 | 159 V / 1.09 V | ±15 % |
| HEL | 43 V | 38–50 V |
| Heaters (AC, pin to pin) | 6.3 V | 5.9–6.9 V |
| 5Y3 filament (AC, pin 2 to 8; both pins are at B+!) | 5.0 V | 4.7–5.4 V |

6. **6V6 dissipation check.** Cathode current = V(pin 8) / 270 Ω. Plate dissipation ≈ (V pin 3 − V pin 8) × (cathode current − 2 mA).
   Expected 9.75 W. If it exceeds 12 W (high mains, or a low-drop rectifier such as the Sovtek 5Y3GT), change R27 to 330 Ω.
7. **Heater voltage.** The 6.3 V winding is loaded to 75 % and US mains is usually above the 115 V the primary is wound for, so the
   heaters may read high. If they exceed 6.9 V with all tubes in, add a 0.22–0.47 Ω 2 W resistor in series with each brown lead.
8. Set SW3 to the impedance of the connected cabinet (or of the two cabinets in parallel) with the amp off.
9. **Connect the feedback.** Plug in a guitar and note the loudness at a low MASTER setting. Switch off, let the supply drain and measure it, then solder
   wire #52 to R24. Switch on with MASTER at 0. Right: silent, and quieter than before at the same MASTER setting (about 7 dB). Wrong: a loud howl
   (around 1 kHz in the simulation) even with MASTER at 0. Switch off at once, drain, and swap T2's **red and brown** leads.

## 11. If something is wrong

| Symptom | Likely cause |
|---|---|
| F1 blows at switch-on | mains wiring error, T1's centre screw touching the cover (shorted turn), or a fast-blow fuse fitted by mistake |
| F2 blows | reversed electrolytic, shorted rectifier, or a B+ wire touching the chassis |
| No B+, heaters fine | HV windings in opposition (see §10 step 2), F2 open, 5Y3 filament not lit |
| B+ about 30 V high, 6V6 cathode at 0 V | 6V6 not conducting: no screen voltage (R28) or open cathode resistor |
| Howl that does not change with MASTER, even at 0 | positive feedback: swap T2's red and brown leads (§10 step 9) |
| Loud hum that does not change with MASTER | power-supply ground order, reversed C13, or OT too close to the heater leads |
| Hum that follows MASTER | heater pair not twisted, HEL not connected, a jack sleeve touching the chassis (second ground bond) |
| Squeal with GAIN up | shield missing on a grid run, grid wire near the brown OT lead, or R5/R10 not at the socket |
| Pop when SHIFT is switched | R35/R36 missing |
| FX send level changes when the tone controls are turned | normal: the loop is after the tone stack |
| No sound, or very thin sound, with all three tone controls at 0 | normal for this tone stack; turn one up |
| No output in one selector position | OT lead on the wrong SW3 lug, A2–B3 link missing (no 16 Ω), or slider not fully in its detent |
| Loop silent with nothing plugged in | J3 is not the switched type, or the send wire is on the wrong J3 lug |
