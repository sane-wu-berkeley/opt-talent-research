# Revision log: release-blocker resolution (November 25, 2026)

Scope: close the R4 release blockers. No new research. Details are in `FINAL_AUDIT.md`
(Addendum R5) and in `SOURCE_VERIFICATION.md` §§1, 7–9.

## R5.1 Primary-source verification (no input changed)

| Input | Official source | Value |
|---|---|---|
| OPT (C03B) approval share, FY2025 decisions | USCIS I-765 workbooks FY2025 Q1–Q4 (byte-identical) | 97.5689% (unchanged) |
| STEM OPT (C03C) approval share | same | 95.9614% (unchanged) |
| H-1B new-employment approval, FY2025 | USCIS H-1B Employer Data Hub export | 97.20% (unchanged) |
| Average income tax | policyengine-us 2.153.1 rerun; IRS 2024 Schedule X | 20.5052% (unchanged) |
| LCA wage extract | 12 DOL disclosure files (byte-identical); independent rebuild | identical rows and moments |
| SEVIS spells | IFP Drive file (same size and folder); independent recount | 290,394 vs 290,397 (tie-breaking) |
| IPEDS / ICPSR | 202 NCES files (byte-identical); deposit cells equal NCES `_rv` | verified |
| Processing-time median | USCIS NAFSA Q&A, Answer 7 | 2.1 months (unchanged) |

## R5.2 Manuscript changes

* **§1 (introduction).** "Corrects" became "re-examines". Added: "The first step is established
  by the deposited code and lists; the second also rests on reading the bare numbers as the
  general codes." No author endorsement is stated or implied.
* **§4.2.** The tax rate is now described as the 2024 federal schedule for a single nonresident,
  with no standard deduction and no FICA (`irs2023`, `irs515`), plus state tax from PolicyEngine.
* **Table 6.** The tax row points to §4.2.
* **Bibliography.** Added `irs2023` (Rev. Proc. 2023-34) and `irs515` (IRS Pub. 515).
* **Pages.** 54 → 55 (the references end on p. 40). No number changed.

## R5.3 Reproducibility files

* **New scripts:**
  * `scripts/audit/uscis_rates.py`
  * `scripts/audit/tax_check.py`
  * `scripts/audit/lca_rebuild.py`
  * `scripts/audit/sevis_counts.py`
* **Checksum record:** `scripts/audit/primary_source_checksums.tsv`, 223 official files with
  URLs and SHA-256s.

## R5.4 Verification

All of the following were run after the final build:

* `check_v2` 47/47; `verify_task11` 146/146; `verify.py` OK; `verify_merge_bug` OK.
* `check_v2_numbers`: 615 / 449 / 0 provisional.
* `independent_recompute`: 35/35. `rr_lp_check`: all agree.
* LaTeX: no warnings.
* PDF SHA-256: `49830dea86777a15727422bf4302f4ac7b30c98231e804599402cfcbe34a48a9`.

## R5.5 Release

* Committed locally and tagged `v1.0-working-paper` (annotated).
* Not pushed: the audit environment has no SSH access to the private remote.

---

# Revision log: final pre-publication audit (November 25, 2026)

Scope: audit corrections only, with no new data, specifications or mechanisms. Baseline:
`9d296b6`. Evidence and severity for each item are in `FINAL_AUDIT.md`, and source records are
in `SOURCE_VERIFICATION.md`. Policy and legal status is as of November 25, 2026. No headline
number changed.

## R4.1 Mathematics

| Result | Problem | Change |
|---|---|---|
| Prop. 1(e) | Listed the wage as a bargaining instrument, although Lemma 1 renegotiates it after authorization. The disagreement point and the self-pay option were unspecified. | The advance and its repayment, B = χg + R, are the only bargained terms. Generalized Nash with weights (β, 1−β) and disagreement payoffs (0, 0). Her self-pay option gives βS̄ − χf < β(S̄ − χf) and does not bind. B* = min{βχf, B̄}. |
| Prop. 3(c) | The tuition/margin split of an absorbed fee was stated as exact. | "To first order", with a curvature caveat, in the statement, the proof and §5.4. §5.4 now separates the exact part (the school pays at recommendation) from the first-order split. |
| Prop. 4(a) | Existence of the equal-revenue deferred rate was not shown. | Intermediate-value argument: NR_D(0) = 0, NR_D(χf) ≥ NR_U, and the smallest such c ≤ χf is the rate. Its price exclusion is nested in U's. |
| Prop. 6 | Ignored the atom of programs at capacity; the share result was stated for expansions too. | No-atom condition; one-sided derivatives G_k(0) and G_k(0⁻); contractions only (δ_M ≤ δ_W ≤ 0). The proof shows the failure for δ > 0. |
| Lemma 1, Prop. 7, A.6 | Wording. | κ is collected in every state, including after reneging. The cross-period factor "equals one when … and need not equal one otherwise". "(i)–(v)". "The bound holds exactly". |

