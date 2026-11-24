"""Re-verify the first-eligibility merge in Amuedo-Dorantes & Shih (openICPSR 248186 V1).

Run from research_audit_2026-10-27/ with the V1 deposit in data/icpsr/248186/V1.
Two coding steps are checked: (i) the six-digit `merge ..., update` keeps the explicit zeros that the
two-digit family merge wrote for earlier years; (ii) xx.0000 "General" codes (15.0000, 41.0000, stored
as bare numbers in the 2008-12 workbooks or as text in 2016) are read as whole two-digit families.
Writes tables/merge_bug_recheck.csv: first-eligibility year per field code as coded and under each fix.
Uses only the authors' deposited files: their saved output panel, their four list workbooks,
and the merge logic of 1_program.do (lines ~279-330), emulated with Stata's documented
`merge ..., update` semantics (fill missing master values only; keep nonmissing master values).
"""
import re, sys
from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parents[1] / "data/icpsr/248186/V1"

# ---------- 1. their saved output ----------
pan = pd.read_stata(D / "ipeds_cip_panel_ready.dta", convert_categoricals=False,
                    columns=["CIPCODE", "AWLEVEL", "year", "treat08", "treat11", "treat12", "treat16", "cstreat"])
cs = pan.groupby("CIPCODE").cstreat.agg(["min", "max"])
assert (cs["min"] == cs["max"]).all(), "cstreat varies within a CIP"
cs = cs["min"]
print("1. Saved output (ipeds_cip_panel_ready.dta)")
for c in ["14.1001", "14.0901", "14.0701", "26.0101", "27.0101", "40.0801"]:
    print(f"   {c}: cstreat = {cs.get(c, 'absent')}")
pan["N"] = pan.groupby(["AWLEVEL", "CIPCODE"]).year.transform("size")
bal = pan[(pan.AWLEVEL == 12) & (pan.N == 20)].drop_duplicates("CIPCODE")
print("   balanced total-degree fields (N==20, AWLEVEL 12):", len(bal),
      "| by cstreat:", bal.cstreat.value_counts().sort_index().to_dict())

# ---------- 2. their list workbooks, read as the do-file reads them ----------
def norm(code, fold=True):
    """fold=True reproduces the do-file: any xx.0000 (or a bare xx stored as a number) becomes the
    two-digit family. fold=False keeps xx.0000 as the six-digit "General" code; only .XXXX is a family."""
    code = str(code).strip()
    wild = "XXXX" in code
    code = code.replace(".XXXX", "")
    if code.endswith(".0"):            # numeric cell read back as float string
        code = code[:-2]
    parts = code.split(".")
    a = parts[0]; b = parts[1] if len(parts) > 1 else ""
    if len(a) == 1: a = "0" + a
    if len(b) == 3: b = b + "0"
    if fold or wild:
        if b == "0000": b = ""
    elif b in ("", "0000"):
        b = "0000"
    return a if b == "" else a + "." + b

def load(fn, sheet, skip, nrows, pos, famfilter=False, fold=True):
    """pos: column position of the code (CIP Code is column B in every workbook)."""
    x = pd.read_excel(D / fn, sheet_name=sheet, header=skip, nrows=nrows, dtype=str)
    if famfilter:   # do-file: drop rows whose family cell repeats a header
        x = x[~x.iloc[:, 0].fillna("").str.contains("CIP Code Family|STEM List")]
    col = x.iloc[:, pos]
    return sorted(set(norm(v, fold) for v in col[col.notna()]))

# cell ranges from 1_program.do: 2008 A4:D448, 2011 A2:D330, 2012 A2:D424 (header row first)
def lists(fold=True):
    return {"08": load("nces_cip_codes_rule_2008.xlsx", "Table 1", 3, 444, 1, famfilter=True, fold=fold),
            "11": load("stem-list-2011.xlsx", "Table 1", 1, 328, 1, fold=fold),
            "12": load("ICE-stem-list-2012.xlsx", "Table 1", 1, 422, 1, fold=fold),
            "16": load("stemList2016.xlsx", "STEM_CIP_2016", 0, None, 1, fold=fold)}
