#!/usr/bin/env python3
"""Figure: institution-level event study of 2008 STEM-list exposure (paper/figures/inst_event.pdf).

Coefficients on exposure x year (base 2007) with institution and state-year fixed effects,
standard errors clustered by institution; data calibration_v2/frictions/p1_event_study_robust.csv
(scripts/frictions/inst_did_es.py, both runs). All 1,410 institutions. Panel (a): the log
nonresident share of master's awards. Panel (b): asinh nonresident and asinh domestic awards,
which show what moves the share after 2016.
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
PANELS = [("(a) Log nonresident share of awards",
           [("all|NR share", "Log nonresident share", "#256abf", "o", 0.0, True)]),
          ("(b) Award counts (asinh)",
           [("all|asinh NR", "Nonresident awards", "#c4651c", "s", -0.12, False),
            ("all|asinh DOM", "Domestic awards", "#59636e", "^", 0.12, True)])]


def draw(ax, e, series):
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.axvline(2007.5, color=MUTED, lw=0.8, ls=(0, (4, 2)))
    for tag, label, col, mk, off, filled in series:
        g = e[e.tag == tag].sort_values("year")
        g = pd.concat([g, pd.DataFrame({"year": [2007], "est": [0.0], "se": [0.0]})]).sort_values("year")
        ax.errorbar(g.year + off, g.est, yerr=1.96 * g.se, fmt=mk + "-", color=col, ms=4.0, lw=1.3,
                    elinewidth=0.8, capsize=0, mfc=col if filled else "white", mec=col, label=label)
    ax.plot([2007], [0], marker="D", ms=4.6, mfc="white", mec=INK, zorder=5)
    ax.set_xticks(range(2004, 2020, 3))
    ax.set_xlim(2003.4, 2019.6)
    ax.grid(axis="y", color=GRIDC, lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def main():
    e = pd.read_csv(SRC)
    plt.rcParams.update({"font.size": 8.3, "pdf.fonttype": 42, "font.family": "DejaVu Sans",
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.titlesize": 8.5, "axes.titlelocation": "left"})
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.75), layout="constrained")
    for ax, (title, series) in zip(axes, PANELS):
        draw(ax, e, series)
        ax.set_title(title, color=INK)
        if len(series) > 1:
            ax.legend(frameon=False, loc="upper center", fontsize=7.6)
    axes[0].set_ylabel("Coefficient on 2008 exposure")
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT)


if __name__ == "__main__":
    main()
