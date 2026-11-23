"""Regenerate manuscript-specific exhibits from the existing data and production model."""

from dataclasses import replace
from pathlib import Path
import importlib.util
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
from calibration_inputs import finance_inputs
from common import DATA, TAB

os.environ.setdefault("SOURCE_DATE_EPOCH", "0")
spec = importlib.util.spec_from_file_location(
    "quantitative", ROOT / "scripts/06_production_counterfactuals.py"
)
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def rows(name, values):
    (HERE / "tables" / f"{name}.tex").write_text(
        "".join(" & ".join(map(str, line)) + r" \\" + "\n" for line in values)
    )


def capacity_shares():
    assignment = finance_inputs().quartile
    cells = pd.read_parquet(DATA / "ma_cells.parquet")
    obs = cells[cells.year.isin([2014, 2019]) & cells.cohort.eq(2008)].copy()
    obs["group"] = (
        obs.school.astype(str).map(assignment).astype("string").fillna("Unclassified")
    )
    nr = obs.pivot_table(index="group", columns="year", values="nr", aggfunc="sum")
    assert nr.sum().tolist() == [38271, 59531] and nr.loc["Q4"].tolist() == [
        14660,
        20427,
    ]
    assert nr.loc["Q1"].tolist() == [2890, 5268]
    results = []
    for group in [*nr.index, "All institutions"]:
        pair = nr.sum() if group == "All institutions" else nr.loc[group]
        shares = 100 * pair / nr.sum()
        results.append(
            [
                group,
                f"{pair[2014]:,.0f}",
                f"{shares[2014]:.2f}",
                f"{pair[2019]:,.0f}",
                f"{shares[2019]:.2f}",
                f"{shares[2019] - shares[2014]:+.2f}",
            ]
        )
    rows("capacity", results)


def read_table(name):
    text = (TAB / (name + ".md")).read_text()
    lines = [s for s in text.splitlines() if s.startswith("|")]

    def parse(line):
        return [c.strip() for c in line.strip("|").split("|")]

    return pd.DataFrame([parse(l) for l in lines[2:]], columns=parse(lines[0]))


def contracts_and_welfare():
    wages = pd.read_parquet(model.RAW / "wage_draws.parquet")
    published = read_table("production_transport")
    welfare = []
    escrow = []
    for regime in model.REGIMES:
        label = regime.replace("_friction", "").capitalize()
        p = model.ref.load_params(regime=regime)
        pop = model.population(p, wages)
        for years in (0, 6):
            par = replace(p, G_years=years)
            scale, intercept, _, _ = model.calibrate(par, pop, 0.1913)
            base, entry = model.solve(par, pop, "No fee", scale, intercept)
            fee, _ = model.solve(par, pop, "Upfront", scale, intercept, entry)
            d = {key: fee[key] - base[key] for key in fee}
            verified = published[
                (published.regime == regime)
                & (published["H-1B continuation years"].astype(float) == years)
                & (published["W log-liquidity premium"].astype(float) == 0)
            ].iloc[0]
            assert abs(float(verified["global CE change"]) - d["global_ce"]) < 0.0001
            welfare.append(
                [label, "OPT only" if not years else "With H-1B"]
                + [
                    f"{v:.2f}"
                    for v in [
                        100 * fee["enrollment"],
                        d["student"] - d["risk"],
                        d["firm"],
                        d["school"],
                        d["global_ce"],
                        d["us"],
                    ]
                ]
            )

        # The named-sponsor comparison uses the six-year continuation economy.
        def escrow_at_rate(multiplier, risk=False):
            policy = replace(p, F1=p.F1 * multiplier, F2=p.F2 * multiplier)
            result, _ = model.solve(
                policy, pop, "Employer escrow", scale, intercept, entry, risk=risk
            )
            return result

        target = fee["receipts"]
        lower = 1e-5
        for upper in np.linspace(0.02, 3.0, 150):
            if escrow_at_rate(upper)["receipts"] >= target:
                break
            lower = upper
        else:
            raise ValueError(
                f"Escrow receipts for {regime} do not reach {target:.3f} on the searched range"
            )
        multiplier = brentq(
            lambda rate: escrow_at_rate(rate)["receipts"] - target,
            lower,
            upper,
            xtol=1e-9,
        )
        matched = escrow_at_rate(multiplier, risk=True)
        fixed = escrow_at_rate(1)
        assert abs(matched["receipts"] - target) < 0.01
        assert np.isclose(
            matched["enrollment"],
            matched["recommendations"] + matched["timing"] + matched["price"],
        )
        escrow.append(
            [
                label,
                f"{target:.2f}",
                f"{multiplier:.4f}",
                f"{100 * fixed['enrollment']:.2f}",
                f"{100 * matched['enrollment']:.2f}",
                f"{matched['global_ce'] - fee['global_ce']:.2f}",
                f"{matched['us'] - fee['us']:.2f}",
            ]
        )
    rows("window_welfare", welfare)
    rows("escrow", escrow)


