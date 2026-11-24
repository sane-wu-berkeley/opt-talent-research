"""Run under policyengine-us, for synthetic single adult tax units in 2024 dollars."""

import json
import numpy as np, pandas as pd
from policyengine_us import Simulation
from importlib.metadata import version
from sources import OUT


def liabilities(state, wages):
    people = {}
    units = {}
    households = {}
    families = {}
    spm = {}
    marital = {}
    for i, w in enumerate(wages):
        pid = f"p{i}"
        members = {"members": [pid]}
        people[pid] = {"age": {"2024": 27}, "employment_income": {"2024": float(w)}}
        for prefix, d in [("t", units), ("f", families), ("s", spm), ("m", marital)]:
            d[f"{prefix}{i}"] = members.copy()
        households[f"h{i}"] = {**members, "state_code": {"2024": state}}
    s = Simulation(
        situation={
            "people": people,
            "tax_units": units,
            "households": households,
            "families": families,
            "spm_units": spm,
            "marital_units": marital,
        }
    )
    state_tax = np.asarray(s.calculate("state_income_tax", 2024))
    # Non-treaty 1040-NR single filer with no itemized deductions.
    federal = np.zeros_like(wages)
    edges = [0, 11600, 47150, 100525, 191950, 243725, 609350, float("inf")]
    for lo, hi, rate in zip(
        edges, edges[1:], [0.1, 0.12, 0.22, 0.24, 0.32, 0.35, 0.37]
    ):
        federal += rate * np.clip(wages - lo, 0, hi - lo)
    return (federal + state_tax) / wages


def main():
    import us

    wage = pd.read_parquet(OUT / "lca_wage_draws.parquet")
    wage = wage[
        wage.new.ge(1) & wage.state.isin([s.abbr for s in us.states.STATES] + ["DC"])
    ]
    rows = []
    headline = []
    for state, d in wage.groupby("state"):
        groups = []
        amounts = []
        for (soc, lvl), g in d.groupby(["soc", "level"]):
            z = g.sort_values("monthly_wage_2024")
            a = z.monthly_wage_2024.to_numpy() * 12
            wt = z.weight.cumsum().to_numpy()
            for pct in [10, 25, 50, 75, 90]:
                amounts.append(a[np.searchsorted(wt, wt[-1] * pct / 100)])
                groups.append((soc, lvl, pct, 0))
        z = d[d.soc.isin(["15-1252", "15-1211", "15-2051", "17-2071"])].sort_values(
            "monthly_wage_2024"
        )
        if len(z):
            wt = z.weight.cumsum().to_numpy()
            a = z.monthly_wage_2024.to_numpy() * 12
            for val in a[np.searchsorted(wt, wt[-1] * (np.arange(100) + 0.5) / 100)]:
                amounts.append(val)
                groups.append(("stem", "all", 0, wt[-1] / 100))
        rates = liabilities(state, np.array(amounts, dtype=float))
        for (soc, lvl, pct, weight), rate in zip(groups, rates):
            if weight:
                headline.append((weight, rate))
            else:
                rows.append([soc, lvl, pct, state, rate])
        print(state, flush=True)
    pd.DataFrame(
        rows, columns=["soc", "level", "wage_pctile", "state", "avg_rate"]
    ).to_csv(OUT / "tax_rates.csv", index=False)
    w, r = np.array(headline).T
    (OUT / "tax_summary.json").write_text(
        json.dumps(
            {
                "percent": 100 * np.average(r, weights=w),
                "positions": w.sum(),
                "policyengine_us": version("policyengine-us"),
                "standard": "2024 single, no federal deductions/treaty/FICA; state resident single-filer schedule; 100 equal position-weight strata within state for headline",
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
