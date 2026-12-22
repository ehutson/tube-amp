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
| Buffered FX loop (revised: after the tone stack, ahead of MASTER) | Tone stack driven by V2a; its output is buffered by a cathode follower that feeds the send; MASTER follows the return | The loop sees the fully voiced preamp signal (drive and EQ), and MASTER does not change the send level. The tone controls now do (see §7). |
| Pedal friendly input and loop | 1 MΩ input, Fender-standard first stage; loop at instrument level (about 1 V peak maximum, 1.5 kΩ source, 1 MΩ return that stays clean to 2 V peak) | Pedals see roughly what they see in front of an amp, at both places. |
| Sensitive to guitar volume | Three cascaded triodes that each clip gently, not one that clips hard; 47 pF bright cap on GAIN | Clipping starts gradually (see §8) and the top end does not disappear when the guitar is turned down. |
| Smooth, Fender-like drive; little clean headroom needed | Warm-biased 100 k / 1.5–1.8 k stages, large grid stoppers, bass trimmed before clipping | No cold clippers, no blocking distortion. |
| Bass / Middle / Treble + adjustable mid scoop | Blackface-value FMV stack, 25 k mid pot, 3-position SHIFT switch on the mid capacitor | Scoop centre 375 / 565 / 895 Hz. |
| Gain + master | GAIN between stages 1 and 2, MASTER after the loop return | |
| Tubes centre stage, wood wrap | Five tubes in a row on a bare aluminium "hot deck", toroid on the deck under a black steel cover, wood deck / fascia / cheeks everywhere else | |

Tube complement: 3 × 12AX7, 1 × 6V6GT, 1 × 5Y3GT.

## 2. Signal path

```
INPUT -> V1a -> GAIN -> V1b -> /22 -> V2a -> BASS/MID/TREBLE + SHIFT -> V2b (cathode follower) -> /32 -> FX SEND
FX RETURN -> V3a -> MASTER -> V3b -> 6V6GT -> OT10SE -> 4 / 8 / 16 ohm selector -> 2 speaker jacks
```

Everything that shapes the sound (three gain stages and the tone stack) sits ahead of the loop; the return side is a
recovery stage, the MASTER control, and a Champ-style driver and power tube. With nothing plugged into the loop the
RETURN jack's switch contact normals the send into the return.

**Why the loop is here.** The first version of this design took the send ahead of the tone stack so that the EQ could not
change the send level. The loop was then moved, at the builder's request, to the conventional position: after the tone
stack, ahead of the master volume. What that changes:

| | Loop before the tone stack (first version) | Loop after the tone stack (this version) |
|---|---|---|
| Signal at the send | Overdriven preamp, not yet equalised | Finished preamp sound: drive and EQ |
| Tone controls | Act on whatever returns from the pedals; do not change the send level | Act before the pedals; change the send level by up to ±10 dB |
| MASTER | Does not change the send level | Does not change the send level |
| Extra parts | – | Follower needs its own bias network (C22, R39, R40); return stage loses its bypass capacitor |

The tone stack still follows all of the preamp clipping, so SHIFT and the EQ shape the overdrive exactly as before.

## 3. The power transformer decides the rectifier

Antek AS-05TC250, from Antek's datasheet and test sheet (https://www.antekinc.com/content/AS-05TC250.pdf):

| Winding | Rating | Use here | Load |
|---|---|---|---|
| 2 × 115 V primary (BLK/RED) | – | in parallel for 120 V | |
| 2 × 250 V (YEL/WHT), 136 Ω each | 70 mA (product page) | in series = 250-0-250 V for the 5Y3 | 49 mA DC = 56 mA rms per winding |
| 6.3 V (BRN/BRN) | 2 A | all heaters + pilot lamp | 1.50 A |
| 6.3 V with 5 V tap (GRN / ORG / BLU) | 2 A | 5 V tap for the 5Y3 filament | 2.0 A |
| static shield (PUR) | | to safety earth | |

Antek's test data: 259 V unloaded and 248 V at 80 mA (windings paralleled) with 120 V on the primary;
primary resistance 22 Ω per winding.

