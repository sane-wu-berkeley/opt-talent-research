"""Priority 2: first stage (own late start on the leave-out index) and pooled reduced form."""
from pathlib import Path
import pandas as pd, pyfixest as pf, warnings
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[2] / "calibration_v2/frictions"
d = pd.read_parquet(OUT / "p2_sample.parquet"); d = d[d.fy.between(2014, 2022)]
rows = []
for tag, df, dep in [("first stage: own late>60 | authorized", d[d.auth], "late"),
                     ("first stage: own gap days | authorized", d[d.auth], "gap"),
                     ("reduced form: take-up, all", d, "authf")]:
    m = pf.feols(f"{dep} ~ Dz | sc + citizen + cal + fy", data=df, vcov={"CRV1": "school+em"}, lean=True)
    t = m.tidy().loc["Dz"]; rows.append(dict(spec=tag, est=t.Estimate, se=t["Std. Error"], n=m._N)); print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(OUT / "p2_first_stage.csv", index=False)
