# Replication check for Amuedo-Dorantes and Shih, openICPSR 248186 V1

**The deposited counts reproduce exactly. The overall completion estimate is sensitive to how the program assigns the year of first eligibility.** Applying the deposited assignment yields a pooled estimate of 0.1487 in inverse-hyperbolic-sine awards. On the same 1,036 fields, with the same outcomes, changing the timing to our historical classification yields 0.0603. This comparison isolates treatment assignment, including the consequent changes in event windows, calendar years and comparison groups.

## What ran

All 32 expected files are present and readable. The inventory covers 20 annual Stata completion files (2004–2023), four workbooks, four source PDFs, two generated datasets, the do-file and the readme. The do-file and actual workbook filenames resolve despite the older filename spellings in the readme. Local SHA-256 fingerprints are recorded in the [inventory](tables/icpsr_inventory.md). They identify the checked files and can be used to repeat the check.

The authors specify Stata 18 or later. No Stata executable was available locally. We executed a Python implementation of the data transformations and no-covariate, pair-balanced group-time estimator. Raw annual files yielded the same 13,339,902 eligible-length source rows as the saved intermediate file. For all **130,207** national field × degree × year keys, all **27** race, sex and total count columns agreed exactly with the deposited analysis panel. The treatment-merge reconstruction also reproduced the saved first-eligible cohort on every raw field code. The deposited total-degree category (12) equals the sum of associate’s, bachelor’s, master’s and harmonized doctorate awards on all 26,803 field-years, for both total and nonresident counts. This validates the corresponding aggregate built from the local NCES files.

