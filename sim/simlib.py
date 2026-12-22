"""Netlist generator + ngspice runner for the 5 W SE amp.

All component values live in VALUES so the simulation, the SPICE export and
the documentation agree.  Usage: see make_plots.py.
"""
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- circuit values (single source of truth for simulation) -------------
VALUES = dict(
    # input stage V1a
    R1="1Meg", R2="33k", R3="100k", R4="1.5k", C1="22u",
    C2="4.7n",
    P1="1Meg",            # GAIN
    R5="120k",
    # V1b
    R6="100k", R7="1.8k", C3="1u",
    C4="10n", R8="470k", R9="22k", R10="47k",
    # V2a (drives the tone stack)
    R11="100k", R12="820",
    # AC-coupled cathode follower V2b (after the tone stack) + send divider
    C22="10n", R39="1Meg", R40="1k", R13="120k",
    C5="100n", R14="47k", R15="1.5k",
    # return / V3a (unbypassed) -> MASTER
    R16="1Meg", R17="10k", R18="100k", R19="2.7k", C6="22n",
    # tone stack
    C7="250p", R20="91k", C8="100n", C9="10n", C20="15n", C21="33n",
    R35="3Meg", R36="3Meg",   # SHIFT anti-pop bleeders
    C19="47p",
    P2="250k", P3="250k", P4="25k",
    P5="1Meg",            # MASTER
    R21="10k",
    # V3b
    R22="100k", R23="1.5k", R24="22k",
    C10="22n", R25="220k", R26="5.6k",
    # power stage
    R27="270", C11="47u", R28="470",
    # power supply
    C12="22u", L1="10", RL1="190", C13="47u",
    R29="1k", C14="40u", R30="2.2k", C15="20u",
    R31="2.2k", C16="20u", R32="4.7k", C17="20u",
    R33="220k", R34="47k", C18="22u",
    # output transformer (5k : 8 ohm).  LP is estimated from the OT10SE's +/-1 dB at 82 Hz; the winding resistances are
    # not published, so the Hammond 125DSE figures stand in (200 ohm of RPRI costs about 2 % of the power)
    LP="9", RPRI="127", RSEC="0.44", RSPK="8", ZPRI="5000",
)

# knob positions 0..1 (electrical fraction of the track from the CCW end)
# shift: 0 = HI (C9 only), 1 = MID (+C20), 2 = LO (+C20+C21)
KNOBS = dict(gain=0.5, bass=0.5, mid=0.5, treble=0.5, master=0.1, shift=1)

