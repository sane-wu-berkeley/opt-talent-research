"""Write the frictions-phase results (institution DiD, SEVIS timing tests, external benchmarks) into
paper/v2_numbers.tex as final data keys, between the markers '% ---- block F' and '% ---- end block F'.
Every value is read from calibration_v2/frictions/*.csv except the published external benchmarks,
which are transcribed from calibration_v2/frictions/bench_external.csv (one row each, cited there)."""
from pathlib import Path
import re, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
F = ROOT / "calibration_v2/frictions"; NUM = ROOT / "paper/v2_numbers.tex"
keys = {}
def put(k, v, d): keys[k] = (float(v), d)

r = pd.read_csv(F / "p1_inst_did.csv")
def did(spec, term="E08post"):
    x = r[(r.spec == spec) & (r.term == term)].iloc[0]; return x
for tag, spec in [("share14", "2004-14|all|inst+st-yr|log NR share"), ("share19", "2004-19|all|inst+st-yr|log NR share"),
                  ("share14-10", "2004-14|pre_nr>=10|inst+st-yr|log NR share"), ("share19-10", "2004-19|pre_nr>=10|inst+st-yr|log NR share"),
                  ("share14-yr", "2004-14|all|inst+yr|log NR share"), ("share14-bal", "2004-14|balanced_reporters|inst+st-yr|log NR share"),
                  ("asinh14", "2004-14|all|inst+st-yr|asinh NR"), ("asinh14-yr", "2004-14|all|inst+yr|asinh NR"),
                  ("asinh19", "2004-19|all|inst+st-yr|asinh NR"),
                  ("dom14", "2004-14|all|inst+st-yr|asinh DOM (placebo)"), ("dom14-10", "2004-14|pre_nr>=10|inst+st-yr|asinh DOM (placebo)"),
                  ("ppml14", "2004-14|all|inst+st-yr|PPML NR"), ("ppmldom14", "2004-14|all|inst+st-yr|PPML DOM"),
                  ("ppml19", "2004-19|all|inst+st-yr|PPML NR"), ("ppmldom19", "2004-19|all|inst+st-yr|PPML DOM"),
                  ("dom19", "2004-19|all|inst+st-yr|asinh DOM (placebo)"), ("dom19-10", "2004-19|pre_nr>=10|inst+st-yr|asinh DOM (placebo)"),
                  ("asinh14-10", "2004-14|pre_nr>=10|inst+st-yr|asinh NR"), ("asinh19-10", "2004-19|pre_nr>=10|inst+st-yr|asinh NR"),
                  ("ppml14-10", "2004-14|pre_nr>=10|inst+st-yr|PPML NR"), ("ppml19-10", "2004-19|pre_nr>=10|inst+st-yr|PPML NR")]:
    x = did(spec); put(f"inst/{tag}", x.est, 3); put(f"inst/{tag}-se", x.se, 3)
x = did("2004-14|pre_nr>=10|DDD inst-yr FE|asinh NR-DOM", "E08postNR"); put("inst/ddd14", x.est, 3); put("inst/ddd14-se", x.se, 3)
x = did("2004-19|pre_nr>=10|DDD inst-yr FE|asinh NR-DOM", "E08postNR"); put("inst/ddd19", x.est, 3); put("inst/ddd19-se", x.se, 3)
for tag, spec in [("e1112-asinh", "2004-14|all|inst+st-yr|asinh NR"), ("e1112-ppml", "2004-14|all|inst+st-yr|PPML NR"),
                  ("e1112-share", "2004-14|all|inst+st-yr|log NR share")]:
    x = did(spec, "E1112post"); put(f"inst/{tag}", x.est, 2); put(f"inst/{tag}-se", x.se, 2)