## R4.2 Policy and law

* **DHS revenue (§5.2).** The text said DHS scored $12.4 billion "with no behavioral response".
  It now reports $16.5 billion (no change in recommendations), $8.4 billion (STEM-eligible only)
  and the primary $12.4 billion as their average. DHS cannot predict the fall in participation.
  "Static score" is defined.
* **Refund (§4.2).** Schools may *request* a refund if no EAD issues, decided case by case and
  never after an EAD issues. Full refund is labelled as an assumption; the no-refund χf is
  reported.
* **New York (§3).** The Trapped at Work Act applies to agreements from Dec. 19, 2026.
  Signing-bonus repayment is allowed after a resignation or a termination for misconduct, and not
  after other terminations or where the job was misrepresented. Source: NY DOL guidance.
* **California (§3).** AB 1697 made AB 692 inoperative in 2026, applied it from Jan. 1, 2027,
  and widened the bonus exception.
* **§2.1, status updates.**
  * July 2026 D/S rule: enjoined Sept. 14 and set aside Nov. 16, 2026.
  * August 2026 CPT guidance: stayed Nov. 17, 2026.
  * $100,000 payment: the implementing *policy* was vacated June 8, 2026, the stay was denied
    July 24, and the payment was extended to Sept. 21, 2027.
  * $103,265 NPRM: no change-of-status exception in the proposed text.
* **Regulatory citation.** 20 CFR 655.731(c)(10)(i)–(ii).

## R4.3 Replication wording

* The abstract, §1 and §2.3 no longer call both coding steps "errors".
* The merge step is described as programming behavior that the deposit establishes. The reading
  of bare entries 15 and 41 is described as an interpretation that the official lists support.
* The abstract now says the replication "aligns two steps of the deposited eligibility coding
  with the official designation lists".

## R4.4 Numbers, tables and text

* **Control-field SE.** Printed 0.048 because of double rounding (stored 0.0475, source
  0.047457). It now prints 0.047 (§4.3, App. B.10).
* **Table layout.** Tables 10 and 20 have equal column widths; Table 20 headers are on two
  lines.
* **Deflator.** §4.2 states that the proposed nominal fees are deflated by the CPI-U, citing BLS
  USDL-26-1685: October 2026 = 337.511; 2024 average 313.689.
* **App. B.10.** The verifier claim is narrowed. It previously said "reproduces every reported
  output"; it now says the verifier "recomputes the inputs, the bound, the frontier and the
  scenario accounts".
* **U.S.-resident MVPF (§5.5).** A note on Nash incidence was added.

## R4.5 References

* Added DOIs and full Federal Register citations (pages, documents, dockets, RINs).
* New entries: `dhs2026ds`, `presidents2026`, `aau2026`, `proc2026`; `bls` is now cited.
* The NY entry now cites NY DOL guidance. The openICPSR deposit shows its DOI URL.
* Reference-list punctuation: the year is no longer run into a preceding date or number, as in
  "September 5, 2025 2025". The bib fields were changed; the licensed `aer.bst` was not.

## R4.6 Reproducibility files

* `scripts/audit/independent_recompute.py` now has 35 checks, adding Table 13 and the low/high
  scenarios. New: `scripts/audit/rr_lp_check.py`, which checks the RR identified sets by linear
  programming.
* `calibration_v2/README.md`: check count 47.
* `paper/.gitignore`: `.fls` and `.fdb_latexmk` added.

## R4.7 Every affected number

Only the control-field standard error changed (0.048 → 0.047). The following are unchanged:

* the coefficient 0.152 (0.152264 grid / 0.152263 analytic);
* 1.93 log points = 1.91%, with interval 0.29–3.58 log points;
* access 24.6% (12.3–34.4%);
* MVPF 2.36 / 0.30, range 1.55–3.35 / 0.24–0.37;
* the deferred benchmark 1.00 / 0.20;
* the shortfall 29% and φ* 42%;
* the domestic change −0.093 (SE 0.029, p = 0.004) and the corrected coefficient 0.051 (SE
  0.031).

The paper has 54 pages before and after.

## R4.8 Verification

All of the following were run after the last numerical edit:

* `check_v2.py` 47/47; `verify_task11.py` 146/146; `historical_inputs/verify.py` OK;
  `verify_merge_bug.py` OK.
* `check_v2_numbers.py`: 615 / 449 / 0 provisional.
* `entry_estimands.py`, `joint_test_coding.py` (seed 20261124) and `rr_sensitivity.py` (seed
  7) reproduced exactly.
* `rr_lp_check.py`: all agree. `independent_recompute.py`: 35/35.
* LaTeX: no warnings and no box errors.

