# Design notes: 5 W single-ended 6V6 head

Every number in this document is either a datasheet value (source given), a hand calculation shown here, or a
simulation result from `sim/` (ngspice, Koren-type tube models). Simulated voltages should be read as ±10 %:
real tubes, mains voltage and transformer tolerances vary by that much. Where something could not be verified
it is flagged **unverified**.

![schematic](img/schematic.png)

## 1. Requirements and the decisions they drove

| Requirement | Decision | Why |
|---|---|---|
| ~5 W, home practice | One 6V6GT, single-ended class A, cathode bias | The textbook 250 V / 45 mA / 5 k point gives 4.5 W; it is the "small Fender" power stage (Champ, Princeton 5F2). |
| Use the Antek AS-05TC250 | Yes, unchanged | Its 5 V 2 A tap and two 250 V windings are exactly what a 5Y3GT full-wave rectifier needs. |
| Tube rectifier preferred | 5Y3GT | 5 V / 2 A filament = the tap rating; its ~40 V drop lands the 6V6 at 237 V plate-to-cathode. No compromise with the loop was needed. |
| Buffered FX loop, unaffected by volume or EQ | Send taken from a cathode follower *before* the tone stack and master | The send level then depends only on the guitar and the GAIN knob. EQ and MASTER sit after the return. |
| Pedal friendly input and loop | 1 MΩ input, Fender-standard first stage; loop at instrument level (≤0.6 V peak, 1 kΩ source, 1 MΩ return) | Pedals see the same thing they see in front of a Fender amp, at both places. |
| Sensitive to guitar volume | Three cascaded triodes that each clip gently, not one that clips hard; 47 pF bright cap on GAIN | Clipping starts gradually (see §8) and the top end does not disappear when the guitar is turned down. |
| Smooth, Fender-like drive; little clean headroom needed | Warm-biased 100 k / 1.5–1.8 k stages, large grid stoppers, bass trimmed before clipping, DC-coupled follower | No cold clippers, no blocking distortion. |
| Bass / Middle / Treble + adjustable mid scoop | Blackface-value FMV stack, 25 k mid pot, 3-position SHIFT switch on the mid capacitor | Scoop centre 355 / 530 / 845 Hz. |
| Gain + master | GAIN between stages 1 and 2, MASTER after the tone stack | |
| Tubes centre stage, wood wrap | Five tubes in a row on a bare aluminium "hot deck", toroid hidden inside, wood deck / fascia / cheeks everywhere else | |

Tube complement: 3 × 12AX7, 1 × 6V6GT, 1 × 5Y3GT.

## 2. Signal path

```
INPUT -> V1a -> GAIN -> V1b -> /22 -> V2a -> V2b (cathode follower) -> /101 -> FX SEND
FX RETURN -> V3a -> BASS/MID/TREBLE + SHIFT -> MASTER -> V3b -> 6V6GT -> 125DSE -> 4 / 8 / 16 ohm
```

The return side on its own is a blackface Fender preamp stage, tone stack and volume control feeding a Champ-style
driver and power tube. The send side is a three-stage overdrive preamp. With nothing plugged into the loop the
RETURN jack's switch contact normals the send into the return.

Putting the EQ after the loop is what makes the send independent of the tone controls. A side benefit is that the
EQ then shapes the overdrive (post-distortion EQ), which makes the SHIFT switch much more audible than it would be
ahead of the clipping stages.

## 3. The power transformer decides the rectifier

Antek AS-05TC250, from Antek's datasheet and test sheet (https://www.antekinc.com/content/AS-05TC250.pdf):

| Winding | Rating | Use here | Load |
|---|---|---|---|
| 2 × 115 V primary (BLK/RED) | – | in parallel for 120 V | |
| 2 × 250 V (YEL/WHT), 136 Ω each | 70 mA (product page) | in series = 250-0-250 V for the 5Y3 | 49 mA DC |
| 6.3 V (BRN/BRN) | 2 A | all heaters + pilot lamp | 1.50 A |
| 6.3 V with 5 V tap (GRN / ORG / BLU) | 2 A | 5 V tap for the 5Y3 filament | 2.0 A |
| static shield (PUR) | | to safety earth | |