x = did("2004-14|all|inst+st-yr|log NR share"); put("inst/n-obs14", x.n, 0); put("inst/n-inst", x.insts, 0)
put("inst/n-inst10", did("2004-14|pre_nr>=10|inst+st-yr|log NR share").insts, 0)
put("inst/n-obs19", did("2004-19|all|inst+st-yr|log NR share").n, 0)
put("inst/n-obs14-10", did("2004-14|pre_nr>=10|inst+st-yr|log NR share").n, 0)
put("inst/n-obs-ppml14", did("2004-14|all|inst+st-yr|PPML NR").n, 0)
put("inst/n-obs19-10", did("2004-19|pre_nr>=10|inst+st-yr|log NR share").n, 0)
for tag, spec in [("ppml19", "2004-19|all|inst+st-yr|PPML NR"), ("ppml14-10", "2004-14|pre_nr>=10|inst+st-yr|PPML NR"),
                  ("ppml19-10", "2004-19|pre_nr>=10|inst+st-yr|PPML NR")]:
    put(f"inst/n-obs-{tag}", did(spec).n, 0)
p = pd.read_parquet(F / "inst_panel.parquet").drop_duplicates("unitid")
import json
put("inst/unclass-pct", json.loads((F / "inst_panel_meta.json").read_text())["pre_nr_unclassified_pct"], 2)
cm = pd.read_csv(F / "fx_citizen_currency_map.csv")
put("fx/excl-pct", 100 * cm.loc[cm.excluded_regime, "n"].sum() / cm.n.sum(), 1)
put("inst/exp-mean", p.E08.mean(), 3); put("inst/exp-p75", p.E08.quantile(0.75), 3)
put("inst/share14-atmean", keys["inst/share14"][0] * p.E08.mean(), 3)
pt = pd.read_csv(F / "p1_pretrend_tests.csv").set_index("tag")
for tag, t in [("share", "all|NR share"), ("share10", "pre_nr>=10|NR share"), ("asinh", "all|asinh NR"), ("ddd10", "pre_nr>=10|DDD NR-DOM"),
               ("asinh10", "pre_nr>=10|asinh NR"), ("dom", "all|asinh DOM"), ("dom10", "pre_nr>=10|asinh DOM"),
               ("ppml", "all|PPML NR"), ("ppml10", "pre_nr>=10|PPML NR")]:
    put(f"inst/pre-p-{tag}", pt.at[t, "p"], 3); put(f"inst/pre-F-{tag}", pt.at[t, "F"], 2)
e = pd.read_csv(F / "p1_event_study_robust.csv")
ev = e[e.tag == "all|asinh NR"].set_index("year"); put("inst/es-asinh-2004", ev.at[2004, "est"], 2)
es = e[e.tag == "all|NR share"].set_index("year")
for y in (2008, 2010, 2012, 2014, 2016, 2019): put(f"inst/es-share-{y}", es.at[y, "est"], 2)
# post-2016 reversal of the share: domestic and nonresident counts at exposed institutions
for tag, t in [("nr", "all|asinh NR"), ("dom", "all|asinh DOM")]:
    g = e[e.tag == t].set_index("year")
    for y in (2004, 2016, 2019):
        put(f"inst/es-{tag}-{y}", g.at[y, "est"], 2); put(f"inst/es-{tag}-{y}-se", g.at[y, "se"], 2)

f = pd.read_csv(F / "fx_delay.csv")
def fx(spec, dep, shock):
    return f[(f.spec == spec) & (f.dep == dep) & (f.shock == shock)].iloc[0]
