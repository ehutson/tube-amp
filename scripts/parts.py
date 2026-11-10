"""Electrical parts list (single source of truth for layout labels, BOM and docs)."""

# ref: (value text, ohms/None, watts/None, rating text, function, location)
R = {
    "R1": ("1M", 1e6, 0.5, "", "Input grid reference", "on J1 lugs"),
    "R2": ("33k", 33e3, 0.5, "", "V1a grid stopper", "on V1 socket pin 2"),
    "R3": ("100k", 100e3, 1, "", "V1a plate load", "main board"),
    "R4": ("1.5k", 1.5e3, 1, "", "V1a cathode bias", "main board"),
    "R5": ("100k", 100e3, 0.5, "", "V1b grid stopper", "on V1 socket pin 7"),
    "R6": ("100k", 100e3, 1, "", "V1b plate load", "main board"),
    "R7": ("1.8k", 1.8e3, 1, "", "V1b cathode bias", "main board"),
    "R8": ("470k", 470e3, 1, "", "Inter-stage divider (top)", "main board"),
    "R9": ("22k", 22e3, 1, "", "Inter-stage divider (bottom)", "main board"),
    "R10": ("47k", 47e3, 0.5, "", "V2a grid stopper", "on V2 socket pin 2"),
    "R11": ("100k", 100e3, 1, "", "V2a plate load", "main board"),
    "R12": ("820R", 820, 1, "", "V2a cathode bias", "main board"),
    "R13": ("220k", 220e3, 1, "", "V2b cathode-follower load", "main board"),
    "R14": ("100k", 100e3, 1, "", "FX send divider (top)", "main board"),
    "R15": ("1k", 1e3, 1, "", "FX send divider (bottom) - sets 1 k send impedance", "main board"),
    "R16": ("1M", 1e6, 0.5, "", "FX return grid reference", "on J3 lugs"),
    "R17": ("10k", 10e3, 0.5, "", "V3a grid stopper", "on V3 socket pin 2"),
    "R18": ("100k", 100e3, 1, "", "V3a plate load", "main board"),
    "R19": ("1.5k", 1.5e3, 1, "", "V3a cathode bias", "main board"),
    "R20": ("100k", 100e3, 1, "", "Tone-stack slope resistor", "main board"),
    "R21": ("10k", 10e3, 0.5, "", "V3b grid stopper", "on V3 socket pin 7"),
    "R22": ("100k", 100e3, 1, "", "V3b plate load", "main board"),
    "R23": ("1.5k", 1.5e3, 1, "", "V3b cathode bias (unbypassed, NFB summing point)", "main board"),
    "R24": ("22k", 22e3, 1, "", "Negative feedback from 8 ohm tap", "main board"),
    "R25": ("220k", 220e3, 1, "", "V4 grid leak", "main board"),
    "R26": ("5.6k", 5.6e3, 0.5, "", "V4 grid stopper", "on V4 socket pin 1 to 5"),
    "R27": ("270R", 270, 3, "3 W", "V4 cathode bias", "power board"),
    "R28": ("470R", 470, 2, "2 W", "V4 screen stopper", "on V4 socket pin 6 to 4"),
    "R29": ("1k", 1e3, 2, "2 W", "B+1 to B+2 dropper", "power board"),
    "R30": ("2.2k", 2.2e3, 2, "2 W", "B+2 to B+3 dropper", "on can capacitor lugs"),
    "R31": ("2.2k", 2.2e3, 2, "2 W", "B+3 to B+4 dropper", "on can capacitor lugs"),
    "R32": ("4.7k", 4.7e3, 1, "", "B+4 to B+5 dropper", "on can capacitor lugs"),
    "R33": ("220k", 220e3, 1, "", "Heater elevation divider (top) / bleeder", "power board"),
    "R34": ("47k", 47e3, 1, "", "Heater elevation divider (bottom)", "power board"),
    "R35": ("10M", 10e6, 0.5, "", "Anti-pop bleeder for C20", "on SW2 lugs 4-5"),
    "R36": ("10M", 10e6, 0.5, "", "Anti-pop bleeder for C21", "on SW2 lugs 1-2"),
    "R37": ("100R", 100, 0.5, "", "Heater artificial centre tap", "on pilot lamp lugs"),
    "R38": ("100R", 100, 0.5, "", "Heater artificial centre tap", "on pilot lamp lugs"),
}

