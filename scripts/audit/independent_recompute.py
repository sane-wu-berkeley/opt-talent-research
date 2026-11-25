#!/usr/bin/env python3
"""Independent recomputation of the headline results (v1.0 working-paper audit).

Written from the formulas stated in the manuscript (Table 10 notes; Propositions 1, 2, 4
and 7; Section 3.4 accounting; Appendix B.10), not by importing or copying
theory/v2/task11_conditional.py, so that an implementation error there would show up as a
disagreement here. The inputs are the same verified extracts:

  paper/v2_numbers.tex                          policy, USCIS, SEVIS, tax and historical keys
  calibration_v2/lca_wage_draws.parquet         position-weighted LCA wage draws
  calibration_v2/sevis_offer_timing.csv         later STEM-extension share by field
  research_audit_2026-10-27/data/icpsr/...      deposited ICPSR 248186 field panel (estimands)

Run from the repository root:  python scripts/audit/independent_recompute.py
Prints each quantity next to the manuscript value and exits 1 on any disagreement beyond the
printed precision.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
K = {k: float(v) for k, v in re.findall(r"\\setvp?\{([^}]*)\}\{(-?[0-9.eE+-]+)\}\{",
                                        (ROOT / "paper/v2_numbers.tex").read_text())}
FAIL = []


def check(name, got, want, tol):
    ok = abs(got - want) <= tol
    print(f"[{'OK ' if ok else 'BAD'}] {name}: recomputed {got:.6f}  manuscript {want:.6f}")
    if not ok:
        FAIL.append(name)


# ---------------------------------------------------------------- inputs (from the text)
# STEM entry wage: new-employment LCA positions in the four STEM SOCs of Section 4.2,
# position-weighted, top-coded at the weighted 99.5th percentile, 2024 $k per month.
d = pd.read_parquet(ROOT / "calibration_v2/lca_wage_draws.parquet")
d = d[(d["new"] >= 1) & d["soc"].isin(["15-1252", "15-1211", "15-2051", "17-2071"])]
Y = d["monthly_wage_2024"].to_numpy() / 1e3
W = d["weight"].to_numpy(float)
W = W / W.sum()
srt = np.argsort(Y, kind="stable")
cw = np.cumsum(W[srt])
top = Y[srt][np.argmax(cw >= 0.995)]
Y = np.where(Y > top, top, Y)
check("mean STEM entry wage ($k/month)", float(W @ Y), K["lca/stem-mean"], 5e-3)
lvl = d["level"].to_numpy()

t = pd.read_csv(ROOT / "calibration_v2/sevis_offer_timing.csv")
t = t[(t["cohort"] == "ALL") & t["field"].isin(["cs", "data", "ee", "other_stem"])]
rx = float((t["share_stem_next"] * t["n_spells"]).sum() / t["n_spells"].sum())
check("share later requesting a STEM extension (%)", 100 * rx, K["sevis/rx-stem"], 5e-3)

h12, h36 = K["sevis/cos-twelve"] / 100, K["sevis/cos-stem"] / 100
chif = K["uscis/approve-opt"] / 100 * K["pol/fee-init-real"]          # expected initial fee
sub = K["uscis/approve-stem"] / 100 * K["pol/fee-sub-real"]           # expected later fee
appr = K["uscis/h1b-approve"] / 100
sel = np.where(lvl == "I", K["h1b/lambda-one"], K["h1b/lambda-two"]) / K["h1b/lambda-rand"]
tax = K["tax/avg"] / 100


def pv(start, n=72.0, r=0.05):
    """Present value at the OPT start of n monthly units that begin `start` months later."""
    q = (1 + r) ** (-1 / 12)
    return q ** start * (1 - q ** n) / (1 - q)


# Two branches per draw: a 12-month spell (prob 1-rx, H-1B request rate h12) and a 36-month
# spell (prob rx, request rate h36).
BR = [(1 - rx, 12.0, h12), (rx, 36.0, h36)]


def cont_months(acc, H, h):
    """Expected H-1B continuation months per prospective user in one branch."""
    if acc == "opt":
        return np.zeros_like(Y)
    if acc == "upper":                       # six undiscounted years per request, no denials
        return np.full_like(Y, 72.0 * h)
    return h * sel * appr * pv(H)            # baseline: weighted selection, approval, discounting


def ext_value_months(acc):
    """Months of value added by the 2008 extension (17 months plus extra H-1B requests)."""
    if acc == "opt":
        return np.full_like(Y, 17.0)
    if acc == "upper":
        return np.full_like(Y, 17.0 + 72.0 * (h36 - h12))
    return 17.0 + appr * sel * (h36 * pv(29.0) - h12 * pv(12.0))


# ---------------------------------------------------------------- Proposition 7 coefficient
# beta * E min{S_i, chi f} / DeltaVbar, DeltaVbar = (1-gamma) E[Y_i m_i]; S_i = (1-gamma) Y_i n_i / beta
# (pre-tax, floor valuation), minimized over beta in {.75,.80,.85}, gamma in {0,.25,.5}, accounts.
best = np.inf
mixed = np.inf
for beta in (0.75, 0.80, 0.85):
    for gam in (0.0, 0.25, 0.5):
        num = {}
        for acc in ("opt", "cont", "upper"):
            num[acc] = sum(p * (W @ (beta * np.minimum((1 - gam) * Y * (H + cont_months(acc, H, h)) / beta, chif)))
                           for p, H, h in BR)
            den = (1 - gam) * (W @ (Y * ext_value_months(acc)))
            best = min(best, num[acc] / den)
        # analytic uniform bound: smallest numerator (no continuation) over largest denominator
        mixed = min(mixed, num["opt"] / ((1 - gam) * (W @ (Y * ext_value_months("upper")))))
check("Prop 7 calibrated coefficient (grid minimum)", best, K["cond/floor-ratio"], 5e-7)
check("analytic uniform bound over continuation", mixed, K["cond/ratio-mixed"], 5e-7)
check("headline bound, log points (x 0.1269)", 100 * best * K["hist/entry08"], K["cond/floor-head"], 5e-5)
check("headline bound as percent fall", 100 * (1 - np.exp(-best * K["hist/entry08"])), 1.91, 5e-3)
assert mixed <= best + 1e-12, "the analytic bound must not exceed the attained minimum"

# ---------------------------------------------------------------- mid scenario (Props 1-2)
# Baseline valuation (Table 12 notes): beta .80, gamma .25, xi .75, lambda_w .5, after tax,
# baseline continuation, later fee charged; offer share .5, self-financing share at the I-20
# reference, pi_w .5. A five-month window: an arriving offer costs half the lead time on average,
# waiting to the end costs all of it (Appendix B.10).
lam_w, win, piw = 0.5, 5.0, K["asm/pi-w"]
nu = K["sevis/buffer-ge-fee"] / 100
d_off, d_end = lam_w * win / 2, lam_w * win


def accounts(beta=0.80, gam=0.25, xi=0.75, acc="cont", o=0.5):
    """Expected access loss and accounts per prospective user ($k) under upfront collection."""
    tot = dict(ex=0.0, stu=0.0, emp=0.0, fe=0.0, rev=0.0)
    for p, H, h in BR:
        u = (1 - gam) * (1 - tax) * Y                    # worker's monthly private gain
        z = u / beta                                     # joint monthly surplus
        n = H + cont_months(acc, H, h)
        S = z * n
        later = sub if H == 36.0 else 0.0
        excl = dict(ex=1.0, stu=beta * S, emp=(1 - xi) * (1 - beta) * S, fe=(1 - xi) * tax * Y * n, rev=0.0)

        def joint(delay):                                # filed with an employer: Nash shares
            return dict(ex=0.0, stu=beta * chif + u * delay + beta * later,
                        emp=(1 - beta) * chif + (1 - beta) * z * delay + (1 - beta) * later,
                        fe=tax * Y * delay, rev=chif + later)

        def alone(delay):                                # paid alone, fee sunk before the match
            return dict(ex=0.0, stu=chif + u * delay + beta * later,
                        emp=(1 - beta) * z * delay + (1 - beta) * later, fe=tax * Y * delay, rev=chif + later)

        viable = S >= chif
        ok_off = S - z * d_off >= chif
        ok_end = beta * (S - z * d_end) >= chif
        clear = beta * S >= chif
        waits = piw * (1 - beta) * chif >= u * (piw * d_off + (1 - piw) * d_end)     # eq. (wait)
        J0, Jo, A0, Ae = joint(0.0), joint(d_off), alone(0.0), alone(d_end)
        # probabilities of each outcome for: offer holders (O), cash-short (N0), self-financing (N1)
        parts = [
            (o * viable, J0), (o * ~viable, excl),
            ((1 - o) * (1 - nu) * piw * ok_off, Jo), ((1 - o) * (1 - nu) * (1 - piw * ok_off), excl),
            ((1 - o) * nu * ~viable, excl),
            ((1 - o) * nu * (viable & ~clear) * piw * ok_off, Jo),
            ((1 - o) * nu * (viable & ~clear) * (1 - piw * ok_off), excl),
            ((1 - o) * nu * (clear & ~waits), A0),
            ((1 - o) * nu * (clear & waits) * piw * ok_off, Jo),
            ((1 - o) * nu * (clear & waits) * (1 - piw) * ok_end, Ae),
            ((1 - o) * nu * (clear & waits) * (piw * ~ok_off + (1 - piw) * ~ok_end), excl),
        ]
        for prob, out in parts:
            prob = np.asarray(prob, float)
            for k in tot:
                tot[k] += p * float(W @ (prob * np.broadcast_to(out[k], Y.shape)))
    return tot


def mvpf(tot, us=False):
    return (tot["emp"] if us else tot["stu"] + tot["emp"]) / (tot["rev"] - tot["fe"])


tot = accounts()
check("mid scenario: access loss (%)", 100 * tot["ex"], K["cond/access-mid"], 5e-4)
for k in ("stu", "emp", "fe", "rev"):
    check(f"mid scenario: {k} ($k per prospective user)", tot[k], K[f"cond/w-mid-{k}"], 5e-4)
mv_g, mv_u = mvpf(tot), mvpf(tot, us=True)
check("MVPF global, mid", mv_g, 2.36, 5e-3)
check("MVPF U.S. residents, mid", mv_u, 0.30, 5e-3)

# Low and high offer shares (Table 12) and the bracket o in [0.30, 0.75] (Section 5.5)
for tag, o_ in (("lo", 0.25), ("hi", 0.75)):
    t_ = accounts(o=o_)
    check(f"{tag} scenario: access loss (%)", 100 * t_["ex"], K[f"cond/access-{tag}"], 5e-4)
    check(f"{tag} scenario: global MVPF", mvpf(t_), (K[f"cond/w-{tag}-stu"] + K[f"cond/w-{tag}-emp"])
          / (K[f"cond/w-{tag}-rev"] - K[f"cond/w-{tag}-fe"]), 5e-4)

# Table 13: one assumption at a time from the baseline (global MVPF, omega = 1)
for key, kw in (("cond/mvpf-mid-xi50", dict(xi=0.5)), ("cond/mvpf-mid-xi90", dict(xi=0.9)),
                ("cond/mvpf-mid-g0", dict(gam=0.0)), ("cond/mvpf-mid-g50", dict(gam=0.5)),
                ("cond/mvpf-mid-b75", dict(beta=0.75)), ("cond/mvpf-mid-b85", dict(beta=0.85)),
                ("cond/mvpf-mid-opt", dict(acc="opt")), ("cond/mvpf-mid-upper", dict(acc="upper"))):
    check(f"Table 13 MVPF, {key.split('mvpf-mid-')[1]}", mvpf(accounts(**kw)), K[key], 5e-4)

# ---------------------------------------------------------------- identities on exported keys
dg = (K["cond/d-stu"] + K["cond/d-emp"]) / (K["cond/d-rev"] - K["cond/d-fe"])
du = K["cond/d-emp"] / (K["cond/d-rev"] - K["cond/d-fe"])
check("deferred benchmark MVPF global", dg, 1.00, 5e-3)
check("deferred benchmark MVPF U.S.", du, 0.20, 5e-3)
check("equal net revenue U vs D ($k)", K["cond/d-rev"] - K["cond/d-fe"],
      K["cond/w-mid-rev"] - K["cond/w-mid-fe"], 5e-3)
short = 100 * (1 - (1 - K["cond/access-mid"] / 100) * np.exp(-K["cond/floor-mid"] / 100))
check("receipts shortfall, demand reaching enrollment, mid (%)", short, 29.37, 5e-3)
phi = 100 * K["cond/phi-LT-mid"] / (K["cond/phi-LT-mid"] + 100 * K["cond/phi-delta"])
check("break-even non-bona fide share, mid, $100k (%)", phi, 41.74, 5e-3)
check("Delta^nb = 1 - self-financing share", K["cond/phi-delta"], 1 - nu, 5e-6)

# ---------------------------------------------------------------- historical estimands
# Field-level national panel (AWLEVEL 7, 2004-14) of nonresident master's awards; equal-weight
# field contrasts relative to the year before eligibility, pooled over cohort-years by treated
# fields; comparison fields never eligible or first eligible after 2014.
D = ROOT / "research_audit_2026-10-27/data"
cls = pd.read_parquet(D / "icpsr_checks/classification.parquet")[["cip", "cohort"]]
pan = pd.read_stata(D / "icpsr/248186/V1/ipeds_cip_panel_ready.dta",
                    columns=["year", "CIPCODE", "AWLEVEL", "nra_t"], convert_categoricals=False)
pan = pan[(pan["AWLEVEL"] == 7) & pan["year"].between(2004, 2014)].rename(columns={"CIPCODE": "cip"})
pan = pan.merge(cls, on="cip", how="inner")
wide = pan.pivot_table(index=["cip", "cohort"], columns="year", values="nra_t", aggfunc="first").dropna()
wide.columns = [int(c) for c in wide.columns]
coh = wide.index.get_level_values("cohort").to_numpy()
ctrl = (coh == 0) | (coh > 2014)


def att(F, cohorts):
    num = wgt = 0.0
    for c in cohorts:
        tr = coh == c
        for yr in range(c, min(c + 6, 2014) + 1):
            diff = F[yr] - F[c - 1]
            num += tr.sum() * (diff[tr].mean() - diff[ctrl].mean())
            wgt += tr.sum()
    return num / wgt


pos = (wide > 0).all(axis=1).to_numpy()
A = {c: np.arcsinh(wide[c].to_numpy(float)) for c in wide.columns}
check("asinh, all fields, pooled 2008-12", att(A, (2008, 2011, 2012)), K["hist/est-asinh-pool-att"], 5e-6)
check("asinh, all fields, 2008 cohort", att(A, (2008,)), K["hist/est-asinh-08-att"], 5e-6)
Lg = {c: np.log(np.where(pos, wide[c].to_numpy(float), np.nan)) for c in wide.columns}
coh_all, ctrl_all = coh, ctrl
coh, ctrl = coh_all[pos], ctrl_all[pos]
Lp = {c: v[pos] for c, v in Lg.items()}
check("log, positive fields, pooled 2008-12", att(Lp, (2008, 2011, 2012)), K["hist/est-log-pool-att"], 5e-6)
check("log, positive fields, 2008 cohort", att(Lp, (2008,)), K["hist/est-log-08-att"], 5e-6)

print(f"\n{'ALL AGREE' if not FAIL else 'DISAGREEMENTS: ' + ', '.join(FAIL)}")
sys.exit(1 if FAIL else 0)