Antek's test data: 259 V unloaded and 248 V at 80 mA (windings paralleled) with 120 V on the primary;
primary resistance 22 Ω per winding.

**Heater budget (6.3 V winding):** 3 × 0.30 A (12AX7) + 0.45 A (6V6GT) + 0.15 A (#47 lamp) = **1.50 A of 2 A**.

**Rectifier filament:** the 5Y3GT needs 5 V at 2.0 A, the tap is rated 2 A. It is the only load on that winding, which
floats at B+ potential (that is why the rectifier needs its own winding, and why this transformer makes the tube
rectifier possible).

**HV current:** 43.3 mA (6V6 cathode) + 1.4 mA (V1) + 1.6 mA (V2) + 1.5 mA (V3) + 0.9 mA (bleeder) = **48.7 mA DC**
against a 70 mA winding.

**Total VA (estimate):** heaters 6.3 × 1.5 = 9.5 VA, filament 5 × 2 = 10 VA, HV ≈ 263 V × 0.049 A × ~1.8 (capacitor-input
form factor) ≈ 23 VA. About 42 VA of 50 VA. The form factor is an estimate; the transformer will run warm, not hot.

**5Y3 limits:** the 5Y3GT wants at least 50 Ω of source resistance per plate with a 20 µF reservoir (JJ datasheet: 350 V,
20 µF, 50 Ω). Each half here has 136 Ω of secondary copper plus the reflected primary,
(250/115)² × 11 Ω = 52 Ω, so **188 Ω per plate**. No added series resistors are needed and the 22 µF reservoir is within
the rating. Simulated peak rectifier current is 0.16 A per plate.

The 6.3 V end of the tapped winding (green) is not used and is insulated.

## 4. Power supply

![psu](img/psu.png)

Rectifier model: one Child-Langmuir diode per plate fitted to the datasheet point 60 V at 125 mA
(I = 2.69e-4 · V^1.5). Transformer: 259 V rms EMF per half, 188 Ω.

| Node | Simulated | Feeds | How it is derived |
|---|---|---|---|
| B+0 | 263 V, 10.7 V p-p ripple | choke | 5Y3 into C12 22 µF |
| B+1 | 254 V, 36 mV p-p | OT primary | L1 10 H (190 Ω) and C13 47 µF |
| B+2 | 246 V, 1.2 mV p-p | 6V6 screen, heater elevation divider | R29 1 k, C14 40 µF |
| B+3 | 237 V | V3 | R30 2.2 k, C15 20 µF |
| B+4 | 230 V | V2 | R31 2.2 k, C16 20 µF |
| B+5 | 224 V | V1 | R32 4.7 k, C17 20 µF |

Checks by hand:

- Choke voltage drop: 48.7 mA × 190 Ω = 9.3 V (simulated 263.3 − 254.1 = 9.2 V).
- Choke filter at 120 Hz: X_L = 2π·120·10 = 7.54 kΩ, X_C(47 µF) = 28 Ω, attenuation 7540/28 ≈ 267. 10.7 V p-p / 267 = 40 mV p-p
  (simulated 36 mV).
- R29: (2.2 mA screen + 4.5 mA preamp + 0.9 mA bleeder) × 1 k = 7.6 V. R30: 4.5 mA × 2.2 k = 9.8 V. R31: 2.9 mA × 2.2 k = 6.4 V.
  R32: 1.36 mA × 4.7 k = 6.4 V. All match the table.

**Why a choke.** A single-ended stage has no push-pull hum cancellation, so whatever ripple is on the plate and screen supplies
is in the speaker. With an RC filter of comparable voltage drop the plate node would carry roughly 15 times more ripple.
The Hammond 158M (10 H, 100 mA, 189–195 Ω depending on which Hammond document you read) costs 9 V.

**Why a can capacitor.** C14–C17 are one JJ 40/20/20/20 µF 500 V can on the deck. It puts the preamp decoupling next to the
preamp tubes, saves about 80 mm of board length that the chassis does not have, and it belongs visually next to the tubes.
The dropping resistors R30–R32 solder across its lugs.

**Capacitor voltage.** A 5Y3 is directly heated and conducts within a couple of seconds, long before the other tubes
draw current, so every filter cap sees the unloaded peak: 259 V × 1.414 = 366 V at 120 V mains, about 381 V at 125 V. All
B+ capacitors are 500 V parts.

**Bleeder and heater elevation.** R33 (220 k) and R34 (47 k) from B+2 discharge the filters when the amp is switched off
(time constant about 45 s, so wait several minutes and measure before touching) and provide
246 × 47/267 = **+43 V** for the heater centre tap. Elevation reduces heater-to-cathode hum and takes stress off the cathode
follower, whose cathode sits at 137 V: heater-to-cathode 137 − 43 = 94 V against a 180 V limit for a 12AX7.
R37/R38 (100 Ω each, on the pilot lamp lugs) form the artificial centre tap of the 6.3 V winding, which has no tap of its own.

**Fuses.** F1 (mains, in the IEC inlet): 50 VA / 120 V = 0.42 A; T 1 A slow-blow rides through the toroid's inrush.
F2 (T 250 mA slow) is in the high-voltage centre tap and protects the transformer if the rectifier or a filter cap shorts.

**No standby switch.** With under 400 V on 500 V capacitors it has nothing to protect, and standby switches cause more
failures than they prevent.

## 5. Power stage

![6v6](img/loadline_6v6.png)

| Quantity | Value | Limit |
|---|---|---|
| Plate to cathode | 237 V | 315 V (6V6GT design centre) |
| Screen to cathode | 234 V | 285 V |
| Cathode voltage / R27 | 11.7 V / 270 Ω | |
| Cathode current | 43.3 mA | OT rated 70 mA |
| Plate current / screen current | 41.1 mA / 2.2 mA | |
| Plate dissipation | **9.75 W** | 12 W (6V6GT), 14 W (6V6GTA, JJ 6V6S) |
| Screen dissipation | 0.5 W | 2 W |

**Bias.** Cathode bias, so no adjustment and no bias supply. R27 = V_k / I_k: the datasheet point (−12.5 V, 45 mA + 4.5 mA screen)
would want 250 Ω; with 20 V less supply than the datasheet assumes, 270 Ω settles at 11.7 V and 43 mA. R27 dissipates
11.7² / 270 = 0.5 W in a 3 W part. C11 (47 µF) bypasses it down to about 26 Hz: 1/(2π · 47 µF · 130 Ω), where 130 Ω is R27 in parallel with the cathode's own 1/gm ≈ 250 Ω.

**Load.** For a pentode in class A the ideal load is about V_q / I_q = 237 / 0.041 = 5.8 k. The standard 5 k tap is the closest
choice and matches the datasheet. On the 5 k line the plate swings from 54 V (grid at 0 V, 78 mA) to 399 V (grid at −23 V, 9 mA):

P = (V_max − V_min)(I_max − I_min) / 8 = (399 − 54)(0.0777 − 0.0087) / 8 = **3.0 W** for a symmetrical grid swing,

with about 3 % second harmonic from the load line alone. Driving further, the full simulation gives:

![power](img/power.png)

| Condition (8 Ω load, 440 Hz) | Output |
|---|---|
| 5 % THD | 2.7 W |
| 10 % THD | 3.6 W |
| Everything on 10 (square wave) | 4.4 W |

So this is honestly a "4 W clean-ish, 4.5 W flat-out" amplifier at 120 V mains. That is what a 250 V winding and a 5Y3 give.
If you want the full 5 W, see §12.

**Output transformer.** Hammond 125DSE: 10 W, 70 mA maximum DC, primary 126.5 Ω, universal secondary. For a 5 k primary the
connections are BLU–BRN primary, BLK common, GRN 4 Ω, YEL 8 Ω, WHT 16 Ω (ORG unused). All three speaker impedances are brought
out to jacks so a 2×12 can be wired any way. The smaller 125CSE (60 mA) would also work; the DSE has more margin over the
43 mA idle current and a bigger core. Hammond rates the series 100 Hz–15 kHz ±1 dB; the low-E fundamental (82 Hz) is therefore
slightly rolled off, as in every small single-ended amp. The simulation assumes 14 H primary inductance, back-calculated
from that rating (**assumption**; Hammond's own 1 kHz small-signal figure is 4.5 H).

**Grid and screen.** R25 (220 k) is the grid leak, well under the 500 k maximum for cathode bias. R26 (5.6 k) at the socket stops
parasitic oscillation and limits grid current when the stage is overdriven. R28 (470 Ω, 2 W) does the same for the screen.

**Negative feedback.** R24 (22 k) from the 8 Ω tap to V3b's unbypassed cathode gives 6.8 dB of feedback (simulated), as in a 5F1
Champ. It lowers the output impedance a little and roughly halves residual hum. Lift one end of R24 for a looser,
louder amp. If the amp howls at first switch-on the feedback is positive: swap the BLU and BRN primary leads.

## 6. Preamp stages

All six triodes use 100 k plate loads. µ = 100 and r_a ≈ 65 k at these currents; stage gain is A = µ · R_L / (R_L + r_a) with R_L
the plate resistor in parallel with whatever follows.

![12ax7](img/loadline_12ax7.png)

| Stage | B+ | Plate | Cathode | Current | R_k / C_k | Gain | Notes |
|---|---|---|---|---|---|---|---|
| V1a input | 224 V | 153 V | 1.07 V | 0.71 mA | 1.5 k / 22 µF | 58 | Fender first stage |
| V1b drive 1 | 224 V | 159 V | 1.17 V | 0.65 mA | 1.8 k / 1 µF | 52 above 190 Hz, 29 below | partial bypass |
| V2a drive 2 | 230 V | 136 V | 0.77 V | 0.94 mA | 820 Ω / none | 42 | soft-clipping stage |
| V2b follower | 230 V | – | 137 V | 0.62 mA | 220 k load | 0.98 | DC coupled to V2a |
| V3a return | 237 V | 161 V | 1.13 V | 0.75 mA | 1.5 k / 22 µF | 58 (into the stack) | blackface stage |
| V3b driver | 237 V | 159 V | 1.18 V | 0.78 mA | 1.5 k / none | 24 open loop, 11 with NFB | feedback summing point |

**V1a.** R1 (1 M) sets the input impedance pedals and pickups expect. R2 (33 k) with the stage's Miller capacitance
(1.6 pF + 59 × 1.7 pF ≈ 100 pF plus wiring) rolls off at about 1/(2π · 33 k · 110 pF) = 44 kHz: radio stays out, the guitar is
untouched, and 33 k adds less hiss than Fender's 68 k. The stage accepts about ±1.1 V before its grid conducts, so a hot boost
pedal overdrives it softly, exactly as it would a Fender. C1 (22 µF) bypasses down to 9 Hz for full gain at all guitar frequencies.

**GAIN.** C2 (4.7 nF) into the 1 M pot is a 33 Hz high-pass. C19 (47 pF, "bright") across the upper part of the pot keeps the
treble from being lost in the pot's own resistance and V1b's Miller capacitance when GAIN is below maximum
(Deluxe Reverb value).

**V1b.** R5 (100 k) right at the grid softens grid-current clipping and prevents blocking distortion. C3 is only 1 µF: with
R_k ∥ (r_a + R_L)/(µ + 1) = 1.8 k ∥ 1.63 k = 860 Ω that puts the bypass corner at 190 Hz, so bass below that gets 5 dB less gain.
Together with C2 and C4 this trims the low end *before* it is clipped, which is the difference between a smooth overdrive and a
flabby one. The tone stack after the loop puts the bass back.

**Inter-stage divider.** R8 / R9 = 470 k / 22 k divides by 22.4 (−27 dB). V1b can swing about ±60 V; V2a clips at about ±1.2 V.
The divider is chosen so that V2a reaches its limit just before V1b reaches its own, so the two stages share the work and neither
is ever driven far into cut-off. C4 (10 nF) with 492 k is a 32 Hz high-pass.

**V2a and the follower.** V2a's cathode is unbypassed (local feedback: softer knee, gain 42). Its plate is DC-coupled to V2b's grid.
The follower's cathode sits a fraction of a volt above its grid, so on large positive swings the follower draws grid current
through V2a's plate load and rounds the peak: the tweed Bassman mechanism, and a large part of why the drive is smooth.
D1 (1N4007) stops the follower's grid from being dragged hundreds of volts positive of its cold cathode during warm-up.
R13 (220 k) keeps the follower current low so its plate has enough voltage across it.

## 7. The effects loop

- **Send level.** V2a's plate cannot swing more than about ±60 V. C5 / R14 / R15 divide the follower's output by 101, so the send
  can never exceed about **±0.6 V** however the amp is set (simulated 0.58–0.77 V peak at full drive). Clean playing is 30–200 mV.
  That is guitar level; no pedal will be overloaded.
- **Send impedance.** R15 ∥ (R14 + follower) ≈ **1 kΩ**. With 5 m of cable (≈ 500 pF) the corner is 320 kHz.
- **Independence.** The send is taken before BASS, MIDDLE, TREBLE, SHIFT and MASTER. None of them can change it.
- **Return.** 1 MΩ (R16), then V3a with the same headroom as the amp's own input (±1.1 V).
- **Normalling.** J3's switch contact carries the send to the return when nothing is plugged into RETURN. The SEND jack is always
  live, so it doubles as a tuner or recording output.
- C5 (100 nF) with 101 k is a 16 Hz high-pass.

Because the return side has the gain of a complete small amplifier, noise from pedals in the loop is amplified as it
would be in front of an amp. That is the price of an instrument-level loop; a line-level loop would be quieter but would
overload pedals.

## 8. Gain structure and touch response

| | Small-signal gain |
|---|---|
| Input to send, GAIN at 10 | 34.9 dB (× 56) |
| Return to speaker (8 Ω), tone controls at 5, MASTER at 10 | 37.5 dB (× 75) |

![touch](img/preamp_touch.png)

Send signal for a 330 Hz input (simulated):

| GAIN | 20 mV in | 50 mV in | 150 mV in | 400 mV in |
|---|---|---|---|---|
| 3 | 31 mV, 0.1 % THD | 77 mV, 0.2 % | 0.23 V, 0.7 % | 0.51 V, 12 % |
| 6 | 0.21 V, 0.8 % | 0.48 V, 6 % | 0.60 V, 34 % | 0.56 V, 42 % |
| 10 | 0.58 V, 26 % | 0.64 V, 43 % | 0.73 V, 57 % | 0.77 V, 60 % |

Read across a row to see what the guitar's volume knob does: at GAIN 6 a single coil played hard (150 mV) is well into overdrive,
and rolling the guitar back to a third of that is nearly clean. Distortion rises gradually over a 20 dB range of input level
rather than switching on. With GAIN at 3 the preamp is clean for anything short of a boosted humbucker, and any overdrive then
comes from the 6V6 when MASTER is high.

With MASTER at 10 and a clean preamp, about 0.12 V at the return drives the power stage to full output.

![freq](img/freq.png)

## 9. Tone stack and SHIFT

![tone](img/tonestack.png)

Fender AB763 values: slope resistor R20 100 k, treble C7 250 pF, bass C8 100 nF, 250 k treble and bass pots, driven directly from
V3a's plate (source impedance ≈ 38 k, as in the original). Two changes:

- **MIDDLE is 25 k** instead of 10 k (6.8 k fixed in many Fenders). At 10 the scoop is only 6–7 dB deep; at 0 it is a deep notch.
- **SHIFT** changes the mid capacitor. C9 (10 nF) is always in circuit; the switch adds C20 (15 nF) and then C21 (33 nF).

| SHIFT | Mid capacitance | Scoop centre (simulated, Mid 3) |
|---|---|---|
| HI | 10 nF | 845 Hz |
| MID | 25 nF | 530 Hz |
| LO | 58 nF | 355 Hz |

LO is the classic blackface scoop. HI moves the dip up towards 800–900 Hz, which fattens the low mids and sounds closer to a
tweed or British voicing. R35 and R36 (10 M) keep the switched capacitors charged so the switch does not pop; in steady state
there is no voltage across the open contacts.

A three-position switch was chosen over a pot because the stack has no single component that moves the scoop frequency
without also changing its depth and the overall level; switching the capacitor does it cleanly.

The stack loses about 18 dB at 1 kHz with the controls at 5; V3a's gain of 58 (35 dB) makes that up.

## 10. Heaters, grounding and hum

- Heaters: AC, tightly twisted pair, elevated to +43 V, artificial centre tap. The pair runs behind the socket row, against the
  chassis, away from the board.
- Ground: one bus wire along the front edge of both boards. Every stage returns to it in signal order, the reservoir capacitor and
  the HV centre tap join at the far (power) end, and the bus is bonded to the chassis at exactly one place: the input jack.
  All rear-panel jacks are insulated from the chassis so they cannot form a second bond.
- Safety earth: the IEC earth pin goes to its own bolt on the rear panel, with only the transformer's static shield under the
  same bolt.
- The toroid sits at the far end of the chassis from V1 and inside the chassis, where its (already small) stray field is
  shielded from the tubes by the aluminium deck.
- The four high-impedance grid runs (input jack to V1a, GAIN to V1b, RETURN to V3a, MASTER to V3b) are shielded cable, shield
  grounded at the pot or jack end only. With three in-phase gain stages in a row this is what keeps the preamp stable.

Estimated hum: 36 mV p-p on the plate supply is attenuated by the pentode's plate resistance working against the load
(5 k / (≈50 k + 5 k)), and 1.2 mV p-p on the screen is multiplied by the screen transconductance. Both are more than 60 dB
below full output before feedback. This is an estimate, not a measurement.

## 11. Mechanical and thermal

- Chassis: Hammond 1444-32, 17 × 10 × 3 in aluminium (431.8 × 254 × 76.2 mm, 1.3 mm wall), with 1434-30 bottom plate.
- Finished head: about 470 mm wide, 270 mm deep, 105 mm to the top of the cheeks plus the tubes (about 85 mm above the deck).
- The front 114 mm of the top is covered by a 6.4 mm wood deck; it hides the board stand-off screws. The tubes stand 38 mm behind
  its edge on bare aluminium; the nearest glass (6V6, 5Y3) is about 20 mm from the wood. Chamfer that edge. If your finish is
  heat-sensitive, increase the gap by trimming the deck.
- Wood on the front is a 3.2 mm fascia so that standard 3/8 in pot bushings still reach through (9.5 mm bushing, 4.5 mm of
  panel). That is why the pots are CTS 450 series (9.5 mm bushing) and the input jack is the long-bushing Switchcraft L12A;
  Alpha pots (6.5 mm bushing) would not reach.
- The 1.3 mm aluminium top carries about 3 kg of iron. The wood deck and cheeks stiffen it; if the top flexes when you press
  between the transformers, add a strip of aluminium angle underneath, behind the socket row.
- 6V6 dissipation 9.75 W + 2.8 W heater, 5Y3 10 W heater + about 2 W, all above the deck in free air. Nothing inside the chassis
  dissipates more than 0.5 W except the toroid.

## 12. Options

| Option | Effect | Check |
|---|---|---|
| GZ34 / 5AR4 in place of the 5Y3 (plug-in) | B+0 rises to about 304 V, 4.5 W at 5 % THD, 6.3 W flat-out (simulated) | Plate dissipation becomes about 13 W: use a 14 W tube (JJ 6V6S) and change R27 to 330 Ω. Not the baseline. |
| Lift R24 | No feedback: about 7 dB more gain after the loop, looser bass, more hum | – |
| C3 22 µF | Full-range gain in V1b: fatter, flabbier overdrive | – |
| Remove C19 | Darker at low GAIN settings | – |
| 6.8 k fixed resistor in place of P4 | Stock blackface mids | – |

## 13. Verification done, and what is not verified

- The KiCad schematic passes ERC with no violations, and its netlist was compared automatically with the simulated netlist:
  all 57 shared resistors and capacitors connect the same nodes.
- Both turret-board layouts were checked the same way: every part on a board sits between the two nets it has in the simulation.
- The 6V6 model reproduces the datasheet point (250 V, 250 V, −12.5 V → 44.8 mA vs 45 mA).
- **Not verified:** nothing has been built or measured. The tube models are behavioural; grid-current and overdrive behaviour in
  particular are approximations. The output transformer's inductance is assumed. Sound is a matter of taste and of the speaker.
- **Mechanical dimensions** come from manufacturer drawings, except those listed as unverified in `BUILD.md` §2; check each
  template against the part in your hand before cutting.