# ref: (value text, voltage, type, function, location)
C = {
    "C1": ("22uF", "50 V", "axial electrolytic", "V1a cathode bypass", "main board"),
    "C2": ("4.7nF", "630 V", "film", "V1a to GAIN coupling", "main board"),
    "C3": ("1uF", "50 V", "axial electrolytic", "V1b cathode bypass (partial)", "main board"),
    "C4": ("10nF", "630 V", "film", "V1b to V2a coupling", "main board"),
    "C5": ("100nF", "630 V", "film", "Cathode follower to send coupling", "main board"),
    "C6": ("22uF", "50 V", "axial electrolytic", "V3a cathode bypass", "main board"),
    "C7": ("250pF", "500 V", "silver mica", "Tone stack treble", "main board"),
    "C8": ("100nF", "630 V", "film", "Tone stack bass", "main board"),
    "C9": ("10nF", "630 V", "film", "Tone stack mid (always in circuit)", "main board"),
    "C10": ("22nF", "630 V", "film", "V3b to V4 coupling", "main board"),
    "C11": ("47uF", "63 V", "axial electrolytic", "V4 cathode bypass", "power board"),
    "C12": ("22uF", "500 V", "axial electrolytic", "Reservoir (B+0)", "power board"),
    "C13": ("47uF", "500 V", "axial electrolytic", "B+1 filter after choke", "power board"),
    "C14": ("40uF", "500 V", "can section", "B+2 screen filter", "can capacitor"),
    "C15": ("20uF", "500 V", "can section", "B+3 (V3) filter", "can capacitor"),
    "C16": ("20uF", "500 V", "can section", "B+4 (V2) filter", "can capacitor"),
    "C17": ("20uF", "500 V", "can section", "B+5 (V1) filter", "can capacitor"),
    "C18": ("22uF", "160 V", "axial electrolytic", "Heater elevation bypass", "power board"),
    "C19": ("47pF", "500 V", "silver mica", "GAIN bright cap", "on P1 lugs 3-2"),
    "C20": ("15nF", "630 V", "film", "SHIFT cap (MID + LO)", "main board"),
    "C21": ("33nF", "630 V", "film", "SHIFT cap (LO)", "main board"),
}

OTHER = {
    "D1": ("1N4007", "V2b grid-cathode protection", "on V2 socket pin 7 to 8"),
    "P1": ("1M audio", "GAIN", "front panel"),
    "P2": ("250k audio", "TREBLE", "front panel"),
    "P3": ("250k audio", "BASS", "front panel"),
    "P4": ("25k linear", "MIDDLE", "front panel"),
    "P5": ("1M audio", "MASTER", "front panel"),
    "SW1": ("SPST toggle 3 A 250 VAC", "POWER", "front panel"),
    "SW2": ("DPDT ON-ON-ON mini toggle", "SHIFT (HI / MID / LO)", "front panel"),
    "PL1": ("6.3 V #47 jewel lamp", "Pilot", "front panel"),
    "J1": ("1/4 in mono, shunt, long bushing", "INPUT", "front panel"),
    "J2": ("1/4 in mono", "FX SEND", "rear panel (insulated)"),
    "J3": ("1/4 in mono, shunt", "FX RETURN", "rear panel (insulated)"),
    "J4": ("1/4 in mono", "SPEAKER 4 ohm", "rear panel (insulated)"),
    "J5": ("1/4 in mono", "SPEAKER 8 ohm", "rear panel (insulated)"),
    "J6": ("1/4 in mono", "SPEAKER 16 ohm", "rear panel (insulated)"),
    "F1": ("T 1 A 250 V 5x20", "Mains fuse (in IEC inlet)", "rear panel"),
    "F2": ("T 250 mA 250 V 5x20", "HT fuse (rectifier centre tap)", "rear panel"),
    "T1": ("Antek AS-05TC250", "Power transformer", "inside, on top plate"),
    "T2": ("Hammond 125DSE", "Output transformer 5k : 4/8/16", "top deck"),
    "L1": ("Hammond 158M 10 H 100 mA", "Filter choke", "top deck"),
    "V1": ("12AX7 / ECC83", "Input + drive 1", "top deck"),
    "V2": ("12AX7 / ECC83", "Drive 2 + FX send follower", "top deck"),
    "V3": ("12AX7 / ECC83", "FX return recovery + driver", "top deck"),
    "V4": ("6V6GT", "Power tube", "top deck"),
    "V5": ("5Y3GT", "Rectifier", "top deck"),
}


def value(ref):
    if ref in R:
        return R[ref][0]
    if ref in C:
        return C[ref][0]
    return OTHER[ref][0]
