#!/usr/bin/env python3
"""Figure: institution-level event study of 2008 STEM-list exposure (paper/figures/inst_event.pdf).

Coefficients on exposure x year (base 2007) with institution and state-year fixed effects,
standard errors clustered by institution; data calibration_v2/frictions/p1_event_study_robust.csv
(scripts/frictions/inst_did_es.py). Two outcomes for all 1,410 institutions: the log nonresident
share of master's awards and asinh nonresident awards.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "calibration_v2/frictions/p1_event_study_robust.csv"
OUT = HERE / "figures/inst_event.pdf"
INK, MUTED, GRIDC = "#1f2328", "#59636e", "#d8dee4"
SERIES = [("all|NR share", "Log nonresident share of awards", "#256abf", "o", -0.12),
          ("all|asinh NR", "asinh nonresident awards", "#c4651c", "s", 0.12)]

def main():
    e = pd.read_csv(SRC)
    plt.rcParams.update({"font.size": 8.5, "pdf.fonttype": 42, "font.family": "DejaVu Sans",
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, ax = plt.subplots(figsize=(6.4, 2.9), layout="constrained")
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.axvline(2007.5, color=MUTED, lw=0.8, ls=(0, (4, 2)))
    for tag, label, col, mk, off in SERIES:
        g = e[e.tag == tag].sort_values("year")
        g = pd.concat([g, pd.DataFrame({"year": [2007], "est": [0.0], "se": [0.0]})]).sort_values("year")
        x = g.year + off
        ax.errorbar(x, g.est, yerr=1.96 * g.se, fmt=mk + "-", color=col, ms=4.2, lw=1.4, elinewidth=0.9,
                    capsize=0, mfc="white" if tag.endswith("asinh NR") else col, mec=col, label=label)
    ax.plot([2007], [0], marker="D", ms=5, mfc="white", mec=INK, zorder=5)
    ax.set_xticks(range(2004, 2020, 2))
    ax.set_xlim(2003.4, 2019.6)
    ax.set_ylabel("Coefficient on 2008 exposure")
    ax.grid(axis="y", color=GRIDC, lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=7.8)
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT)

if __name__ == "__main__":
    main()