## R4.9 Release status

Not committed, tagged or pushed. Material inputs remain unverified against the original files
(`SOURCE_VERIFICATION.md` §5), and the SSH remote is not reachable from the audit environment.

---

# Revision log: final pre-circulation technical corrections (November 24, 2026)

Scope: correctness only. No new data, no general-equilibrium extension, no optimal mechanism.
No headline number was kept at the expense of a correct statement; where a number changed,
the change is listed in §R3.3.

## R3.1 Mathematical corrections

| Result | Problem | Change |
|---|---|---|
| Prop. 1(e) | Stated that pre- and post-offer collection give the same *payoffs* whenever a contract exists. False: with S̄ = 100, f = 50, β = 0.8, χ = 1, η = 0, ℓ = 0, κ = 30 the employer can advance the whole fee, but the graduate can bear at most 30 of her Nash share of 40. | Split into *participation equivalence* (η = 0 and ℓ + θS̄ ≥ f) and *payoff equivalence*, which also needs χ·min{ℓ, f} + κ ≥ βχf. Otherwise her burden is χ·min{ℓ, f} + κ < βχf and the employer bears the rest. The proof writes the burden B = χg + R and maximizes the generalized Nash product (βS̄ − B)^β((1−β)S̄ − χf + B)^(1−β) over the feasible set [0, χ·min{ℓ, f} + κ], so B* = min{βχf, χ·min{ℓ, f} + κ}. It shows the employer constraint holds at B* whenever a contract exists. The counterexample is in the text. |
| Prop. 2(b) | Invoked the Nash split of Prop. 1(d) without stating η = 0. | Adds η = 0. Because ℓ ≥ f in (b), the payoff condition of Prop. 1(e) holds, so the Nash split is implementable. |
| Prop. 7(a) | The minimum loss βmin{S̄, χf} assumed every financed offer holder bears her Nash share. Without that assumption it fails: a cash-short holder (ℓ = κ = 0) whose employer finances the whole fee against its rent bears nothing under Lemma 1. | New assumption (v): every graduate who participates with an employer bears at least βχf, as under Prop. 1(e)'s payoff condition. The proof notes that without (v) the bound need not be uniform in o. The quantitative model imposes Nash incidence. |
| Prop. 7(iii) | Asserted that s and Λ cancel across 2008 and the fee date. That holds only if taste dispersion and the index are the same at both dates. | (iii) now requires the demand semi-elasticity not to fall: (1−Λ_fee)/s_fee ≥ (1−Λ_08)/s_08 with fixed tuition, or the squared (1−Λ) terms under constant-cost pricing. The proof derives the cross-period factor [(1−Λ_fee)/s_fee]/[(1−Λ_08)/s_08] multiplying b/a. Statement (c) and the text in the Introduction, §4 and §5.1 no longer say that s cancels. |
| 0.152 coefficient | Described as holding "for any continuation value"; not verified as a minimum. | Over continuation values from none to six undiscounted years per request, the minimum is established analytically. Fewer matches clear the fee at lower continuation, so pairing the no-continuation loss with the upper-continuation value bounds the ratio at every intermediate value; that mixed bound is 0.152263. A scan over 41 continuation values in two families and the (β, γ) grid has its minimum 0.152264 at the upper value. Over (β, γ) the coefficient is the minimum among the nine specified calibration scenarios, not over all parameters; the text says so. |

## R3.2 Units, regimes and wording

* **Log points versus percent.** Every demand bound is 100 × Δln demand. Tables 9, 10 and 11
  and the designs table are now labelled "log points". The text gives percent equivalents as
  100(1 − e^(−x/100)) at the headline (1.93 log points = 1.91 percent; interval 0.29–3.58 log
  points = 0.29–3.51 percent).
  New macros: `\LogPct{key}`, `\BndPct{estimate}`.
* **Revenue shortfall.** When the demand fall reaches enrollment, the shortfall was
  1 − (1 − access)(1 − x/100), which treated log points as percent. It is now
  1 − (1 − access)·e^(−x/100), via the `\Shortfall` macro.
* **Negative confidence limits.** In Table 9's notes and in §5.1, a negative lower limit means no
  strictly positive lower bound is established. It does not mean demand would rise.
* **§5.4 and the receipts paragraph of §5.2.** The rationed and unrationed cases are now
  "illustrative institutional regimes", not limits that bracket the bound. The text notes that a mix
  of programs, financing failures, or curvature that changed since 2008 can place the bound
  outside them.
* **Appendix B.9.** Retitled "Exploratory sensitivity…". It states that this is "an exploratory
  sensitivity analysis inspired by Rambachan and Roth (2023)", not HonestDiD inference, and that
  the sets carry no coverage guarantee. §2.2, §5.1, the Introduction and the Conclusion use the
  same wording.
