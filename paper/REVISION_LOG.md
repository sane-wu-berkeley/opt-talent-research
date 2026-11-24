# Revision log: technical precision and internal validity (November 24, 2026)

Scope: a mathematically defensible working paper for SSRN and PhD applications. The research
architecture is unchanged; no general-equilibrium or optimal-mechanism extension was attempted.

## 1. Mathematical change log

| Result | Status before | Change |
|---|---|---|
| Lemma 1 | Valid under its assumptions | Unchanged. Reneging probability now written η (was ϱ, easily confused with the refund share ρ). |
| Prop. 1(b) | False as stated when η > 0 and κ > 0 | Added the joint-willingness condition [β + (1−η)(1−β)]S̄ ≥ χf. Enforceable repayment relaxes the cash constraint but is a transfer and cannot make a match worth financing. The proof now derives both conditions from the contract (g, e, R). |
| Prop. 1(e) | False as stated for graduates without an offer | Equivalence of pre- and post-offer collection now holds only for offer holders, with η = 0, the advance, repayment and wage bargained before the fee is sunk, and ℓ + θS̄ ≥ f. With η > 0 it fails on an interval of S̄. Without an offer there is no counterparty, so enforceable repayment cannot restore equivalence. |
| Prop. 1 preamble | Missing assumptions | Risk neutrality, no discounting between recommendation and work, and S̄ pricing post-filing search are now stated. |
| Prop. 2(b), (c) | Missing condition | The arriving match must satisfy both conditions of Prop. 1(b) at S̄^w. |
| Prop. 2(d) | False as stated | Waiting lowers exclusion by π_w times the mass whose delayed match clears the financing and participation constraints, not by π_w times all cash-short graduates. Among self-financers, waiting can raise exclusion, so exclusion need not fall in π_w; the numerical verifier documents a rise of up to 0.22 points. |
| Prop. 3 | Mixed exact and local statements | (c) now says it compares full absorption with full pass-through only. (d) is labelled first order. (e) states the second-order condition. The curvature cancellation is first order only and requires the same curvature factor in 2008 and under the fee. |
| Prop. 4 / eq. (7) | Valid | Unchanged, as instructed. The calibration violates its payroll-capacity premise for 12-month graduates, so the deferred design is now described as a frictionless benchmark. |
| Prop. 4(c) | Valid at equal charges only | The text now says the threshold applies at equal charges per filing; at equal net revenue the direction of the change is ambiguous. |
| Prop. 5 (timing) | Valid | Unchanged. |
| Prop. 6 (queues) | Valid only with enrollment weights | G_k is now enrollment-weighted and the proof uses E e^h. With equal weights the claim can fail. |
| Prop. 7 | Valid under unstated assumptions; level not established | Restated as a bound with assumptions (i)–(iv): students bear the fee; a single index with fixed tuition or constant-cost logit pricing; the same take-up and Λ_fee ≤ Λ_08; and ΔV̄ bounding each student's gain. The bound is now shown to be exact under constant-cost pricing, because ln A* is concave. Convex costs, heterogeneity and diversion are described as first-order or identification caveats. |

## 2. Econometric change log

* **Alternative estimands.** `scripts/historical_inputs/entry_estimands.py` re-estimates the
  historical response with asinh counts, log counts on positive-count fields, and stacked
  Poisson (PPML), for the 2008 cohort alone and pooled over 2008–12. New Table 9 shows each
  estimand and the bound it implies.
* **asinh is not a conservative log change.** The text no longer treats the asinh
  difference-in-differences as a conservative version of the log change.
* **Joint test of the coding correction.** `research_audit_2026-10-27/scripts/joint_test_coding.py`
  uses a paired field bootstrap (999 draws) on the same fields for both codings.
  * Domestic change: −0.093 (SE 0.029, p = 0.004).
  * Merge-only fix: −0.082 (SE 0.026).
  * Nonresident change: +0.032 (SE 0.040), not significant.
* **Rambachan–Roth sensitivity.** `scripts/frictions/rr_sensitivity.py` covers the institution
  share and the field-level 2008-cohort counts, using the joint covariance of the event-study
  coefficients.
  * Two restrictions: relative magnitudes, and smoothness built on a GLS linear pre-trend.
  * Both identified sets have closed forms; confidence sets come from 20,000 draws from the
    joint normal distribution.
  * This is a parametric approximation. The HonestDiD package was not installed, because the
    install was blocked by a permission check. New Appendix B.9 and Table 22 report the results.
* **Cap-exempt continuation.** SEVIS records cannot separate cap-exempt employers, and the local
  SEVIS database could not be opened with the installed DuckDB. A bounding row treating every
  request as cap-exempt was added to Table 14.

## 3. Headline results before and after

