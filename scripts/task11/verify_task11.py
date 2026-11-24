"""Independent verification of Task 11 (spec section 11.7).

Does not import theory/v2/task11_conditional.py. Recomputes every block-E output that has a
closed form from the raw extracts (wage draws, SEVIS, USCIS, tax and historical-estimate files)
and compares it with paper/v2_numbers.tex and calibration_v2/frontier_grid.csv.

    python scripts/task11/verify_task11.py      # exits 1 on any failure
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / "calibration_v2"
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def close(a, b, tol=1e-6, rel=False):
    return abs(a - b) <= (tol * max(1.0, abs(b)) if rel else tol)


K = {k: float(v) for k, v in re.findall(r"^\\setvp?\{([^}]*)\}\{([-0-9.eE]+)\}", (ROOT / "paper/v2_numbers.tex").read_text(), re.M)}

# ---- raw inputs, recomputed -----------------------------------------------------------
d = pd.read_parquet(C / "lca_wage_draws.parquet")
d = d[(d.new >= 1) & d.soc.isin(["15-1252", "15-1211", "15-2051", "17-2071"])].sort_values("monthly_wage_2024", kind="stable")
w = d.weight.to_numpy(float) / d.weight.sum()
lev = d.level.to_numpy()
y = d.monthly_wage_2024.to_numpy() / 1000
cap = y[np.searchsorted(np.cumsum(w), 0.995)]
y = np.minimum(y, cap)
ybar = float(w @ y)
check("lca/stem-mean recomputed (winsorized p99.5)", close(ybar, K["lca/stem-mean"], 5e-3), f"{ybar:.4f}")
t = pd.read_csv(C / "sevis_offer_timing.csv").query("cohort=='ALL' and field in ['cs','data','ee','other_stem']")
rx = float(np.average(t.share_stem_next, weights=t.n_spells))
check("sevis/rx-stem recomputed", close(100 * rx, K["sevis/rx-stem"], 1e-3), f"{100*rx:.3f}")
cos = pd.read_csv(C / "sevis_h1b_cos.csv").query("cohort=='ALL' and stem_next != 'ALL'").set_index("stem_next").share_request
h12, h36 = float(cos["False"]), float(cos["True"])
check("H-1B request rates match keys", close(100 * h12, K["sevis/cos-twelve"], 1e-6) and close(100 * h36, K["sevis/cos-stem"], 1e-6))
u = pd.read_csv(C / "uscis_processing.csv")
fy25 = u[(u.fy_or_date == "FY2025") & u.category.isin(["C03B", "C03C"])].set_index("category")
p = fy25.approvals["C03B"] / (fy25.approvals["C03B"] + fy25.denials["C03B"])
p2 = fy25.approvals["C03C"] / (fy25.approvals["C03C"] + fy25.denials["C03C"])
check("approval shares recomputed", close(100 * p, K["uscis/approve-opt"], 1e-6) and close(100 * p2, K["uscis/approve-stem"], 1e-6))
tax = json.loads((C / "tax_summary.json").read_text())["percent"] / 100
check("tax rate matches key", close(100 * tax, K["tax/avg"], 1e-9))
did = pd.read_csv(C / "historical_inputs/balanced_entry_did.tsv", sep="\t").set_index("sample")
b08 = float(did.at["deposited_benchmark", "att"])
check("2008 entry estimate reproduces Table 2 (0.1269)", close(b08, K["hist/entry08"], 5e-5), f"{b08:.6f}")
F1, F2 = K["pol/fee-init-real"], K["pol/fee-sub-real"]
chif, chi2F2 = p * F1, p2 * F2
nu = K["sevis/buffer-ge-fee"] / 100
dh = h36 - h12

# ---- continuation: weighted selection, FY2025 approval, 5% discounting ------------------
lam = {"I": K["h1b/lambda-one"], "II": K["h1b/lambda-two"]}
sel = np.array([lam[v] for v in lev]) / K["h1b/lambda-rand"]
check("weighted-selection ratios: level I below 1, level II about 1",
      sel.min() < 0.6 and 1.0 < sel.max() < 1.05, f"{sel.min():.4f}, {sel.max():.4f}")
a_h1b = K["uscis/h1b-approve"] / 100
mdisc = 1.05 ** (-1 / 12)
D = lambda start: sum(mdisc ** (start + m) for m in range(72))   # explicit sum, not the closed form
check("discounted six years from month 12 and 36 match keys",
      close(D(12), K["cond/c-disc12"], 1e-6, rel=True) and close(D(36), K["cond/c-disc36"], 1e-6, rel=True),
      f"{D(12):.4f}, {D(36):.4f}")
ext = {"opt": np.full_like(y, 17.0), "upper": np.full_like(y, 17 + 72 * dh),
       "cont": 17 + a_h1b * sel * (h36 * D(29) - h12 * D(12))}
for acc_ in ext:
    check(f"extension months, {acc_} account", close(float(w @ ext[acc_]), K[f"cond/c-ext-{acc_}"], 1e-6, rel=True))
check("baseline continuation is below the upper value", K["cond/c-months-cont"] < K["cond/c-months-upper"]
      and close(K["cond/c-ratio"], K["cond/c-months-cont"] / K["cond/c-months-upper"], 1e-4, rel=True))


def cont_n(Hv, hv, selv, acc_):
    """Months in OPT-start present value, per draw (no per-petition charge)."""
    if acc_ == "opt":
        return Hv.copy()
    if acc_ == "upper":
        return Hv + 72 * hv
    return Hv + hv * selv * a_h1b * np.where(Hv == 36, D(36), D(12))

# ---- 11.7(1): closed-form floor -------------------------------------------------------
for acc, months in (("upper", 17 + 72 * dh), ("opt", 17.0)):
    closed = 100 * b08 * 0.75 * chif / (ybar * months)
    key = K[f"cond/fg-75-0-{acc}"]
    tol = 1e-3 if acc == "upper" else 2e-3   # opt account: a few draws have S < chi f (exact E min)
    check(f"11.7(1) closed-form floor, {acc} account", close(closed, key, tol, rel=True), f"closed {closed:.5f} vs key {key:.5f}")
check("11.7(1) headline = minimum of the floor grid",
      close(K["cond/floor-head"], min(v for k, v in K.items() if k.startswith("cond/fg-")), 1e-9))
check("headline floor uses the upper continuation value (largest extension value)",
      close(K["cond/floor-head"], min(v for k, v in K.items() if k.startswith("cond/fg-") and k.endswith("-upper")), 1e-9))
check("floor under the baseline continuation exceeds the headline", K["cond/floor-head-cont"] > K["cond/floor-head"])
check("95% interval of the headline floor scales with the 2008 estimate",
      close(K["cond/floor-head-lo"], K["cond/floor-head"] * K["hist/entry08-lo"] / b08, 1e-3, rel=True)
      and close(K["cond/floor-head-hi"], K["cond/floor-head"] * K["hist/entry08-hi"] / b08, 1e-3, rel=True))
Hh = np.concatenate([np.full_like(y, 12.0), np.full_like(y, 36.0)])
hh = np.concatenate([np.full_like(y, h12), np.full_like(y, h36)])
ss = np.concatenate([sel, sel]); ww = np.concatenate([w * (1 - rx), w * rx]); YY = np.concatenate([y, y])
for g in (0, 25, 50):
    for b in (75, 80, 85):
        for acc in ("upper", "cont"):
            Sx = (1 - g / 100) * YY / (b / 100) * cont_n(Hh, hh, ss, acc)      # floor: no tax, joint surplus
            num = float(ww @ ((b / 100) * np.minimum(Sx, chif)))
            closed = 100 * b08 * num / ((1 - g / 100) * float(w @ (y * ext[acc])))
            check(f"floor grid {acc} b={b} g={g} (exact E min)", close(closed, K[f"cond/fg-{b}-{g}-{acc}"], 2e-3, rel=True),
                  f"{closed:.5f} vs {K[f'cond/fg-{b}-{g}-{acc}']:.5f}")

# ---- baseline model, recomputed in closed form ----------------------------------------
beta, gam, xi, lam, W = 0.80, 0.25, 0.75, 0.5, 5.0
do, de = lam * W / 2, lam * W
Y2 = np.concatenate([y, y]); w2 = np.concatenate([w * (1 - rx), w * rx])
H = np.concatenate([np.full_like(y, 12.0), np.full_like(y, 36.0)])
n = cont_n(H, np.concatenate([np.full_like(y, h12), np.full_like(y, h36)]), np.concatenate([sel, sel]), "cont")
uu = (1 - gam) * (1 - tax) * Y2; V = uu * n; S = V / beta; z = uu / beta
check("baseline continuation months per user", close(float(w2 @ (n - H)), K["cond/c-months-cont"], 1e-6, rel=True))
check("baseline price exclusion (joint surplus below the expected fee) reproduced",
      close(100 * float(w2 @ (S < chif)), K["cond/price-mid"], 1e-6) , f"{100 * float(w2 @ (S < chif)):.5f}%")
EU, EV, ES, Ez, EY, EYn = (float(w2 @ x) for x in (uu, V, S, z, Y2, Y2 * n))
lost = V + (1 - xi) * (1 - beta) * S + tax * (1 - xi) * Y2 * n


def outcome(o, nu_, pw):
    """Independent implementation of the filing rules of spec 11.4, per draw, aggregated."""
    viable = S >= chif
    band = viable & (beta * S < chif)
    clear = viable & ~band
    okw = S - z * do >= chif
    oke = beta * (S - z * de) >= chif
    wants = pw * (1 - beta) * chif >= uu * (pw * do + (1 - pw) * de)
    sub = np.where(H == 36, chi2F2, 0.0)
    # probabilities of each terminal state, per draw
    pr = {}
    pr["offer_now"] = o * viable
    pr["wait_offer"] = (1 - o) * ((1 - nu_) * pw * okw + nu_ * (band * pw * okw + (clear & wants) * pw * okw))
    pr["alone_now"] = (1 - o) * nu_ * (clear & ~wants)
    pr["alone_end"] = (1 - o) * nu_ * (clear & wants) * (1 - pw) * oke
    excl = 1 - sum(pr.values())
    part = 1 - excl
    stu = (pr["offer_now"] * beta * chif + pr["wait_offer"] * (beta * chif + uu * do) + pr["alone_now"] * chif
           + pr["alone_end"] * (chif + uu * de) + part * beta * sub + excl * V)
    emp = (pr["offer_now"] * (1 - beta) * chif + pr["wait_offer"] * ((1 - beta) * chif + (1 - beta) * z * do)
           + pr["alone_end"] * (1 - beta) * z * de + part * (1 - beta) * sub + excl * (1 - xi) * (1 - beta) * S)
    fe = pr["wait_offer"] * tax * Y2 * do + pr["alone_end"] * tax * Y2 * de + excl * tax * (1 - xi) * Y2 * n
    rev = part * (chif + sub)
    delay = pr["wait_offer"] * do + pr["alone_end"] * de
    waiters = (1 - o) * ((1 - nu_) + nu_ * (band | (clear & wants)))
    LT = (excl - (~viable)) * lost + delay * (z + tax * Y2)
    agg = lambda x: float(w2 @ x)
    return dict(access=100 * agg(excl), stu=agg(stu), emp=agg(emp), fe=agg(fe), rev=agg(rev),
                wait=100 * agg(waiters), LT=agg(LT))


# ---- 11.7(2): frontier closed form ------------------------------------------------------
g = pd.read_csv(C / "frontier_grid.csv")
closed = 100 * (1 - g.offer_share) * (1 - g.selffin_share) * (1 - g.pi_w)
px = K["cond/price-mid"]
gap = (g.access_loss_pct - closed)
check("11.7(2) frontier exceeds 100(1-o)(1-nu)(1-pi_w) only through price, hold-up and late-filing exclusion (< 1 pp)",
      (gap >= -closed * px / 100 - 1e-6).all() and (gap < 1.0).all(), f"gap in [{gap.min():.4f}, {gap.max():.4f}] pp")
indep = np.array([outcome(r.offer_share, r.selffin_share, r.pi_w)["access"] for r in g.itertuples()])
check("frontier access loss reproduced exactly on all 1,323 rows", np.abs(indep - g.access_loss_pct).max() < 1e-8,
      f"max diff {np.abs(indep - g.access_loss_pct).max():.1e}")
check("frontier grid complete (21 x 21 x 3)", len(g) == 1323 and not g.isna().any().any())

# ---- scenarios -------------------------------------------------------------------------
for s_, o in (("lo", .25), ("mid", .5), ("hi", .75)):
    r = outcome(o, nu, 0.5)
    for name, key in (("access", f"cond/access-{s_}"), ("stu", f"cond/w-{s_}-stu"), ("emp", f"cond/w-{s_}-emp"),
                      ("fe", f"cond/w-{s_}-fe"), ("rev", f"cond/w-{s_}-rev"), ("wait", f"cond/wait-{s_}"),
                      ("LT", f"cond/phi-LT-{s_}")):
        check(f"scenario {s_}: {name} reproduced", close(r[name], K[key], 1e-6, rel=True), f"{r[name]:.5f} vs {K[key]:.5f}")
    if s_ == "mid":
        NR = r["rev"] - r["fe"]
        fD = NR / p
        check("11.7(3) deferred charge = net revenue / p (exclusion under D below 0.001 percent)",
              close(fD, K["cond/d-fd"], 1e-4, rel=True) and K["cond/d-access"] < 1e-3, f"{fD:.5f} vs {K['cond/d-fd']:.5f}")
        check("11.7(3) equal net revenue", close(K["cond/d-rev"] - K["cond/d-fe"], NR, 1e-6, rel=True))
        check("11.7(3) MVPF_D(omega=1) = 1", close((K["cond/d-stu"] + K["cond/d-emp"]) / (K["cond/d-rev"] - K["cond/d-fe"]), 1.0, 1e-4))
        check("deferred: graduates bear beta, employers 1 - beta",
              close(K["cond/d-stu"], beta * NR, 1e-4, rel=True) and close(K["cond/d-emp"], (1 - beta) * NR, 1e-4, rel=True))
        check("deferred payroll capacity recomputed",
              close(100 * float(w @ (fD <= 0.25 * y * 12)), K["cond/d-cap12"], 1e-6) and close(100 * float(w @ (fD <= 0.25 * y * 36)), K["cond/d-cap36"], 1e-6))
        check("MVPF_U(1) > MVPF_D(1) (Prop. 4(a))", (r["stu"] + r["emp"]) / NR > 1.0)
for tag in ("lo", "hi"):
    ob = K[f"bench/o-{tag}"] / 100
    r = outcome(ob, nu, 0.5)
    NRb = r["rev"] - r["fe"]
    check(f"MVPF band at o = {ob:.2f} reproduced", close(r["access"], K[f"cond/band-{tag}-access"], 1e-6, rel=True)
          and close((r["stu"] + r["emp"]) / NRb, K[f"cond/band-{tag}-mvpf"], 1e-6, rel=True)
          and close(r["emp"] / NRb, K[f"cond/band-{tag}-mvpfus"], 1e-6, rel=True))
check("MVPF band contains the mid scenario", K["cond/band-hi-mvpf"] < (K["cond/w-mid-stu"] + K["cond/w-mid-emp"]) /
      (K["cond/w-mid-rev"] - K["cond/w-mid-fe"]) < K["cond/band-lo-mvpf"])

# ---- deadline risk ----------------------------------------------------------------------
mu = K["uscis/historical-p50"]
for s, sg in (("lo", .75), ("mid", 1.5), ("hi", 2.5)):
    val = 100 * 0.5 * math.erfc((4.0 - mu) / sg / math.sqrt(2))
    check(f"deadline risk {s}", close(val, K[f"cond/risk-{s}"], 1e-6), f"{val:.4f}")
check("screened share = 1 - nu", close(K["cond/phi-delta"], 1 - nu, 1e-6))

# ---- 11.7(4): monotonicity --------------------------------------------------------------
mono = True
for pw, gg in g.groupby("pi_w"):
    A = gg.pivot(index="selffin_share", columns="offer_share", values="access_loss_pct").to_numpy()
    Fl = gg.pivot(index="selffin_share", columns="offer_share", values="demand_floor_pct").to_numpy()
    mono &= (np.diff(A, axis=1) <= 1e-9).all() and (np.diff(A, axis=0) <= 1e-9).all() and (np.diff(Fl, axis=1) <= 1e-9).all()
check("11.7(4) access falls in o and nu; floors fall in o", mono)
A = g.pivot_table(index=["offer_share", "selffin_share"], columns="pi_w", values="access_loss_pct")
dA = np.diff(A.to_numpy(), axis=1)
nu0 = np.array([ix[1] == 0 for ix in A.index])
check("11.7(4) access falls in pi_w for cash-short graduates; self-financers can rise < 0.5 pp (more of them wait)",
      (dA[nu0] <= 1e-9).all() and dA.max() < 0.5, f"max rise {dA.max():.4f} pp")
fl = [K["cond/floor-lo"], K["cond/floor-mid"], K["cond/floor-hi"]]
check("scenario floors fall with the offer share and exceed the headline", fl[0] > fl[1] > fl[2] > K["cond/floor-head"])

# ---- 11.7(5): assumptions of Proposition 7 ----------------------------------------------
tk = pd.read_csv(C / "task11_takeup.csv").set_index("fy")
r08, rnow = tk.at["2007-2014", "per_100_scheduled"], tk.at["2015-2022", "per_100_scheduled"]
check("take-up did not fall (bound holds without rescaling)", rnow >= r08, f"{r08:.2f} -> {rnow:.2f}")
bal = float(did.at["continuous_fields_vs_benchmark", "att"])
check("balanced-cell estimate reported (smaller: floors also reported with it)", bal < b08, f"{bal:.4f}")
check("balanced-cell keys match", close(bal, K["hist/entry08-bal"], 5e-5))
sw = pd.read_csv(C / "task11_control_switching.csv").set_index("group")
ctrl = sw.loc["control (unlisted through 2014)"]
check("no post-2008 fall of nonresident relative to domestic awards in control fields", ctrl.ci_low > 0 or ctrl.mean_post_deviation >= 0,
      f"{ctrl.mean_post_deviation:.3f} (SE {ctrl.se:.3f})")

# ---- B4-B5 sensitivity rows: lower entry wage and per-petition H-1B charges ----------------
def build(yv, charge, acc="cont"):
    """Arrays for one valuation; a selected request is filed only if its value exceeds the charge."""
    Yb = np.concatenate([yv, yv]); ub = (1 - gam) * (1 - tax) * Yb; zb = ub / beta
    hb = np.concatenate([np.full_like(yv, h12), np.full_like(yv, h36)])
    if acc == "upper":
        qb, per, cd = hb, np.full_like(H, 72.0), np.ones_like(H)
    elif acc == "cont":
        qb = hb * np.concatenate([sel, sel])
        per = a_h1b * np.where(H == 36, D(36), D(12)); cd = mdisc ** H
    else:
        qb, per, cd = np.zeros_like(H), np.zeros_like(H), np.ones_like(H)
    fb = ((per * zb > charge * cd) & (qb > 0)).astype(float)
    nb = H + qb * per * fb
    hr = charge * cd * qb * fb
    Sb = zb * nb - hr
    return dict(Y=Yb, u=ub, z=zb, n=nb, hr=hr, S=Sb, V=beta * Sb)


def outcome_x(A, o, nu_, pw):
    S_, V_, z_, u_, Y_, n_, hr = A["S"], A["V"], A["z"], A["u"], A["Y"], A["n"], A["hr"]
    viable = S_ >= chif; band = viable & (beta * S_ < chif); clear = viable & ~band
    okw = S_ - z_ * do >= chif; oke = beta * (S_ - z_ * de) >= chif
    wants = pw * (1 - beta) * chif >= u_ * (pw * do + (1 - pw) * de)
    sub = np.where(H == 36, chi2F2, 0.0)
    pr = dict(offer_now=o * viable,
              wait_offer=(1 - o) * ((1 - nu_) * pw * okw + nu_ * (band * pw * okw + (clear & wants) * pw * okw)),
              alone_now=(1 - o) * nu_ * (clear & ~wants),
              alone_end=(1 - o) * nu_ * (clear & wants) * (1 - pw) * oke)
    excl = 1 - sum(pr.values()); part = 1 - excl
    stu = (pr["offer_now"] * beta * chif + pr["wait_offer"] * (beta * chif + u_ * do) + pr["alone_now"] * chif
           + pr["alone_end"] * (chif + u_ * de) + part * beta * sub + excl * V_)
    emp = (pr["offer_now"] * (1 - beta) * chif + pr["wait_offer"] * ((1 - beta) * chif + (1 - beta) * z_ * do)
           + pr["alone_end"] * (1 - beta) * z_ * de + part * (1 - beta) * sub + excl * (1 - xi) * (1 - beta) * S_)
    fe = (pr["wait_offer"] * tax * Y_ * do + pr["alone_end"] * tax * Y_ * de
          + excl * (1 - xi) * (tax * Y_ * n_ + hr))
    rev = part * (chif + sub)
    holdup = (1 - o) * nu_ * band * (1 - pw * okw)
    agg = lambda x: float(w2 @ x)
    return dict(access=100 * agg(excl), price=100 * agg(~viable), holdup=100 * agg(holdup),
                stu=agg(stu), emp=agg(emp), fe=agg(fe), rev=agg(rev))


med = float(y[np.searchsorted(np.cumsum(w), 0.5)])          # y is sorted with weights w
check("LCA weighted median matches lca/stem-p50", close(med, K["lca/stem-p50"], 1e-6), f"{med:.4f}")
sc = 6.25 / med
check("B4 wage scale = 6.25 / LCA median", close(sc, K["cond/x-w75-scale"], 1e-6), f"{sc:.4f}")
defl = K["pol/fee-init-real"] / K["pol/fee-init-nom"]
var = {"base": build(y, 0.0), "opt": build(y, 0.0, "opt"), "upper": build(y, 0.0, "upper"), "w75": build(y * sc, 0.0),
       "h100": build(y, 100 * defl), "h103": build(y, 103.265 * defl)}
_sel = sel; sel = np.ones_like(sel); var["nosel"] = build(y, 0.0); sel = _sel   # cap-exempt bound
r0 = outcome_x(var["base"], .5, nu, .5)
check("sensitivity base row reproduces the mid scenario", close(r0["access"], K["cond/access-mid"], 1e-6, rel=True)
      and close((r0["stu"] + r0["emp"]) / (r0["rev"] - r0["fe"]), (K["cond/w-mid-stu"] + K["cond/w-mid-emp"]) /
                (K["cond/w-mid-rev"] - K["cond/w-mid-fe"]), 1e-6, rel=True))
for tag, A in var.items():
    r = outcome_x(A, .5, nu, .5)
    nr = r["rev"] - r["fe"]
    for name, val, digits_tol in (("access", r["access"], 1e-6), ("price", r["price"], 1e-6),
                                  ("liq", r["access"] - r["price"] - r["holdup"], 1e-6), ("holdup", r["holdup"], 1e-6),
                                  ("netrev", nr, 1e-6), ("mvpf", (r["stu"] + r["emp"]) / nr, 1e-6),
                                  ("mvpfus", r["emp"] / nr, 1e-6)):
        key = K[f"cond/x-{tag}-{name}"]
        check(f"B4-B5 {tag}: {name} reproduced", close(val, key, max(digits_tol, 1e-6), rel=True) or abs(val - key) < 1e-6,
              f"{val:.6f} vs {key:.6f}")
check("floor ratio = headline floor / (100 x 2008 estimate)",
      close(K["cond/floor-ratio"], K["cond/floor-head"] / (100 * b08), 1e-4, rel=True))
import pandas as _pd
_sc = _pd.read_csv(ROOT / "calibration_v2/task11_ratio_scan.csv")
check("ratio scan: minimum over continuation values equals the headline ratio (attained at the upper value)",
      close(_sc.ratio.min(), K["cond/floor-ratio"], 1e-4, rel=True) and K["cond/ratio-scan-lam"] == 1.0)
_num0 = float(w2 @ (0.75 * np.minimum(Y2 / 0.75 * H, chif)))          # no continuation, beta .75, gamma 0
_denU = float(w @ (y * (17 + 72 * dh)))                                 # six undiscounted years
check("mixed bound (smallest numerator / largest denominator) reproduced and <= headline ratio",
      close(_num0 / _denU, K["cond/ratio-mixed"], 2e-3, rel=True) and K["cond/ratio-mixed"] <= K["cond/floor-ratio"] + 1e-6,
      f"{_num0 / _denU:.6f} vs {K['cond/ratio-mixed']:.6f}")
check("cap-exempt bound lies between the baseline and upper continuation (MVPF)",
      K["cond/x-base-mvpf"] <= K["cond/x-nosel-mvpf"] <= K["cond/x-upper-mvpf"])
check("OPT-only account: price exclusion and hold-up both bite", K["cond/x-opt-price"] > 1 and K["cond/x-opt-holdup"] > 0.05)
check("upper account reproduces the earlier six-year valuation (MVPF in the sensitivity table)",
      close(K["cond/x-upper-mvpf"], K["cond/mvpf-mid-upper"], 1e-4, rel=True) and close(K["cond/x-opt-mvpf"], K["cond/mvpf-mid-opt"], 1e-4, rel=True))
check("H-1B charges lower net revenue (lost charges on excluded graduates)",
      K["cond/x-h103-netrev"] < K["cond/x-h100-netrev"] < K["cond/x-base-netrev"])
# lower wage: floor at the same grid; closed form E[beta*min(S, chi f)] / dV with scaled draws
fl = []
for b_ in (0.75, 0.80, 0.85):
    for g_ in (0.0, 0.25, 0.5):
        for acc in ("opt", "cont", "upper"):
            Yl = np.concatenate([y * sc, y * sc]); zl = (1 - g_) * Yl / b_
            nl = cont_n(H, np.concatenate([np.full_like(y, h12), np.full_like(y, h36)]), np.concatenate([sel, sel]), acc)
            Sl = zl * nl
            dvl = (1 - g_) * float(w @ (y * sc * ext[acc]))
            fl.append(100 * b08 * float(w2 @ (b_ * np.minimum(Sl, chif))) / dvl)
check("B4 floor at the lower wage reproduced (closed form, same tolerance as the floor grid)", close(min(fl), K["cond/x-w75-floor"], 2e-3, rel=True),
      f"{min(fl):.5f} vs {K['cond/x-w75-floor']:.5f}")
check("B4 floor rises when wages fall (smaller extension value)", K["cond/x-w75-floor"] > K["cond/floor-head"])
unr = 100 * b08 * chif / (ybar * (17 + 72 * dh))
check("B2 unrationed-absorption floor = headline / 0.75 (closed form)", close(unr, K["cond/x-unr-floor"], 1e-3, rel=True)
      and close(K["cond/x-unr-floor"], K["cond/floor-head"] / 0.75, 1e-3, rel=True), f"{unr:.4f}")
check("B2 balanced-cell version", close(100 * K["hist/entry08-bal"] * chif / (ybar * (17 + 72 * dh)), K["cond/x-unr-floor-bal"], 1e-3, rel=True))
check("B2 Prop 3(c) at mid: passed-on loss exceeds chi f, so unrationed programs absorb", K["cond/w-mid-stu"] > chif,
      f"{K['cond/w-mid-stu']:.1f} vs {chif:.1f}")

fails = 0
for name, ok, detail in results:
    fails += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))
print(f"\n{len(results) - fails}/{len(results)} passed")
sys.exit(1 if fails else 0)
