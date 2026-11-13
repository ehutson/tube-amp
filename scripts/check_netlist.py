"""Check that the KiCad netlist (kicad/amp.net) and the simulated circuit (sim/simlib.py) are the same circuit.

    python3 scripts/check_netlist.py        # exits non-zero and lists the differing nets on a mismatch

Every resistor, capacitor and tube electrode that exists in both is compared net by net.  Parts that only one
side has (pots, jacks, switches, transformers, heater wiring, R41) are ignored, so this proves "same connections
between the shared parts", not that the unshared parts are right.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sim"))
import simlib  # noqa: E402

TUBE_PINS = {"XV1A": ("V1", "1 2 3"), "XV1B": ("V1", "6 7 8"), "XV2A": ("V2", "1 2 3"), "XV2B": ("V2", "6 7 8"),
             "XV3A": ("V3", "1 2 3"), "XV3B": ("V3", "6 7 8"), "XV4": ("V4", "3 5 8 4")}      # plate grid cathode (screen)


def sim_nets():
    nets = {}
    # shift=0 leaves both SHIFT capacitors behind their 10M resistors, which is how the schematic draws them
    for line in simlib.netlist(knobs=dict(shift=0), psu="ac").splitlines():
        f = line.split()
        if not f or f[0][0] in "*.":
            continue
        if f[0] in TUBE_PINS:
            tube, pins = TUBE_PINS[f[0]]
            for node, pin in zip(f[1:], pins.split()):
                nets.setdefault(node, set()).add(f"{tube}.{pin}")
        elif re.fullmatch(r"[RC]\d+", f[0]):
            for node in f[1:3]:
                nets.setdefault(node, set()).add(f[0])
    return nets.values()


def kicad_nets():
    t = open(os.path.join(HERE, "..", "kicad", "amp.net")).read()
    for blk in re.split(r"\(net\s+\(code", t[t.index("(nets"):])[1:]:
        yield {ref if ref[0] in "RC" else f"{ref}.{pin}" for ref, pin in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk)}


def main():
    sim, kic = list(sim_nets()), list(kicad_nets())
    shared = set().union(*sim) & set().union(*kic)
    a = {frozenset(n & shared) for n in sim} - {frozenset()}
    b = {frozenset(n & shared) for n in kic} - {frozenset()}
    for name, only in (("simulation only", a - b), ("schematic only", b - a)):
        for n in sorted(only, key=sorted):
            print(f"{name}: {' '.join(sorted(n))}")
    print(f"{len(shared)} shared terminals/parts, {len(a & b)} matching nets, {len(a ^ b)} differing")
    return 1 if a ^ b else 0


if __name__ == "__main__":
    sys.exit(main())
