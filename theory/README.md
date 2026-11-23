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

## Historical interpretation and policy design

The 2015 increase predates the May 2016 reform. The production fit uses the master's entry contrast and holds the additional 2016 duration contrast out. The baseline prediction is 0.0666, compared with 0.0592 (SE 0.0494). A separate outcome cutoff through 2014 yields 0.0574. The confidence interval is wide enough to include zero.

A hiring deadline makes processing dispersion consequential even when mean processing time is fixed. Its effect depends on the position of the deadline in the timing distribution. The public processing medians discipline the center. The deadline and dispersion remain sensitivity parameters. The two-group queue model uses the historical relative growth ratio of 0.658 as a descriptive local supply target. The observed continuous financial interactions remain external evidence.

The theory compares anticipated match value, hold-up, and cash thresholds. Production reports effects in each of three regimes and shows how per-recommendation and aggregate-revenue comparisons differ. All welfare rankings depend on the chosen population, budget and transfer accounting.

## Production calibration, November 22, 2026

The [quantitative manuscript](../research_audit_2026-10-27/manuscript_blueprint.md) reports the finite-fee experiments in 2024 dollars. The [source audit](../research_audit_2026-10-27/calibration_input_audit.md) gives the observed populations, denominators, and proxy definitions. The [parameter map](calibration_map.yaml) supplies the current public inputs.

The authors label Level 12 “Total Degrees.” It combines associate’s, bachelor’s, master’s and harmonized doctorates. Certificates enter Level 15. The primary production calibration uses the master’s estimate (0.1913), the pooled degree estimate (0.1667) as a sensitivity, and a second fit using only outcomes through 2014. Historical estimates are in asinh awards. The simulation uses log enrollment changes as an explicit measurement bridge.

Run Stage 6 using Python 3.12 after restoring the project data and preceding panels:

```sh
python scripts/06_production_counterfactuals.py --refresh-inputs
python theory/model_reference.py --check
```

The production module imports the reference eligibility gates, normal timing integrals, surplus and continuation primitives. It integrates the two offer states, conditions renewal on reaching a job, and uses matched DOL wage and prevailing-level records. The source code implements the extensions needed for a balanced financing pool, exact DHS projected wage-level probabilities, conditional renewal, risk accounting, and a common aggregate-revenue comparison. The independent [validation table](../research_audit_2026-10-27/tables/production_validation.md) reports the second-seed and reference-supply checks. The original reference checks remain in [checks.json](checks.json).

## Unmeasured behavioral margins

Residual cash, an employer commitment before recommendation, institutional appropriations for fee support, and hiring deadlines remain sensitivity inputs. Graduate funding categories supply no cash-balance distribution. The production model uses risk-neutral participation and a separate student risk adjustment in welfare. A forward-looking recommendation date, a general-equilibrium wage response and an estimated distribution of canceled offers would require additional evidence.