L = lists(fold=True)
print("\n2. Their list workbooks")
for y, codes in L.items():
    fam = [c for c in codes if len(c) == 2]
    print(f"   20{y}: {len(codes)} codes; two-digit family rows: {fam}; contains 14.1001: {'14.1001' in codes}")

# ---------- 3. emulate the merge ----------
years = ["08", "11", "12", "16"]
def tables(L):
    allc = sorted(set().union(*L.values()))
    stem = pd.DataFrame({"CIPCODE": allc})
    for y in years:
        stem[f"stem{y}"] = stem.CIPCODE.isin(L[y]).astype(int)   # missing -> 0, as in the do-file
    return stem[stem.CIPCODE.str.len() == 2].set_index("CIPCODE"), stem[stem.CIPCODE.str.len() == 7].set_index("CIPCODE")
fam, six = tables(L)

def first_year(row):
    for y, g in zip(years, (2008, 2011, 2012, 2016)):
        if row[f"stem{y}"] == 1:
            return g
    return 0

def assign(code, fix=False, fam=None, six=None):
    f = fam.loc[code[:2]] if code[:2] in fam.index else None
    s = six.loc[code] if code in six.index else None
    out = {}
    for y in years:
        k = f"stem{y}"
        fv = None if f is None else int(f[k])
        sv = None if s is None else int(s[k])
        if fix:      # eligible if listed at either level
            out[k] = int((fv or 0) or (sv or 0))
        else:        # Stata: family merge first, then six-digit merge with `update`
            out[k] = fv if fv is not None else (sv if sv is not None else 0)
    return first_year(out)

emu = pd.Series({c: assign(c, False, fam, six) for c in cs.index})
fixd = pd.Series({c: assign(c, True, fam, six) for c in cs.index})
famL, sixL = tables(lists(fold=False))
lit_only = pd.Series({c: assign(c, False, famL, sixL) for c in cs.index})   # fix the 15/41 read only
both = pd.Series({c: assign(c, True, famL, sixL) for c in cs.index})        # fix both
match = (emu == cs).mean()
print(f"\n3. Emulated Stata merge reproduces saved cstreat on {100*match:.2f}% of {len(cs)} field codes")
if match < 1:
    print("   mismatches:", (emu[emu != cs]).head(10).to_dict(), "saved:", cs[emu != cs].head(10).to_dict())
chg = cs[fixd != cs]
print(f"   codes whose first eligibility changes when listing at either level counts: {len(chg)}")
print("   transitions saved -> corrected:", pd.crosstab(cs[fixd != cs], fixd[fixd != cs]).to_dict())
bc = bal.CIPCODE
print("   balanced sample, cstreat==2016: saved", int((cs[bc] == 2016).sum()), "| corrected", int((fixd[bc] == 2016).sum()))
aff = chg[chg.index.isin(bc)]
print("   balanced codes moved out of 2016, by two-digit family:", aff.index.str[:2].value_counts().to_dict())
for lab, v in [("fix 15/41 read only", lit_only), ("fix both", both)]:
    print(f"   {lab}: balanced cohorts", v[bc].value_counts().sort_index().to_dict())
fam15 = [c for c in cs.index if c[:2] in ("15", "41")]
never = [c for c in fam15 if c not in sixL.index and c[:2] + ".0000" != c]
print(f"   family 15/41 codes in the panel: {len(fam15)}; never listed as six-digit codes: {len(never)};",
      "coded cohorts of those:", cs[never].value_counts().to_dict())
pd.DataFrame({"cstreat_as_coded": cs, "fix_update_merge": fixd, "fix_0000_read": lit_only, "fix_both": both}).rename_axis("cipcode").to_csv(
    Path(__file__).resolve().parents[1] / "tables/merge_bug_recheck.csv")
