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
| Break-even fraud share | Drawn by pgfplots directly from `v2_numbers.tex` |

`build_frontier.py` reads `calibration_v2/frontier_grid.csv` when it exists, with columns `offer_prob, median_cash_k, enroll_change_pct` on a complete rectangular grid. Until then it draws a provisional surface from the closed-form exclusion rule and stamps it PROVISIONAL. The anchors are always read from `v2_numbers.tex`.

## Superseded files

The paper no longer inputs these files. They remain for reference.

- `sections/model.tex`, `sections/calibration.tex`, `sections/proofs.tex`, the v1 model.
- `tables/window_welfare.tex` and `tables/escrow.tex`, the v1 simulation tables.
- `figures/fee_experiment.pdf` and `figures/institutional_share.pdf`, the v1 figures.
- `refs_v2.bib`, now merged into `refs.bib`.
- The Table 4 rows from `tables/capacity.tex`, now typed directly into `sections/evidence.tex`.

`model_v2_standalone.tex` builds Sections 3–4 and Appendix A on their own.
