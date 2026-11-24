"""Home-currency shocks for SEVIS citizenship countries. Source: IMF IFS end-of-month national currency
per US dollar (codeforIATI/imf-exchangerates mirror, gh-pages imf_exchangerates.csv, retrieved 2026-11-23,
sha256 1e776c68...). Output: one row per SEVIS citizen string x month with ln(LCU/USD)."""
from pathlib import Path
import re, difflib, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "calibration_v2/frictions"
imf = pd.read_csv(OUT / "raw/imf_exchangerates_eom.csv")
imf = imf[(imf.Date >= "2008-01-01") & (imf.Date <= "2024-12-31") & (imf.Frequency == "M")]
imf["m"] = pd.to_datetime(imf.Date).dt.to_period("M")
cur = imf.groupby(["Currency", "m"]).Rate.median().rename("lcu").reset_index()
names = imf.drop_duplicates("Country")[["Country", "Currency"]]
norm = lambda s: re.sub(r"[^a-z ]", "", str(s).lower().split(",")[0]).strip()
k2cur = {norm(c): cu for c, cu in zip(names.Country, names.Currency)}
manual = {"taiwan": "TWD", "turkey": "TRY", "russia": "RUB", "hong kong": "HKD", "macau": "MOP", "burma": "MMK",
          "syria": "SYP", "congo (kinshasa)": "CDF", "congo (brazzaville)": "XAF", "kyrgyzstan": "KGS",
          "swaziland": "SZL", "laos": "LAK", "west bank": "ILS", "gaza strip": "ILS", "austria": "EUR", "ireland": "EUR",
          "republic of korea (south korea)": "KRW", "turkmenistan": "TMT", "venezuela": "VED", "cuba": "CUP",
          "netherlands antilles": "ANG", "british virgin islands": "USD", "turks and caicos islands": "USD",
          "ecuador": "USD", "panama": "USD", "el salvador": "USD", "monaco": "EUR", "reunion": "EUR"}
for c in ["france", "germany", "spain", "italy", "greece", "netherlands", "belgium", "portugal", "finland", "slovakia",
          "cyprus", "slovenia", "estonia", "luxembourg", "malta", "latvia", "lithuania", "croatia"]:
    manual[c] = "EUR"
cit = pd.read_csv(OUT / "citizen_counts.csv", header=None, names=["citizen", "n"])
def currency(s):
    if s in manual: return manual[s]
    m = difflib.get_close_matches(norm(s), k2cur.keys(), 1, 0.85)
    return k2cur[m[0]] if m else None
cit["currency"] = cit.citizen.map(currency)
# official rates that do not track market rates (multiple-rate or hyperinflation regimes): flag
cit["excluded_regime"] = cit.currency.isin(["VED", "IRR", "LBP", "ZWL", "ZWG", "SYP", "SDG", "SSP", "LYD", "CUP", "MMK", "TMT"])
months = pd.period_range("2008-01", "2024-12", freq="M")
usd = pd.DataFrame({"Currency": "USD", "m": months, "lcu": 1.0})
cur = pd.concat([cur, usd]); cur["lne"] = np.log(cur.lcu)
fx = cit.merge(cur.rename(columns={"Currency": "currency"}), on="currency", how="left")
fx["em"] = fx.m.dt.year * 100 + fx.m.dt.month
fx[["citizen", "currency", "excluded_regime", "em", "lne"]].to_parquet(OUT / "fx_country_month.parquet", index=False)
cov = cit.assign(has=cit.currency.isin(cur.Currency.unique()))
print("SEVIS programs with a currency series: %.4f; in excluded regimes: %.4f" %
      (cov.loc[cov.has, "n"].sum() / cov.n.sum(), cov.loc[cov.excluded_regime, "n"].sum() / cov.n.sum()))
print(cov[~cov.has].sort_values("n", ascending=False).head(15).to_string())
cit.to_csv(OUT / "fx_citizen_currency_map.csv", index=False)