* **Domestic spillover.** In the Abstract, Introduction, §2.3 and Conclusion, "does not survive" and
  "disappears" become "no longer provides statistically significant evidence of a positive
  spillover at the 5 percent level". §2.3 adds that the interval [−0.009, 0.111] does not rule out
  a spillover of the merge-only size.
* **Causal language.** "OPT eligibility raised nonresident degree production" and "eligibility
  raised the nonresident share" become statements about the estimated coefficients and
  associations (Introduction, §2.2, §2.3, Conclusion).
* **Abstract.** The 0.152 coefficient is described as model-conditional, resting on the
  bargaining and demand assumptions and a calibrated upper value of the extension. "Cannot rule
  out zero" is now "do not establish a strictly positive lower bound".
* **Calibration table.** The row for s and Λ is no longer "Cancel"; it reads "Stability assumed,
  Prop. 7(iii)".

## R3.3 Every affected number

Demand bounds were already 100 × Δln. Their values are unchanged; only the label changed, and a
percent equivalent was added.

| Quantity | Printed before | After (log points → percent fall) |
|---|---|---|
| Headline bound (asinh, pooled) | 1.93 "percent", CI 0.29–3.58 | 1.93 log points → 1.91%; CI 0.29–3.58 → 0.29–3.51% |
| asinh, positive fields, pooled | 2.30%, [0.86, 3.74] | 2.30 log points (2.27%), [0.86, 3.74] |
| Log counts, positive fields, pooled | 2.28%, [0.81, 3.76] | 2.28 log points (2.26%), [0.81, 3.76] |
| PPML, pooled | 1.33%, [−0.61, 3.27] | 1.33 log points (1.32%), [−0.61, 3.27]: no positive lower bound |
| asinh, 2008 cohort | 1.71%, [−0.31, 3.73] | 1.71 log points (1.69%): no positive lower bound |
| asinh positive / log, 2008 cohort | 2.20% / 2.17% | 2.20 (2.17%) / 2.17 (2.14%) log points |
| PPML, 2008 cohort | 1.47%, [−0.65, 3.59] | 1.47 log points (1.46%): no positive lower bound |
| Baseline-continuation minimum (Table 10) | 2.43% | 2.43 log points (2.40%) |
| OPT-window minimum (Table 10) | 3.91% | 3.91 log points (3.83%) |
| Balanced-cell bound | 0.58% | 0.58 log points (0.58%) |
| Bound at the share estimate (§2.4) | 4.9% | 4.9 log points (4.80%) |
| Scenario bounds low / mid / high | 8.9 / 6.6 / 4.2% | 8.9 / 6.6 / 4.2 log points (8.48 / 6.34 / 4.15%) |
| Deferred design bound | 1.5% | 1.5 log points (1.45%) |
| Unrationed regime, all / balanced | 2.58 / 0.77% | 2.58 / 0.77 log points (2.54 / 0.77%) |
| Bound at the NSCG wage | 2.73% | 2.73 log points (2.69%) |
| Receipts shortfall, demand reaching enrollment (low / mid / high) | 42 / 30 / 16% | **42 / 29 / 16%** (exact 42.23 / 29.37 / 15.94, was 42.48 / 29.53 / 16.02) |
| Coefficient 0.152 | 0.152 | 0.152 (scan minimum 0.152264; mixed analytic bound 0.152263) |
| Access, MVPFs, waiting, timing | — | Unchanged |

## R3.4 Limitations added

13. **Nash incidence.** The minimum-loss bound and the welfare accounts assume offer holders bear
    their Nash share. Cash-short holders facing a low repayment cap bear less, and the bound is
    then not uniform in the offer share.
14. **Stability of the demand semi-elasticity** between 2008–12 and the fee date is assumed and
    cannot be checked. If tastes are more dispersed today, the coefficient must be scaled down by
    the cross-period factor.
15. **0.152 is a minimum over specified scenarios** for (β, γ). It is a uniform minimum only over
    continuation values.

## R3.5 Verification

| Check | Result |
|---|---|
| `theory/v2/check_v2.py` | 47/47. New: the Prop. 1(e) counterexample (burden 30, not 40); constrained Nash burden = min{βχf, χ·min{ℓ, f} + κ} with existence iff ℓ + θS̄ ≥ f on 300 random draws |
| `scripts/task11/verify_task11.py` | 146/146. New: the scan minimum equals the headline coefficient at λ = 1; the mixed bound is reproduced and ≤ the coefficient |
| `scripts/historical_inputs/verify.py` | All passed |
| `research_audit_2026-10-27/scripts/verify_merge_bug.py` | Reproduces the saved cohorts |
| `paper/check_v2_numbers.py` | 0 provisional, 0 undefined keys |
| `latexmk` | 54 pages, 0 warnings, 0 overfull or underfull boxes |

---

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
