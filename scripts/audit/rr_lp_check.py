#!/usr/bin/env python3
"""Independent check of the closed-form identified sets in scripts/frictions/rr_sensitivity.py.

The sensitivity script computes the relative-magnitudes (RM) and smoothness (SD) identified sets
for the 2008-14 average effect in closed form. This script recomputes the same sets by linear
programming over the post-period bias (scipy.optimize.linprog), using the same event-study
coefficients, and compares them on a grid of restriction parameters. It also refits the GLS
pre-trend slope by whitened least squares. It does not test the confidence sets, which are a
parametric approximation and not HonestDiD inference.

Run from the repository root:  python scripts/audit/rr_lp_check.py
"""
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
src = (ROOT / "scripts/frictions/rr_sensitivity.py").read_text()
ns = {"__file__": str(ROOT / "scripts/frictions/rr_sensitivity.py")}
exec(src.split("rng = np.random.default_rng")[0], ns)      # data loaders and closed-form bounds only
inst, field, bounds, XPRE = ns["inst"], ns["field"], ns["bounds"], ns["XPRE"]
P = 7
fails = []


def lp_rm(b, Mbar):
    pre, post = b[:3], b[3:]
    full = np.append(pre, 0.0)
    c = Mbar * np.abs(np.diff(full)).max()
    A, u = [], []
    for k in range(P):                     # |d_k - d_{k-1}| <= c with d_{-1} = delta_2007 = 0
        row = np.zeros(P); row[k] = 1.0
        if k > 0:
            row[k - 1] = -1.0
        A += [row, -row]; u += [c, c]
    obj = np.full(P, 1.0 / P)
    lo = linprog(obj, A_ub=np.array(A), b_ub=np.array(u), bounds=[(None, None)] * P)
    hi = linprog(-obj, A_ub=np.array(A), b_ub=np.array(u), bounds=[(None, None)] * P)
    m = post.mean()
    return m - (-hi.fun), m - lo.fun          # theta = mean(b_post) - mean(delta_post)


def gls_slope(pre, Vpre):
    L = np.linalg.cholesky(np.linalg.inv(Vpre))
    y, x = L.T @ pre, L.T @ XPRE
    return float(np.linalg.lstsq(x[:, None], y, rcond=None)[0][0])


def lp_sd(b, M, Vpre):
    pre, post = b[:3], b[3:]
    s = gls_slope(pre, Vpre)
    j = np.arange(1, P + 1)
    A, u = [], []
    for k in range(P):                     # |r_k - 2 r_{k-1} + r_{k-2}| <= M, r_0 = r_{-1} = 0
        row = np.zeros(P); row[k] = 1.0
        if k >= 1:
            row[k - 1] = -2.0
        if k >= 2:
            row[k - 2] = 1.0
        A += [row, -row]; u += [M, M]
    obj = np.full(P, 1.0 / P)
    lo = linprog(obj, A_ub=np.array(A), b_ub=np.array(u), bounds=[(None, None)] * P)
    hi = linprog(-obj, A_ub=np.array(A), b_ub=np.array(u), bounds=[(None, None)] * P)
    base = post.mean() - s * j.mean()
    return base - (-hi.fun), base - lo.fun, s


series = {"institution share": inst(), "field asinh": field("asinh"), "field log": field("log")}
for name, (b, V) in series.items():
    for Mbar in (0.0, 0.1, 0.5, 1.0, 2.0):
        cf = bounds(b, Mbar=Mbar); lp = lp_rm(b, Mbar)
        ok = np.allclose(cf, lp, atol=1e-8)
        fails += [] if ok else [f"{name} RM {Mbar}"]
        print(f"[{'OK ' if ok else 'BAD'}] {name:18s} RM Mbar={Mbar:<4} closed [{cf[0]: .6f},{cf[1]: .6f}]  LP [{lp[0]: .6f},{lp[1]: .6f}]")
    for M in (0.0, 0.01, 0.05):
        cf = bounds(b, M=M, Vpre=V[:3, :3]); lo, hi, s = lp_sd(b, M, V[:3, :3])
        ok = np.allclose(cf, (lo, hi), atol=1e-8)
        fails += [] if ok else [f"{name} SD {M}"]
        print(f"[{'OK ' if ok else 'BAD'}] {name:18s} SD M={M:<5} closed [{cf[0]: .6f},{cf[1]: .6f}]  LP [{lo: .6f},{hi: .6f}]  GLS slope {s: .6f}")
print("\nALL AGREE" if not fails else "DISAGREEMENTS: " + ", ".join(fails))
raise SystemExit(1 if fails else 0)