def figures():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
        }
    )

    def finish(fig, name):
        fig.savefig(HERE / "figures" / f"{name}.pdf", facecolor="white")
        plt.close(fig)

    es = read_table("count_event_study")
    series = (
        es.set_index(es.Coefficient.str[-4:].astype(int))
        .drop(columns="Coefficient")
        .astype(float)
    )
    fig, ax = plt.subplots(figsize=(6.25, 2.8), layout="constrained")
    ax.axhline(0, color=".55", linewidth=0.7)
    ax.axvline(2015.5, color=".45", linestyle="--", linewidth=0.8)
    ax.errorbar(
        series.index,
        series.Estimate,
        yerr=[series.Estimate - series["2.5%"], series["97.5%"] - series.Estimate],
        fmt="o",
        color="#214c67",
        capsize=3.5,
        ms=5,
    )
    ax.plot(2014, 0, marker="D", ms=4, color="white", markeredgecolor="black")
    ax.set(
        xticks=range(2012, 2020),
        ylabel="Log relative award rate",
        xlabel="Award year",
        ylim=(-0.16, 0.61),
        xlim=(2011.6, 2019.4),
    )
    finish(fig, "historical_event")
    ex = read_table("production_extrapolation")
    fig, ax = plt.subplots(figsize=(6.25, 2.6), layout="constrained")
    x = np.arange(3)
    for idx, (col, name, color) in enumerate(
        [
            ("Naive enrollment %", "Duration-only score", "#a3afb6"),
            ("Full enrollment %", "Financing model", "#214c67"),
        ]
    ):
        ax.bar(
            x + (idx - 0.5) * 0.32,
            ex[col].astype(float),
            width=0.31,
            label=name,
            color=color,
        )
    ax.axhline(0, color="0.3", lw=0.7)
    ax.set(
        xticks=x,
        xticklabels=["Low", "Baseline", "High"],
        xlabel="Financing and timing frictions",
        ylabel="Enrollment change (%)",
        ylim=(-40, 1),
    )
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    finish(fig, "fee_experiment")
    en = read_table("production_enrollment")
    names = [
        "Upfront",
        "Top subsidy",
        "Pooled financing",
        "Payroll / hybrid",
        "Employer at start",
        "Delay refund",
    ]
    fig, ax = plt.subplots(figsize=(6.25, 3.35), layout="constrained")
    for i, (regime, label, marker, c) in enumerate(
        zip(
            model.REGIMES,
            ["Low", "Baseline", "High"],
            ["o", "s", "^"],
            ["#78909b", "#152f42", "#85803b"],
        )
    ):
        y = np.arange(6) + (i - 1) * 0.19
        vals = (
            en[en.regime.eq(regime)]
            .set_index("design")
            .loc[names, "top_share"]
            .astype(float)
        )
        ax.scatter(100 * vals, y, s=25, marker=marker, color=c, label=label)
    ax.axvline(100 * model.W0, ls=":", lw=1, color=".35", label="2019")
    ax.axvline(100 * model.W14, ls="--", lw=1, color=".35", label="2014")
    ax.set(
        yticks=np.arange(6),
        yticklabels=[
            "Upfront",
            "Top-school subsidy",
            "University pool",
            "Deferred payroll",
            "Employer at start",
            "Delay refund",
        ],
        xlabel="Share at top-capacity institutions (%)",
        ylim=(5.55, -0.6),
        xlim=(33.6, 47),
    )
    ax.legend(
        bbox_to_anchor=(0.5, -0.22),
        loc="upper center",
        ncols=5,
        frameon=False,
        fontsize=8,
        handlelength=1.4,
        columnspacing=1.25,
    )
    finish(fig, "institutional_share")


if __name__ == "__main__":
    capacity_shares()
    contracts_and_welfare()
    figures()
