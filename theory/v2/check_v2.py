#!/usr/bin/env python3
"""Numerical checks of the closed forms in sections/model_v2.tex.

  python check_v2.py      -> prints PASS/FAIL per claim, exits 1 on failure

Checks: Lemma 1 (advance share), Prop 1 (participation sets),
Prop 2 (waiting rule), Prop 3 (rationed incidence; logit pricing: pass-through,
envelope, absorption rule; the margin test of part (d)), Prop 4 (phi*),
Prop 5(d) sign of d Sbar / d sigma, deadline risk, and Prop 7 (floor on the
demand response: loss bound, concavity of the log-logit, rationing).
"""
import math

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import norm

res = []


def add(name, ok, detail=""):
    res.append((name, bool(ok), detail))


# ---- timing block (normal) -------------------------------------------------
def Sbar(mu, sig, d=2.0, D=5.0, H=36.0, z=9.4, Gam=0.0, K=9.0, p=0.97):
    kd, kD = (d - mu) / sig, (D - mu) / sig
    Pi = norm.cdf(kD)
    Lam = sig * (norm.pdf(kd) - norm.pdf(kD) - kd * (norm.cdf(kD) - norm.cdf(kd)))
    return z * p * (Pi * (H - d) - Lam) + p * Pi * (Gam - K)


# Lemma 1
beta, varrho, chi = 0.8, 0.1, 0.97
theta = (1 - varrho) * (1 - beta) / chi
add("Lemma 1: theta ~ 0.18 at beta=.8, varrho=.1", abs(theta - 0.1856) < 1e-3, f"theta={theta:.4f}")
add("Hold-up band width (1-b)/b in [0.18,0.33]",
    abs((1 - .85) / .85 - 0.176) < 0.01 and abs((1 - .75) / .75 - 0.333) < 0.01)

# Prop 1(b) at varrho=kappa=0: cash condition with full employer pledge equals Sbar >= chi f
th0 = (1 - beta) / chi
ok = True
for S in np.linspace(10, 200, 50):
    for f in np.linspace(5, 150, 50):
        lhs = min(1e9, beta * S / chi) + th0 * S >= f   # unconstrained cash
        ok &= (lhs == (S >= chi * f - 1e-9))
add("Prop 1(b): with ample cash, offer-holders participate iff Sbar >= chi f", ok)

# Prop 2: waiting rule
mu = 2.1
S0 = Sbar(mu, 1.5)
ok_a, ok_b = True, True
for w in (0.5, 1, 2, 3, 5):
    for lam in (0.25, 0.5, 1.0):
        Sw, Sw0 = Sbar(mu + lam * w, 1.5), Sbar(mu + lam * w + 0.5, 1.5)
        for pi in (0.2, 0.5, 0.8):
            # (a) no fee: filing now weakly dominates
            ok_a &= beta * S0 >= pi * beta * Sw + (1 - pi) * beta * Sw0 - 1e-9
            for F in (10, 30, 65):
                VN = beta * S0 - chi * F
                VW = pi * beta * (Sw - chi * F) + (1 - pi) * (beta * Sw0 - chi * F)
                Cw = S0 - pi * Sw - (1 - pi) * Sw0
                ok_b &= math.isclose(VW - VN, pi * (1 - beta) * chi * F - beta * Cw, rel_tol=1e-9, abs_tol=1e-9)
add("Prop 2(a): no fee -> file immediately", ok_a)
add("Prop 2(b): V_W - V_N = pi(1-b)chi f - b C_w", ok_b)

# Prop 3: logit monopoly
M, s, ce = 1.0, 20.0, 0.0


def profit(T, v, c, k):
    x = (v - T - ce) / s
    return (T - c - k) * M / (1 + math.exp(-x))


def opt(v, c, k):
    r = minimize_scalar(lambda T: -profit(T, v, c, k), bounds=(c + k, c + k + 2000), method="bounded",
                        options={"xatol": 1e-10})
    T = r.x
    L = 1 / (1 + math.exp(-(v - T - ce) / s))
    return T, -r.fun, L


v, c = 100.0, 30.0
T0, P0, L0 = opt(v, c, 0.0)
h = 1e-3
T1, P1, _ = opt(v + h, c, 0.0)
T2, P2, _ = opt(v, c, h)
add("Prop 3(b): markup = s/(1-Lambda)", abs((T0 - c) - s / (1 - L0)) < 1e-4, f"Lambda={L0:.3f}")
add("Prop 3(b): dPi/dv = A = M Lambda", abs((P1 - P0) / h - M * L0) < 1e-3, f"{(P1-P0)/h:.4f} vs {M*L0:.4f}")
add("Prop 3(b): dT/dv = Lambda", abs((T1 - T0) / h - L0) < 1e-3, f"{(T1-T0)/h:.4f}")
add("Prop 3(b): dT/dk = 1 - Lambda", abs((T2 - T0) / h - (1 - L0)) < 1e-3, f"{(T2-T0)/h:.4f}")
_, PA, _ = opt(v, c, 0.0 + 8.0)          # absorb: cost 8 per enrollee
_, PB, _ = opt(v - 10.0, c, 0.0)         # pass on: value loss 10
_, PC, _ = opt(v - 6.0, c, 0.0)          # pass on: value loss 6
add("Prop 3(c): absorb iff Delta_v > chi F r (exact)", PA > PB and PA < PC,
    f"absorb {PA:.3f}; pass(10) {PB:.3f}; pass(6) {PC:.3f}")