put("fx/n", fx("main", "authf", "dep15").n, 0); put("fx/countries", fx("main", "authf", "dep15").countries, 0)
put("fx/months", fx("main", "authf", "dep15").months, 0); put("fx/n-auth", fx("main, authorized", "late", "dep15").n, 0)
put("fx/treated15", fx("main", "authf", "dep15").treated_countries, 0); put("fx/treated20", fx("main", "authf", "dep20").treated_countries, 0)
put("fx/late-base", 100 * fx("main, authorized", "late", "dep15").dep_mean, 1)
put("fx/take-base", 100 * fx("main", "authf", "dep15").dep_mean, 1)
rows = {"take15": ("main", "authf", "dep15"), "take20": ("main", "authf", "dep20"), "takecont": ("main", "authf", "dep10pct"),
        "late15": ("main, authorized", "late", "dep15"), "late20": ("main, authorized", "late", "dep20"),
        "latecont": ("main, authorized", "late", "dep10pct"),
        "take15-cfy": ("country x FY FE", "authf", "dep15"), "late15-cfy": ("country x FY FE, authorized", "late", "dep15"),
        "late20-cfy": ("country x FY FE, authorized", "late", "dep20"), "take20-cfy": ("country x FY FE", "authf", "dep20"),
        "take15-tr": ("country-specific linear trends", "authf", "dep15"),
        "latecont-tr": ("country-specific linear trends, authorized", "late", "dep10pct"),
        "take15-lead": ("lead placebo (12 months)", "authf", "dep_lead15"), "late15-lead": ("lead placebo (12 months), authorized", "late", "dep_lead15"),
        "take15-lag": ("lag placebo (12 months)", "authf", "dep_lag15"), "late15-lag": ("lag placebo (12 months), authorized", "late", "dep_lag15"),
        "late20-lag": ("lag placebo (12 months), authorized", "late", "dep_lag20"),
        "latecont-lag": ("lag placebo (12 months), authorized", "late", "dep_lag10pct"),
        "late15-pre17": ("FY2014-16, authorized", "late", "dep15"), "late15-post17": ("FY2017-22, authorized", "late", "dep15"),
        "take15-pre17": ("FY2014-16", "authf", "dep15"), "take15-post17": ("FY2017-22", "authf", "dep15")}
for k, (spec, dep, shock) in rows.items():
    x = fx(spec, dep, shock)
    put(f"fx/{k}", 100 * x.b_shock, 2); put(f"fx/{k}-se", 100 * x.se_shock, 2)
    put(f"fx/{k}-x", 100 * x.b_x_delay, 2); put(f"fx/{k}-xse", 100 * x.se_x_delay, 2)
b = pd.read_csv(F / "p2_liquidity_delay.csv")
def p2(spec, thin):
    return b[(b.spec == spec) & (b.thin == thin) & (b.dep == "authf")].iloc[0]
for k, (spec, thin) in {"tot": ("FY14-22 main", "thin_tot"), "tot-lag": ("FY14-22 lag placebo (D at m-12)", "thin_tot"),
                        "ext": ("FY14-22 main", "thin_ext"), "ext-lag": ("FY14-22 lag placebo (D at m-12)", "thin_ext")}.items():
    x = p2(spec, thin); put(f"i20/{k}", 100 * x.est, 2); put(f"i20/{k}-se", 100 * x.se, 2)
put("i20/n", p2("FY14-22 main", "thin_tot").n, 0)
fs = pd.read_csv(F / "p2_first_stage.csv").set_index("spec")
put("i20/fs-late", 100 * fs.at["first stage: own late>60 | authorized", "est"], 1)
# external benchmarks (bench_external.csv; Open Doors from bench_opendoors_graduate_funding.csv)
od = pd.read_csv(F / "bench_opendoors_graduate_funding.csv").set_index("year")
put("bench/od-family", od.at["2024/25", "Personal and Family"], 1); put("bench/od-univ", od.at["2024/25", "U.S. College or University*"], 1)
put("bench/od-family-13", od.at["2012/13", "Personal and Family"], 1)
for k, v, d in [("o-lo", 30, 0), ("o-hi", 75, 0), ("nu-hi", 60, 0), ("sed-tv", 72.5, 1), ("sed-tv-19", 69.1, 1),
                ("sed-tv-14", 58.5, 1), ("cmu-offer", 78, 0), ("cmu-accept", 72, 0), ("nace-offer", 40, 0),
                ("intl-emp", 44.6, 1), ("dom-emp", 62.1, 1), ("intern-intl", 53, 0), ("intern-dom", 85, 0),
                ("mpower-apr", 15.57, 2), ("prodigy-apr", 13.1, 1), ("nscg-all", 75, 0), ("nscg-se", 110, 0),
                ("nscg-eng", 107, 0), ("nscg-cm", 130, 0), ("nscg-cit-all", 60, 0)]:
    put(f"bench/{k}", v, d)
