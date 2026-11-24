# Revision 2: streamlined model, welfare specification, and data spec

New files only. Nothing in `paper/sections/` or `theory/` is overwritten.

| File | Destination | Contents |
|---|---|---|
| `model_v2.tex` | `paper/sections/` | Section 3: Lemma 1, Props. 1–4 (missing parties, filing date, university incidence, designs/MVPF/fraud) |
| `calibration_v2.tex` | `paper/sections/` | Section 4: parameter table, SEVIS-based offers and cash, tuition-identified demand, welfare accounting, φ*, timing risk |
| `proofs_v2.tex` | `paper/sections/` | Appendix A: proofs; timing comparative statics (A.4) and queues (A.5) moved here |
| `refs_v2.bib` | `paper/` | Grout; Acemoglu–Pischke; Lochner–Monge-Naranjo; Hendren–Sprung-Keyser; Doran–Gelber–Isen; Card et al. |
| `model_v2_standalone.tex`, `.pdf` | `paper/` | Standalone model and calibration build |
| `parameters_v2.yaml` | `theory/v2/` | Changed and new parameters, with output files they come from |
| `data_extraction_spec.md` | `theory/v2/` | Handoff to GPT: SEVIS, LCA, IPEDS, USCIS, rule text, taxes |
| `check_v2.py` | `theory/v2/` | 24 numerical checks, including the deadline-risk derivative (all pass) |

## Status

The switchover is complete. `paper/main.tex` now inputs the v2 sections, `refs_v2.bib` is merged into `paper/refs.bib`, and every number the empirical team computes lives in `paper/v2_numbers.tex`. Tasks 9–10 of `data_extraction_spec.md` map the simulation outputs to those keys. Doran, Gelber and Isen (2022) is verified: *JPE* 130(10): 2501–2533.

## What changed, in one line each

- **Centerpiece:** collection before the offer removes two parties. The co-financier channel (ℓ < f) is large; the co-bearer (hold-up) channel is narrow at realistic β (band width 18–33% of the fee).
- **Filing date is endogenous.** Without a fee everyone files early. With one, cash-short graduates wait, and participate with probability π_w. The fee becomes partly a tax on time.
- **Schools:** under logit pricing, tuition passes through Λ of a value change and 1 − Λ of a cost change. A school absorbs the fee iff Δv > χFr. Absorbing beats passing on only when passing on would exclude students; tuition-dependent schools often can't afford to absorb.
- **Welfare:** expected dollars, β ∈ [0.75, 0.85], replacement share ξ, MVPF at equal net revenue for ω ∈ {0, 1}, and the break-even fraud share φ*(c^nb). No CARA over multi-year payoffs.
- **Identification:** s comes from tuition. The 2004–14 holdout entry estimate (0.127) becomes an out-of-sample test. The logit pricing condition exposes that the current draft's s = $368.5k cannot be reconciled with IPEDS margins.

The November 23 extraction and identification decision supersede the planned calibration status above. The measured tuition instrument fails validation check 6, and SEVIS work-start dates do not identify early offers. See [the empirical report](../../calibration_v2/README.md).
