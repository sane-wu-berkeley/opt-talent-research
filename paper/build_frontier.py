#!/usr/bin/env python3
"""Figure 2: OPT access lost over the two shares public records do not reveal.

    python paper/build_frontier.py           # writes paper/figures/frontier.pdf
    python paper/build_frontier.py --print   # also prints the scenario points

Axes: the offer share at recommendation (o) and the self-financing share among
graduates without an offer (nu), both on [0, 1]; one panel per offer-arrival
probability pi_w. Data: calibration_v2/frontier_grid.csv from Task 11
(theory/v2/task11_conditional.py). Without that file the panels show the closed
form 100(1-o)(1-nu)(1-pi_w), which Task 11 reproduces when every match clears the
fee. The horizontal line marks the I-20 reference share (sevis/buffer-ge-fee). The light
band brackets the offer share between the external benchmarks bench/o-lo and bench/o-hi
(calibration_v2/frictions/bench_external.csv); it is a bracket, not an estimate.
"""

import argparse
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
GRID = HERE.parent / "calibration_v2" / "frontier_grid.csv"
NUMBERS = HERE / "v2_numbers.tex"
OUT = HERE / "figures" / "frontier.pdf"
PI_W = (0.25, 0.5, 0.75)
SCEN = {"lo": 0.25, "mid": 0.5, "hi": 0.75}
# single-hue sequential ramp (blue, light -> dark)
RAMP = ["#f4f8fd", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
INK, MUTED = "#1f2328", "#59636e"
AXIS = np.round(np.arange(0, 1.0001, 0.05), 2)


def keys():
    pat = re.compile(r"^\\setv(p?)\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", re.M)
    vals, prov = {}, set()
    for p, k, v, _ in pat.findall(NUMBERS.read_text()):
        try:
            vals[k] = float(v)
        except ValueError:
            continue
        if p:
            prov.add(k)
    return vals, prov


def surface(pw):
    """Return (offer axis, self-financing axis, access-loss matrix [nu, o], from_grid)."""
    if GRID.exists():
        g = pd.read_csv(GRID)
        g = g[np.isclose(g.pi_w, pw)]
        z = g.pivot(index="selffin_share", columns="offer_share", values="access_loss_pct")
        return z.columns.to_numpy(), z.index.to_numpy(), z.to_numpy(), True
    O, N = np.meshgrid(AXIS, AXIS)
    return AXIS, AXIS, 100 * (1 - O) * (1 - N) * (1 - pw), False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true")
    args = ap.parse_args()
    vals, prov = keys()
    nu_ref = vals["sevis/buffer-ge-fee"] / 100
    o_lo, o_hi = vals["bench/o-lo"] / 100, vals["bench/o-hi"] / 100
    provisional = any(k.startswith("cond/") for k in prov) or not GRID.exists()

    plt.rcParams.update({"font.size": 8.5, "pdf.fonttype": 42, "font.family": "DejaVu Sans",
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED})
    cmap = LinearSegmentedColormap.from_list("seqblue", RAMP)
    levels = np.arange(0, 80.1, 10)
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.75), sharey=True, layout="constrained")
    used_grid = False
    for ax, pw in zip(axes, PI_W):
        x, y, z, from_grid = surface(pw)
        used_grid |= from_grid
        cf = ax.contourf(x, y, z, levels=levels, cmap=cmap, vmin=0, vmax=80)
        cs = ax.contour(x, y, z, levels=levels[1:-1], colors="white", linewidths=0.6)
        ax.clabel(cs, fmt="%d", fontsize=6.5, inline=True, inline_spacing=2)
        ax.axvspan(o_lo, o_hi, facecolor="white", alpha=0.22, lw=0, zorder=2)
        for edge in (o_lo, o_hi):
            ax.axvline(edge, color="white", lw=1.1, ls=(0, (1, 1.5)), zorder=3)
        ax.axhline(nu_ref, color=INK, lw=1.0, ls=(0, (4, 2)))
        if pw == 0.75:
            ax.text(0.98, nu_ref + 0.03, f"I-20 reference ({100 * nu_ref:.1f}%)", ha="right",
                    va="bottom", fontsize=6.8, color=INK)
        if pw == 0.5:
            for name, o in SCEN.items():
                ax.plot(o, nu_ref, marker="o", ms=4.5, mfc="white", mec=INK, mew=0.9, zorder=5,
                        clip_on=False)
                ax.text(o, nu_ref + 0.045, name, ha="center", va="bottom", fontsize=6.5, color=INK)
            ax.text(0.5 * (o_lo + o_hi), 0.955, "benchmark range of $o$", ha="center", va="top",
                    fontsize=6.5, color=INK, zorder=6)
        ax.set_title(fr"$\pi_w$ = {pw:g}", fontsize=8.5, color=INK)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([0, 0.5, 1])
        ax.set_xticklabels(["0", "0.5", "1"])
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel(r"Self-financing share without an offer, $\nu$")
    fig.supxlabel("Offer share at recommendation, $o$", fontsize=8.5, color=INK)
    bar = fig.colorbar(cf, ax=axes, shrink=0.9, pad=0.015)
    bar.set_label("Lose OPT access (% of prospective users)", color=INK, fontsize=8)
    bar.outline.set_visible(False)
    if provisional:
        fig.text(0.5, 0.5, "PROVISIONAL", fontsize=26, color="#be1e1e", alpha=0.12,
                 ha="center", va="center", rotation=12, weight="bold")
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT)
    if args.print:
        src = "Task 11 grid" if used_grid else "closed form"
        print(f"frontier: {src}; I-20 reference nu = {nu_ref:.4f}; provisional = {provisional}")
        x, y, z, _ = surface(0.5)
        j = int(np.argmin(np.abs(y - nu_ref)))
        for name, o in SCEN.items():
            i = int(np.argmin(np.abs(x - o)))
            print(f"  {name}: o = {o:.2f}, nu = {y[j]:.2f} (grid point nearest the reference),"
                  f" pi_w = 0.5 -> access loss {z[j, i]:.1f}%")


if __name__ == "__main__":
    main()
