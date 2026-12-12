# Paying before the Job Offer

Timing Frictions, Liquidity, and the Design of High-Skilled Visa Fees. See [SSRN submission materials](SSRN_submission.md) for the December 11 revision. The compiled manuscript is [`main.pdf`](main.pdf).

## Build

From this directory:

```sh
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The bibliography uses the AER style. `aer.bst` is included unmodified because it is not part of a minimal TeX installation. The build needs `threeparttable`, `pgfplots`, `xfp`, `xcolor`, and `natbib`, all in standard TeX Live.

## Where the numbers live

Every number the paper takes from the data extraction (`theory/v2/data_extraction_spec.md`, Tasks 1–9) or the conditional evaluation (Task 11) is stored once, in **`v2_numbers.tex`**:

```tex
\setv{key}{value}{digits}    % final value
\setvp{key}{value}{digits}   % provisional: prints in red
```

| Block | Content | Written by |
|---|---|---|
| A | Policy values and prior facts | fixed |
| B | Administrative inputs (Tasks 1–9) | `scripts/v2/registry.py` |
| C | Historical estimates (`hist/`) and two-year margins (`inst/margin-`) | fixed; duplicates Tables 2 and 16 |
| D | Pre-specified assumptions (`asm/`) | fixed before Task 11 ran |
| E | Conditional evaluation (`cond/`, plus `lca/stem-mean`, `sevis/rx-stem`) | `python theory/v2/task11_conditional.py --write` |

- **Derived quantities are computed when the paper compiles**: net revenue, MVPFs, the 2016 prediction, the pricing test of Table 8, revenue shortfalls, the floor's interval and the break-even shares. Do not store them. The helper macros (`\NetRev`, `\MVPFg`, `\MVPFus`, `\MVPFDg`, `\MVPFDus`, `\Shortfall`, `\FloorLo`, `\FloorHi`, `\ChiF`) are defined in `v2_numbers.tex`.
- **Conventions.** Losses are nonnegative. FE is the nonnegative loss of other government revenue, so net revenue is receipts minus FE.
- **Red disappears once everything is final.** Block E is final as of November 23, 2026 (`--write --final`).
- **The audit script** lists undefined keys used in the text and every value still provisional:

```sh
python paper/check_v2_numbers.py --list
```

## Figures

| Figure | Source |
|---|---|
| `figures/historical_event.pdf` | `build_exhibits.py` (empirical event study) |
| `figures/frontier.pdf` (Figure 3) | `python paper/build_frontier.py`, from `calibration_v2/frontier_grid.csv` (Task 11) and the benchmark bracket keys `bench/o-lo`, `bench/o-hi` |
| `figures/inst_event.pdf` (Figure 1) | `python paper/build_inst_event.py`, from `calibration_v2/frictions/p1_event_study_robust.csv` (both runs of `scripts/frictions/inst_did_es.py`); panel (a) share, panel (b) nonresident and domestic counts |
| Break-even share (Figure 3) | pgfplots, from block E |

Figure 3 plots access loss over the offer share and the self-financing share, one panel per offer-arrival probability, with the I-20 share as a labeled reference line. It is stamped PROVISIONAL while block E is provisional. Without the grid file the script draws the closed form `100(1-o)(1-nu)(1-pi_w)`.

## Superseded files

The paper no longer inputs these files. They remain for reference.

- `sections/quantitative_evidence.tex`, `sections/designs_evidence.tex`: the version without numerical counterfactuals, committed as `b5a370c` and kept as the fallback.
- `sections/model.tex`, `sections/calibration.tex`, `sections/proofs.tex`: the v1 model.
- `tables/window_welfare.tex` and `tables/escrow.tex`, the v1 simulation tables.
- `figures/fee_experiment.pdf` and `figures/institutional_share.pdf`, the v1 figures.
- `refs_v2.bib`, now merged into `refs.bib`.
- The Table 4 rows from `tables/capacity.tex`, now typed directly into `sections/evidence.tex`.

`model_v2_standalone.tex` builds Sections 3–4 and Appendix A on their own.

## Conditional evaluation, November 23, 2026

The extraction showed that public records identify neither the offer share at recommendation (recorded work starts equal authorization starts in 290,390 of 290,397 spells) nor cash at that date (documented funds stop at the first-year requirement), and that tuition variation does not identify demand (validation check 6). Task 10 was retired. The paper now reports:

- a model-conditional **bound** on the fall in log demand that holds for any offer share, cash distribution and arrival probability under the assumptions of Proposition 7 (see Section 5), from the 2008 entry response in ratio form; the logit scale and market shares need not be estimated only because Proposition 7(iii) assumes the demand semi-elasticity did not fall since 2008;
- **conditional results** over the full range of the two unobserved shares (Figures 3 and 4);
- a **pricing test** (see the appendix pricing test) under which unrationed logit pricing would value 17 months of work authorization at under $2,000, so programs are treated as rationed.

All Task 11 checks pass and block E is final; the December revision contains no red placeholders. With the balanced-cell entry estimate (0.0379) the headline bound is 0.58 log points; the paper reports both. Demand bounds are 100 × Δln demand (log points); the percent fall is 100(1 − e^(−x/100)).