| Quantity | Before (df58ab1) | After |
|---|---|---|
| Demand result | "Lowers demand by at least 1.93%" (unconditional) | Fee's log-demand effect ≥ 0.152 × the 2008 log-entry effect (model-conditional ratio). |
| 1.93% figure | Headline lower bound, 95% CI 0.29–3.58 | Model-conditional calibration at the asinh estimate; same CI. |
| Bound, log counts (positive fields, pooled) | not reported | 2.28% (estimate 0.150, SE 0.049) |
| Bound, PPML (all fields, pooled) | not reported | 1.33% (estimate 0.087, SE 0.065; CI includes 0) |
| Bound, 2008 cohort only | not reported | asinh 0.112 (CI includes 0) → 1.71%; PPML 0.097 → 1.47% (CI includes 0) |
| Field 2008 cohort, RR linear-trend 95% set | not reported | asinh [−0.140, 0.364]; log [−0.015, 0.442] |
| Institution share 2008–14 | "flat pre-trends" | Pre-test p = 0.33; RR relative-magnitude breakdown M̄ = 0.10; linear-trend set [−0.195, 0.613] |
| Domestic coefficient correction | 0.144 → 0.051, "interval excludes the original" | Same point estimates; joint test −0.093 (SE 0.029, p = 0.004) |
| Access loss, mid scenario | 24.6% | 24.6% (unchanged) |
| Offer-share range | "bracket the evidence supports" | Illustrative scenario bracket, not a statistical bound (12.3–34.4% access; MVPF 1.55–3.35) |
| MVPF, mid scenario (global / U.S.) | 2.36 / 0.30 | 2.36 / 0.30, labelled a discrete total-cost-to-revenue ratio |
| Deferred design MVPF | 1.00 / 0.20 | 1.00 / 0.20, as a frictionless benchmark; 12-month withholding covers the charge for 0% of graduates |
| OPT-window MVPF | 1.88, "conservative lower-valuation bound" | 1.88, a conditional valuation sensitivity |
| Every request cap-exempt (MVPF) | not reported | 2.46 |
| Receipts below static score, mid | 30% | 24.6% with unexhausted queues; 30% if the demand fall reaches enrollment (illustrative) |
| GAO 38.4% employer-name gap | "bounds the share from above" | Reference point only, bounding the share in neither direction; $115k threshold labelled illustrative |

## 4. Unresolved assumptions and limitations

1. **Historical response not robustly identified.** No credible specification establishes a strictly
   positive response once zeros are kept (PPML) or modest departures from parallel trends are
   allowed. The level of the demand bound is therefore not identified.
2. **Common index across periods.** Prop. 7 needs Λ_fee ≤ Λ_08 and the same take-up; neither is
   testable with public data.
3. **Upper value of the extension.** ΔV̄ is assumed to bound the responsiveness-weighted mean gain.
   Pre-tax valuation and the upper continuation value provide slack, but its size is not verified.
4. **Diversion versus entry.** The DiD comparisons may include diversion from comparison fields,
   which would overstate the response.
5. **Offer holders and arriving offers are treated as financed** whenever the match covers the
   expected fee. This is inconsistent with Lemma 1 when κ is small, so exclusion is understated.
6. **Deferred collection** is not implementable at the computed charge for 12-month graduates
   without collection into H-1B employment.
7. **The MVPFs are discrete average ratios.** Marginal policy derivatives are not computed.
8. **Continuation.** Cap-subject and cap-exempt requests cannot be separated, and SEVIS request
   rates reflect FY2008–14 selection probabilities.
9. **LCA wages come from employers that chose to sponsor**, a selected group.
10. **Offer share, self-financing share and arrival probability** are not identified; their ranges
    are scenarios.
11. **The Rambachan–Roth sets are a parametric approximation**, not the HonestDiD conditional or FLCI
    procedures. The smoothness restriction does not constrain the pre-period.
12. **Deferred to after application deadlines:** the constrained optimal collection mechanism and
    equilibrium extensions.

## 5. Verification

| Check | Result |
|---|---|
| `theory/v2/check_v2.py` | 45/45 passed |
| `scripts/task11/verify_task11.py` | 144/144 passed (adds checks for the floor ratio and the cap-exempt bound) |
| `scripts/historical_inputs/verify.py` | All passed. A Python 3.10 fallback for `hashlib.file_digest` was added. |
| `research_audit_2026-10-27/scripts/verify_merge_bug.py` | Reproduces the saved cohorts on 100% of 1,728 codes |
| `entry_estimands.py` | Asserts the headline 0.1269 |
| `joint_test_coding.py` | Point estimates match `reestimate_pooled.py` |
| `paper/check_v2_numbers.py` | 0 provisional keys, 0 undefined keys |
| `latexmk` | 52 pages, 0 warnings, 0 overfull or underfull boxes, 0 BibTeX warnings |
