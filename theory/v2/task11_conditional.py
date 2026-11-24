#!/usr/bin/env python3
"""Task 11: conditional evaluation of the proposed OPT fee (reference implementation).

Run from the repository root:

    python theory/v2/task11_conditional.py           # compute, write calibration_v2/task11_*.csv
                                                     # and calibration_v2/frontier_grid.csv, print keys
    python theory/v2/task11_conditional.py --write   # also store the keys in paper/v2_numbers.tex
                                                     # as provisional (\\setvp)
    python theory/v2/task11_conditional.py --write --final   # same, as final (\\setv), after checks

Specification: theory/v2/data_extraction_spec.md, Task 11. Every assumption is a named
constant below and appears in theory/v2/parameters_v2.yaml (block task11).

Inputs (verified extracts only):
  paper/v2_numbers.tex                    policy, USCIS, SEVIS, tax and historical keys
  calibration_v2/lca_wage_draws.parquet   position-weighted LCA wage draws
  calibration_v2/sevis_offer_timing.csv   later STEM-extension share by field

Conventions: money in thousands of 2024 dollars per prospective OPT user; time in months.
Losses are nonnegative. FE is the nonnegative loss of other government revenue, so net
revenue is receipts minus FE and MVPF(omega) = (omega*stu + emp + sch + dom) / (rev - FE).
"""

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
NUMBERS = ROOT / "paper" / "v2_numbers.tex"
OUT = ROOT / "calibration_v2"

# ---- pre-specified assumptions (Task 11) ------------------------------------
STEM_SOC = ["15-1252", "15-1211", "15-2051", "17-2071"]
WINSOR = 0.995            # winsorize wage draws at the weighted 99.5th percentile
WAIT_W = 5.0              # filing window: 90 days before to 60 days after program end
LAMBDA_W = 0.5            # share of waiting time lost as lead time (grid 0.25, 0.5, 1)
H1B_MONTHS = 72.0         # continuation: six years of H-1B employment per approved request
DISC = 0.05               # annual discount rate; continuation months are discounted to the OPT start
# Continuation accounts. "cont" (baseline): request rate x weighted-selection ratio for the draw's
# LCA wage level x FY2025 initial-employment approval rate x discounted six years. "upper": the
# request rate x six undiscounted years (no denials, no discounting, historical selection), used
# for the demand floor, which takes the largest value of the 2008 extension. "opt": no continuation.
ACCOUNTS = ("opt", "cont", "upper")
LEVEL_KEY = {"I": "h1b/lambda-one", "II": "h1b/lambda-two"}   # weighted selection by wage level
EXT08, EXT16 = 17.0, 7.0  # months added by the 2008 and 2016 extensions
BASE = dict(beta=0.80, gamma=0.25, after_tax=True, account="cont", xi=0.75, sub_fee=True)
FLOOR = dict(beta=0.75, gamma=0.0, after_tax=False, xi=0.75, sub_fee=False)
SCEN = {"lo": 0.25, "mid": 0.50, "hi": 0.75}   # offer share at recommendation
PI_W = 0.5                # offer arrival during the wait (grid 0.25, 0.5, 0.75)
DEADLINE = 4.0            # months from earliest filing to the latest acceptable start
SIGMA = {"lo": 0.75, "mid": 1.5, "hi": 2.5}
WITHHOLD = 0.25           # payroll share available to a deferred charge
GRID = np.round(np.arange(0, 1.0001, 0.05), 2)
PI_GRID = (0.25, 0.5, 0.75)
# Sensitivity rows (B4, B5), evaluated at the mid scenario
WAGE_ALT = 6.25           # $k/month: NCSES NSCG 2023 median, non-citizens aged <= 29, all occupations
                          # ($75,000/yr); LCA draws are rescaled so their weighted median equals it
H1B_CHARGES = {"h100": 100.0,     # 2025 proclamation payment if enforced (consular route; upper bound)
               "h103": 103.265}   # Aug-2026 NPRM: every cap-subject petition, incl. change of status
                                  # nominal $k, deflated with the fee deflator pol/fee-init-real / -nom


