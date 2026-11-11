"""Generate every analysis figure used in docs/DESIGN.md (run: python sim/make_plots.py).

Needs ngspice on PATH plus numpy + matplotlib.  Writes PNGs to docs/img and a
JSON file with the measured numbers (docs/img/sim_results.json) that the
documentation generator reads so the text always matches the simulation.
"""
import json
import os
import re
import sys
import tempfile

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simlib import VALUES, netlist, run  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "img")
os.makedirs(OUT, exist_ok=True)

# palette (validated categorical order) + inks
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
plt.rcParams.update({
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "axes.edgecolor": "#b9b8b2", "axes.labelcolor": INK2, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "lines.linewidth": 2, "legend.frameon": False,
    "figure.dpi": 150,
})
RES = {}


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)
    print("wrote", name)


# ---------------- tube models (same equations as sim/tubes.lib) -------------
def triode_ia(va, vg, MU=100., EX=1.4, KG1=1060., KP=600., KVB=300.):
    va = np.maximum(va, 1e-6)
    e1 = va / KP * np.log1p(np.exp(KP * (1 / MU + vg / np.sqrt(KVB + va * va))))
    return 2 * np.maximum(e1, 0) ** EX / KG1


def pentode_ia(va, vg1, vg2, MU=12.67, EX=1.198, KG1=915., KP=38.07, KVB=30.2):
    e1 = vg2 / KP * np.log1p(np.exp(KP * (1 / MU + vg1 / vg2)))
    return 2 * e1 ** EX / KG1 * np.arctan(va / KVB)


def pentode_ig2(vg1, vg2, MU=12.67, EX=1.198, KG2=4500.):
    return np.maximum(vg2 / MU + vg1, 0) ** EX / KG2


def num(s):
    m = re.match(r"([\d.]+)\s*(Meg|k|u|n|p|m)?", s)
    return float(m.group(1)) * {"Meg": 1e6, "k": 1e3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "m": 1e-3, None: 1}[m.group(2)]


# ---------------- ngspice helpers ------------------------------------------
def spice_op(nodes, **kw):
    extra = ".control\nop\n" + "\n".join(f"print v({n})" for n in nodes) + "\n.endc"
    out = run(netlist(extra=extra, **kw))
    return {k: float(v) for k, v in re.findall(r"^v\((\w+)\)\s+=\s+([-+\d.eE]+)", out, re.M)}


def spice_ac(node, src="in", knobs=None, **kw):
    tmp = tempfile.mktemp(suffix=".dat")
    extra = f".control\nac dec 80 10 30k\nwrdata {tmp} vdb({node})\n.endc"
    if src == "v2a":      # drive the V2a grid directly (tone-stack response without the preamp voicing)
        kw.update(vin="VIN in 0 DC 0\nVG2A g2a 0 DC 0 AC 1")
    if src == "ret":
        kw.update(vin="VIN in 0 DC 0\nVRET ret 0 DC 0 AC 1", loop="RLOOP send 0 1Meg")
    out = run(netlist(knobs=knobs, extra=extra, **kw))
    d = np.loadtxt(tmp)
    os.unlink(tmp)
    return d[:, 0], d[:, 1]


def spice_tran(vin_pk, f=440., knobs=None, nodes=("send", "spk"), cycles=40, keep=3, **kw):
    T = cycles / f
    tmp = tempfile.mktemp(suffix=".dat")
    extra = (f".control\nset wr_singlescale\ntran {1/f/500} {T} {T-keep/f} {1/f/500}\nwrdata {tmp} "
             + " ".join(f"v({n})" for n in nodes) + "\n.endc")
    run(netlist(knobs=knobs, vin=f"VIN in 0 SIN(0 {vin_pk} {f})", extra=extra, **kw))
    d = np.loadtxt(tmp)
    os.unlink(tmp)
    return d[:, 0] - d[0, 0], {n: d[:, i + 1] for i, n in enumerate(nodes)}


def thd(t, y, f):
    n = int((t[-1] - t[0]) * f)
    tt = np.linspace(t[-1] - n / f, t[-1], 8192, endpoint=False)
    yy = np.interp(tt, t, y)
    yy -= yy.mean()
    F = np.abs(np.fft.rfft(yy)) / len(yy) * 2
    h = F[n::n][:12]
    return h[0], float(np.sqrt((h[1:] ** 2).sum()) / h[0])