**Heater budget (6.3 V winding):** 3 × 0.30 A (12AX7) + 0.45 A (6V6GT) + 0.15 A (#47 lamp) = **1.50 A of 2 A**.

**Rectifier filament:** the 5Y3GT needs 5 V at 2.0 A, the tap is rated 2 A. It is the only load on that winding, which
floats at B+ potential (that is why the rectifier needs its own winding, and why this transformer makes the tube
rectifier possible).

**HV current:** 43.3 mA (6V6 cathode) + 1.4 mA (V1) + 1.8 mA (V2) + 1.3 mA (V3) + 0.9 mA (bleeder) = **48.7 mA DC**.
The winding rating is an rms figure and a capacitor-input rectifier draws its current in short pulses, so the number to compare
is the simulated **56 mA rms per winding against 70 mA** (80 %), not the DC current.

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
| B+5 | 223 V | V1 | R32 4.7 k, C17 20 µF |

Checks by hand:

- Choke voltage drop: 48.7 mA × 190 Ω = 9.3 V (simulated 263.3 − 254.1 = 9.2 V).
- Choke filter at 120 Hz: X_L = 2π·120·10 = 7.54 kΩ, X_C(47 µF) = 28 Ω, attenuation 7540/28 ≈ 267. 10.7 V p-p / 267 = 40 mV p-p
  (simulated 36 mV).
- R29: (2.2 mA screen + 4.5 mA preamp + 0.9 mA bleeder) × 1 k = 7.6 V. R30: 4.5 mA × 2.2 k = 9.8 V. R31: 3.2 mA × 2.2 k = 7.0 V.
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
follower, whose cathode sits at 97 V: heater-to-cathode 97 − 43 = 54 V against a 180 V limit for a 12AX7.
R37/R38 (100 Ω each, on the pilot lamp lugs) form the artificial centre tap of the 6.3 V winding, which has no tap of its own.

**Fuses.** F1 (mains, in the IEC inlet): 50 VA / 120 V = 0.42 A; T 1 A slow-blow rides through the toroid's inrush.
F2 (T 250 mA slow) is in the high-voltage centre tap and protects the transformer if the rectifier or a filter cap shorts.

**Power switch.** SW1 is a DPST that opens live and neutral together, so T1 is fully disconnected when it is off, even on an outlet wired with
live and neutral swapped. F1 stays in the live, ahead of the switch. The safety earth is never switched. The inlet itself is still live while the
cord is plugged in, and the filter capacitors still need time to drain.

**No standby switch.** With under 400 V on 500 V capacitors it has nothing to protect, and standby switches cause more
failures than they prevent.

## 5. Power stage

![6v6](img/loadline_6v6.png)

| Quantity | Value | Limit |
|---|---|---|
| Plate to cathode | 237 V | 315 V (6V6GT design centre) |
| Screen to cathode | 234 V | 285 V |
| Cathode voltage / R27 | 11.7 V / 270 Ω | |
| Cathode current | 43.3 mA | OT rated 60 mA |
| Plate current / screen current | 41.1 mA / 2.2 mA | |
| Plate dissipation | **9.75 W** | 12 W (6V6GT), 14 W (6V6GTA, JJ 6V6S) |
| Screen dissipation | 0.5 W | 2 W |

**Bias.** Cathode bias, so no adjustment and no bias supply. R27 = V_k / I_k: the datasheet point (−12.5 V, 45 mA + 4.5 mA screen)
would want 250 Ω; with 20 V less supply than the datasheet assumes, 270 Ω settles at 11.7 V and 43 mA. R27 dissipates
11.7² / 270 = 0.5 W in a 3 W part. C11 (47 µF) bypasses it down to about 26 Hz: 1/(2π · 47 µF · 130 Ω), where 130 Ω is R27 in parallel with the cathode's own 1/gm ≈ 250 Ω.

**Why R27 and C11 are on the power board.** About 43 mA of cathode current flows through them, and it carries the full
audio signal. On the power board their ground end lands next to C12/C13, where the output stage's current returns anyway; on the
main board that current would flow along the preamp's ground bus. The power board also keeps R27's 0.5 W away from the
preamp parts. Wire #47 from V4 pin 8 to K6 is about 5 cm, which makes no difference at a cathode. The costs are small: C11
sits warm, under V5 and next to R27, but it sees 11.7 V on a 63 V rating, so it should still last decades. K6 also sits
next to the B+ caps, so probe it with care.

**Load.** For a pentode in class A the ideal load is about V_q / I_q = 237 / 0.041 = 5.8 k. The standard 5 k tap is the closest
choice and matches the datasheet. On the 5 k line the plate swings from 54 V (grid at 0 V, 78 mA) to 399 V (grid at −23 V, 9 mA):

P = (V_max − V_min)(I_max − I_min) / 8 = (399 − 54)(0.0777 − 0.0087) / 8 = **3.0 W** for a symmetrical grid swing,

with about 3 % second harmonic from the load line alone. Driving further, the full simulation gives:

![power](img/power.png)

| Condition (8 Ω load, 440 Hz) | Output |
|---|---|
| 5 % THD | 2.8 W |
| 10 % THD | 3.9 W |
| Everything on 10 (square wave) | 5.2 W |

So this is honestly a "3 W clean, 4 W clean-ish, 5 W flat-out" amplifier at 120 V mains. That is what a 250 V winding and a 5Y3 give.
If you want the full 5 W, see §12.

**Output transformer.** Musical Power Supplies OT10SE in HC87 covers: 12 VA, 60 mA maximum DC, 450 V DC maximum, primary taps for 5 k and 7 k,
secondary taps for 4, 8 and 16 Ω. It runs here at 43 mA and 254 V. The first version of the design used a Hammond 125DSE (10 W, 70 mA).

| Lead | Use |
|---|---|
| Brown (5 k tap) | V4 plate |
| Red (end of the primary) | B+1 |
| Blue (7 k tap) | not used; insulated, because it swings about 1.2 times as far as the plate (to roughly 500 V) |
| Black | secondary common, grounded |
| Green / yellow / orange | 4 / 8 / 16 Ω, to SW3 |

- **5 k, not 7 k.** With the 7 k tap 3.5 W comes with 10.5 % distortion instead of 7 %, and the flat-out power is lower.
- **Red and brown are swapped on purpose.** The maker's drawing labels red as the plate lead and puts phase dots on red and black. Wired that way
  the yellow tap would be in opposite phase to the plate and the feedback through R24 would be positive: the simulation then howls at about 1 kHz with
  MASTER at 0. With brown on the plate the yellow tap follows the plate and the feedback is negative. The drawing is of the standard OT10SE and
  the dots are **unverified** on the HC87, so BUILD.md connects the feedback last.
- **Bass.** The maker rates it ±1 dB from 82 Hz. That works out to roughly 9 H of primary inductance, which the simulation uses (**estimate**; the winding
  resistances are not published either, so the Hammond's stand in). Feedback keeps the low E (82 Hz) level with the midrange, but the 6V6 has to
  supply the magnetising current, so low notes distort sooner: at 82 Hz the simulation gives 1.5 W at 9 % THD and 2.3 W at 14 %. The 440 Hz figures above do
  not show this. It is normal for a small single-ended amp.

The three secondary taps go to a slide switch (SW3) whose common feeds two speaker jacks wired in parallel, so a 2×12 can be wired any way and two
cabinets can be connected (see "Speaker outputs" below).

**Grid and screen.** R25 (220 k) is the grid leak, well under the 500 k maximum for cathode bias. R26 (5.6 k) at the socket stops
parasitic oscillation and limits grid current when the stage is overdriven. R28 (470 Ω, 2 W) does the same for the screen.

**Speaker outputs.** SW3 is a Switchcraft 11D1049X three-position, two-pole slide switch rated 3 A / 125 VAC (data sheet); the
largest speaker current here is √(5 W / 4 Ω) = 1.1 A rms, about 9 V rms on the 16 Ω tap. Each pole has four lugs and a slider that
bridges lugs 1–2, 2–3 or 3–4, so one pole cannot select three taps on its own: pole A does 4 Ω (A1–A2), pole B does 8 Ω (B2–B3)
and 16 Ω (B3–B4), with A2 and B3 linked as the common. In every position exactly one tap reaches the common, and no position
joins two taps (A3, A4 and B1 are unused). Slider up = 4 Ω, centre = 8 Ω, down = 16 Ω. J4 and J5 are in parallel, so two cabinets see the same voltage and the amplifier
sees their impedances in parallel: set SW3 to the combined value (two 16 Ω cabinets → 8 Ω, two 8 Ω cabinets → 4 Ω; one cabinet →
its own impedance). Assume the switch opens the circuit (or briefly joins two taps) while it moves, so change it only with the amp off or MASTER at zero: a
pentode output stage must never run without a load. The sleeves and the black common lead are grounded.

**Safety load.** R41 (470 Ω, 2 W) is wired permanently from the 16 Ω tap to common, so the transformer still sees a load
(about 150 kΩ reflected to the primary instead of an open circuit) while SW3 is between positions or if a speaker lead falls out.
It is a backstop that limits the flyback voltage, not permission to play without a speaker. It takes 16/470 = 3 % of the output
power (0.15 dB) on every selector setting and dissipates under 0.2 W at full output. It is **not in the simulation**; the
power figures above are without it.

**Negative feedback.** R24 (22 k) from the 8 Ω tap to V3b's unbypassed cathode gives 6.8 dB of feedback (simulated), as in a 5F1
Champ. It is taken from the yellow lead at SW3 lug B2, not from the jacks, so the feedback is the same whichever
impedance is selected. R24 sits on V3's socket (pin 8) so the wire from the selector does not have to cross the board. It lowers the output impedance a little and roughly halves residual hum. Lift one end of R24 for a looser,
louder amp. If the amp howls when R24 is connected, at any MASTER setting, the feedback is positive: swap T2's red and brown leads.

## 6. Preamp stages

All six triodes use 100 k plate loads. µ = 100 and r_a ≈ 65 k at these currents; stage gain is A = µ · R_L / (R_L + r_a) with R_L
the plate resistor in parallel with whatever follows.

![12ax7](img/loadline_12ax7.png)

| Stage | B+ | Plate | Cathode | Current | R_k / C_k | Gain | Notes |
|---|---|---|---|---|---|---|---|
| V1a input | 223 V | 153 V | 1.07 V | 0.71 mA | 1.5 k / 22 µF | 58 | Fender first stage |
| V1b drive 1 | 223 V | 159 V | 1.17 V | 0.65 mA | 1.8 k / 1 µF | 52 above 190 Hz, 29 below | partial bypass |
| V2a drive 2 / tone driver | 230 V | 136 V | 0.77 V | 0.94 mA | 820 Ω / none | 28 (into the stack) | soft-clipping stage |
| V2b send follower | 230 V | – | 97 V | 0.81 mA | 1 k bias + 120 k load | 0.97 | AC coupled, bootstrapped grid leak |
| V3a return | 237 V | 182 V | 1.48 V | 0.55 mA | 2.7 k / none | 20 | clean to 2 V peak in |
| V3b driver | 237 V | 159 V | 1.09 V | 0.78 mA | 1.5 k / none | 24 open loop, 11 with NFB | feedback summing point |

**V1a.** R1 (1 M) sets the input impedance pedals and pickups expect. R2 (33 k) with the stage's Miller capacitance
(1.6 pF + 59 × 1.7 pF ≈ 100 pF plus wiring) rolls off at about 1/(2π · 33 k · 110 pF) = 44 kHz: radio stays out, the guitar is
untouched, and 33 k adds less hiss than Fender's 68 k. The stage accepts about ±1.1 V before its grid conducts, so a hot boost
pedal overdrives it softly, exactly as it would a Fender. C1 (22 µF) bypasses down to 9 Hz for full gain at all guitar frequencies.

**GAIN.** C2 (4.7 nF) into the 1 M pot is a 33 Hz high-pass. C19 (47 pF, "bright") across the upper part of the pot keeps the
treble from being lost in the pot's own resistance and V1b's Miller capacitance when GAIN is below maximum
(Deluxe Reverb value). C19 runs from lug 3 (input) to lug 2 (wiper). Turning GAIN down puts a large resistance above the
wiper, and with V1b's ~100 pF input capacitance that would dull the highs. C19 lets them past that resistance at nearly
full level while the lows and mids are attenuated. With a few hundred kΩ above the wiper it acts from about 4–7 kHz up.
The lower GAIN is set, the stronger the lift, and at GAIN 10 the cap is shorted and does nothing.

**V1b.** R5 (120 k) right at the grid softens grid-current clipping and prevents blocking distortion. C3 is only 1 µF: with
R_k ∥ (r_a + R_L)/(µ + 1) = 1.8 k ∥ 1.63 k = 860 Ω that puts the bypass corner at 190 Hz, so bass below that gets 5 dB less gain.
Together with C2 and C4 this trims the low end *before* it is clipped, which is the difference between a smooth overdrive and a
flabby one. The tone stack that follows the clipping stages puts the bass back.

**Inter-stage divider.** R8 / R9 = 470 k / 22 k divides by 22.4 (−27 dB). V1b can swing about ±60 V; V2a clips at about ±1.2 V.
The divider is chosen so that V2a reaches its limit just before V1b reaches its own, so the two stages share the work and neither
is ever driven far into cut-off. C4 (10 nF) with 492 k is a 32 Hz high-pass.

**V2a.** The cathode is unbypassed (local feedback: softer knee). Its plate drives the tone stack directly, as the second
stage does in a blackface Fender. Loaded by the stack its gain is 28; its output impedance is about
100 k ∥ (r_a + (µ+1)·R12) = 100 k ∥ 148 k = 60 kΩ, a little higher than the 38 kΩ of a bypassed Fender stage.

**V2b, the send follower.** The tone stack's output (the TREBLE wiper) is a high-impedance point, 100 kΩ or more
at some settings, and cannot drive a cable. V2b buffers it. Because the wiper sits at 0 V DC the follower has to be
AC-coupled and biased on its own:

- C22 (10 nF) couples the wiper to the grid.
- R40 (1 k) between cathode and the tap sets the bias: I = V_gk / R40 ≈ 0.81 V / 1 k = 0.81 mA.
- R13 (120 k) from the tap to ground is the load: the cathode sits at 0.81 mA × 121 k = 97 V, leaving 132 V across the tube.
- R39 (1 M) returns the grid to the tap, not to ground. The tap follows the signal (gain 0.97), so only 3 % of the signal
  appears across R39 and the stack sees more than 20 MΩ. The tone stack is therefore loaded less than in a Fender, where
  it works into a 1 M volume pot.

The follower passes about ±30 V cleanly. On the negative half-cycle it can only pull down as far as its 0.81 mA standing
current allows into 120 k ∥ 48.5 k, about −28 V; beyond that it rounds off. That only happens with GAIN near maximum
and the tone controls well above 5, where the signal is already a clipped waveform.

D1, the protection diode of the first version's DC-coupled follower, is gone: the grid is now tied to its own cathode
through R39 and R40 and cannot be pulled away from it at switch-on.

**Why the output comes from the cathode.** The reason is impedance, not phase. The only loop where polarity matters is the
global feedback, from the OT back to V3b, and it starts after the return. An extra inversion ahead of the send would only flip
the absolute polarity at the speaker. A plate-output stage would not do the job here:

- *Output impedance.* A 12AX7 plate stage has 40–60 kΩ of output impedance, barely better than the wiper itself. The follower's
  is about 1/gm, well under 1 kΩ (1.5 kΩ after the send divider), so cable and pedal inputs do not load it.
- *Gain.* A plate stage would add about ×50 to a signal that is already clipped, far past guitar level. The follower adds none.
- *Load on the stack.* Whatever follows the stack connects from the wiper to ground and forms a divider with the stack's
  100–250 kΩ source impedance. That source impedance changes with frequency and with the knob settings, so a load
  changes the shape of the curves, not just the level. A plate stage's grid leak goes to ground, so the stack sees the whole
  1 MΩ, which is what a Fender stack normally drives, so stock curves. The follower's R39 is bootstrapped (see above) and looks like more
  than 20 MΩ, so the stack is loaded a little less than stock. The larger difference is Miller capacitance. A plate
  stage with a gain of 50 shows about 100 pF at its grid, which against the stack's source impedance rolls off treble from about
  6–16 kHz depending on the settings. The follower's plate is at AC ground and its cathode follows the grid, so its input capacitance
  is a few pF.

**V3a, return recovery.** R19 (2.7 k) is not bypassed. That sets the gain to
µ·R_L / (R_L + r_a + (µ+1)·R19) = 100 × 91 k / (91 k + 65 k + 273 k) ≈ 21 (simulated 20) and gives the return a wide
linear range: simulated distortion is 0.5 % at 0.3 V peak, 1.6 % at 1 V and 3.8 % at 2 V. The gain of 20 makes up most
of the 30 dB lost in the send divider. C6 (22 nF) into the 1 M MASTER pot is a 7 Hz high-pass.

## 7. The effects loop

- **Send level.** C5 / R14 / R15 divide the follower's output by 32. With the tone controls at 5 the send peaks at about
  **1 V** with GAIN at 10 and a hot input (simulated 0.8–1.0 V); with every tone control at 10 it can reach 1.5 V. Clean
  playing is 10–200 mV. That is guitar level; pedals that are happy in front of an amp are happy here.
- **Send impedance.** R15 ∥ (R14 + follower) ≈ **1.5 kΩ**. With 5 m of cable (≈ 500 pF) the corner is above 200 kHz.
- **What changes the send level.** GAIN and the guitar, as before, and now also BASS, MIDDLE, TREBLE and SHIFT: turning one
  tone control from 5 to 10 raises the level in its band by about 3 dB (MIDDLE), 7 dB (BASS, at 82 Hz) or 12 dB (TREBLE, at 5 kHz),
  and with all three at 0 the stack passes
  almost nothing (that is how a Fender stack behaves). MASTER does not affect the send; it is after the return.
- **Return.** 1 MΩ (R16), then V3a, clean up to about 2 V peak (see §6).
- **Normalling.** J3's switch contact carries the send to the return when nothing is plugged into RETURN. The SEND jack is always
  live, so it doubles as a tuner or recording output that carries the complete preamp sound.
- C5 (100 nF) with 48.5 k is a 33 Hz high-pass.

The return side has a gain of 177 to the speaker with MASTER at 10, so noise from pedals in the loop is amplified much as it
would be in front of a clean amp; in normal use MASTER is well below 10 and attenuates that noise with the signal.
That is the price of an instrument-level loop; a line-level loop would be quieter but would overload pedals.

**Stability.** V2b (before the loop) and V3a/V3b (after it) are in different bottles, and the follower's grid lead and
the tone-stack output are shielded, so the 45 dB of gain after the return cannot couple back into the high-impedance
tone-stack output.

## 8. Gain structure and touch response

| | Small-signal gain |
|---|---|
| Input to send, GAIN at 10, tone controls at 5 | 27.6 dB (× 24) |
| Return to speaker (8 Ω), MASTER at 10 | 44.9 dB (× 177) |

The product of the two is the same as in the first version (the tone stack's loss simply moved from the return side to the
send side), so the amp as a whole has the same gain and the same feel.

![touch](img/preamp_touch.png)

Send signal for a 330 Hz input, tone controls at 5 (simulated):

| GAIN | 20 mV in | 50 mV in | 150 mV in | 400 mV in |
|---|---|---|---|---|
| 3 | 13 mV, 0.1 % THD | 31 mV, 0.2 % | 94 mV, 0.6 % | 0.24 V, 2.6 % |
| 6 | 84 mV, 0.5 % | 0.20 V, 1.7 % | 0.43 V, 25 % | 0.50 V, 49 % |
| 10 | 0.36 V, 11 % | 0.48 V, 39 % | 0.52 V, 65 % | 0.73 V, 73 % |

The THD figures at high drive are larger than a listener would expect because the tone stack, which now sits ahead of the send,
attenuates the 330 Hz fundamental more than its harmonics.

Read across a row to see what the guitar's volume knob does: at GAIN 6 a single coil played hard (150 mV) is well into overdrive,
and rolling the guitar back to a third of that is nearly clean. Distortion rises gradually over a 20 dB range of input level
rather than switching on. With GAIN at 3 the preamp is clean for anything short of a boosted humbucker, and any overdrive then
comes from the 6V6 when MASTER is high.

With MASTER at 10 and a clean preamp, about 40 mV peak at the return drives the power stage to its 5 % THD point.

![freq](img/freq.png)

## 9. Tone stack and SHIFT

![tone](img/tonestack.png)

Fender AB763 values: slope resistor R20 91 k (100 k in the original), treble C7 250 pF, bass C8 100 nF, 250 k treble and bass pots, driven directly from
V2a's plate (source impedance ≈ 60 k; 38 k in the original, which shifts the curves only slightly). Two changes:

- **MIDDLE is 25 k** instead of 10 k (6.8 k fixed in many Fenders). At 10 the scoop is only 6–7 dB deep; at 0 it is a deep notch.
- **SHIFT** changes the mid capacitor. C9 (10 nF) is always in circuit; the switch adds C20 (15 nF) and then C21 (33 nF).

| SHIFT | Mid capacitance | Scoop centre (simulated, Mid 3) |
|---|---|---|
| HI | 10 nF | 895 Hz |
| MID | 25 nF | 565 Hz |
| LO | 58 nF | 375 Hz |

LO is the classic blackface scoop. HI moves the dip up towards 800–900 Hz, which fattens the low mids and sounds closer to a
tweed or British voicing. R35 and R36 (3 M) keep the switched capacitors charged so the switch does not pop; in steady state
there is no voltage across the open contacts.

**Values from stock.** R5, R13 and R20 were 100 k and R35/R36 10 M in the first version of the design. They were changed to
120 k, 120 k, 91 k and 3 M to use resistors the builder already had, and the whole amp was re-simulated:

| Part | Change | Simulated effect |
|---|---|---|
| R5 (V1b grid stopper) | 100 k → 120 k | None measurable. Anything from about 68 k to 150 k works. |
| R13 (V2b load) | 100 k → 120 k | Follower runs at 0.81 mA instead of 0.87 mA, cathode at 97 V instead of 88 V. Gain (0.97) and clean swing (about −28 V) unchanged. |
| R20 (slope resistor) | 100 k → 91 k | Scoop centres 2–6 % higher (355 / 548 / 868 → 377 / 564 / 894 Hz), stack loss at 1 kHz 0.2 dB lower, tone curves within 0.5 dB. A 120 k part would move the scoop about 8 % lower. |
| R35/R36 (bleeders) | 10 M → 3 M | Under 0.1 dB on the tone curves; the switched capacitors still sit at 0 V when open. 1 M still works (0.8 dB). |

All other supply and plate voltages moved by less than 0.4 V, and the gain to FX SEND by less than 0.1 dB. The five plate loads
(R3, R6, R11, R18, R22) stay at 100 k, because they set the stages' gain and operating points.

A three-position switch was chosen over a pot because the stack has no single component that moves the scoop frequency
without also changing its depth and the overall level; switching the capacitor does it cleanly.

From V2a's plate to the TREBLE wiper the stack loses 13.3 dB at 1 kHz with the controls at 5. The plots show the response from
V2a's grid to the wiper, i.e. including V2a's gain.

**What C7 does.** C7 is the only path from V2a's plate to the top of the TREBLE pot. The bass and middle sections sit on the
other side of R20. Being small, C7 passes mostly upper mids and treble, and the TREBLE wiper blends that path (near 10) with the
bass/mid path (near 0). Into the 250 k pot its corner is about 1/(2π · 250 k · 250 pF) ≈ 2.5 kHz. Because C7 carries the
highs, BASS and MIDDLE also change how much treble gets through, as in any Fender stack.

**Why C7 and C19 are silver mica.** Below about 1 nF, film capacitors are hard to get at 500 V: polyester and polypropylene
start around 1 nF, and polystyrene is scarce. The choice is silver mica or ceramic. Silver mica holds ±5 % and barely
drifts with temperature, which matters for a 250 pF treble cap and a 47 pF bright cap, where a few pF moves the response.
Ordinary ceramics (other than C0G/NP0) change value with voltage and temperature and can be microphonic. The 500 V rating
covers C7, which sits on V2a's plate at 136 V. These are also the parts Fender used in the same places. A 500 V C0G
ceramic would work just as well.

## 10. Heaters, grounding and hum

- Heaters: AC, tightly twisted pair, elevated to +43 V, artificial centre tap. The pair runs behind the socket row, against the
  chassis, away from the board.
- Ground: one bus wire along the front edge of both boards. Every stage returns to it in signal order, and the bus is bonded to
  the chassis at exactly one place: the input end. The layout follows Blencowe, *Designing Valve Guitar Amplifiers*, ch. 14
  (`docs/Grounding.pdf`):
  - The HV centre tap goes straight to C12's negative turret, so the rectifier charging pulses stay in the T1–V5–C12 loop and
    never flow along the bus (fig. 14.10).
  - MASTER's ground (V3b's grid reference) and the speaker common both land on the bus at R23, V3b's cathode, which is where
    the feedback is applied (figs. 14.13, 14.18). The speaker common runs beside the NFB wire.
  - The FX jack sleeves (J2 linked to J3) land on the bus at R19, V3a's cathode: J3 is V3a's grid reference, with 45 dB of gain
    behind it. Their wire runs beside the shielded return cable. Any ground-loop current from external pedal power then
    enters the bus at R19 rather than through the can's ground lug, which carries the filter return currents.
  - The can (C14–C17) has a single ground lug, so C14's screen-supply return shares wire 18 to the input end with the preamp
    filters. Wire 18 is 18 AWG to keep that shared impedance low (the book's fallback for can caps). Moving C14 to a separate
    cap on the power board would be the cleaner fix if hum or instability shows up.
  There the bond is made twice over, by the input jack's bushing and by a soldered wire to a lug clamped under the board
  stand-off next to it. The jack nut clamps through the wood fascia and can work loose as the wood moves; the guitar's strings
  must not lose their connection to safety earth when it does.
  All rear-panel jacks are insulated from the chassis so they cannot form a second bond.
- Safety earth: the IEC earth pin goes to its own bolt on the rear panel, with only the transformer's static shield under the
  same bolt.
- The toroid sits at the far end of the chassis from V1, on the deck in an Antek CA-003 steel cover, which adds some shielding to its
  (already small) stray field. The cover and its plate are earthed; the centre screw is insulated from the cover (no shorted turn).
- Six high-impedance runs are shielded cable with the shield grounded at one end only: input jack to V1a, GAIN to V1b,
  TREBLE wiper to C22, V2 pin 7 to the board (follower grid), RETURN to V3a, MASTER to V3b. With three in-phase gain stages
  in a row, and a loop return with 45 dB of gain behind it, this is what keeps the amplifier stable.

Estimated hum: 36 mV p-p on the plate supply is attenuated by the pentode's plate resistance working against the load
(5 k / (≈50 k + 5 k)), and 1.2 mV p-p on the screen is multiplied by the screen transconductance. Both are more than 60 dB
below full output before feedback. This is an estimate, not a measurement.

## 11. Mechanical and thermal

- Chassis: Hammond 1444-32, 17 × 10 × 3 in aluminium (431.8 × 254 × 76.2 mm, 1.3 mm wall), with 1434-30 bottom plate.
- Finished head: about 470 mm wide, 270 mm deep, 105 mm to the top of the cheeks plus the tubes (about 85 mm above the deck; the T1 cover is 53 mm high plus its nut).
- T1, T2 and L1 leads all drop through holes hidden under the parts, so no wiring shows from above.
- The front 114 mm of the top is covered by a 6.4 mm wood deck; it hides the board stand-off screws. The tubes stand 38 mm behind
  its edge on bare aluminium; the nearest glass (6V6, 5Y3) is about 20 mm from the wood. Chamfer that edge. If your finish is
  heat-sensitive, increase the gap by trimming the deck.
- Wood on the front is a 3.2 mm fascia so that standard 3/8 in pot bushings still reach through (9.5 mm bushing, 4.5 mm of
  panel). That is why the pots are CTS 450 series (9.5 mm bushing) and the input jack is the long-bushing Switchcraft L12A;
  Alpha pots (6.5 mm bushing) would not reach.
- The 1.3 mm aluminium top carries about 3.5 kg of iron. The wood deck and cheeks stiffen it; if the top flexes when you press
  between the transformers, add a strip of aluminium angle underneath, behind the socket row.
- 6V6 dissipation 9.75 W + 2.8 W heater, 5Y3 10 W heater + about 2 W, all above the deck in free air. The toroid is outside
  too, so nothing inside the chassis dissipates more than about 0.5 W apart from R27.

## 12. Options

| Option | Effect | Check |
|---|---|---|
| GZ34 / 5AR4 in place of the 5Y3 (plug-in) | B+0 rises to about 304 V, 4.5 W at 5 % THD, 6.3 W flat-out (simulated) | Plate dissipation becomes about 13 W: use a 14 W tube (JJ 6V6S) and change R27 to 330 Ω. HV winding current rises to about 65 mA rms of 70, and the 6V6 draws about 50 mA of the output transformer's 60. Not the baseline. |
| Lift R24 | No feedback: about 7 dB more gain after the loop, looser bass, more hum | – |
| C3 22 µF | Full-range gain in V1b: fatter, flabbier overdrive | – |
| Remove C19 | Darker at low GAIN settings | – |
| 6.8 k fixed resistor in place of P4 | Stock blackface mids | – |

## 13. Verification done, and what is not verified

- The KiCad schematic passes ERC with no errors (7 warnings: six four-way wire junctions and the earth flag), and `python3 scripts/check_netlist.py` compares its netlist with the
  simulated netlist: every resistor, capacitor and tube electrode that both contain (82 of them) sits on the same net in both.
  Parts only one side has (pots, jacks, switches, transformers, heater wiring, R41) are outside that check. An earlier version
  of the check found and removed a short between the 8 Ω and 16 Ω taps in a draft of the selector drawing.
- Both turret-board layouts were checked the same way: all 39 board-mounted parts sit between the two nets they have in the simulation.
- The 6V6 model reproduces the datasheet point (250 V, 250 V, −12.5 V → 44.8 mA vs 45 mA).
- **Not verified:** nothing has been built or measured. The tube models are behavioural; grid-current and overdrive behaviour in
  particular are approximations. The output transformer's inductance is estimated and its phase
  has to be checked at first power-up. Sound is a matter of taste and of the speaker.
- **Mechanical dimensions** come from manufacturer drawings, except those listed as unverified in `BUILD.md` §2; check each
  template against the part in your hand before cutting.