def read_keys(path=NUMBERS):
    pat = re.compile(r"^\\setvp?\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", re.M)
    out = {}
    for key, val, _ in pat.findall(path.read_text()):
        try:
            out[key] = float(val)
        except ValueError:
            pass
    return out


def wage_draws(return_level=False):
    d = pd.read_parquet(OUT / "lca_wage_draws.parquet")
    d = d[(d.new >= 1) & d.soc.isin(STEM_SOC)]
    y = d.monthly_wage_2024.to_numpy() / 1000.0
    w = d.weight.to_numpy().astype(float)
    order = np.argsort(y)
    cum = np.cumsum(w[order]) / w.sum()
    cap = y[order][np.searchsorted(cum, WINSOR)]
    if return_level:
        return np.minimum(y, cap), w / w.sum(), cap, d.level.to_numpy()
    return np.minimum(y, cap), w / w.sum(), cap


def disc_months(start, months=H1B_MONTHS, rate=DISC):
    """Present value, at the OPT start, of `months` monthly units beginning `start` months later."""
    dlt = (1.0 + rate) ** (-1.0 / 12.0)
    return dlt ** np.asarray(start, float) * (1.0 - dlt ** months) / (1.0 - dlt)


def selection_ratio(K, level):
    """Weighted-lottery selection at the draw's wage level relative to random selection."""
    lam = {lv: K[key] for lv, key in LEVEL_KEY.items()}
    return np.array([lam[lv] for lv in level]) / K["h1b/lambda-rand"]


def ext_months(K, acc, sel):
    """Months of value the 2008 extension added, per draw, under one account (floor denominator).

    The extension moved a graduate from the 12-month to the extended window and raised the
    H-1B request rate from cos-twelve to cos-stem; under "cont" the continuation begins after
    the extended window and is weighted, approved and discounted like the baseline."""
    h12, h36 = K["sevis/cos-twelve"] / 100.0, K["sevis/cos-stem"] / 100.0
    if acc == "opt":
        return np.full_like(sel, EXT08)
    if acc == "upper":
        return np.full_like(sel, EXT08 + H1B_MONTHS * (h36 - h12))
    a = K["uscis/h1b-approve"] / 100.0
    return EXT08 + a * sel * (h36 * disc_months(12.0 + EXT08) - h12 * disc_months(12.0))


def stem_extension_share():
    t = pd.read_csv(OUT / "sevis_offer_timing.csv")
    t = t[(t.cohort == "ALL") & t.field.isin(["cs", "data", "ee", "other_stem"])]
    return float(np.average(t.share_stem_next, weights=t.n_spells))