CIRCUIT = r"""
* 5 W single-ended 6V6 guitar amplifier - full circuit
.include {lib}

* ---------------- input ------------------
R1   in    0     {R1}
R2   in    g1a   {R2}
XV1A a1a g1a k1a 12AX7
R3   b4    a1a   {R3}
R4   k1a   0     {R4}
C1   k1a   0     {C1}
C2   a1a   p1t   {C2}
* GAIN pot P1 (1M audio)
RP1A p1t   p1w   {{{P1}*(1-{gain})+1}}
RP1B p1w   0     {{{P1}*{gain}+1}}
C19  p1t   p1w   {C19}
R5   p1w   g1b   {R5}
XV1B a1b g1b k1b 12AX7
R6   b4    a1b   {R6}
R7   k1b   0     {R7}
C3   k1b   0     {C3}
C4   a1b   n8    {C4}
R8   n8    n9    {R8}
R9   n9    0     {R9}
R10  n9    g2a   {R10}
XV2A a2a g2a k2a 12AX7
R11  b3b   a2a   {R11}
R12  k2a   0     {R12}
* tone stack (driven from the V2a plate)
C7   a2a   tst   {C7}
R20  a2a   tss   {R20}
C8   tss   tsb   {C8}
C9   tss   tsm   {C9}
{shiftcaps}
RP2A tst   tso   {{{P2}*(1-{treble})+1}}
RP2B tso   tsb   {{{P2}*{treble}+1}}
RP3  tsb   tsm   {{{P3}*{bass}+1}}
RP4  tsm   0     {{{P4}*{mid}+1}}
* cathode follower (AC coupled, bootstrapped bias) - FX send buffer
C22  tso   g2b   {C22}
XV2B b3b g2b k2b 12AX7
R39  g2b   tap   {R39}
R40  k2b   tap   {R40}
R13  tap   0     {R13}
C5   k2b   n14   {C5}
R14  n14   send  {R14}
R15  send  0     {R15}
* FX loop: send normalled to return
{loop}
R16  ret   0     {R16}
R17  ret   g3a   {R17}
XV3A a3a g3a k3a 12AX7
R18  b3    a3a   {R18}
R19  k3a   0     {R19}
C6   a3a   p5t   {C6}
* MASTER pot P5 (1M audio)
RP5A p5t   p5w   {{{P5}*(1-{master})+1}}
RP5B p5w   0     {{{P5}*{master}+1}}
R21  p5w   g3b   {R21}
XV3B a3b g3b k3b 12AX7
R22  b3    a3b   {R22}
R23  k3b   0     {R23}
{nfb}
C10  a3b   n25   {C10}
R25  n25   0     {R25}
R26  n25   g6    {R26}
* ---------------- power stage ------------------
XV4  a6 g6 k6 s6 6V6GT
R27  k6    0     {R27}
C11  k6    0     {C11}
R28  b2    s6    {R28}
* output transformer
RPRI b1    op1   {RPRI}
LP   op1   a6    {LP}
LS   0     spk0  {{{LP}*{RSPK}/{ZPRI}}}
KOT  LP LS 0.9995
RSEC spk0  spk   {RSEC}
RSPK spk   0     {RSPK}
* ---------------- power supply ------------------
{psu}
RL1  b0    b0x   {RL1}
L1   b0x   b1    {L1}
C13  b1    0     {C13}
R29  b1    b2    {R29}
C14  b2    0     {C14}
R30  b2    b3    {R30}
C15  b3    0     {C15}
R31  b3    b3b   {R31}
C16  b3b   0     {C16}
R32  b3b   b4    {R32}
C17  b4    0     {C17}
R33  b2    hel   {R33}
R34  hel   0     {R34}
C18  hel   0     {C18}
"""

PSU_DC = "VB0 b0 0 DC {b0}\n"
PSU_AC = """* PT: 250-0-250 secondary (two 250 V windings in series), 5Y3GT, C-input
VHT1 ht1 0 SIN(0 {vpk} 60)
VHT2 0 ht2 SIN(0 {vpk} 60)
RHT1 ht1 p1 {rht}
RHT2 ht2 p2 {rht}
XD1 p1 b0 5Y3HALF
XD2 p2 b0 5Y3HALF
C12 b0 0 {C12}
"""


def netlist(knobs=None, values=None, psu="dc", b0=263.0, voc=259.0, rht=188.0,
            loop=True, nfb=True, vin="VIN in 0 DC 0 AC 1", extra=""):
    v = dict(VALUES)
    if values:
        v.update(values)
    k = dict(KNOBS)
    if knobs:
        k.update(knobs)
    if psu == "dc":
        p = PSU_DC.format(b0=b0)
    else:
        p = PSU_AC.format(vpk=voc * 2 ** 0.5, rht=rht, **v)
    lp = "VLOOP send ret DC 0" if loop is True else loop
    fb = "R24 spk k3b {R24}".format(**v) if nfb else "* no NFB"
    sh = int(k.pop("shift"))
    sc = "* SHIFT switch SW2: position %d\n" % sh
    sc += ("C20  tss   tsm   %s\n" % v["C20"]) if sh >= 1 else ("C20  tss   sw2a  %s\nR35  sw2a  tsm   %s\n" % (v["C20"], v["R35"]))
    sc += ("C21  tss   tsm   %s" % v["C21"]) if sh >= 2 else ("C21  tss   sw2b  %s\nR36  sw2b  tsm   %s" % (v["C21"], v["R36"]))
    body = CIRCUIT.format(shiftcaps=sc, lib=os.path.join(HERE, "tubes.lib"), psu=p, loop=lp,
                          nfb=fb, **v, **k)
    return "* amp\n" + body + "\n" + vin + "\n" + extra + "\n.end\n"


def run(net, keep=False):
    with tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False) as f:
        f.write(net)
        path = f.name
    r = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True)
    if not keep:
        os.unlink(path)
    return r.stdout + r.stderr


def read_wrdata(path):
    """ngspice wrdata -> list of columns (each vector is written as x,y pair)."""
    import numpy as np
    return np.loadtxt(path)
