#!/usr/bin/env python3
# Usage (requires policyengine-us==2.153.1): python scripts/audit/tax_check.py calibration_v2/lca_wage_draws.parquet
# Audit result (Nov 25, 2026): average rate 20.505226850720014 percent (federal part 17.4554), identical to tax_summary.json.
"""Independent recomputation of the average income-tax rate on STEM entry wages (audit, Nov 2026).
Federal: 2024 single-filer brackets applied to gross wages (non-resident 1040-NR, no standard
deduction, no FICA). State: policyengine-us state_income_tax for a single 27-year-old resident.
Headline: within each state, 100 equal position-weight wage strata of new-employment level I-II
LCA positions in SOC 15-1252, 15-1211, 15-2051, 17-2071; strata weighted by state positions."""
import sys, numpy as np, pandas as pd
from importlib.metadata import version
from policyengine_us import Simulation
STATES = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
d = pd.read_parquet(sys.argv[1])
d = d[(d.new >= 1) & d.state.isin(STATES) & d.soc.isin(["15-1252","15-1211","15-2051","17-2071"])]
EDGES=[0,11600,47150,100525,191950,243725,609350,np.inf]; RATES=[.10,.12,.22,.24,.32,.35,.37]
def federal(w): return sum(r*np.clip(w-lo,0,hi-lo) for lo,hi,r in zip(EDGES,EDGES[1:],RATES))
num=den=0.0; fed_only=0.0
for st, g in d.groupby("state"):
    g=g.sort_values("monthly_wage_2024", kind="stable"); cw=g.weight.cumsum().to_numpy(); a=g.monthly_wage_2024.to_numpy()*12
    w=a[np.searchsorted(cw, cw[-1]*(np.arange(100)+0.5)/100)]
    sit={"people":{},"tax_units":{},"households":{},"families":{},"spm_units":{},"marital_units":{}}
    for i,x in enumerate(w):
        p=f"p{i}"; sit["people"][p]={"age":{"2024":27},"employment_income":{"2024":float(x)}}
        for k,pre in [("tax_units","t"),("families","f"),("spm_units","s"),("marital_units","m")]: sit[k][f"{pre}{i}"]={"members":[p]}
        sit["households"][f"h{i}"]={"members":[p],"state_code":{"2024":st}}
    stx=np.asarray(Simulation(situation=sit).calculate("state_income_tax",2024))
    r=(federal(w)+stx)/w; wt=cw[-1]/100
    num+=wt*r.sum(); fed_only+=wt*(federal(w)/w).sum(); den+=wt*100
print("policyengine-us", version("policyengine-us"), "states", d.state.nunique(), "positions", den)
print("average rate (%)", 100*num/den, " federal part (%)", 100*fed_only/den)