class Model:
    """Expected outcomes per prospective OPT user, by group, for one valuation."""

    KEYS = ("ex", "stu", "emp", "fe", "rev", "delay")

    def __init__(self, K, y, wt, rx, beta, gamma, after_tax, xi, sub_fee, account="cont",
                 lam_w=LAMBDA_W, h1b_charge=0.0, sel=None):
        self.K = K
        tax = K["tax/avg"] / 100.0
        self.t_fe = tax                                  # FE always uses the statutory rate
        t_val = tax if after_tax else 0.0
        self.chif = K["uscis/approve-opt"] / 100.0 * K["pol/fee-init-real"]
        self.sub = (K["uscis/approve-stem"] / 100.0 * K["pol/fee-sub-real"]) if sub_fee else 0.0
        h12, h36 = K["sevis/cos-twelve"] / 100.0, K["sevis/cos-stem"] / 100.0
        # two branches per draw: 12 months (no extension) and 36 months (extension)
        self.Y = np.concatenate([y, y])
        self.w = np.concatenate([wt * (1 - rx), wt * rx])
        H = np.concatenate([np.full_like(y, 12.0), np.full_like(y, 36.0)])
        h = np.concatenate([np.full_like(y, h12), np.full_like(y, h36)])
        self.H36 = (H == 36.0).astype(float)
        self.beta, self.xi = beta, xi
        self.u = (1 - gamma) * (1 - t_val) * self.Y     # worker's private gain per month
        self.z = self.u / beta                           # joint flow surplus
        # continuation: a selected request (probability q) is filed when the value of continued
        # employment exceeds any per-petition charge c, paid at the end of OPT; the charge comes
        # out of the joint surplus (Nash split). n counts months in OPT-start present value.
        assert account in ACCOUNTS, account
        sel = np.ones_like(y) if sel is None else np.asarray(sel, float)
        if account == "upper":
            q, per_req, cdisc = h, np.full_like(H, H1B_MONTHS), np.ones_like(H)
        elif account == "cont":
            a = K["uscis/h1b-approve"] / 100.0
            q = h * np.concatenate([sel, sel])
            per_req, cdisc = a * disc_months(H), disc_months(H, months=1.0)
        else:
            q, per_req, cdisc = np.zeros_like(H), np.zeros_like(H), np.ones_like(H)
        filed = (per_req * self.z > h1b_charge * cdisc).astype(float) * (q > 0)
        self.cont_months = q * per_req * filed           # expected continuation months per user
        self.n = H + self.cont_months
        self.hrev = h1b_charge * cdisc * q * filed       # expected H-1B charges per user
        self.S = self.z * self.n - self.hrev             # joint surplus
        self.V = beta * self.S                           # worker's private value of OPT
        self.do, self.de = lam_w * WAIT_W / 2.0, lam_w * WAIT_W   # lead time lost

    def _excluded(self):
        b, xi = self.beta, self.xi
        return dict(ex=1.0, stu=self.V, emp=(1 - xi) * (1 - b) * self.S,
                    fe=(1 - xi) * (self.t_fe * self.Y * self.n + self.hrev), rev=0.0, delay=0.0)

    def _participate(self, own_share, delay):
        b, cf = self.beta, self.chif
        stu = own_share * cf + self.u * delay + b * self.sub * self.H36
        emp = (1 - own_share) * cf + (1 - b) * self.z * delay + (1 - b) * self.sub * self.H36
        return dict(ex=0.0, stu=stu, emp=emp, fe=self.t_fe * self.Y * delay,
                    rev=cf + self.sub * self.H36, delay=delay)

    def _mix(self, parts):
        """parts: list of (probability vector, outcome dict) -> expected outcome vectors."""
        return {k: sum(p * np.broadcast_to(o[k], p.shape) for p, o in parts) for k in self.KEYS}

    def groups(self, pi_w):
        b, cf = self.beta, self.chif
        one = np.ones_like(self.S)
        viable = (self.S >= cf).astype(float)            # joint surplus covers the fee
        band = viable * (b * self.S < cf)                # hold-up band
        clear = viable - band
        ok_wait = (self.S - self.z * self.do >= cf).astype(float)
        ok_end = (b * (self.S - self.z * self.de) >= cf).astype(float)
        exc = self._excluded()
        off_now = self._participate(b, 0.0)
        off_wait = self._participate(b, self.do)
        alone_now = self._participate(1.0, 0.0)
        alone_end = self._participate(1.0, self.de)
        # Offer holders: financed whenever the match is viable (conservative for exclusion).
        O = self._mix([(viable, off_now), (1 - viable, exc)])
        # Cash-short without an offer: wait; join an employer if one arrives (Prop. 2(c)).
        N0 = self._mix([(pi_w * ok_wait, off_wait), (one - pi_w * ok_wait, exc)])
        # Self-financing without an offer: Prop. 2(b) outside the band, wait inside it.
        cost_wait = self.u * (pi_w * self.do + (1 - pi_w) * self.de)
        wants_wait = (pi_w * (1 - b) * cf >= cost_wait).astype(float)
        cw, cn = clear * wants_wait, clear * (1 - wants_wait)
        N1 = self._mix([
            (cn, alone_now),
            (cw * pi_w * ok_wait, off_wait),
            (cw * (1 - pi_w) * ok_end, alone_end),
            (cw * (pi_w * (1 - ok_wait) + (1 - pi_w) * (1 - ok_end)), exc),
            (band * pi_w * ok_wait, off_wait),
            (band * (1 - pi_w * ok_wait), exc),
            (1 - viable, exc),
        ])
        info = dict(viable=viable, band=band, wait_clear=cw, ok_wait=ok_wait)
        return O, N1, N0, info

    def _cache(self, pi_w):
        """Weighted group expectations for one arrival probability (outcomes are linear in o, nu)."""
        if not hasattr(self, "_memo"):
            self._memo = {}
        if pi_w not in self._memo:
            O, N1, N0, info = self.groups(pi_w)
            b, xi, w = self.beta, self.xi, self.w
            lost = self.V + (1 - xi) * (1 - b) * self.S + (1 - xi) * (self.t_fe * self.Y * self.n + self.hrev)
            per_month = self.z + self.t_fe * self.Y
            c = {}
            for name, G in (("O", O), ("N1", N1), ("N0", N0)):
                c[name] = {k: float(np.sum(w * G[k])) for k in self.KEYS}
                c[name]["lost"] = float(np.sum(w * G["ex"] * lost))
                c[name]["delay_loss"] = float(np.sum(w * G["delay"] * per_month))
            c["price"] = float(np.sum(w * (1 - info["viable"])))
            c["price_lost"] = float(np.sum(w * (1 - info["viable"]) * lost))
            c["band_out"] = float(np.sum(w * info["band"] * (1 - pi_w * info["ok_wait"])))
            c["wait_share"] = float(np.sum(w * (info["wait_clear"] + info["band"])))
            self._memo[pi_w] = c
        return self._memo[pi_w]

    @staticmethod
    def _mixgroups(c, o, nu, k):
        return o * c["O"][k] + (1 - o) * (nu * c["N1"][k] + (1 - nu) * c["N0"][k])

    def evaluate(self, o, nu, pi_w):
        c = self._cache(pi_w)
        out = {k: self._mixgroups(c, o, nu, k) for k in self.KEYS}
        out["price"] = c["price"]
        out["holdup"] = (1 - o) * nu * c["band_out"]
        out["waiters"] = (1 - o) * ((1 - nu) + nu * c["wait_share"])
        return out

    def timing_loss(self, o, nu, pi_w):
        """L^T: global surplus lost to timing exclusion and delay, per bona fide applicant.

        Price exclusion (joint surplus below the expected fee) is common to U and to D at
        equal charges, so it is netted out."""
        c = self._cache(pi_w)
        return (self._mixgroups(c, o, nu, "lost") - c["price_lost"]
                + self._mixgroups(c, o, nu, "delay_loss"))