# ---------------- 1. power supply ------------------------------------------
def fig_psu(voc=259., rht=188.):
    nodes = "b0 b1 b2 b3 b3b b4 hel a1a k1a a1b k1b a2a k2a k2b tap a3a k3a a3b k3b a6 k6 s6 op1".split()
    tmp = tempfile.mktemp(suffix=".dat")
    extra = (".control\nset wr_singlescale\ntran 0.1m 8 0 0.1m uic\n"
             f"wrdata {tmp} " + " ".join(f"v({n})" for n in nodes) + " i(vht1)\n.endc")
    run(netlist(psu="ac", voc=voc, rht=rht, extra=extra))
    d = np.loadtxt(tmp)
    os.unlink(tmp)
    t = d[:, 0]
    v = {n: d[:, i + 1] for i, n in enumerate(nodes)}
    iht = d[:, len(nodes) + 1]
    w = t > t[-1] - 0.1
    dc = {n: float(v[n][w].mean()) for n in nodes}
    rip = {n: float(v[n][w].max() - v[n][w].min()) for n in ("b0", "b1", "b2", "b3", "b4")}
    RES["psu"] = dict(voc=voc, rht=rht, dc=dc, ripple_pp=rip, ipk_rect=float(abs(iht[w]).max()))
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.8))
    for i, (n, lab) in enumerate([("b0", "B+0 reservoir"), ("b1", "B+1 plate"), ("b2", "B+2 screen"), ("b4", "B+5 (V1)")]):
        a.plot(t, v[n], color=C[i], label=f"{lab}  {dc[n]:.0f} V")
    a.set(xlabel="time after switch-on (s)", ylabel="V", title="Supply rails settling (tubes modelled warm)")
    a.legend(loc="lower right")
    ww = t > t[-1] - 0.05
    b.plot((t[ww] - t[ww][0]) * 1e3, v["b0"][ww] - dc["b0"], color=C[0], label=f"B+0 ripple {rip['b0']:.1f} V p-p")
    b.plot((t[ww] - t[ww][0]) * 1e3, (v["b1"][ww] - v["b1"][ww].mean()) * 100, color=C[1],
           label=f"B+1 ripple x100 ({(v['b1'][ww].max()-v['b1'][ww].min())*1e3:.0f} mV p-p)")
    b.set(xlabel="ms", ylabel="V (AC part)", title="Ripple before / after the choke")
    b.legend(loc="upper right")
    RES["psu"]["ripple_b1_mVpp"] = float((v["b1"][ww].max() - v["b1"][ww].min()) * 1e3)
    RES["psu"]["ripple_b2_mVpp"] = float((v["b2"][ww].max() - v["b2"][ww].min()) * 1e3)
    save(fig, "psu.png")
    return dc


# ---------------- 2. triode load lines --------------------------------------
def fig_triode(dc):
    va = np.linspace(0, 320, 600)
    stages = [
        ("V1a input", "b4", "a1a", "k1a", "R3", "R4"),
        ("V1b drive 1", "b4", "a1b", "k1b", "R6", "R7"),
        ("V2a drive 2 / tone driver", "b3b", "a2a", "k2a", "R11", "R12"),
        ("V3a recovery", "b3", "a3a", "k3a", "R18", "R19"),
    ]
    fig, axs = plt.subplots(2, 2, figsize=(11, 8))
    RES["triodes"] = {}
    for ax, (name, bn, an, kn, ra, rk) in zip(axs.flat, stages):
        for vg in np.arange(0, -4.5, -0.5):
            ia = triode_ia(va, vg) * 1e3
            ax.plot(va, ia, color="#9a9992", lw=1)
            j = np.searchsorted(ia, 3.3)
            if j < len(va):
                ax.text(va[j], 3.32, f"{vg:g}", fontsize=7, color=INK2, ha="center", va="bottom")
        B, Ra, Rk = dc[bn], num(VALUES[ra]), num(VALUES[rk])
        ax.plot([0, B], [B / (Ra + Rk) * 1e3, 0], color=C[0], label=f"DC load line {VALUES[ra]} + {VALUES[rk]}, B+ = {B:.0f} V")
        # cathode bias line: Ia = -Vg/Rk  -> plot as points along grid curves
        vgs = np.linspace(-4, 0, 200)
        pts = []
        for vg in vgs:
            i = -vg / Rk
            # find va where triode_ia(va, vg) == i
            ia = triode_ia(va, vg)
            k = np.searchsorted(ia, i)
            if 0 < k < len(va):
                pts.append((va[k], i * 1e3))
        if pts:
            p = np.array(pts)
            ax.plot(p[:, 0], p[:, 1], color=C[1], ls="--", lw=1.5, label=f"cathode bias line Rk = {VALUES[rk]}")
        vq = dc[an] - dc[kn]
        iq = dc[kn] / Rk * 1e3
        ax.plot([vq], [iq], "o", ms=9, color=C[7], mec=SURF, mew=2, zorder=5,
                label=f"Q: Vak {vq:.0f} V, Ia {iq:.2f} mA, Vgk -{dc[kn]:.2f} V")
        RES["triodes"][name] = dict(B=B, Va=dc[an], Vk=dc[kn], Ia_mA=iq)
        ax.set(xlim=(0, 320), ylim=(0, 3.5), xlabel="Vak (V)", ylabel="Ia (mA)", title=f"{name} - 12AX7")
        ax.legend(loc="upper right", fontsize=8)
    save(fig, "loadline_12ax7.png")


