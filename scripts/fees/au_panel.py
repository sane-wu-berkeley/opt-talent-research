"""Build citizenship x month panels from the Home Affairs BP0016 (485) and BP0015 (500) pivot extracts.
Outputs calibration_v2/fees/au_panel.parquet (local only) with:
  l485      primary first-485 lodgements (Post-Higher Education Work + Post-Vocational Education Work)
  l485_2nd  primary second-485 lodgements (Second Post-Higher Education Work)
  g485      primary first-485 grants
  pool      primary student-visa grants (Higher Ed, PG Research, VET), 12-month sum ending 18 months earlier
  l500_on   primary onshore (In Australia) student-visa lodgements, Higher Ed + PG Research + VET
  l500_off  primary offshore (Outside Australia) student-visa lodgements, all sectors
  l500_off_award / l500_off_elicos  offshore primary lodgements in award vs ELICOS/non-award sectors
"""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
AU = ROOT / "research_audit_2026-10-27/data/australia"; P = AU / "parsed"
OUT = ROOT / "calibration_v2/fees"; OUT.mkdir(parents=True, exist_ok=True)
PAC = ["Fiji", "Papua New Guinea", "Solomon Islands", "Tonga", "Timor-Leste", "Vanuatu", "Kiribati", "Samoa", "Tuvalu",
       "Naoero", "Nauru", "Palau", "Marshall Islands", "Micronesia, Federated States of"]
ASEAN = ["Brunei Darussalam", "Cambodia", "Indonesia", "Lao Peoples Dem Republic", "Malaysia", "Myanmar", "Philippines",
         "Singapore", "Thailand", "Vietnam", "Timor-Leste"]

def ym(df, fycol):
    fy0 = df[fycol].astype(str).str[:4].astype(int)
    mi = df["Month"].astype(str).str.extract(r"(\d{2})")[0].astype(int)   # 1 = July
    year = fy0 + (mi >= 7).astype(int); cm = (mi + 5) % 12 + 1
    return (year * 100 + cm).astype(int)

def agg(df, mask, name):
    return df[mask].groupby(["cit", "ym"], observed=True).Total.sum().rename(name)

h = pd.read_parquet(P / "bp0016l-temporary-graduate-visas-lodged-.parquet")
h["ym"] = ym(h, "Financial Year of Visa Lodged"); h["cit"] = h["Citizenship Country"].astype(str)
prim = h["Applicant Type"] == "Primary"; sub = h["Visa Sub-type"].astype(str)
s = [agg(h, prim & sub.isin(["Post-Higher Education Work", "Post-Vocational Education Work"]), "l485"),
     agg(h, prim & (sub == "Post-Higher Education Work"), "l485_he"),
     agg(h, prim & (sub == "Second Post-Higher Education Work"), "l485_2nd"),
     agg(h, ~prim & sub.isin(["Post-Higher Education Work", "Post-Vocational Education Work"]), "l485_sec")]
hg = pd.read_parquet(P / "bp0016l-temporary-graduate-visa-granted-.parquet")
hg["ym"] = ym(hg, "Financial Year of Visa Grant"); hg["cit"] = hg["Citizenship Country"].astype(str)
s.append(agg(hg, (hg["Applicant Type"] == "Primary") & hg["Visa Sub-type"].astype(str).isin(
    ["Post-Higher Education Work", "Post-Vocational Education Work"]), "g485"))
sl = pd.read_parquet(P / "bp0015l-student-visas-lodged-report-lock.parquet")
sl["ym"] = ym(sl, "Financial Year of Visa Lodged"); sl["cit"] = sl["Citizenship Country"].astype(str)
sp = sl["Applicant Type"] == "Primary"; sec = sl.Sector.astype(str); loc = sl["Client Location"].astype(str)
award = sec.isin(["Higher Education Sector", "Postgraduate Research Sector", "Vocational Education and Training Sector"])
s += [agg(sl, sp & award & (loc == "In Australia"), "l500_on"),
      agg(sl, sp & (loc == "Outside Australia"), "l500_off"),
      agg(sl, sp & (loc == "Outside Australia") & sec.isin(["Higher Education Sector", "Postgraduate Research Sector",
          "Vocational Education and Training Sector", "Schools Sector"]), "l500_off_award"),
      agg(sl, sp & (loc == "Outside Australia") & sec.isin(["Independent ELICOS Sector", "Non-Award Sector"]), "l500_off_elicos")]