def deferred(model, target):
    """Deferred payroll charge f_D with equal net revenue; returns outcome dict."""
    p = model.K["uscis/approve-opt"] / 100.0

    def outcomes(f):
        viable = (model.S >= p * f).astype(float)
        rev = np.sum(model.w * p * f * viable)
        fe = np.sum(model.w * (1 - model.xi) * (model.t_fe * model.Y * model.n + model.hrev) * (1 - viable))
        return viable, rev, fe

    # smallest charge that raises the target: revenue less forgone taxes rises in f until the
    # charge starts to exclude matches, so scan up to the first crossing, then bisect
    step, lo = 0.5, 0.0
    while True:
        _, rev, fe = outcomes(lo + step)
        if rev - fe >= target:
            break
        lo += step
        if lo > 1000.0:
            raise ValueError("deferred charge cannot raise the target net revenue")
    hi = lo + step
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        _, rev, fe = outcomes(mid)
        if rev - fe < target:
            lo = mid
        else:
            hi = mid
    f = 0.5 * (lo + hi)
    viable, rev, fe = outcomes(f)
    b, xi = model.beta, model.xi
    stu = np.sum(model.w * (b * p * f * viable + model.V * (1 - viable)))
    emp = np.sum(model.w * ((1 - b) * p * f * viable + (1 - xi) * (1 - b) * model.S * (1 - viable)))
    return dict(f=f, stu=float(stu), emp=float(emp), fe=float(fe), rev=float(rev),
                access=float(100 * np.sum(model.w * (1 - viable))))


