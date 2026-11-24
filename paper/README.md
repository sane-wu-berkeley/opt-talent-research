# Paying before the Job Offer

Financing, Authorization Risk, and the Allocation of STEM Talent. The compiled manuscript is [`main.pdf`](main.pdf).

## Build

From this directory:

```sh
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The bibliography uses the AER style. `aer.bst` is included unmodified because it is not part of a minimal TeX installation. The build needs `threeparttable`, `pgfplots`, `xfp`, `xcolor`, and `natbib`, all in standard TeX Live.

## Where the numbers live

Every number the paper takes from the v2 data extraction (`theory/v2/data_extraction_spec.md`) or the v2 simulation is stored once, in **`v2_numbers.tex`**:

```tex
\setv{key}{value}{digits}    % final value
\setvp{key}{value}{digits}   % provisional placeholder: prints in red
```

- **Totals and derived quantities are computed when the paper compiles.** These include the U.S.-resident and global rows of the welfare table, the MVPF ratios, the break-even fraud shares and their figure, post-fee market shares, and the anchor coordinates. Do not store them.
- **Results-dependent wording is generated from the numbers.** A few sentences (for example, whether a share rises or falls, or whether a prediction is inside its interval) use `\Vif`.
- **Red disappears once everything is final.** Red marks every provisional value and every quantity computed while any input is provisional. It goes away when no `\setvp` remains.
- **The audit script** lists undefined keys used in the text and every value still provisional:

```sh
python paper/check_v2_numbers.py --list
```

## Figures

| Figure | Source |
|---|---|
| `figures/historical_event.pdf` | `build_exhibits.py` (empirical event study) |
| `figures/frontier.pdf` | `python paper/build_frontier.py` |
| Break-even fraud share | Analytical relative-benefit curve drawn with pgfplots in the empirical build |

The frontier figure reads the production assessment and, for an estimated response surface, requires a complete verified grid.

## Superseded files

The paper no longer inputs these files. They remain for reference.

- `sections/model.tex`, `sections/calibration.tex`, `sections/proofs.tex`, the v1 model.
- `tables/window_welfare.tex` and `tables/escrow.tex`, the v1 simulation tables.
- `figures/fee_experiment.pdf` and `figures/institutional_share.pdf`, the v1 figures.
- `refs_v2.bib`, now merged into `refs.bib`.
- The Table 4 rows from `tables/capacity.tex`, now typed directly into `sections/evidence.tex`.

`model_v2_standalone.tex` builds Sections 3–4 and Appendix A on their own.

## Empirical build, November 23, 2026

The published PDF uses the measured administrative inputs and the identification result in [the extraction report](../calibration_v2/README.md). The enrollment fixed-effects slope is negative. The public-institution IV slope is positive and its first stage has essentially no power. Task 5 validation check 6 stops the production calibration. The original simulation exhibition templates remain in `sections/quantitative.tex` and `sections/designs.tex` for a future validated fit. This build uses `quantitative_evidence.tex` and `designs_evidence.tex`, which contain the empirical support diagnostic, historical targets, accounting identities and conditional policy comparisons.

`build_frontier.py` uses `calibration_v2/production_status.json`. With the present estimates it draws the domain and the three proxy coordinates. A simulated contour requires an executed production fit and a complete 19-by-50 grid. The registry deliberately retains unresolved source values and numerical template seeds as provisional. Only the two author notes may appear in red in this PDF. The empirical entries and historical target estimates are available independently of the numerical counterfactuals.
