"""Draw the empirical support diagnostic, or a verified production frontier."""

import argparse
import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "calibration_v2"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args()
    status = json.loads((OUT / "production_status.json").read_text())
    anchors = status["proxy_anchors"]
    plt.rcParams.update(
        {
            "font.size": 9,
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "font.family": "DejaVu Sans",
        }
    )
    fig, (ax, detail) = plt.subplots(
        1, 2, figsize=(7, 3.35), width_ratios=[1.38, 1], layout="constrained"
    )
    if status["simulation_executed"]:
        raw = pd.read_csv(OUT / "frontier_grid.csv")
        grid = raw.pivot(
            index="median_cash_k", columns="offer_prob", values="enroll_change_pct"
        )
        if (
            grid.shape != (50, 19)
            or grid.isna().any().any()
            or not (
                np.allclose(grid.columns, np.arange(0.05, 1, 0.05))
                and np.allclose(grid.index, np.arange(2, 102, 2))
            )
        ):
            raise ValueError("Incomplete or nonconforming production grid")
        surface = ax.contourf(grid.columns, grid.index, grid, cmap="viridis")
        fig.colorbar(surface, ax=ax, label="Enrollment change (%)")
    else:
        ax.add_patch(
            Rectangle(
                (0.05, 2), 0.9, 98, edgecolor="#42627a", facecolor="#e9eff4", lw=1
            )
        )
        ax.text(
            0.50,
            55,
            "Prespecified\nsimulation domain",
            ha="center",
            va="center",
            color="#324f66",
        )
    x, y = np.array(list(anchors.values())).T
    ax.scatter(x, y, marker="D", s=24, c="#a44523", zorder=4)
    ax.set(
        xlim=(0, 1.04),
        ylim=(-4, 104),
        xlabel="Probability of an early offer",
        ylabel="Residual cash (thousands of 2024 dollars)",
    )
    ax.set_title("A. Proposed grid and proxies", loc="left", fontsize=10)
    detail.bar(list(anchors), y, color=["#44657d", "#668196", "#8aa0b0"], width=0.55)
    for i, m in enumerate(y):
        detail.text(i, m + 0.06, f"${m:.2f}k", ha="center", va="bottom")
    detail.axhline(2, ls="--", lw=1, color="#666666")
    detail.text(2.46, 2.04, "Grid minimum", ha="right", va="bottom", fontsize=8)
    detail.set(
        xlim=(-0.55, 2.55),
        ylim=(0, 2.35),
        xlabel="Administrative proxy point",
        ylabel="Residual cash (thousands)",
    )
    detail.set_title("B. Cash coordinates in detail", loc="left", fontsize=10)
    fig.savefig(
        HERE / "figures/frontier.pdf", metadata={"CreationDate": None, "ModDate": None}
    )
    plt.close(fig)
    if args.print:
        print(status["status"], anchors)


if __name__ == "__main__":
    main()