_, Pk, _ = opt(v, c + 5, 3)
_, Pv, _ = opt(v - 3, c + 5, 0)
add("Prop 3(b): profit depends on v - c - k only", abs(Pk - Pv) < 1e-6)

# Prop 3(d): with re-optimized tuition, d ln A / dv = (1 - Lambda) / m
T3, _, L3 = opt(v + h, c, 0.0)
lnA0 = math.log(M * L0)
lnA1 = math.log(M / (1 + math.exp(-((v + h) - T3 - ce) / s)))
m0 = T0 - c
add("Prop 3(d): d ln N/dv = (1-Lambda)/m under unrationed pricing",
    abs((lnA1 - lnA0) / h - (1 - L0) / m0) < 1e-4, f"{(lnA1-lnA0)/h:.5f} vs {(1-L0)/m0:.5f}")

# Prop 3(a): a rationed program keeps enrollment while the demand shift is within its queue
rng = np.random.default_rng(7)
ok = True
for _ in range(2000):
    Nbar = rng.uniform(50, 150)
    g = rng.uniform(0.0, 1.0)
    A = Nbar * math.exp(g)
    d = rng.uniform(0.0, 2.0)
    N1 = min(A * math.exp(-d), Nbar)
    expect = 0.0 if d <= g else d - g
    ok &= abs((math.log(Nbar) - math.log(N1)) - expect) < 1e-9
add("Prop 3(a): rationed enrollment falls by (shift - queue)^+", ok)

# Prop 7(a): every filing state loses at least beta*min(S, chi f)
ok = True
for _ in range(20000):
    b = rng.uniform(0.6, 0.95)
    S = rng.uniform(5, 400)
    cf = rng.uniform(5, 150)
    Sw = S * rng.uniform(0.5, 1.0)
    Sw0 = Sw * rng.uniform(0.5, 1.0)
    pi = rng.uniform(0, 1)
    floor = b * min(S, cf)
    base = b * S
    losses = [base - b * max(S - cf, 0.0),                     # offer holder, financed
              base,                                            # excluded
              base - (b * S - cf) if b * S >= cf else base,    # files alone now (or excluded)
              base - (pi * b * max(Sw - cf, 0.0) + (1 - pi) * max(b * Sw0 - cf, 0.0))]  # waits
    ok &= min(losses) >= floor - 1e-9
add("Prop 7(a): loss >= beta*min(S, chi f) in every state", ok)

# Prop 7(b): concavity of log-logit gives -dlnA_fee >= (b/a) dlnA_08 at a common index
def lnL(x):
    return -math.log1p(math.exp(-x))


ok = True
for _ in range(20000):
    x = rng.uniform(-6, 6)
    a = rng.uniform(0.001, 3.0)
    bb = rng.uniform(0.001, 3.0)
    lhs = lnL(x) - lnL(x - bb)
    rhs = (bb / a) * (lnL(x + a) - lnL(x))
    ok &= lhs >= rhs - 1e-12
add("Prop 7(b): log-logit concavity bound", ok)

# Prop 7(c): rationing never amplifies an increase in demand
ok = all(math.log(min(A * math.exp(dd), 100.0)) - math.log(min(A, 100.0)) <= dd + 1e-12
         for A in (60.0, 95.0, 100.0, 130.0) for dd in (0.01, 0.1, 0.5))
add("Prop 7(c): Delta ln N <= Delta ln A when seats are rationed", ok)

# Prop 4(c): phi* rearrangement
for L in (5.0, 40.0):
    for cnb in (25.0, 250.0):
        for dnb in (0.05, 0.3):
            ps = L / (L + cnb * dnb)
            lhs = ps * cnb * dnb
            rhs = (1 - ps) * L
            add(f"Prop 4(c): phi* indifference (L={L},c={cnb},D={dnb})", abs(lhs - rhs) < 1e-9, f"phi*={ps:.3f}")

# Prop 5(d): sign of dSbar/dsigma
hh = 1e-4
neg = all((Sbar(m, sg + hh) - Sbar(m, sg - hh)) < 0 for m in (1.0, 2.0, 3.0, 3.5) for sg in (0.5, 1, 1.5, 2.5))
pos = all((Sbar(m, sg + hh, d=1, D=2.5) - Sbar(m, sg - hh, d=1, D=2.5)) > 0 for m in (3.0, 5.0) for sg in (0.5, 1.5, 2.5))
add("Prop 5(d): dS/dsigma < 0 when mu <= (d+D)/2", neg)
add("Prop 5(d): dS/dsigma > 0 when mu > D", pos)

# Deadline risk conditional on issuance is 1 - Pi. Increasing dispersion
# can either raise or reduce it, depending on which side of the mean D falls.
for deadline in [2.0, 3.0, 4.0]:
    mean, sigma = 3.0, 1.5
    def missed(sd):
        return norm.sf((deadline - mean) / sd)
    k = (deadline - mean) / sigma
    numeric = (missed(sigma + hh) - missed(sigma - hh)) / (2 * hh)
    analytic = k * norm.pdf(k) / sigma
    add(f"Deadline-risk derivative at D={deadline:g}", abs(numeric - analytic) < 1e-8)

fails = 0
for n, ok, d in res:
    fails += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {n}" + (f": {d}" if d else ""))
print(f"\n{len(res) - fails}/{len(res)} passed")
raise SystemExit(1 if fails else 0)