# ---------------- 3. 6V6 load line -------------------------------------------
def fig_6v6(dc):
    vq = dc["a6"] - dc["k6"]
    vg2 = dc["s6"] - dc["k6"]
    vgq = -dc["k6"]
    rk = num(VALUES["R27"])
    ik = dc["k6"] / rk
    ig2 = float(pentode_ig2(vgq, vg2))
    iq = ik - ig2
    RL = num(VALUES["ZPRI"])
    va = np.linspace(0, 520, 1000)
    fig, ax = plt.subplots(figsize=(11, 6.2))
    for vg in (0, -5, -10, -15, -20, -25, -30):
        ia = pentode_ia(va, vg, vg2) * 1e3
        ax.plot(va, ia, color="#9a9992", lw=1)
        if ia[-1] < 105:
            ax.text(505, ia[-1] + 1, f"{vg} V", fontsize=8, color=INK2, ha="right")
        else:
            ax.text(150, 104, "Vg1 = 0 V", fontsize=8, color=INK2, ha="left")
    ax.plot(va, pentode_ia(va, vgq, vg2) * 1e3, color="#55544f", lw=1.3, ls=":")
    for pmax, col, lab in ((12, C[3], "12 W (6V6GT design-centre max)"), (14, C[7], "14 W (6V6GTA / JJ 6V6S max)")):
        ax.plot(va[20:], pmax / va[20:] * 1e3, color=col, lw=1.5, ls="--", label=lab)
    # AC load line through Q
    i_ll = (iq + (vq - va) / RL) * 1e3
    ax.plot(va, i_ll, color=C[0], label=f"AC load line {RL/1e3:.0f} k through Q")
    # intersections with Vg1 = 0 and cut-off
    i0 = pentode_ia(va, 0, vg2) * 1e3
    k = np.argmin(abs(i0 - i_ll))
    vmin, imax = va[k], i_ll[k]
    vmax_lin = vq + iq * RL          # where load line hits Ia=0
    # symmetrical grid swing: Vg1 = 2*Vgq
    i2 = pentode_ia(va, 2 * vgq, vg2) * 1e3
    k2 = np.argmin(abs(i2 - i_ll))
    vmax, imin = va[k2], i_ll[k2]
    pout = (vmax - vmin) * (imax - imin) * 1e-3 / 8
    d2 = ((imax + imin) / 2 - iq * 1e3) / (imax - imin) * 100
    ax.plot([vmin, vmax], [imax, imin], "s", ms=7, color=C[0], mec=SURF, mew=1.5)
    ax.annotate(f"Vg1 = 0\n{vmin:.0f} V, {imax:.0f} mA", (vmin, imax), (vmin + 25, imax + 6), fontsize=9,
                arrowprops=dict(arrowstyle="-", color=INK2))
    ax.annotate(f"Vg1 = {2*vgq:.0f} V\n{vmax:.0f} V, {imin:.0f} mA", (vmax, imin), (vmax - 10, imin + 14), fontsize=9,
                arrowprops=dict(arrowstyle="-", color=INK2))
    ax.plot([vq], [iq * 1e3], "o", ms=10, color=C[7], mec=SURF, mew=2, zorder=5,
            label=f"Q: Vak {vq:.0f} V, Ia {iq*1e3:.1f} mA, Vg1 {vgq:.1f} V, Pa {vq*iq:.1f} W")
    ax.set(xlim=(0, 520), ylim=(0, 110), xlabel="Vak (V)", ylabel="Ia (mA)",
           title=f"6V6GT single-ended, Vg2k = {vg2:.0f} V, Rk = {VALUES['R27']} ohm, {RL/1e3:.0f} k load")
    ax.legend(loc="upper right", fontsize=9)
    RES["6v6"] = dict(Vak=vq, Vg2k=vg2, Vg1=vgq, Ik_mA=ik * 1e3, Ia_mA=iq * 1e3, Ig2_mA=ig2 * 1e3,
                      Pa_W=vq * iq, Pg2_W=vg2 * ig2, Vmin=float(vmin), Imax_mA=float(imax),
                      Vmax=float(vmax), Imin_mA=float(imin), Pout_loadline_W=float(pout), H2_pct=float(d2))
    save(fig, "loadline_6v6.png")


