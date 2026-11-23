# Theory: sequential investment, upfront fees, and institutional supply

This folder holds the model section, its proofs, the notation, and the calibration map that the empirical team uses for the 2026 counterfactual.

| File | Contents |
|---|---|
| `theory_section.tex` | Model, Lemmas 1–2, Propositions 1–5, Corollaries 1–2, Remarks 1–3, and the moment-mapping principles |
| `appendix_proofs.tex` | Proofs of every lemma, proposition, and corollary |
| `notation_table.tex` | Notation with units and the matching code names |
| `calibration_map.yaml` | Every parameter and moment with its source file, table row, estimate, SE, role, and low/baseline/high regime |
| `calibration_table.tex` | Paper table generated from the YAML by `make_calibration_table.py` (do not edit by hand) |
| `model_reference.py` | Closed forms, exact CARA certainty equivalents, a simulated applicant population, the enrollment calibration, and numerical checks of each proposition |
| `checks.json` | Output of `python model_reference.py --check` (71 checks, all passing) |
| `main.tex`, `main.pdf` | Standalone build of the section and appendix (17 pages) |

Build with `latexmk -pdf main.tex`. Run the checks with `python model_reference.py --check --json checks.json`, which needs numpy, scipy, and pyyaml. After editing the YAML, run `python make_calibration_table.py`.

## What the model adds

The fee in the proposed rule is due before the DSO recommendation. That is before the work-authorization filing, before any EAD, and often before any job offer. The model separates three costs of that timing from the fee's ordinary price effect:

1. **Liquidity.** Students cannot borrow against U.S. earnings.
2. **Limited pledgeability.** An employer can advance only its own expected rent, because the worker can change employers, repayment agreements are limited, and offers can be reneged on (Lemma 1).
3. **Hold-up.** A student without an offer pays a fee that is sunk when she later bargains with an employer, so she participates only if β·S̄ ≥ F^e (Lemma 2, Proposition 2(a)).

All three disappear under complete contracting (Proposition 1). When they bind, the fee excludes matches whose surplus exceeds the fee, and it selects participants on wealth rather than productivity (Proposition 2). A fee and a return reduction that exclude the same number of students therefore produce different participant pools.

## Decisions that differ from the original brief

- **The 2015 jump does not calibrate duration.** It predates the May 2016 rule. It disciplines short-run supply together with the cell accounting (91% of 2015 growth was in continuing cells, 54% by 2019). Duration is identified from the 2008/2011/2012 entry effects, with the 2016 contrast as an overidentification check. The model predicts a 2016 effect of about 0.09, inside the estimate's CI of [-0.038, 0.156].
- **The processing-uncertainty result has a condition with real content.** Dispersion lowers expected surplus only if mean processing ends before the midpoint between the start date and the hiring deadline. In the high-friction corner (μ_τ = 5 months, deadline 2.5 months) dispersion *raises* expected surplus, because only an early draw saves the match. The checks report this reversal.
- **Proposition 4 is stated as a testable prediction.** The audit's finance interactions have intervals that include zero. The 38.3% → 34.3% share shift calibrates the ratio of slack capacity (0.658), and the finance interactions enter as inequalities. The fee prediction (top-capacity share rises; rationed programs refill from wealthier applicants in their queues) can be checked once the rule takes effect.
- **Extrapolating duration elasticities understates the fee's effect (Corollary 2).** Duration reforms move the liquidity margin by o·θ < 1 per dollar of value; a fee moves it by 1/χ ≥ 1. Applying the duration semi-elasticity to the fee is a lower bound.
- **Fee design (Proposition 5).** For global welfare, deferred payroll ≥ employer-at-start ≥ upfront. A 12-month OPT window may not carry $70k on payroll, in which case the hybrid applies. For U.S.-resident welfare, the upfront fee wins only through the hold-up incidence it places on students without offers. The rule's accountability rationale is modeled in Remark 3.

## Reference numbers (illustrative, not results)

These come from the reference parameters, which are placeholders until the TO_FILL entries are pulled. They show how the mechanisms scale, not what the counterfactual will find.

| Regime | Timing exclusion | Rule Δln N (model) | Duration-elasticity extrapolation | Δ top share |
|---|---|---|---|---|
| Low friction | 0.20 | −0.09 | −0.02 | +0.012 |
| Baseline | 0.48 | −0.22 | −0.04 | +0.020 |
| High friction | 0.62 | −0.57 | −0.34 | +0.022 |

## Handoff to the empirical team

1. **TO_FILL entries in the YAML:** USCIS I-765 (c)(3) approval rates (p); DOL OFLC LCA/PERM entry wages by SOC and wage level (w); USCIS H-1B registration and selection counts (λ); IPEDS tuition margins (m_u); Open Doors graduate funding sources (liquidity discipline).
2. **VERIFY entries:** the processing-time snapshots are third-party readings of the USCIS tool, so re-pull them from the official tool. Also verify the premium processing fee ($1,780) and the status of the $100k H-1B payment.
3. **Confirm that "Level 12" in `icpsr_pooled.md` means all award levels.** M1 and M2 assume it does.
4. **Replace the reference population** in `draw_population` (wage spread, the W liquidity premium, the 0.38 W share) with IPEDS/Open Doors-based distributions. Keep the function signatures so `--check` still runs.
5. **Run the counterfactual list** in `calibration_map.yaml → counterfactuals` across all three regimes and the σ_τ, o, ℓ, and κ grids.

## Open theory items

- Endogenous timing of the recommendation (Remark 1). Waiting for an offer turns part of the timing exclusion into delay.
- The extension fee is in reduced form (Corollary 1, and `F2_value` in the code). A two-stage solve would be more precise.
- The literature positioning paragraph and citations are not drafted yet. They belong with the literature review.
