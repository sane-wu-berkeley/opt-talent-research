# Revision 2: streamlined model, welfare specification, and data spec

New files only. Nothing in `paper/sections/` or `theory/` is overwritten.

| File | Destination | Contents |
|---|---|---|
| `model_v2.tex` | `paper/sections/` | Section 3: Lemma 1, Props. 1–4 (missing parties, filing date, university incidence, designs/MVPF/fraud) |
| `calibration_v2.tex` | `paper/sections/` | Section 4: parameter table, SEVIS-based offers and cash, tuition-identified demand, welfare accounting, φ*, timing risk |
| `proofs_v2.tex` | `paper/sections/` | Appendix A: proofs; timing comparative statics (A.4), queues (A.5), the floor on the demand response (A.6: Proposition 7, Corollary 1) |
| `refs_v2.bib` | `paper/` | Grout; Acemoglu–Pischke; Lochner–Monge-Naranjo; Hendren–Sprung-Keyser; Doran–Gelber–Isen; Card et al. |
| `model_v2_standalone.tex`, `.pdf` | `paper/` | Standalone model and calibration build |
| `parameters_v2.yaml` | `theory/v2/` | Changed and new parameters, with output files they come from |
| `data_extraction_spec.md` | `theory/v2/` | Handoff to GPT: SEVIS, LCA, IPEDS, USCIS, rule text, taxes; Task 11 (conditional evaluation) replaces Task 10 |
| `task11_conditional.py` | `theory/v2/` | Reference implementation of Task 11: floors, frontier grid, scenarios, deferred design, φ* inputs |
| `check_v2.py` | `theory/v2/` | 47 numerical checks, including the deadline-risk derivative, Prop. 1(e), Prop. 3(a) and (d), and Prop. 7 (all pass) |

## Status

The switchover is complete. `paper/main.tex` now inputs the v2 sections, `refs_v2.bib` is merged into `paper/refs.bib`, and every number the empirical team computes lives in `paper/v2_numbers.tex`. Tasks 9–10 of `data_extraction_spec.md` map the simulation outputs to those keys. Doran, Gelber and Isen (2022) is verified: *JPE* 130(10): 2501–2533.

## What changed, in one line each

- **Centerpiece:** collection before the offer removes two parties. The co-financier channel (ℓ < f) is large; the co-bearer (hold-up) channel is narrow at realistic β (band width 18–33% of the fee).
- **Filing date is endogenous.** Without a fee everyone files early. With one, cash-short graduates wait, and participate with probability π_w. The fee becomes partly a tax on time.
- **Schools:** rationed programs are the default (Prop. 3(a)): with a waitlist, a program passes the fee on and keeps its seats. Under unrationed logit pricing (special case), tuition passes through Λ of a value change and 1 − Λ of a cost change, and a school absorbs iff Δv > χFr. Prop. 3(d): margin × entry response = value change / (1 − Λ), which rejects unrationed pricing at observed margins.
- **Welfare:** expected dollars, β ∈ [0.75, 0.85], replacement share ξ, MVPF at equal net revenue for ω ∈ {0, 1}, and the break-even fraud share φ*(c^nb). No CARA over multi-year payoffs.
- **Identification:** the level of s is not needed, but Prop. 7(iii) assumes the demand semi-elasticity (1 − Λ)/s did not fall between 2008 and the fee date, and (v) assumes Nash incidence for offer holders. Under those assumptions Prop. 7 turns the 2004–14 entry estimate (0.127) into a model-conditional bound on the fee's log-demand effect, in ratio form, valid for any offer share, cash distribution and arrival rate; the level is only as well identified as the entry estimate, which is not robust (Section 5.1). The 2016 extension (0.059, SE 0.049) is a weak check (Cor. 1). Offer share o and self-financing share ν are reported over [0, 1].

The November 23 extraction and identification decision supersede the planned calibration status above. The measured tuition instrument fails validation check 6, and SEVIS work-start dates do not identify early offers. See [the empirical report](../../calibration_v2/README.md).

**Conditional evaluation (November 23, later).** Task 11 replaces Task 10. `task11_conditional.py --write` fills block E of `paper/v2_numbers.tex` with provisional values from the verified extracts. All Task 11 checks pass (independent verifier: `scripts/task11/verify_task11.py`, 59/59), the registry writes the new data keys, and block E is final.