def norm_sf(x):
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()

    K = read_keys()
    y, wt, cap, level = wage_draws(return_level=True)
    sel = selection_ratio(K, level)
    rx = stem_extension_share()
    ybar = float(np.sum(wt * y))
    nu_ref = K["sevis/buffer-ge-fee"] / 100.0
    b08 = K["hist/entry08"]
    dh = (K["sevis/cos-stem"] - K["sevis/cos-twelve"]) / 100.0
    chif = K["uscis/approve-opt"] / 100.0 * K["pol/fee-init-real"]

    def dV_of(yy, acc, g=0.0):
        """Value of the 2008 extension per prospective user, $k (floor denominator)."""
        return (1 - g) * float(np.sum(wt * yy * ext_months(K, acc, sel)))

    dV = {acc: dV_of(y, acc) for acc in ACCOUNTS}

    keys = {"lca/stem-mean": (ybar, 2), "sevis/rx-stem": (100 * rx, 1)}
    # continuation inputs and values (baseline account), months per prospective user
    keys["cond/c-sel-one"] = (K["h1b/lambda-one"] / K["h1b/lambda-rand"], 2)
    keys["cond/c-sel-two"] = (K["h1b/lambda-two"] / K["h1b/lambda-rand"], 2)
    keys["cond/c-sel-mean"] = (float(np.sum(wt * sel)), 2)
    keys["cond/c-lvl-one"] = (100 * float(np.sum(wt * (level == "I"))), 1)
    keys["cond/c-disc12"] = (float(disc_months(12.0)), 1)
    keys["cond/c-disc36"] = (float(disc_months(36.0)), 1)

    def MM(yy=y, **kw):
        return Model(K, yy, wt, rx, sel=sel, **kw)

    base = MM(**BASE)
    for acc in ACCOUNTS:
        m = base if acc == "cont" else MM(**{**BASE, "account": acc})
        keys[f"cond/c-months-{acc}"] = (float(np.sum(m.w * m.cont_months)), 1)
        keys[f"cond/c-ext-{acc}"] = (float(np.sum(wt * ext_months(K, acc, sel))), 1)
    keys["cond/c-ratio"] = (keys["cond/c-months-cont"][0] / keys["cond/c-months-upper"][0], 2)
    floors = {acc: MM(account=acc, **FLOOR) for acc in ACCOUNTS}

    def floor_pct(o, nu, pi_w):
        vals = []
        for acc, m in floors.items():
            dv = m.evaluate(o, nu, pi_w)["stu"]
            vals.append(100 * b08 * dv / dV[acc])
        return min(vals)

    # floor grid: beta x gamma x account, exact E[beta*min(S, chi f)] (offer share 1 is the
    # least harmful state, Proposition 7(a)); the headline is the minimum over the grid, so it
    # holds for any continuation value up to the upper account
    fgrid = []
    for b in (0.75, 0.80, 0.85):
        for g in (0.0, 0.25, 0.5):
            for acc in ACCOUNTS:
                m = MM(**{**FLOOR, "beta": b, "gamma": g, "account": acc})
                val = 100 * b08 * m.evaluate(1.0, 0.0, PI_W)["stu"] / dV_of(y, acc, g)
                keys[f"cond/fg-{int(round(100*b))}-{int(round(100*g))}-{acc}"] = (val, 1)
                fgrid.append(dict(beta=b, gamma=g, account=acc, floor_pct=val))
    pd.DataFrame(fgrid).to_csv(OUT / "task11_floor_grid.csv", index=False)
    head_val = min(r["floor_pct"] for r in fgrid)
    keys["cond/floor-head"] = (head_val, 2)
    keys["cond/floor-head-cont"] = (min(r["floor_pct"] for r in fgrid if r["account"] == "cont"), 2)
    keys["cond/floor-head-opt"] = (min(r["floor_pct"] for r in fgrid if r["account"] == "opt"), 2)
    # 95 percent interval: the floor is linear in the 2008 estimate
    keys["cond/floor-head-lo"] = (head_val * K["hist/entry08-lo"] / b08, 2)
    keys["cond/floor-head-hi"] = (head_val * K["hist/entry08-hi"] / b08, 2)
    # Proposition 7 delivers a ratio: floor = ratio x historical log-entry response
    keys["cond/floor-ratio"] = (head_val / (100 * b08), 3)
    # Uniformity over continuation values: scale continuation by lam in [0, 1] within the upper
    # and baseline families, in both the numerator (who clears the fee) and the denominator
    # (value of the 2008 extension), on the (beta, gamma) grid. "mixed" pairs the smallest
    # numerator with the largest denominator, a bound that needs no knowledge of continuation.
    Y2 = np.concatenate([y, y]); w2 = np.concatenate([wt * (1 - rx), wt * rx])
    H2 = np.concatenate([np.full_like(y, 12.0), np.full_like(y, 36.0)])
    h2 = np.concatenate([np.full_like(y, K["sevis/cos-twelve"] / 100), np.full_like(y, K["sevis/cos-stem"] / 100)])
    cont2 = h2 * np.concatenate([sel, sel]) * K["uscis/h1b-approve"] / 100 * disc_months(H2)
    fam = {"upper": (H1B_MONTHS * h2, ext_months(K, "upper", sel) - EXT08),
           "cont": (cont2, ext_months(K, "cont", sel) - EXT08)}
    scan, nums, dens = [], [], []
    for b in (0.75, 0.80, 0.85):
        for g in (0.0, 0.25, 0.5):
            for fname, (cm, em) in fam.items():
                for lam in np.linspace(0, 1, 41):
                    S2 = (1 - g) * Y2 / b * (H2 + lam * cm)
                    num = float(w2 @ (b * np.minimum(S2, chif)))
                    den = (1 - g) * float(wt @ (y * (EXT08 + lam * em)))
                    scan.append(dict(beta=b, gamma=g, family=fname, lam=lam, ratio=num / den))
                    nums.append((b, g, num)); dens.append((b, g, den))
    sc = pd.DataFrame(scan); sc.to_csv(OUT / "task11_ratio_scan.csv", index=False)
    imin = sc.ratio.idxmin()
    keys["cond/ratio-scan-min"] = (float(sc.ratio.min()), 3)
    keys["cond/ratio-scan-lam"] = (float(sc.lam[imin]), 2)
    keys["cond/ratio-scan-upper"] = (float(sc.family[imin] == "upper"), 0)
    mixed = min(min(n for (bb, gg, n) in nums if (bb, gg) == (b, g)) / max(d for (bb, gg, d) in dens if (bb, gg) == (b, g))
                for b in (0.75, 0.80, 0.85) for g in (0.0, 0.25, 0.5))
    keys["cond/ratio-mixed"] = (mixed, 3)
    # B2: unrationed (constant-cost) limit with the fee absorbed by the school. The entry
    # surcharge moves log enrollment by (1-Lambda) chi f / m against (1-Lambda) dV / m in 2008,
    # so Lambda and m cancel; the full expected fee replaces beta*min(S, chi f).
    keys["cond/x-unr-floor"] = (min(100 * b08 * chif / dV[a] for a in dV), 2)
    keys["cond/x-unr-floor-bal"] = (min(100 * K["hist/entry08-bal"] * chif / dV[a] for a in dV), 2)
    keys["cond/phi-delta"] = (1 - nu_ref, 3)

    # headline floor (scenario-free) and its check at o = 1
    head = {acc: 100 * b08 * FLOOR["beta"] * chif / dV[acc] for acc in dV}
    assert abs(floor_pct(1.0, 0.0, PI_W) - min(head.values())) < 1e-9, "floor check at o=1"

    rows = []
    for s, o in SCEN.items():
        r = base.evaluate(o, nu_ref, PI_W)
        fl = floor_pct(o, nu_ref, PI_W)
        LT = base.timing_loss(o, nu_ref, PI_W)
        keys[f"cond/access-{s}"] = (100 * r["ex"], 1)
        keys[f"cond/floor-{s}"] = (fl, 1)
        for comp in ("stu", "emp", "fe", "rev"):
            keys[f"cond/w-{s}-{comp}"] = (r[comp], 1)
        keys[f"cond/phi-LT-{s}"] = (LT, 1)
        mv1 = (r["stu"] + r["emp"]) / (r["rev"] - r["fe"])
        mv0 = r["emp"] / (r["rev"] - r["fe"])
        rows.append(dict(scenario=s, offer_share=o, selffin_share=nu_ref, pi_w=PI_W,
                         access_loss_pct=100 * r["ex"], demand_floor_pct=fl,
                         price_excl_pct=100 * r["price"], holdup_pct=100 * r["holdup"],
                         waiters_pct=100 * r["waiters"], stu=r["stu"], emp=r["emp"],
                         fe=r["fe"], rev=r["rev"], mvpf_global=mv1, mvpf_us=mv0, LT=LT))
        keys[f"cond/wait-{s}"] = (100 * r["waiters"], 0)
        if s == "mid":
            keys["cond/price-mid"] = (100 * r["price"], 2)
            keys["cond/holdup-mid"] = (100 * r["holdup"], 1)
            target = r["rev"] - r["fe"]
            d = deferred(base, target)
            keys.update({"cond/d-fd": (d["f"], 1), "cond/d-stu": (d["stu"], 1),
                         "cond/d-emp": (d["emp"], 1), "cond/d-fe": (d["fe"], 1),
                         "cond/d-rev": (d["rev"], 1), "cond/d-access": (d["access"], 1)})
            keys["cond/d-cap12"] = (100 * float(np.sum(wt * (d["f"] <= WITHHOLD * y * 12))), 0)
            keys["cond/d-cap36"] = (100 * float(np.sum(wt * (d["f"] <= WITHHOLD * y * 36))), 0)
            # deferred design under the floor valuation: equal gross receipts
            fu = floors["upper"].evaluate(o, nu_ref, PI_W)
            p = K["uscis/approve-opt"] / 100.0
            fD = fu["rev"] / p
            keys["cond/d-floor"] = (min(100 * b08 * FLOOR["beta"] * p * fD / dV[a] for a in dV), 1)
            # OPT-window account (no continuation value): access, price and hold-up exclusion
            mo = MM(**{**BASE, "account": "opt"}).evaluate(o, nu_ref, PI_W)
            keys["cond/access-mid-opt"] = (100 * mo["ex"], 1)
            keys["cond/price-mid-opt"] = (100 * mo["price"], 1)
            keys["cond/holdup-mid-opt"] = (100 * mo["holdup"], 1)
            # sensitivity of the MVPF of upfront collection (global) at mid
            for tag, change in [("xi50", dict(xi=0.5)), ("xi90", dict(xi=0.9)),
                                ("g0", dict(gamma=0.0)), ("g50", dict(gamma=0.5)),
                                ("b75", dict(beta=0.75)), ("b85", dict(beta=0.85)),
                                ("opt", dict(account="opt")), ("upper", dict(account="upper"))]:
                m = MM(**{**BASE, **change})
                q = m.evaluate(o, nu_ref, PI_W)
                keys[f"cond/mvpf-mid-{tag}"] = ((q["stu"] + q["emp"]) / (q["rev"] - q["fe"]), 2)
            # B4-B5: entry wage and continuation sensitivity; split exclusion into price and liquidity
            order = np.argsort(y)
            med = float(y[order][np.searchsorted(np.cumsum(wt[order]), 0.5)])
            scale = WAGE_ALT / med
            defl = K["pol/fee-init-real"] / K["pol/fee-init-nom"]
            keys["cond/x-w75-scale"] = (scale, 3)
            keys["cond/x-lca-p50"] = (med, 2)
            variants = {"base": (y, 0.0, "cont"), "opt": (y, 0.0, "opt"), "upper": (y, 0.0, "upper"),
                        "w75": (y * scale, 0.0, "cont")}
            variants.update({tag: (y, c * defl, "cont") for tag, c in H1B_CHARGES.items()})
            variants["nosel"] = (y, 0.0, "cont")   # every request cap-exempt: no weighted lottery
            for tag, (yy, ch, acc) in variants.items():
                sv = np.ones_like(y) if tag == "nosel" else sel
                m = Model(K, yy, wt, rx, sel=sv, **{**BASE, "account": acc}, h1b_charge=ch)
                q = m.evaluate(o, nu_ref, PI_W)
                nr = q["rev"] - q["fe"]
                keys[f"cond/x-{tag}-access"] = (100 * q["ex"], 1)
                keys[f"cond/x-{tag}-price"] = (100 * q["price"], 1)
                # liquidity exclusion: neither price nor hold-up (the hold-up band is viable)
                keys[f"cond/x-{tag}-liq"] = (100 * (q["ex"] - q["price"] - q["holdup"]), 1)
                keys[f"cond/x-{tag}-holdup"] = (100 * q["holdup"], 1)
                keys[f"cond/x-{tag}-netrev"] = (nr, 1)
                keys[f"cond/x-{tag}-mvpf"] = ((q["stu"] + q["emp"]) / nr, 2)
                keys[f"cond/x-{tag}-mvpfus"] = (q["emp"] / nr, 2)
            # floor at the lower wage: same grid as the headline, values scale with the draws
            ylo = y * scale
            fl = []
            for b in (0.75, 0.80, 0.85):
                for g in (0.0, 0.25, 0.5):
                    for acc in ACCOUNTS:
                        m = MM(ylo, **{**FLOOR, "beta": b, "gamma": g, "account": acc})
                        fl.append(100 * b08 * m.evaluate(1.0, 0.0, PI_W)["stu"] / dV_of(ylo, acc, g))
            keys["cond/x-w75-floor"] = (min(fl), 2)

    # MVPF and access over the external bracket of the offer share (Table tab:bench)
    for tag, o in (("lo", K["bench/o-lo"] / 100.0), ("hi", K["bench/o-hi"] / 100.0)):
        q = base.evaluate(o, nu_ref, PI_W)
        nr = q["rev"] - q["fe"]
        keys[f"cond/band-{tag}-access"] = (100 * q["ex"], 1)
        keys[f"cond/band-{tag}-mvpf"] = ((q["stu"] + q["emp"]) / nr, 2)
        keys[f"cond/band-{tag}-mvpfus"] = (q["emp"] / nr, 2)
        keys[f"cond/band-{tag}-floor"] = (floor_pct(o, nu_ref, PI_W), 1)

    mu = K["uscis/historical-p50"]
    for s, sg in SIGMA.items():
        keys[f"cond/risk-{s}"] = (100 * norm_sf((DEADLINE - mu) / sg), 1)

    # frontier grid
    grid = []
    for pw in PI_GRID:
        for o in GRID:
            for nu in GRID:
                r = base.evaluate(o, nu, pw)
                grid.append(dict(offer_share=o, selffin_share=nu, pi_w=pw,
                                 access_loss_pct=100 * r["ex"],
                                 demand_floor_pct=floor_pct(o, nu, pw)))
    pd.DataFrame(grid).to_csv(OUT / "frontier_grid.csv", index=False)
    pd.DataFrame(rows).to_csv(OUT / "task11_scenarios.csv", index=False)
    meta = dict(wage_cap_k=float(cap), ybar_k=ybar, rx=rx, dh=dh, chif=chif, dV=dV,
                headline_floor_pct=head, nu_ref=nu_ref, disc=DISC,
                h1b_approve=K["uscis/h1b-approve"], sel_mean=float(np.sum(wt * sel)))
    (OUT / "task11_meta.json").write_text(json.dumps(meta, indent=2))

    for k, (v, dgt) in keys.items():
        print(f"\\setvp{{{k}}}{{{v:.6f}}}{{{dgt}}}")
    print(json.dumps(meta, indent=2), flush=True)

    if args.write:
        text = NUMBERS.read_text()
        macro = "setv" if args.final else "setvp"
        for k, (v, dgt) in keys.items():
            entry = rf"\{macro}{{{k}}}{{{v:.6f}}}{{{dgt}}}"
            pat = rf"^\\setvp?\{{{re.escape(k)}\}}\{{[^}}]*\}}\{{\d+\}}"
            text, n = re.subn(pat, lambda _: entry, text, flags=re.M)
            if not n:
                text += "\n" + entry + "\n"
        NUMBERS.write_text(text)


if __name__ == "__main__":
    main()
