"""Task 11 input 7: did nonresident master's awards fall in never-listed fields after 2008?

Uses the ICPSR V1 award files and the field classification behind Table 2, Panel B
(scripts/historical_inputs/entry_and_takeup.py). For control fields (unlisted through 2014),
compute ln(nonresident) - ln(domestic) master's awards by year, fit a linear trend on 2004-07,
and report the mean post-2008 deviation with a field-cluster bootstrap. Switching of
nonresident students from control into newly eligible fields would make the deviation negative.
Treated fields are shown for comparison.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/historical_inputs"))
from entry_and_takeup import awards, DATA  # noqa: E402

a = awards()
cls = pd.read_parquet(DATA / "icpsr_checks/classification.parquet")[["cip", "cohort"]]
a = a.merge(cls, on="cip", validate="m:1")
a["dom"] = a.total - a.nr
fields = a.groupby(["cip", "cohort", "year"])[["nr", "dom"]].sum().reset_index()
YEARS = range(2004, 2015)


def deviation(f):
    s = f.groupby("year")[["nr", "dom"]].sum().reindex(YEARS)
    r = np.log(s.nr) - np.log(s.dom)
    pre = r.loc[2004:2007]
    slope, icpt = np.polyfit(pre.index, pre.values, 1)
    dev = r - (icpt + slope * np.array(list(YEARS)))
    return dev.loc[2008:2014].mean(), dev


rng = np.random.default_rng(20261123)
out = []
for label, mask in [("control (unlisted through 2014)", (fields.cohort == 0) | (fields.cohort > 2014)),
                    ("treated (2008, 2011, 2012)", fields.cohort.isin([2008, 2011, 2012]))]:
    f = fields[mask]
    est, dev = deviation(f)
    cips = f.cip.unique()
    boots = []
    for _ in range(500):
        pick = rng.choice(cips, len(cips))
        g = f.set_index("cip").loc[pick].reset_index()
        boots.append(deviation(g)[0])
    se = float(np.std(boots, ddof=1))
    out.append(dict(group=label, fields=len(cips), mean_post_deviation=est, se=se,
                    ci_low=est - 1.96 * se, ci_high=est + 1.96 * se,
                    **{f"dev_{y}": dev.loc[y] for y in YEARS}))
res = pd.DataFrame(out)
res.to_csv(ROOT / "calibration_v2/task11_control_switching.csv", index=False)
print(res[["group", "fields", "mean_post_deviation", "se", "ci_low", "ci_high"]].to_string())