# ---------------- 4. tone stack ---------------------------------------------
def fig_tone():
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.6))
    RES["tone"] = {}

    def panel(ax, title, sweeps, key):
        for i, (lab, kn) in enumerate(sweeps):
            f, db = spice_ac("tso", "v2a", dict(master=1.0, **kn))
            m = (f > 100) & (f < 3000)
            fmin = f[m][np.argmin(db[m])]
            ax.semilogx(f, db, color=C[i], label=lab if key != "shift" else f"{lab}  (dip {fmin:.0f} Hz)")
            RES["tone"].setdefault(key, {})[lab] = dict(dip_hz=float(fmin), dip_db=float(db[m].min()),
                                                        at_82=float(np.interp(82, f, db)), at_1k=float(np.interp(1000, f, db)),
                                                        at_5k=float(np.interp(5000, f, db)))
        ax.set(xlim=(20, 20000), ylim=(-5, 35), xlabel="Hz", ylabel="gain, V2a grid to tone-stack output (dB)", title=title)
        ax.legend(fontsize=8, loc="lower right")

    panel(axs[0, 0], "SHIFT switch (Bass 5, Mid 3, Treble 5)",
          [("LO", dict(shift=2, mid=0.3)), ("MID", dict(shift=1, mid=0.3)), ("HI", dict(shift=0, mid=0.3))], "shift")
    panel(axs[0, 1], "MIDDLE 0 / 5 / 10 (shift MID)",
          [("Mid 0", dict(mid=0.0)), ("Mid 5", dict(mid=0.5)), ("Mid 10", dict(mid=1.0))], "mid")
    panel(axs[1, 0], "BASS 0 / 5 / 10 (audio taper, shift MID)",
          [("Bass 0", dict(bass=0.0)), ("Bass 5", dict(bass=0.1)), ("Bass 10", dict(bass=1.0))], "bass")
    panel(axs[1, 1], "TREBLE 0 / 5 / 10 (audio taper, shift MID)",
          [("Treble 0", dict(treble=0.0)), ("Treble 5", dict(treble=0.1)), ("Treble 10", dict(treble=1.0))], "treble")
    save(fig, "tonestack.png")


# ---------------- 5. preamp touch response -----------------------------------
def fig_touch():
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.9))
    f0 = 330.
    RES["touch"] = {}
    for ax, (gname, g) in zip(axs, [("GAIN 3 (3 % of track)", 0.03), ("GAIN 6 (20 % of track)", 0.2), ("GAIN 10", 1.0)]):
        for i, vin in enumerate((0.02, 0.05, 0.15, 0.4)):
            t, d = spice_tran(vin, f0, dict(gain=g, master=0.02), nodes=("send",))
            y = d["send"] - d["send"].mean()
            _, th = thd(t, d["send"], f0)
            ax.plot(t * 1e3, y, color=C[i], label=f"{vin*1e3:.0f} mV pk in: {abs(y).max():.2f} V pk, THD {th*100:.0f} %")
            RES["touch"].setdefault(gname, {})[f"{vin*1e3:.0f}mV"] = dict(send_pk=float(abs(y).max()), thd_pct=th * 100)
        ax.set(xlabel="ms", ylabel="FX SEND (V)", title=gname, ylim=(-1.0, 1.6))
        ax.legend(fontsize=7.5, loc="upper right")
    save(fig, "preamp_touch.png")


