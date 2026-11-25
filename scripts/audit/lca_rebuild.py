#!/usr/bin/env python3
"""Independent rebuild of the STEM entry-wage extract from the 12 DOL OFLC quarterly LCA disclosure
files (FY2023-25), written for the v1.0 audit without using scripts/v2/wages.py.
Step 1 (per file): python scripts/audit/lca_rebuild.py extract calibration_v2/raw/LCA_Disclosure_Data_FY2023_Q1.xlsx /tmp/lca23q1.parquet
Step 2 (all):      python scripts/audit/lca_rebuild.py build
Audit result (Nov 25, 2026): 424,448 rows identical to calibration_v2/lca_wage_draws.parquet;
STEM new-employment positions 295,994; p25 7.500000, p50 8.833083, p75 10.141667 ($k/month, 2024 $);
p99.5 cap 16.25; winsorized mean 9.097412; level-I position share 0.3483."""
import sys
if sys.argv[1]=='extract':
    import sys, fastexcel, pandas as pd
    f, out = sys.argv[2], sys.argv[3]
    cols = ["CASE_NUMBER","CASE_STATUS","VISA_CLASS","FULL_TIME_POSITION","PW_WAGE_LEVEL","SOC_CODE",
            "WAGE_RATE_OF_PAY_FROM","WAGE_UNIT_OF_PAY","TOTAL_WORKER_POSITIONS","NEW_EMPLOYMENT","WORKSITE_STATE"]
    d = fastexcel.read_excel(f).load_sheet(0, use_columns=cols).to_pandas()
    n0 = len(d)
    d.to_parquet(out, index=False)
    print(f, n0, d.CASE_STATUS.value_counts().to_dict())
else:
    import glob, re, numpy as np, pandas as pd
    CPI = {2023: 304.702, 2024: 313.689, 2025: 321.943}   # CPI-U annual averages (BLS)
    STEM = ["15-1252","15-1211","15-2051","17-2071"]
    ALL8 = STEM + ["13-1161","13-2051","13-1111","13-2011"]
    UNIT = {"year":1,"month":12,"bi-weekly":26,"week":52,"hour":2080}
    parts=[]; log=[]
    for f in sorted(glob.glob("/tmp/lca*q*.parquet")):
        yy, q = re.search(r"lca(\d\d)q(\d)", f).groups(); fy = 2000+int(yy)
        d = pd.read_parquet(f); n0=len(d)
        soc = d.SOC_CODE.astype(str).str.extract(r"^(\d{2}-\d{4})(?:\.\d{2})?$", expand=False)
        keep = (d.CASE_STATUS.str.strip().str.lower().isin(["certified","certified - withdrawn"]) & d.VISA_CLASS.eq("H-1B")
                & d.FULL_TIME_POSITION.eq("Y") & d.PW_WAGE_LEVEL.isin(["I","II"]) & soc.isin(ALL8))
        d = d[keep].assign(soc=soc[keep], fy=fy, q=int(q))
        d["monthly_wage_2024"] = pd.to_numeric(d.WAGE_RATE_OF_PAY_FROM, errors="coerce")*d.WAGE_UNIT_OF_PAY.str.lower().map(UNIT)/12*CPI[2024]/CPI[fy]
        parts.append(d); log.append((fy,int(q),n0,len(d)))
    d = pd.concat(parts).sort_values(["fy","q"], kind="stable").drop_duplicates("CASE_NUMBER", keep="last")
    d = d.rename(columns={"PW_WAGE_LEVEL":"level","TOTAL_WORKER_POSITIONS":"weight","NEW_EMPLOYMENT":"new","WORKSITE_STATE":"state"})
    d = d.dropna(subset=["monthly_wage_2024","weight"]); d = d[(d.weight>0)&(d.monthly_wage_2024>0)]
    s = d[(d.new>=1) & d.soc.isin(STEM)].sort_values("monthly_wage_2024", kind="stable")
    w = s.weight.to_numpy(float); y = s.monthly_wage_2024.to_numpy()/1000; cw=np.cumsum(w)/w.sum()
    q = lambda p: y[np.searchsorted(cw, p)]
    cap = q(0.995); mean = float(np.average(np.minimum(y,cap), weights=w))
    print("files (fy,q,rows,kept):", log)
    print("all-8-SOC rows after dedup:", len(d), " STEM new-employment rows:", len(s), " positions:", w.sum())
    print("p25 %.6f p50 %.6f p75 %.6f  cap(p99.5) %.4f  winsorized mean %.6f  raw mean %.4f" % (q(.25), q(.5), q(.75), cap, mean, np.average(y,weights=w)))
    print("level I position share %.4f" % (w[s.level.eq('I').to_numpy()].sum()/w.sum()))
    print("SOC position shares:", (s.groupby('soc').weight.sum()/w.sum()).round(4).to_dict())
    ref = pd.read_parquet("calibration_v2/lca_wage_draws.parquet")
    mine = d[["soc","level","fy","state","new","weight","monthly_wage_2024"]].reset_index(drop=True)
    print("rows mine vs repository extract:", len(mine), len(ref))
    key=["soc","level","fy","state","new","weight"]
    a = mine.assign(m=mine.monthly_wage_2024.round(6)).sort_values(key+["m"]).reset_index(drop=True)
    b = ref.assign(m=ref.monthly_wage_2024.round(6)).sort_values(key+["m"]).reset_index(drop=True)
    print("identical row multisets:", len(a)==len(b) and (a[key].astype(str).values==b[key].astype(str).values).all() and np.allclose(a.m.values,b.m.values))