sg = pd.read_parquet(P / "bp0015l-student-visas-granted-report-loc.parquet")
sg["ym"] = ym(sg, "Financial Year of Visa Grant"); sg["cit"] = sg["Citizenship Country"].astype(str)
s.append(agg(sg, (sg["Applicant Type"] == "Primary") & sg.Sector.astype(str).isin(
    ["Higher Education Sector", "Postgraduate Research Sector", "Vocational Education and Training Sector"]), "g500"))
d = pd.concat(s, axis=1).reset_index()
cits = d.cit.unique(); months = pd.period_range("2008-07", "2026-09", freq="M")
grid = pd.MultiIndex.from_product([cits, months.year * 100 + months.month], names=["cit", "ym"])
d = d.set_index(["cit", "ym"]).reindex(grid).fillna(0).reset_index()
d["t"] = ((d.ym // 100 - 2008) * 12 + d.ym % 100 - 7).astype(int)
d = d.sort_values(["cit", "t"])
# pool: 12-month sum of award-sector primary student grants ending 18 months before t
r = d.groupby("cit").g500.transform(lambda x: x.rolling(12, min_periods=12).sum())
d["pool"] = d.groupby("cit")["g500"].transform(lambda x: x.rolling(12, min_periods=12).sum().shift(18))
d["cm"] = d.ym % 100; d["year"] = d.ym // 100
d["fy"] = d.year + (d.cm >= 7).astype(int)
d["exempt"] = d.cit.isin(PAC); d["asean"] = d.cit.isin(ASEAN); d["pacific500"] = d.cit.isin(PAC)
# GDP per capita (World Bank, latest 2019-23) with manual name map
wb = pd.read_csv(AU / "wb_gdppc_latest.csv")
m = {"China, Peoples Republic of (excl SARs)": "China", "Vietnam": "Viet Nam", "Hong Kong (SAR of the PRC)": "Hong Kong SAR, China",
     "Korea, South": "Korea, Rep.", "Iran": "Iran, Islamic Rep.", "United States of America": "United States",
     "Germany, Fed Republic of": "Germany", "Egypt": "Egypt, Arab Rep.", "Netherlands, Kingdom of The": "Netherlands",
     "Ireland, Republic of": "Ireland", "Macau (SAR of the PRC)": "Macao SAR, China", "Lao Peoples Dem Republic": "Lao PDR",
     "Slovakia": "Slovak Republic", "Palestine, State of": "West Bank and Gaza", "Kyrgyzstan": "Kyrgyz Republic",
     "Syrian Arab Republic": "Syrian Arab Republic", "Congo, Dem Republic of The": "Congo, Dem. Rep.", "Naoero": "Nauru",
     "Gambia": "Gambia, The", "Bahamas": "Bahamas, The", "Saint Lucia": "St. Lucia", "St Kitts and Nevis": "St. Kitts and Nevis",
     "St Vincent & the Grenadines": "St. Vincent and the Grenadines", "Yemen, Republic of": "Yemen, Rep.",
     "Turkey": "Turkiye", "Czech Republic": "Czechia", "Brunei Darussalam": "Brunei Darussalam", "Russia": "Russian Federation",
     "Venezuela": "Venezuela, RB", "Micronesia, Federated States of": "Micronesia, Fed. Sts."}
g = dict(zip(wb.country, wb.gdppc_usd))
d["gdppc"] = d.cit.map(lambda c: g.get(m.get(c, c), np.nan))
d.to_parquet(OUT / "au_panel.parquet", index=False)
tot = d[d.ym >= 202307].groupby("cit").l485.sum()
print(d.shape, "cits", d.cit.nunique(), "| share of 2023-26 485 lodgements with GDPpc: %.3f" % (tot[d.groupby('cit').gdppc.first().reindex(tot.index).notna()].sum() / tot.sum()))
print(d.groupby("ym")[["l485", "l485_2nd", "l500_on", "l500_off", "g485"]].sum().loc[202501:].astype(int).to_string())
