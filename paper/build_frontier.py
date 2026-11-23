#!/usr/bin/env python3
"""Build figures/frontier.pdf (Figure 2): the enrollment effect of the
proposed fee over (probability of an offer when the fee is due, median
residual cash), with the SEVIS and I-20 anchors.

Usage (from the repository root or paper/):
    python paper/build_frontier.py            # data mode if the grid exists
    python paper/build_frontier.py --print    # also print anchor values

Data mode.  Reads calibration_v2/frontier_grid.csv written by the v2
simulation, with columns
    offer_prob        probability of an offer at the earliest filing date (0-1)
    median_cash_k     median residual cash at recommendation ($1,000, 2024)
    enroll_change_pct percent change in enrollment under the proposed fees
    access_loss_pct   percent of exposed graduates losing OPT access (optional)
on a rectangular grid.

Provisional mode (grid absent).  Evaluates the exclusion rule of
Propositions 1-2 in closed form: a graduate without an offer is excluded if
her cash is below the fee and no offer arrives during a two-month wait,
    access_loss = (1 - o) * Pr(cash < f | median m) * (1 - pi_2),
with lognormal cash (log s.d. 1) and pi_2 = sevis/piw-two.  Enrollment
falls by E_SHARE times the access loss.  The figure is stamped PROVISIONAL.

Anchors always come from paper/v2_numbers.tex:
    offer interval  [sevis/offer-low, sevis/offer-high]  (percent)
    cash interval   sevis/buffer-p50 x [0.25, 0.75]      ($1,000)
"""
from __future__ import annotations

import argparse
import csv
import math
import re
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
NUMBERS = HERE / "v2_numbers.tex"
GRID = HERE.parent / "calibration_v2" / "frontier_grid.csv"
OUT = HERE / "figures" / "frontier.pdf"

E_SHARE = 0.4      # provisional: share of excluded graduates who forgo enrollment
CASH_SD_LOG = 1.0  # provisional: log s.d. of residual cash
DEPLETION = (0.25, 0.50, 0.75)


def read_numbers(path: Path) -> dict[str, float]:
    vals = {}
    pat = re.compile(r"\\setvp?\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}")
    for line in path.read_text().splitlines():
        line = line.split("%", 1)[0]
        for key, val, _ in pat.findall(line):
            try:
                vals[key] = float(val)
            except ValueError:
                pass
    return vals


def norm_cdf(x):
    return 0.5 * (1.0 + np.vectorize(math.erf)(np.asarray(x) / math.sqrt(2.0)))


def provisional(o, m, v):
    fee = v["pol/fee-init-real"]
    pi2 = v["sevis/piw-two"] / 100.0
    short = norm_cdf((np.log(fee) - np.log(m)) / CASH_SD_LOG)
    access = (1.0 - o) * short * (1.0 - pi2)
    fixed = (1.0 - o) * short
    return 100 * access, -100 * E_SHARE * access, -100 * E_SHARE * fixed


def anchors(v):
    lo, hi = v["sevis/offer-low"] / 100, v["sevis/offer-high"] / 100
    p50 = v["sevis/buffer-p50"]
    return {
        "A": (hi, DEPLETION[2] * p50),
        "B": ((lo + hi) / 2, DEPLETION[1] * p50),
        "C": (lo, DEPLETION[0] * p50),
    }


def load_grid(path: Path):
    rows = list(csv.DictReader(path.open()))
    o = sorted({float(r["offer_prob"]) for r in rows})
    m = sorted({float(r["median_cash_k"]) for r in rows})
    z = np.full((len(m), len(o)), np.nan)
    for r in rows:
        z[m.index(float(r["median_cash_k"])), o.index(float(r["offer_prob"]))] = float(r["enroll_change_pct"])
    if np.isnan(z).any():
        raise ValueError(f"{path} is not a complete rectangular grid")
    return np.array(o), np.array(m), z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true", help="print anchor values")
    args = ap.parse_args()
    v = read_numbers(NUMBERS)
    anc = anchors(v)

    if GRID.exists():
        o, m, z = load_grid(GRID)
        mode = "data"
    else:
        o = np.linspace(0.05, 0.95, 91)
        m = np.linspace(2.0, 100.0, 99)
        oo, mm = np.meshgrid(o, m)
        _, z, _ = provisional(oo, mm, v)
        mode = "provisional"

    if args.print or mode == "provisional":
        for name, (oa, ma) in anc.items():
            if mode == "provisional":
                acc, enr, fix = provisional(np.array(oa), np.array(ma), v)
                print(f"anchor {name}: offer={oa:.3f} cash={ma:.1f}k  access_loss={float(acc):.1f}%  "
                      f"enroll={float(enr):.1f}%  enroll_fixed_filing={float(fix):.1f}%")
            else:
                print(f"anchor {name}: offer={oa:.3f} cash={ma:.1f}k")

    plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm", "font.size": 10})
    fig, ax = plt.subplots(figsize=(6.4, 4.3))
    levels = np.arange(np.floor(z.min() / 5) * 5, 0.01, 5)
    cf = ax.contourf(o, m, z, levels=levels, cmap="Greys_r", alpha=0.85)
    cs = ax.contour(o, m, z, levels=levels, colors="k", linewidths=0.6)
    ax.clabel(cs, fmt="%d", fontsize=8, inline=True)
    cb = fig.colorbar(cf, ax=ax, pad=0.02)
    cb.set_label("Enrollment change (percent)")

    lo, hi = v["sevis/offer-low"] / 100, v["sevis/offer-high"] / 100
    p50 = v["sevis/buffer-p50"]
    ax.add_patch(Rectangle((lo, DEPLETION[0] * p50), hi - lo, (DEPLETION[2] - DEPLETION[0]) * p50,
                           fill=False, edgecolor="#b01e1e", linewidth=1.6, linestyle="--"))
    for name, (oa, ma) in anc.items():
        ax.plot(oa, ma, marker="o", color="#b01e1e", markersize=5)
        ax.annotate(name, (oa, ma), xytext=(5, 4), textcoords="offset points", color="#b01e1e", fontsize=10)

    ax.set_xlabel("Probability of an offer when the fee is due")
    ax.set_ylabel("Median residual cash (\\$1,000, 2024)")
    ax.set_xlim(o.min(), o.max())
    ax.set_ylim(m.min(), m.max())
    if mode == "provisional":
        ax.text(0.5, 0.55, "PROVISIONAL", transform=ax.transAxes, fontsize=34, color="#b01e1e",
                alpha=0.18, ha="center", va="center", rotation=22, weight="bold")
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor="white", metadata={"CreationDate": None, "ModDate": None})
    print(f"wrote {OUT} ({mode} mode)")


if __name__ == "__main__":
    main()
