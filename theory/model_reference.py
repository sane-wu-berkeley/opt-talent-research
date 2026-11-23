#!/usr/bin/env python3
"""Reference implementation of the OPT timing model (theory/theory_section.tex).

Purpose
-------
1. Closed forms for expected surplus, months lost, and thresholds
   (eqs. Sbar, Lambda, V1/L1/V0/L0).
2. Exact CARA certainty equivalents by quadrature for each fee design.
3. A simulated applicant population for participation, composition,
   revenue, and welfare under designs U, D, E, Q and pooling P.
4. Numerical checks of every proposition's sign claims on the calibration
   grid (`python model_reference.py --check`).

Units: $ thousands (2024) and months.  Parameters come from
theory/calibration_map.yaml (regimes: low_friction, baseline, high_friction).
This file is a reference for the empirical team's simulation code, not the
production calibration: it fixes functional forms and conventions so the
production code can be tested against it.
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import yaml
from scipy.special import expit
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
REGIMES = ("low_friction", "baseline", "high_friction")


# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Params:
    # policy
    F1: float = 70.0
    F2: float = 30.0
    rho: float = 1.0
    H: float = 36.0
    H1: float = 12.0
    # process
    p: float = 0.96
    mu: float = 3.5
    sigma: float = 1.5
    d: float = 2.0
    D_minus_d: float = 3.0
    # surplus
    w: float = 9.0
    w0_ratio: float = 0.25
    beta: float = 0.5
    K_months: float = 1.0
    r_annual: float = 0.05
    lam1: float = 0.15
    G_years: float = 6.0
    # financing
    o: float = 0.4
    varrho: float = 0.10
    kappa: float = 0.0
    ell_median: float = 25.0
    ell_sdlog: float = 1.0
    corr_qL: float = 0.0
    b_W: float = 0.0
    b_M: float = 0.0
    savings: float = 0.2
    # preferences
    RRA: float = 2.0
    W_ref: float = 200.0
    # supply
    eps_M: float = 0.95
    eps_ratio: float = 0.658
    s_gap: float = 0.5
    # welfare
    zeta_share: float = 0.15
    fbar_share: float = 0.5
    m_u: float = 20.0

    @property
    def D(self) -> float:
        return self.d + self.D_minus_d

    @property
    def chi(self) -> float:
        """Expected non-refunded share of a cash fee: 1 - (1-p) rho."""
        return 1.0 - (1.0 - self.p) * self.rho

    @property
    def gamma(self) -> float:
        return self.RRA / self.W_ref

    @property
    def z(self) -> float:
        """Flow match surplus: worker gain (w - w0) = beta * z."""
        return (self.w - self.w0_ratio * self.w) / self.beta

    @property
    def K(self) -> float:
        return self.K_months * self.w


def load_params(path: Path = HERE / "calibration_map.yaml", regime: str = "baseline") -> Params:
    """Build Params for one regime from the YAML map."""
    y = yaml.safe_load(path.read_text())

    def g(block, key):
        node = y[block][key]
        if isinstance(node, dict) and regime in node:
            return float(node[regime])
        if isinstance(node, dict) and "baseline" in node:
            return float(node["baseline"])
        return float(node["value"])

    fin, sup = y["financing"], y["supply"]
    return Params(
        F1=g("policy", "F1"), F2=g("policy", "F2"), rho=g("policy", "rho"),
        p=g("process", "p"), mu=g("process", "mu_tau"), sigma=g("process", "sigma_tau"),
        d=g("process", "d"), D_minus_d=g("process", "D_minus_d"),
        w=g("surplus", "w"), w0_ratio=g("surplus", "w0_over_w"), beta=g("surplus", "beta"),
        K_months=g("surplus", "K_months_of_wage"),
        lam1=float(y["surplus"]["h1b"]["lambda_level1"].get(regime, y["surplus"]["h1b"]["lambda_level1"]["baseline"])),
        o=g("financing", "o"), varrho=g("financing", "varrho"), kappa=g("financing", "kappa"),
        ell_median=float(fin["liquidity"]["median"][regime]),
        ell_sdlog=float(fin["liquidity"]["sd_log"][regime]),
        corr_qL=g("financing", "corr_q_L"), savings=g("financing", "savings_rate_opt"),
        RRA=g("preferences", "RRA"), W_ref=float(y["preferences"]["W_ref"]["baseline"]),
        eps_M=float(sup["queue_gap"]["eps_M"][regime]),
        eps_ratio=float(sup["queue_gap"]["eps_W_over_eps_M_target"]),
        s_gap=float(sup["queue_gap"]["s_k"]),
        zeta_share=g("welfare", "zeta_share_of_wages"),
        fbar_share=g("welfare", "payroll_capacity_share"),
        m_u=float(sup["tuition_margin_m_u"]["baseline"]),
    )


# ---------------------------------------------------------------------------
# Surplus primitives (Section 2.3)
# ---------------------------------------------------------------------------
N_SEASONS = {12: 1, 29: 2, 36: 3}


def n_seasons(H: float) -> int:
    return N_SEASONS.get(int(round(H)), max(1, int(H // 12)))


def annuity(months: float, r_annual: float) -> float:
    rm = r_annual / 12.0
    return months if rm == 0 else (1.0 - (1.0 + rm) ** (-months)) / rm


def Gamma(P: Params, z=None, level=1, H=None) -> np.ndarray:
    """Continuation value: G * [1 - (1 - lambda(level))^n(H)]."""
    z = P.z if z is None else z
    H = P.H if H is None else H
    lam = 1.0 - (1.0 - P.lam1) ** np.asarray(level, dtype=float)  # weighted entries
    G = np.asarray(z) * annuity(12.0 * P.G_years, P.r_annual)
    return G * (1.0 - (1.0 - lam) ** n_seasons(H))


def Lambda_normal(P: Params) -> float:
    """E[(tau-d)^+ 1{tau<=D}] for normal tau (eq. Lambda, closed form)."""
    kd, kD = (P.d - P.mu) / P.sigma, (P.D - P.mu) / P.sigma
    return P.sigma * (norm.pdf(kd) - norm.pdf(kD) - kd * (norm.cdf(kD) - norm.cdf(kd)))


def Pi(P: Params) -> float:
    return float(norm.cdf((P.D - P.mu) / P.sigma))


def months_worked(P: Params) -> float:
    return P.p * (Pi(P) * (P.H - P.d) - Lambda_normal(P))


def S_bar(P: Params, z=None, Gam=None) -> np.ndarray:
    """Expected surplus at t=2 (eq. Sbar)."""
    z = P.z if z is None else z
    Gam = Gamma(P, z) if Gam is None else Gam
    return z * months_worked(P) + P.p * Pi(P) * (Gam - P.K)


# Quadrature over standardized tau ------------------------------------------------
_E = np.linspace(-9.0, 9.0, 36001)
_W = norm.pdf(_E) * (_E[1] - _E[0])


def S_of_tau(P: Params, tau, z=None, Gam=None, discount=False):
    """Realized surplus S(tau) on tau <= D (eq. S, or eq. S-general if discount)."""
    z = P.z if z is None else z
    Gam = Gamma(P, z) if Gam is None else Gam
    start = np.maximum(tau, P.d)
    if not discount:
        return z * (P.H - start) + Gam - P.K
    rm = P.r_annual / 12.0
    flows = z * (np.exp(-rm * start) - np.exp(-rm * P.H)) / rm
    return flows + np.exp(-rm * P.H) * Gam - P.K


def S_bar_numeric(P: Params, discount=False) -> float:
    tau = P.mu + P.sigma * _E
    S = S_of_tau(P, tau, discount=discount)
    return float(P.p * np.sum(np.where(tau <= P.D, S, 0.0) * _W))


def dS_dsigma_analytic(P: Params) -> float:
    """Eq. (dS-dsigma) with normal psi."""
    kd, kD = (P.d - P.mu) / P.sigma, (P.D - P.mu) / P.sigma
    S_D = float(S_of_tau(P, P.D))
    return -P.p * (S_D * norm.pdf(kD) * kD / P.sigma + P.z * (norm.pdf(kd) - norm.pdf(kD)))


# ---------------------------------------------------------------------------
# Certainty equivalents (exact CARA) for the student's share, by design
# ---------------------------------------------------------------------------
def _ce(values: np.ndarray, probs: np.ndarray, gamma: float) -> float:
    probs = probs / probs.sum()
    if gamma <= 0:
        return float(np.dot(values, probs))
    m = values.min()
    return float(m - math.log(np.dot(np.exp(-gamma * (values - m)), probs)) / gamma)


def student_payoff_states(P: Params, design: str, R: float, z=None, o=1):
    """Return (values, probs) of the student's net payoff under a design.

    design in {"none", "U", "D", "E", "Q"}; R is the expected revenue per
    participant (equal-revenue scoring).  For o=1, U uses the Nash share
    (beta) of the fee; for o=0, U is sunk and borne fully (hold-up).
    """
    z = P.z if z is None else z
    beta, p = P.beta, P.p
    tau = P.mu + P.sigma * _E
    ontime = tau <= P.D
    S = S_of_tau(P, tau, z=z)
    m = P.H - np.maximum(tau, P.d)
    w_on, w_late = _W * ontime, _W * (~ontime)
    share = beta if (design != "U" or o == 1) else 1.0

    if design == "none":
        vals_A, v_late, v_fail = beta * S, 0.0, 0.0
    elif design == "U":
        F = R / P.chi
        vals_A = beta * S - share * F
        v_late, v_fail = -share * F, -share * F * (1 - P.rho)
    elif design == "E":
        FE = R / (p * Pi(P))
        vals_A, v_late, v_fail = beta * (S - FE), 0.0, 0.0
    elif design == "D":
        f = R / months_worked(P)
        vals_A, v_late, v_fail = beta * (S - f * m), 0.0, 0.0
    elif design == "Q":
        r_tau = np.minimum(np.maximum(tau - P.d, 0) / (P.H - P.d), 1.0)
        Er = float(np.sum(r_tau * w_on) + np.sum(w_late))
        FQ = R / (P.chi - p * Er)
        vals_A = beta * S - share * FQ * (1 - r_tau)
        v_late, v_fail = 0.0, -share * FQ * (1 - P.rho)
    else:
        raise ValueError(design)
    vals = np.concatenate([np.atleast_1d(vals_A), [v_late, v_fail]])
    probs = np.concatenate([p * w_on, [p * w_late.sum(), 1 - p]])
    keep = probs > 0
    return vals[keep], probs[keep]


def CE(P: Params, design="none", R=0.0, z=None, o=1, gamma=None) -> float:
    vals, probs = student_payoff_states(P, design, R, z=z, o=o)
    return _ce(vals, probs, P.gamma if gamma is None else gamma)


def fee_cash(P: Params, design: str, R: float) -> float:
    """Cash due at t=2 (liquidity margin) for an expected revenue R."""
    if design == "U":
        return R / P.chi
    if design == "Q":
        tau = P.mu + P.sigma * _E
        r_tau = np.where(tau <= P.D, np.minimum(np.maximum(tau - P.d, 0) / (P.H - P.d), 1.0), 1.0)
        return R / (P.chi - P.p * float(np.sum(r_tau * _W)))
    return 0.0  # D, E collect from the producing match


# ---------------------------------------------------------------------------
# Population and participation (Lemma 2, Prop. 2)
# ---------------------------------------------------------------------------
@dataclass
class Population:
    q: np.ndarray
    ell: np.ndarray
    o: np.ndarray
    level: np.ndarray
    z: np.ndarray
    Sbar: np.ndarray
    group: np.ndarray  # 1 = W (top capacity), 0 = M


def draw_population(P: Params, n=200_000, seed=0, w_spread=0.25, W_share=0.38, W_ell_shift=0.5) -> Population:
    """Gaussian copula for (q, ln ell); wages log-linear in q; levels = q quartiles.

    W_share: baseline share of applicants at top-capacity schools (M9, 0.383).
    W_ell_shift: log-liquidity premium of applicants at W (bounded; set 0 to switch off).
    """
    rng = np.random.default_rng(seed)
    q = rng.standard_normal(n)
    e = P.corr_qL * q + math.sqrt(1 - P.corr_qL ** 2) * rng.standard_normal(n)
    group = (rng.random(n) < W_share).astype(int)
    ell = P.ell_median * np.exp(P.ell_sdlog * e + W_ell_shift * group)
    o = (rng.random(n) < P.o).astype(int)
    level = 1 + np.searchsorted(np.quantile(q, [0.25, 0.5, 0.75]), q)
    w_i = P.w * np.exp(w_spread * q)
    z = (w_i - P.w0_ratio * P.w) / P.beta
    Sbar = S_bar(P, z=z, Gam=Gamma(P, z=z, level=level))
    return Population(q, ell, o, level, z, Sbar, group)


def theta(P: Params, Sbar) -> np.ndarray:
    return ((1 - P.varrho) * (1 - P.beta) * Sbar + P.kappa) / P.chi / np.maximum(Sbar, 1e-9)


def participates(P: Params, pop: Population, design: str, R: float, b=None):
    """Participation indicator under a design (risk-neutral rule, Lemma 2).

    Returns (participate, price_excluded, timing_excluded).
    """
    b = np.where(pop.group == 1, P.b_W, P.b_M) if b is None else b
    S = pop.Sbar
    if design in ("D", "E"):
        part = S >= R
        return part, ~part, np.zeros_like(part)
    if design == "P":  # university pays from B_u where b covers the fee
        Ft = np.maximum(fee_cash(P, "U", R) - b, 0.0)
        covered = Ft <= 0
        partU, _, _ = participates(P, pop, "U", R, b=b)
        part = np.where(covered, S >= 0, partU)
        return part, ~part & (S < R), ~part & (S >= R)
    F_cash = np.maximum(fee_cash(P, design, R) - b, 0.0)
    Fe = F_cash * P.chi if design == "U" else (F_cash / fee_cash(P, design, R) * R if fee_cash(P, design, R) > 0 else 0.0)
    th = theta(P, S)
    V1 = (P.beta + (1 - P.varrho) * (1 - P.beta)) * S >= Fe  # kappa cancels (App. A)
    L1 = np.minimum(pop.ell, P.beta * S / P.chi) + th * S >= F_cash
    V0 = P.beta * S >= Fe
    L0 = pop.ell >= F_cash
    part = np.where(pop.o == 1, V1 & L1, V0 & L0)
    price = S < Fe
    timing = ~part & ~price
    return part, price, timing


def welfare(P: Params, pop: Population, design: str, R: float, risk=False) -> dict:
    part, price, timing = participates(P, pop, design, R)
    S = pop.Sbar
    out = {
        "participation": float(part.mean()),
        "price_excluded": float(price.mean()),
        "timing_excluded": float(timing.mean()),
        "timing_loss_per_applicant": float((S * timing).mean()),
        "W_G_per_applicant": float((S * part).mean()),
        "mean_q_participants": float(pop.q[part].mean()),
        "mean_ell_participants": float(pop.ell[part].mean()),
        "revenue_per_applicant": float(R * part.mean()),
    }
    # U.S.-resident welfare (eq. WUS)
    iota = np.full_like(S, P.beta)
    if design in ("U", "Q"):
        iota = np.where(pop.o == 0, 1.0, P.beta)
    zeta = P.zeta_share * P.w * months_worked(P)
    out["W_US_per_applicant"] = float((((1 - P.beta) * S + zeta + iota * R) * part).mean())
    return out



# ---------------------------------------------------------------------------
# Enrollment margin (t=1): logit in the anticipated t=2 payoff E[Phi]
# ---------------------------------------------------------------------------
def expected_Phi(P: Params, pop: Population, design: str, R: float, F2_value=0.0) -> np.ndarray:
    """E_o[Phi_i] at t=1 (risk neutral), using Lemma 2 for each offer state.

    F2_value: expected subsequent-fee cost shared by Nash bargaining
    (paid from a verified match, Cor. 1), subtracted as beta * F2_value.
    """
    S = pop.Sbar
    if design in ("D", "E"):
        phi = np.where(S >= R, P.beta * (S - R), 0.0)
        return phi - P.beta * F2_value
    b = np.where(pop.group == 1, P.b_W, P.b_M)
    Fc = np.maximum(fee_cash(P, design, R) - b, 0.0)
    Fe = Fc * P.chi
    th = theta(P, S)
    ok1 = ((P.beta + (1 - P.varrho) * (1 - P.beta)) * S >= Fe) & (np.minimum(pop.ell, P.beta * S / P.chi) + th * S >= Fc)
    ok0 = (P.beta * S >= Fe) & (pop.ell >= Fc)
    phi1 = np.where(ok1, P.beta * (S - Fe), 0.0)
    phi0 = np.where(ok0, P.beta * S - Fe, 0.0)
    return P.o * phi1 + (1 - P.o) * phi0 - P.beta * F2_value


def enroll_share(Phi: np.ndarray, s_e: float, c_e: float) -> float:
    return float(np.mean(expit((Phi - c_e) / s_e)))


def calibrate_enrollment(P: Params, target=0.1667, e0=0.5, n=100_000, seed=11):
    """Choose (s_e, c_e): share e0 at H=12 with no fee, and
    ln N(H=29) - ln N(H=12) = target (moment M1, entry 12 -> 29)."""
    from scipy.optimize import brentq
    P12, P29 = replace(P, H=12), replace(P, H=29)
    Phi12 = expected_Phi(P12, draw_population(P12, n=n, seed=seed), "U", 0.0)
    Phi29 = expected_Phi(P29, draw_population(P29, n=n, seed=seed), "U", 0.0)

    def c_for(s_e):
        return brentq(lambda c: enroll_share(Phi12, s_e, c) - e0, Phi12.min() - 50 * s_e, Phi12.max() + 50 * s_e)

    def gap(log_s):
        s_e = math.exp(log_s)
        c = c_for(s_e)
        return math.log(enroll_share(Phi29, s_e, c) / e0) - target

    lo, hi = math.log(1e-2), math.log(1e5)
    if gap(lo) * gap(hi) > 0:
        raise RuntimeError("enrollment calibration: target not bracketed")
    s_e = math.exp(brentq(gap, lo, hi))
    return s_e, c_for(s_e)

# ---------------------------------------------------------------------------
# Institutional supply (Prop. 4): queue-gap model
# ---------------------------------------------------------------------------
def supply_response(eps_k: float, s_gap: float, delta: float, n=400_001) -> float:
    """Delta ln N_k for a log demand shift delta with gap g ~ N(m, s), eps = Phi(-m/s)."""
    m = -s_gap * norm.ppf(eps_k)
    g = m + s_gap * norm.ppf(np.linspace(0.5 / n, 1 - 0.5 / n, n))
    dlnN = np.where(g < 0, np.minimum(delta, -g), np.minimum(g + delta, 0.0))
    return float(dlnN.mean())


def share_change(P: Params, delta_W: float, delta_M: float, sW0=0.383) -> float:
    eW, eM = P.eps_ratio * P.eps_M, P.eps_M
    nW = sW0 * math.exp(supply_response(eW, P.s_gap, delta_W))
    nM = (1 - sW0) * math.exp(supply_response(eM, P.s_gap, delta_M))
    return nW / (nW + nM) - sW0


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def run_checks(regime="baseline") -> list[tuple[str, bool, str]]:
    P = load_params(regime=regime)
    res: list[tuple[str, bool, str]] = []

    def add(name, ok, detail):
        res.append((name, bool(ok), detail))

    # Closed form vs quadrature
    a, b = float(S_bar(P)), S_bar_numeric(P)
    add("Sbar closed form = quadrature", abs(a - b) < 1e-3 * abs(a), f"{a:.3f} vs {b:.3f}")

    # Lemma 1: theta < 1 at baseline
    th = float(theta(P, S_bar(P)))
    add("Lemma 1: theta < 1", th < 1, f"theta = {th:.3f}")

    # Prop 1: timing irrelevance under complete contracting
    Pc = replace(P, o=1.0, varrho=0.0, kappa=1e9, RRA=0.0)
    popc = draw_population(Pc, n=50_000, seed=1)
    popc.ell[:] = 1e9
    R = P.F1 * P.chi
    sets = [participates(Pc, popc, dsg, R)[0] for dsg in ("U", "D", "E")]
    add("Prop 1: participation invariant to timing/payer", all((s == sets[0]).all() for s in sets),
        f"shares {[round(float(s.mean()), 4) for s in sets]}")

    # Prop 2: timing exclusion and FOSD
    pop = draw_population(P, n=200_000, seed=2)
    part, price, timing = participates(P, pop, "U", R)
    add("Prop 2(a): timing exclusion > 0", timing.mean() > 0,
        f"E^T = {timing.mean():.3f}, E^P = {price.mean():.4f}, loss/applicant = {(pop.Sbar*timing).mean():.1f}")
    k = part.sum()
    thr = np.sort(pop.Sbar)[-k]
    partD = pop.Sbar >= thr  # equal-mass return reduction = upper set
    xs = np.quantile(pop.q, np.linspace(0.01, 0.99, 99))
    fosd_q = all((pop.q[partD] >= x).mean() >= (pop.q[part] >= x).mean() - 1e-3 for x in xs)
    add("Prop 2(b): q under fee FOSD-dominated", fosd_q,
        f"mean q fee {pop.q[part].mean():.3f} vs return-cut {pop.q[partD].mean():.3f}")
    xl = np.quantile(pop.ell, np.linspace(0.01, 0.99, 99))
    fosd_l = all((pop.ell[part] >= x).mean() >= (pop.ell[partD] >= x).mean() - 1e-3 for x in xl)
    add("Prop 2(c): ell under fee FOSD-dominates (corr=0)", fosd_l if P.corr_qL <= 0 else True,
        f"median ell fee {np.median(pop.ell[part]):.1f} vs {np.median(pop.ell[partD]):.1f}")

    # Prop 3 signs
    h = 1e-4
    dH = (float(S_bar(replace(P, H=37))) - float(S_bar(P)))
    add("Prop 3(a): dSbar/dH > 0", dH > 0, f"{dH:.2f} per month (incl. H-1B season step at 36->37: none)")
    dmu = (float(S_bar(replace(P, mu=P.mu + h))) - float(S_bar(P))) / h
    add("Prop 3(c): dSbar/dmu < 0", dmu < 0, f"{dmu:.3f}")
    grid_ok, worst = True, 0.0
    for mu in (1.0, 2.0, 2.5, 3.0, 3.5):
        for sg in (0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0):
            for Dd in (1.5, 3.0, 6.0):
                Q = replace(P, mu=mu, sigma=sg, D_minus_d=Dd)
                if Q.mu > (Q.d + Q.D) / 2:
                    continue
                num = (float(S_bar(replace(Q, sigma=sg + h))) - float(S_bar(replace(Q, sigma=sg - h)))) / (2 * h)
                ana = dS_dsigma_analytic(Q)
                grid_ok &= (num < 0) and abs(num - ana) < 1e-3 * max(1, abs(ana))
                worst = max(worst, num)
    add("Prop 3(d): dSbar/dsigma < 0 on grid with mu <= (d+D)/2; analytic = numeric", grid_ok,
        f"max derivative on grid {worst:.3f}")
    cond = P.mu <= (P.d + P.D) / 2
    pairs = ((0.75, 1.5), (1.5, 2.5))
    disc = [S_bar_numeric(replace(P, sigma=s2), discount=True) - S_bar_numeric(replace(P, sigma=s1), discount=True)
            for s1, s2 in pairs]
    ces = [CE(replace(P, sigma=s2)) - CE(replace(P, sigma=s1)) for s1, s2 in ((0.5, 1.0), (1.0, 1.5), (1.5, 2.5), (2.5, 3.0))]
    rp = [float(S_bar(P)) * P.beta - CE(replace(P, RRA=r)) for r in (1.0, 2.0, 4.0)]
    if cond:
        add("Prop 3(d): sign robust to r > 0 (exact discounting)", all(x < 0 for x in disc), f"dSbar = {[round(x, 2) for x in disc]}")
        add("Prop 3(d): CE falls in sigma (truncated case, numeric)", all(x < 0 for x in ces), f"dCE = {[round(x, 2) for x in ces]}")
    else:
        add("Prop 3(d) hypothesis fails (mu > (d+D)/2): dispersion raises Sbar (reported, not a failure)",
            True, f"mu = {P.mu}, (d+D)/2 = {(P.d + P.D) / 2}; dSbar(r>0) = {[round(x, 2) for x in disc]}, dCE = {[round(x, 2) for x in ces]}")
    add("Prop 3(d): RP rises in gamma", rp[0] < rp[1] < rp[2], f"RP(RRA=1,2,4) = {[round(x, 1) for x in rp]}")

    # Cor 2: extrapolation bias via the calibrated enrollment margin
    s_e, c_e = calibrate_enrollment(P)
    P29 = replace(P, H=29)
    dV = float(S_bar(P) - S_bar(P29))
    Fsharp = dV / P.chi
    pop29 = draw_population(P29, n=150_000, seed=3)
    pop36 = draw_population(P, n=150_000, seed=3)
    N29 = enroll_share(expected_Phi(P29, pop29, "U", 0.0), s_e, c_e)
    up = math.log(enroll_share(expected_Phi(P, pop36, "U", 0.0), s_e, c_e) / N29)
    down = -math.log(enroll_share(expected_Phi(P29, pop29, "U", Fsharp * P.chi), s_e, c_e) / N29)
    add("Cor 2: |dlnN(fee F#)| > dlnN(duration 29->36), equal value shift", down > up,
        f"dV = {dV:.1f}, F# = {Fsharp:.1f}; duration +{up:.4f} vs fee -{down:.4f} (s_e = {s_e:.1f})")

    # Illustrative rule counterfactual (reference parameters; NOT a paper result)
    R1 = P.F1 * P.chi
    N0 = enroll_share(expected_Phi(P, pop36, "U", 0.0), s_e, c_e)
    Nrule = enroll_share(expected_Phi(P, pop36, "U", R1, F2_value=P.F2 * P.chi), s_e, c_e)
    naive = s_e and -(1.0 / s_e) * (1 - N0) * (P.beta * (R1 + P.F2 * P.chi))  # semi-elasticity x value change
    add("Illustrative: rule dlnN vs duration-elasticity extrapolation", True,
        f"model {math.log(Nrule / N0):+.3f} vs extrapolated {naive:+.3f}")

    # Prop 4: reallocation (expansion common delta; fee deltas from the model by group)
    ds_exp = share_change(P, 0.44, 0.44)
    add("Prop 4(a): expansion lowers s_W", ds_exp < 0, f"Delta s_W = {ds_exp:+.4f} for common delta = 0.44")
    Phi0, Phi1 = expected_Phi(P, pop36, "U", 0.0), expected_Phi(P, pop36, "U", R1)
    pr0 = expit((Phi0 - c_e) / s_e)
    pr1 = expit((Phi1 - c_e) / s_e)
    dW = math.log(pr1[pop36.group == 1].mean() / pr0[pop36.group == 1].mean())
    dM = math.log(pr1[pop36.group == 0].mean() / pr0[pop36.group == 0].mean())
    ds_fee = share_change(P, dW, dM)
    add("Prop 4(b): fee raises s_W (model-derived delta_W >= delta_M)", (dM <= dW <= 0) and ds_fee > 0,
        f"delta_W = {dW:+.3f}, delta_M = {dM:+.3f}, Delta s_W = {ds_fee:+.4f}")
    rW = supply_response(P.eps_ratio * P.eps_M, P.s_gap, 0.01) / supply_response(P.eps_M, P.s_gap, 0.01)
    add("Prop 4(a): local ratio dlnN_W/dlnN_M = eps ratio", abs(rW - P.eps_ratio) < 0.03, f"{rW:.3f} vs 0.658")

    # Prop 5: rankings at equal revenue (static scoring)
    PR = replace(P, RRA=2.0)
    Rbar_D = P.fbar_share * P.z * months_worked(P)
    R5 = min(P.F1 * P.chi, Rbar_D)
    WU, WE, WD = (welfare(PR, pop, dsg, R5)["W_G_per_applicant"] for dsg in ("U", "E", "D"))
    add("Prop 5(a): W^G(D) >= W^G(E) >= W^G(U) (participation)", WD >= WE - 1e-9 and WE >= WU,
        f"U {WU:.1f}  E {WE:.1f}  D {WD:.1f}; R = {R5:.1f}, Rbar_D = {Rbar_D:.1f}")
    ceU, ceE, ceD = (CE(PR, dsg, R5) for dsg in ("U", "E", "D"))
    add("Prop 5(a): CE^D >= CE^E >= CE^U (o=1)", ceD >= ceE - 1e-6 and ceE >= ceU - 1e-6,
        f"{ceU:.2f}, {ceE:.2f}, {ceD:.2f}")
    P12 = replace(P, H=12)
    Rbar12 = P.fbar_share * P12.z * months_worked(P12)
    add("Prop 5(b): payroll capacity of 12-month OPT vs $70k (regime-dependent, informational)", True,
        f"Rbar_D(H=12) = {Rbar12:.1f} vs R = {P.F1 * P.chi:.1f} -> {'hybrid D+E needed' if Rbar12 < P.F1 * P.chi else 'D feasible'}")
    WQ = welfare(PR, pop, "Q", R5)
    add("Prop 5(c): Q needs more cash than U", fee_cash(P, "Q", R5) > fee_cash(P, "U", R5),
        f"F_Q = {fee_cash(P, 'Q', R5):.1f} vs F_U = {fee_cash(P, 'U', R5):.1f}; W^G(Q) = {WQ['W_G_per_applicant']:.1f}")
    usU, usD = (welfare(PR, pop, dsg, R5)["W_US_per_applicant"] for dsg in ("U", "D"))
    add("Prop 5(d): U.S.-resident comparison evaluated", True, f"W^US U {usU:.1f} vs D {usD:.1f}")

    # Validation: DHS static scoring and overidentification
    lo, hi = 88374 * 70 + 74088 * 30, 194554 * 70 + 95384 * 30
    add("Validation: DHS static range", abs(lo / 1e6 - 8.41) < 0.01 and abs(hi / 1e6 - 16.48) < 0.01,
        f"{lo/1e6:.2f}B, {hi/1e6:.2f}B")
    P12, P29 = replace(P, H=12), replace(P, H=29)
    ratio = float((S_bar(P) - S_bar(P29)) / (S_bar(P29) - S_bar(P12)))
    pred = ratio * 0.1667
    add("Overid: predicted 2016 effect within M5 95% CI", -0.0376 <= pred <= 0.1560,
        f"value ratio {ratio:.3f} -> predicted {pred:.3f}; M5 = 0.0592 [-0.038, 0.156]")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="run proposition checks on all regimes")
    ap.add_argument("--regime", default="baseline", choices=REGIMES)
    ap.add_argument("--json", type=Path, help="write check results as JSON")
    a = ap.parse_args()
    regimes = REGIMES if a.check else (a.regime,)
    allres, failed = {}, 0
    for reg in regimes:
        res = run_checks(reg)
        allres[reg] = [{"check": n, "pass": ok, "detail": d} for n, ok, d in res]
        print(f"\n=== regime: {reg} ===")
        for n, ok, d in res:
            failed += not ok
            print(f"[{'PASS' if ok else 'FAIL'}] {n}: {d}")
    if a.json:
        a.json.write_text(json.dumps(allres, indent=2))
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