# Proposition 7: alternative estimands of the historical entry response (entry_estimands.py)
ee = pd.read_csv(ROOT / "calibration_v2/historical_inputs/entry_estimands.tsv", sep="\t")
for tag, est in [("asinh", "asinh, all fields"), ("asinhpos", "asinh, positive fields"), ("log", "log, positive fields"),
                 ("ppml", "PPML, all fields")]:
    for ctag, coh in [("08", "2008 cohort"), ("pool", "pooled 2008-12")]:
        x = ee[(ee.estimand == est) & (ee.cohorts == coh)].iloc[0]
        for f in ("att", "se", "lo", "hi"):
            put(f"hist/est-{tag}-{ctag}-{f}", x[f], 3)
        put(f"hist/est-{tag}-{ctag}-treated", x.treated, 0); put(f"hist/est-{tag}-{ctag}-controls", x.controls, 0)
# joint inference on the deposited vs corrected coding (research_audit .../joint_test_coding.py)
jt = pd.read_csv(ROOT / "research_audit_2026-10-27/tables/joint_test_coding.tsv", sep="\t")
for ctag, cod in [("merge", "fix_update_merge minus coded"), ("both", "fix_both minus coded")]:
    for otag, out in [("dom", "asin_domestic_t"), ("nr", "asin_nra_t"), ("tot", "asin_total_t")]:
        x = jt[(jt.coding == cod) & (jt.outcome == out)].iloc[0]
        put(f"coding/{ctag}-{otag}", x.att, 3); put(f"coding/{ctag}-{otag}-se", x.se, 3)
        put(f"coding/{ctag}-{otag}-p", x.p_boot, 3); put(f"coding/{ctag}-{otag}-corr", x["corr"], 2)
# Rambachan-Roth sensitivity (rr_sensitivity.py)
rr = pd.read_csv(F / "rr_sensitivity.csv")
for tag, ser in [("inst", "institution: log nonresident share"), ("fasinh", "field 2008 cohort: asinh nonresident awards"),
                 ("flog", "field 2008 cohort: log nonresident awards (positive fields)")]:
    g = rr[rr.series == ser]
    b0 = g[g.restriction == "none"].iloc[0]
    put(f"rr/{tag}-avg", b0.lb, 3); put(f"rr/{tag}-lo", b0.ci_lo, 3); put(f"rr/{tag}-hi", b0.ci_hi, 3)
    put(f"rr/{tag}-chi2", b0.pre_wald_chi2_3, 2)
    for kind in ("RM", "SD"):
        k = g[g.restriction == kind]
        brk = k[k.ci_lo <= 0].param.min()
        put(f"rr/{tag}-{kind.lower()}-brk", brk, 2 if kind == "RM" else 4)
    sd0 = g[(g.restriction == "SD") & (g.param == 0)].iloc[0]
    put(f"rr/{tag}-sd0-lo", sd0.ci_lo, 3); put(f"rr/{tag}-sd0-hi", sd0.ci_hi, 3)
    rm1 = g[(g.restriction == "RM") & (g.param == 1.0)].iloc[0]
    put(f"rr/{tag}-rm1-lo", rm1.ci_lo, 3); put(f"rr/{tag}-rm1-hi", rm1.ci_hi, 3)
block = ["% ---- block F: frictions phase (scripts/frictions/export_keys.py) -------------"]
block += [rf"\setv{{{k}}}{{{v:.6f}}}{{{d}}}" for k, (v, d) in keys.items()]
block += ["% ---- end block F ------------------------------------------------------------"]
text = NUM.read_text()
text = re.sub(r"\n% ---- block F:.*?% ---- end block F[^\n]*\n", "\n", text, flags=re.S)
# tidy the sensitivity keys appended by task11 (collapse blank lines at the end)
text = re.sub(r"\n{3,}", "\n\n", text).rstrip() + "\n\n" + "\n".join(block) + "\n"
NUM.write_text(text)
print(len(keys), "keys written")