For the analysis we used stored asinh outcomes, 20-year field balance, the treated window −5 to +6, and never-treated and eligible not-yet-treated comparison fields observed at both dates. Post effects compare mean field changes to year −1. Pre-event effects use adjacent-year changes under the legacy default. Pooled and event effects weight group-time contrasts by treated field counts. Field-level influence functions include the contribution from estimated treatment-group shares. In the no-covariate case the group-time estimate has a simple mean-change form. Package versions are unpinned in V1. Our numbers are an independent numerical rerun. Native Stata output and standard-error parity with the authors’ installation remain unverified. The published abstract reports 14–15 percent. The 0.1487 estimate is consistent with its reported scale, while asinh estimates have no single percentage interpretation near zero. The publisher page supplied the abstract, not the full printed tables for a cell-by-cell check. [Published article](https://www.aeaweb.org/articles?id=10.1257/pandp.20261100) · [Estimator source](https://github.com/friosavila/stpackages/blob/main/csdid/csdid.ado) · [Replication deposit](https://www.openicpsr.org/openicpsr/project/248186/version/V1/view)

## Why the 2016 assignments diverge

- **2008.** The deposited April 18 list has 216 literal degrees. Our September 25 list has 217. Chemical engineering (14.0701) accounts for the difference.
- **2011 and 2012.** The lists agree code for code, with 328 and 422 explicit degrees respectively.
- **2016.** Both sources designate the same four complete families. The V1 workbook contains 212 additional explicit codes. Its accompanying PDF and our source both contain 220. The eight workbook omissions are enumerated in the [list comparison](tables/icpsr_lists.md).
- **The merge changes first eligibility even where the source lists agree.** For example, 14.1001 (electrical and electronics engineering) is listed in the 2008 workbook. The 2016 workbook designates its entire two-digit family, 14. The do-file first merges family-level records with zeros for the earlier years. Stata’s subsequent six-digit `merge, update` preserves nonmissing values, including those zeros. The saved panel therefore assigns 14.1001 first treatment in 2016. The same mechanism applies in families 26, 27 and 40. Conversely, folding explicit `15.0000` and `41.0000` into two-digit keys can extend early eligibility to other programs within those families.

Among 1,457 deposited field codes also present in the CIP 2010 dictionary, 224 first-treatment assignments differ. Of these, 197 codes assigned to 2016 in V1 have earlier historical assignments (143 in 2008, 26 in 2011 and 28 in 2012). In the 20-year balanced total-degree sample used for estimation, V1 has **154** fields first assigned to 2016. Reading the workbooks literally, with explicit degrees and true family wildcards, leaves **zero** newly eligible 2016 fields in this same sample. First eligibility and a longer extension for previously eligible students are different exposures. [Cohort matrix](tables/icpsr_cohort_matrix.md) · [Code-by-code disagreements](tables/icpsr_disagreements.md)

## Estimate comparison

Numbers are pooled asinh contrasts. Parentheses contain independently calculated field-level standard errors. “Other recipients” is the authors’ domestic measure, total awards minus U.S. nonresident awards.

| All degree outcomes | V1 counts and coded timing | Same counts, literal author workbooks | Same counts, our historical timing | Our NCES data and harmonized fields |
|---|---:|---:|---:|---:|
| All awards | 0.1487 (0.0266) | 0.0608 (0.0300) | 0.0603 (0.0300) | 0.0711 (0.0301) |
| Other recipients | 0.1444 (0.0275) | 0.0513 (0.0308) | 0.0509 (0.0308) | 0.0590 (0.0306) |
| Nonresident recipients | 0.1351 (0.0373) | 0.1675 (0.0405) | 0.1667 (0.0405) | 0.1668 (0.0391) |
| Balanced fields | 1,036 | 1,036 | 1,036 | 1,100 |

The change from 0.1487 to 0.0608 occurs using the authors’ own workbooks and award counts. Substituting our dated lists and historical crosswalk changes that estimate by a further −0.0005. Swapping V1 counts for NCES counts on matched balanced fields yields 0.0603 at four decimals. The broader harmonized NCES sample admits additional field lineages and yields 0.0711. The matched source counts do have some differences before balancing. [Count comparison](tables/icpsr_count_comparison.md) · [Regression estimates and standard errors](tables/icpsr_pooled.md)

| Total awards by degree | V1 coded timing | V1 counts, historical timing | NCES harmonized fields |
|---|---:|---:|---:|
| Bachelor’s | 0.1666 | 0.0745 | 0.0715 |
| Master’s | 0.1521 | 0.0930 | 0.0926 |

The largest substantive change concerns domestic recipients. On V1 counts their all-degree estimate falls to 0.0509, with an approximate 95% interval of −0.009 to 0.111. The nonresident estimate remains positive and increases under historical timing. This weakens a domestic crowd-in interpretation and leaves open other causes of differential growth. The result changes neither our earlier pre-2016 trend finding nor the need for linked job-offer and authorization dates to estimate timing-related welfare losses. [Cohort estimates](tables/icpsr_cohort_effects.md) · [Bachelor’s and master’s event studies](tables/icpsr_event_studies.md) · [Earlier identification report](benchmark_and_identification_report.md)

The pooled output also includes all ten demographic outcomes the do-file estimates for Table 2. Its last display line calls the domestic-women estimate twice. The comparison table labels the separately estimated men’s and women’s outcomes. Whether the duplication carried into the published table remains unverified.

## Repeat the checks

Using the research environment from the [pipeline guide](../scripts/README.md), run `python scripts/icpsr_inputs.py` and then `python scripts/icpsr_estimates.py` from the repository root. The V1 files remain in the ignored data directory. The compact estimates, diagnostics and code are versioned.

For a licensed Stata installation with the required user-written commands installed, `python scripts/icpsr_native.py` runs a working copy of the do-file, substitutes a local working directory, and saves the batch log and generated datasets separately from the archived V1 inputs. The native wrapper checks for an end-of-run marker before reporting success.

## Decomposition of the two coding errors (recheck, November 23, 2026)

`scripts/verify_merge_bug.py` re-derives first eligibility from the deposited workbooks and `1_program.do` alone. Emulating the do-file's two-digit merge followed by the six-digit `merge ..., update` reproduces the saved `cstreat` for all 1,728 field codes in `ipeds_cip_panel_ready.dta`. Two errors are separated. (i) The `update` merge keeps the zeros that the family merge writes for earlier years, which dates 154 balanced total-degree fields (families 14, 26, 27, 40, and four codes in 41) to 2016. (ii) The general codes 15.0000 and 41.0000, stored as the bare numbers 15 and 41 in the 2008–12 workbooks and as text in 2016, are read as whole two-digit families, which codes 13 fields that appear on no list (for example 15.1701) as eligible from 2008. First-eligibility years as coded and under each correction are in `tables/merge_bug_recheck.csv`; the log is `tables/merge_bug_recheck_log.txt`.

`scripts/reestimate_pooled.py` re-estimates the pooled not-yet-treated contrast on the saved total-degree panel (point estimates; `tables/merge_bug_reestimate_log.txt`):

| Coding | Nonresident | Domestic | Total |
|---|---:|---:|---:|
| As coded | 0.1351 | 0.1444 | 0.1487 |
| Fix the `update` merge only | 0.1277 | 0.0627 | 0.0703 |
| Fix the 15.0000/41.0000 reading only | 0.1706 | 0.1334 | 0.1394 |
| Fix both (= literal workbooks) | 0.1675 | 0.0513 | 0.0608 |