# ---------------- 6. output power -------------------------------------------
def fig_power():
    f0 = 440.
    ms = [0.02, 0.04, 0.07, 0.1, 0.15, 0.2, 0.3, 0.45, 0.7, 1.0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9))
    rows = []
    for m in ms:
        t, d = spice_tran(0.1, f0, dict(gain=0.03, master=m), nodes=("spk", "g6"))
        y = d["spk"] - d["spk"].mean()
        p = float((y ** 2).mean() / num(VALUES["RSPK"]))
        _, th = thd(t, d["spk"], f0)
        rows.append((m, p, th * 100))
    r = np.array(rows)
    a.plot(r[:, 2], r[:, 1], "-o", color=C[0], ms=5)
    a.set(xlabel="THD at speaker (%)", ylabel="output power into 8 ohm (W)", title="Power vs distortion (clean preamp, MASTER swept)")
    p5 = float(np.interp(5, r[:, 2], r[:, 1]))
    p10 = float(np.interp(10, r[:, 2], r[:, 1]))
    a.annotate(f"{p5:.1f} W @ 5 % THD", (5, p5), (12, p5 - 1.2), arrowprops=dict(arrowstyle="-", color=INK2), fontsize=9)
    t, d = spice_tran(0.1, f0, dict(gain=0.03, master=0.45), nodes=("spk",))
    b.plot(t * 1e3, d["spk"], color=C[0], label="clean preamp, edge of power-amp clip")
    t, d = spice_tran(0.15, f0, dict(gain=1.0, master=1.0), nodes=("spk",))
    y = d["spk"] - d["spk"].mean()
    pmax = float((y ** 2).mean() / num(VALUES["RSPK"]))
    b.plot(t * 1e3, d["spk"], color=C[1], label=f"everything on 10 ({pmax:.1f} W)")
    b.set(xlabel="ms", ylabel="speaker voltage (V)", title="Speaker waveform, 440 Hz")
    b.legend(fontsize=8, loc="upper right")
    RES["power"] = dict(P_5pct=p5, P_10pct=p10, P_max_square=pmax, sweep=rows)
    save(fig, "power.png")


# ---------------- 7. frequency responses -------------------------------------
def fig_freq():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9))
    for i, (lab, g) in enumerate([("GAIN 10", 1.0), ("GAIN 7", 0.3), ("GAIN 5", 0.1), ("GAIN 3", 0.03)]):
        f, db = spice_ac("send", "in", dict(gain=g))
        a.semilogx(f, db, color=C[i], label=lab)
    a.set(xlim=(20, 20000), xlabel="Hz", ylabel="input to FX SEND (dB)", title="Input to FX SEND, tone controls at 5")
    a.legend(fontsize=8)
    f, db = spice_ac("spk", "ret", dict(master=1.0, mid=0.5))
    b.semilogx(f, db, color=C[0], label="with NFB (R24 22k)")
    f2, db2 = spice_ac("spk", "ret", dict(master=1.0, mid=0.5), nfb=False)
    b.semilogx(f2, db2, color=C[1], label="NFB lifted")
    b.set(xlim=(20, 20000), xlabel="Hz", ylabel="RETURN to speaker (dB)", title="Return-to-speaker, MASTER 10")
    b.legend(fontsize=8)
    RES["nfb_db"] = float(np.interp(1000, f2, db2) - np.interp(1000, f, db))
    RES["gain_ret_spk_db"] = float(np.interp(1000, f, db))
    f, db = spice_ac("send", "in", dict(gain=1.0))
    RES["gain_in_send_max_db"] = float(np.interp(1000, f, db))
    save(fig, "freq.png")


if __name__ == "__main__":
    dc = fig_psu()
    # all small-signal / transient runs use the settled reservoir voltage
    import simlib
    _n = simlib.netlist

    def _netlist(*a, **k):
        if k.get("psu", "dc") == "dc":
            k.setdefault("b0", dc["b0"])
        return _n(*a, **k)
    netlist = _netlist  # noqa: F811
    globals()["netlist"] = _netlist
    fig_triode(dc)
    fig_6v6(dc)
    fig_tone()
    fig_touch()
    fig_power()
    fig_freq()
    with open(os.path.join(OUT, "sim_results.json"), "w") as fh:
        json.dump(RES, fh, indent=1)
    print(json.dumps({k: v for k, v in RES.items() if k in ("6v6", "power", "nfb_db", "gain_ret_spk_db")}, indent=1))
    print(json.dumps(RES["psu"], indent=1))
