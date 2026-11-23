#!/usr/bin/env python3
"""Generate theory/calibration_table.tex from theory/calibration_map.yaml.

Run after editing the YAML so the paper's Table (tab:calib) and the
machine-readable map never diverge:  python theory/make_calibration_table.py
"""
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
y = yaml.safe_load((HERE / "calibration_map.yaml").read_text())


def tex(s) -> str:
    s = str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("~", r"\~{}"), ("^", r"\^{}")):
        s = s.replace(a, b)
    return s


def fmt(v):
    if isinstance(v, float):
        return f"{v:g}"
    return tex(v)


ROWS = [
    # (block, key, symbol)
    ("policy", "F1", r"$F$"), ("policy", "F2", r"$F_2$"), ("policy", "rho", r"$\rho$"),
    ("process", "p", r"$p$"), ("process", "mu_tau", r"$\mu_\tau$"), ("process", "sigma_tau", r"$\sigma_\tau$"),
    ("process", "d", r"$d$"), ("process", "D_minus_d", r"$D-d$"),
    ("surplus", "w", r"$w$"), ("surplus", "w0_over_w", r"$w^0/w$"), ("surplus", "beta", r"$\beta$"),
    ("surplus", "K_months_of_wage", r"$K/w$"),
    ("financing", "o", r"$o$"), ("financing", "varrho", r"$\varrho$"), ("financing", "kappa", r"$\kappa$"),
    ("financing", "corr_q_L", r"$\mathrm{corr}(q,\ln L)$"), ("financing", "savings_rate_opt", r"$s$"),
    ("preferences", "RRA", r"RRA"),
    ("welfare", "zeta_share_of_wages", r"$\zeta/w$"), ("welfare", "payroll_capacity_share", r"$\bar f/z$"),
]

lines = [
    r"\begin{table}[htbp]\centering\footnotesize\setlength{\tabcolsep}{3pt}",
    r"\caption{Parameters, sources, and sensitivity regimes}\label{tab:calib}",
    r"\begin{tabular}{@{}llrrrl@{}}",
    r"\toprule",
    r"Parameter & Role & Low friction & Baseline & High friction & Status\\",
    r"\midrule",
]
for block, key, sym in ROWS:
    node = y[block][key]
    if "value" in node:
        lo = base = hi = node["value"]
    else:
        lo, base, hi = node.get("low_friction", "--"), node.get("baseline", "--"), node.get("high_friction", "--")
    lines.append(f"{sym} & {tex(node.get('role', 'policy'))} & {fmt(lo)} & {fmt(base)} & {fmt(hi)} & "
                 f"{tex(node.get('status', 'ok'))}\\\\")
liq = y["financing"]["liquidity"]["median"]
lines.append(rf"median $\ell$ & bounded & {fmt(liq['low_friction'])} & {fmt(liq['baseline'])} & "
             rf"{fmt(liq['high_friction'])} & ok\\")
lam = y["surplus"]["h1b"]["lambda_level1"]
lines.append(rf"$\lambda$ (level I) & public & {fmt(lam['low_friction'])} & {fmt(lam['baseline'])} & "
             rf"{fmt(lam['high_friction'])} & {tex(lam['status'])}\\")
lines += [r"\midrule", r"\multicolumn{6}{@{}l}{\emph{Targets and checks (file in \texttt{research\_audit\_2026-10-27/tables/})}}\\"]
for mid, m in y["moments"].items():
    if "estimate" in m:
        val = f"{m['estimate']:g}" + (f" ({m['se']:g})" if "se" in m else "")
    else:
        val = "see map"
    src = Path(m.get("file", m.get("source", ""))).name
    lines.append(rf"\multicolumn{{2}}{{@{{}}l}}{{{tex(mid)}}} & \multicolumn{{2}}{{r}}{{{tex(val)}}} & "
                 rf"\multicolumn{{2}}{{l}}{{\texttt{{{tex(src)}}}: {tex(m['use'])}}}\\")
lines += [
    r"\bottomrule",
    r"\end{tabular}",
    r"\begin{minipage}{0.95\textwidth}\footnotesize\vspace{0.5em}",
    r"\emph{Notes:} Money in thousands of 2024 dollars; time in months. ``Role'' as defined in",
    r"\texttt{calibration\_map.yaml}. TO\_FILL entries are read by the empirical team from the named public",
    r"source; VERIFY entries come from secondary readings of official sources. Moments marked",
    r"\emph{excluded} are listed to document that aggregate and subgroup estimates are not mixed.",
    r"\end{minipage}",
    r"\end{table}",
]
(HERE / "calibration_table.tex").write_text("\n".join(lines) + "\n")
print("wrote", HERE / "calibration_table.tex")
