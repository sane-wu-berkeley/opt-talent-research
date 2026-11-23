# Data-extraction specification for the revised calibration

**For:** the empirical team (GPT). **From:** the theory side. **Date:** November 23, 2026.

This document says exactly which files to read, which records to keep, what to compute, and what to write. Each output feeds one parameter in `theory/v2/parameters_v2.yaml` and one result in `paper/sections/model_v2.tex`. Write all outputs to `calibration_v2/` at the repository root. Keep any file over 50 MB out of Git, as with the rest of the repository.

| Task | Output | Feeds |
|---|---|---|
| 1. SEVIS offer timing | `sevis_offer_timing.csv`, `sevis_offer_survival.csv` | o, π_w (Props. 1–2) |
| 2. SEVIS liquidity buffer | `sevis_liquidity_buffer.csv` | ℓ (Props. 1–2, 4) |
| 3. SEVIS CPT and H-1B change of status | `sevis_cpt_day1.csv`, `sevis_h1b_cos.csv` | CPT bound; λ check |
| 4. H-1B LCA entry wages | `lca_entry_wages.csv`, `lca_wage_draws.parquet` | w, z |
| 5. IPEDS tuition semi-elasticity | `ipeds_tuition_panel.parquet`, `ipeds_tuition_elasticity.csv` | s, Λ_u (Prop. 3) |
| 6. USCIS processing and decisions | `uscis_processing.csv` | μ_τ, σ_τ, p |
| 7. Proposed rule: CPT scope | `rule_cpt_mentions.md` | CPT bound |
| 8. Income tax on OPT wages | `tax_rates.csv` | fiscal externality |
| 9. IPEDS institutional breakdown | `ipeds_breakdown.csv` | Table 5 (`tab:breakdown`) |
| 10. v2 simulation outputs | `frontier_grid.csv` + entries in `paper/v2_numbers.tex` | Sections 5--6 |

---

## 0. SEVIS source files and handling

- **Archive:** `research_audit_2026-10-27/data/sevis/clean_OPT_Observatory_data_and_docs_Jan26_update.zip`. It holds 19 CSVs, `cleaned_YYYY_all.csv` for FY2004 and FY2006–2022. Together they expand to about 25 GB.
- **Documentation:** `research_audit_2026-10-27/documentation/sevis/data_dictionary.md` and `data_processing.md`. Read both first.
- **Handling:**
  - Extract one year at a time to a scratch directory outside the repository, read only the columns needed, write the reduced extract as Parquet, and delete the CSV.
  - Ignore the `__MACOSX/` entries.
  - Use DuckDB or Polars lazy scans. Do not load a full year into pandas.
- **Duplicate check before anything else:** `cleaned_2004_all.csv` and `cleaned_2006_all.csv` have the same byte size (232,475,019). Compare SHA-256 hashes of the two members. If they are identical, drop FY2004 and record that in `calibration_v2/README.md`.
- **Structure:** records are events, not people (see the dictionary). `INDIVIDUAL_KEY` is unique only *within* a year file.
- **Columns to read** (dictionary names):

  `INDIVIDUAL_KEY, STUDENT_KEY, Year, CLASS_OF_ADMISSION, COUNTRY_OF_BIRTH, COUNTRY_OF_CITIZENSHIP, FIRST_ENTRY_DATE, SCHOOL_NAME, CAMPUS_CITY, CAMPUS_STATE, MAJOR_1_CIP_CODE, PROGRAM_START_DATE, PROGRAM_END_DATE, STUDENT_EDU_LEVEL_DESC, EMPLOYER_NAME, EMPLOYMENT_DESCRIPTION, AUTHORIZATION_START_DATE, AUTHORIZATION_END_DATE, OPT_AUTHORIZATION_START_DATE, OPT_AUTHORIZATION_END_DATE, OPT_EMPLOYER_START_DATE, OPT_EMPLOYER_END_DATE, EMPLOYMENT_OPT_TYPE, EMPLOYMENT_TIME, UNEMPLOYMENT_DAYS, TUITION_FEES, STUDENTS_PERSONAL_FUNDS, FUNDS_FROM_THIS_SCHOOL, FUNDS_FROM_OTHER_SOURCES, ON_CAMPUS_EMPLOYMENT, REQUESTED_STATUS, STATUS_CODE`

- **School crosswalk:** match `SCHOOL_NAME` + `CAMPUS_CITY` + `CAMPUS_STATE` to IPEDS `UNITID`.
  - First match exactly on normalized name and state, then fuzzily (token-set ratio ≥ 92, same state).
  - Hand-check the 200 schools with the most post-completion OPT spells.
  - Report the match rate, weighted by spells, in `calibration_v2/README.md`, and save the crosswalk as `sevis_unitid_crosswalk.csv`.
- **Field groups** (CIP 2010; map older codes with the NCES crosswalk already in the repository):
  - `cs`: 11.01xx, 11.07xx
  - `ee`: 14.09xx, 14.10xx
  - `data`: 27.05xx, 30.70xx, 30.08xx
  - `other_stem`: any other code on the STEM list in force at the spell date
  - `nonstem`: all remaining codes

## 1. Offer timing (Props. 1–2: o and π_w)

**Years:** use files FY2006–FY2014 only. The OPT Observatory documents that employers cannot be reliably matched to authorization periods from FY2015 onward.

**Spell definition.** Keep rows where:
- `CLASS_OF_ADMISSION == "f1"`
- `STUDENT_EDU_LEVEL_DESC == "master's"`
- `EMPLOYMENT_DESCRIPTION == "opt"`
- `EMPLOYMENT_OPT_TYPE == "post-completion"`
- `OPT_AUTHORIZATION_START_DATE` is not null

A *spell* is one post-completion authorization.

**Within a year file,** the spell key is `(INDIVIDUAL_KEY, SCHOOL_NAME, PROGRAM_END_DATE, OPT_AUTHORIZATION_START_DATE)`.

**Across year files,** a spell appears in every year it is active.
- Test whether `STUDENT_KEY` is stable across adjacent files: on a 1% sample, check whether `(STUDENT_KEY, PROGRAM_START_DATE, SCHOOL_NAME)` matches one-to-one between FY t and FY t+1.
- If it is stable, use `(STUDENT_KEY, OPT_AUTHORIZATION_START_DATE)`. If not, use a hash of `(COUNTRY_OF_BIRTH, FIRST_ENTRY_DATE, SCHOOL_NAME, MAJOR_1_CIP_CODE, PROGRAM_START_DATE, PROGRAM_END_DATE, OPT_AUTHORIZATION_START_DATE)`.
- Keep the spell's record from the **latest** file ≤ FY2014 in which it appears, since employer rows accumulate over time.
- Report the share of hash collisions.

**Variables per spell:**

| Name | Definition |
|---|---|
| `E` | `PROGRAM_END_DATE` |
| `A0`, `A1` | `OPT_AUTHORIZATION_START_DATE`, `OPT_AUTHORIZATION_END_DATE` |
| `J1` | earliest non-null `OPT_EMPLOYER_START_DATE` among the spell's employer rows |
| `n_emp` | number of distinct `EMPLOYER_NAME` within the spell |
| `U` | max `UNEMPLOYMENT_DAYS` within the spell |
| `stem_next` | 1 if the same student has a later `EMPLOYMENT_OPT_TYPE == "stem"` authorization |
| `cohort` | federal fiscal year of `E` |

**Quality filters.** Count and report drops at each step.
- `E` between 2006-10-01 and 2014-09-30.
- `A0 − E` between −90 and +150 days. The requested start must be within 60 days after program end; the slack absorbs data-entry noise.
- `J1 − A0` between −365 and +365 days when `J1` is present.

**Outputs.**

`sevis_offer_timing.csv`: one row per `cohort × field_group`, plus `ALL` rows. Columns:
- `n_spells`
- `share_J1_le_A0`, which is the **lower bound for o**
- `share_J1_le_A0_7`, `_14`, `_30`, where `_30` is the **upper bound for o**
- `share_J1_le_A0_60`, `_90`
- `share_no_J1`
- `p25/p50/p75` of `A0 − E` (days)
- `p25/p50/p75` of `J1 − A0` (days)
- `mean_U`, `share_stem_next`

Repeat by capacity quartile (after the IPEDS merge) and by the top ten citizenship countries in `sevis_offer_timing_by_group.csv`.

`sevis_offer_survival.csv`: Kaplan–Meier survival S(m) of "no employer yet" at m = 0, 0.5, 1, …, 12 months **after E**, and separately after `A0`.
- Censor at `A1` or at the file's extraction date.
- Report by field group and cohort, with Greenwood standard errors.
- The model uses π_w = 1 − S(w) for waits w ≤ 5 months.

**Interpretation notes for the paper.** Filing and recommendation dates are not observed, and `J1` is a work start, not an offer date. This is why o is reported as an interval. Do not try to impute offer dates.

## 2. Liquidity buffer (ℓ)

**Years:** FY2010–FY2022. The financial fields are not affected by the employer-matching problem.

**Records:** master's programs (`STUDENT_EDU_LEVEL_DESC == "master's"`). For each program (`STUDENT_KEY` within file, deduplicated across files as in Task 1 but without the OPT fields), keep the **earliest** record, which is closest to I-20 issuance.

**Buffer:** `PF + OTHER − TUITION_FEES − LIVING`, where:
- `PF = STUDENTS_PERSONAL_FUNDS`
- `OTHER = FUNDS_FROM_OTHER_SOURCES`
- `LIVING` = the IPEDS off-campus cost of attendance minus tuition and fees for the matched `UNITID` and year. If that is missing, use the state median.

Also report `SCHOOL = FUNDS_FROM_THIS_SCHOOL` and `ONCAMPUS = ON_CAMPUS_EMPLOYMENT` separately. All amounts are annual dollars; deflate to 2024 with CPI-U.

**Filters:** drop non-positive `TUITION_FEES`, and drop values above the 99.9th percentile of each field by year (report the counts).

**Output** `sevis_liquidity_buffer.csv`: one row per `cohort × field_group × capacity_quartile`, plus `ALL` rows. Columns:
- `n`
- `p10, p25, p50, p75, p90` of the buffer
- `share_buffer_ge_65`, `share_buffer_ge_28` (the real fees in thousands of 2024 dollars)
- `p50` of PF, OTHER, SCHOOL, and TUITION_FEES
- `share_PF_zero`

The model takes ℓ = buffer × depletion, with depletion in {0.25, 0.5, 0.75}.

## 3. CPT and H-1B change of status

`sevis_cpt_day1.csv`, from FY2010–FY2022, one row per `UNITID × fiscal year` of master's records:
- `n_students`
- `n_any_cpt`, where `EMPLOYMENT_DESCRIPTION == "cpt"`
- `n_cpt_le30`: CPT with `AUTHORIZATION_START_DATE` ≤ `PROGRAM_START_DATE` + 30 days
- `share_cpt_le30`
- `flag_day1` = `share_cpt_le30 ≥ 0.5`
- the IPEDS graduate tuition for the year

Also summarize the number of flagged schools and their share of master's students per year. Cross-check aggregate CPT counts against `research_audit_2026-10-27/data/sevis/annual_opt_stem_cpt_2007_2024.pdf` (ICE published totals) and report the ratio.

`sevis_h1b_cos.csv`, from FY2008–FY2014 spells built in Task 1: the share of spells whose student has `REQUESTED_STATUS ∈ {"h1b","1b1"}` on any record, by `stem_next` (proxy for authorized duration 12 vs 29 months) and cohort. This checks the per-season continuation probability λ, not a target.

## 4. H-1B LCA entry wages (w)

**Source:** DOL Office of Foreign Labor Certification, LCA (H-1B, H-1B1, E-3) disclosure data, quarterly files for **FY2023–FY2025**. Check field names against each year's record layout before filtering.

**Filters:**
- `CASE_STATUS ∈ {"Certified", "Certified - Withdrawn"}`
- `VISA_CLASS == "H-1B"`
- `FULL_TIME_POSITION == "Y"`
- `PW_WAGE_LEVEL ∈ {"I", "II"}`

**SOC sets:**
- STEM: 15-1252, 15-1211, 15-2051, 17-2071
- Non-STEM comparison (12-month OPT graduates): 13-1161, 13-2051, 13-1111, 13-2011

**Wage:**
- Use `WAGE_RATE_OF_PAY_FROM`.
- Annualize by `WAGE_UNIT_OF_PAY`: Year ×1, Month ×12, Bi-Weekly ×26, Week ×52, Hour ×2080.
- Monthly wage = annual / 12. Deflate to 2024 dollars with CPI-U.
- Weight by `TOTAL_WORKER_POSITIONS`.
- Produce two versions: all cases, and cases with `NEW_EMPLOYMENT ≥ 1` (closest to first jobs after OPT).

**Outputs:**
- `lca_entry_wages.csv`: one row per `soc × level × fy × version`, with columns `n_cases, n_positions, p10, p25, p50, p75, p90` (monthly, 2024 dollars).
- `lca_wage_draws.parquet`: case-level `soc, level, monthly_wage_2024, weight`, used to rank-map simulated productivity as before.

**Caveat:** LCAs are filed positions, not hires.

## 5. IPEDS tuition semi-elasticity (s)

**Sources:** the IPEDS files already in the repository snapshot (`ipeds-sources.tar.gz`), 2010–2024.
- Institutional Characteristics, academic-year charges: graduate tuition and fees, in-state and out-of-state (in the dictionary these are the graduate `TUITION`/`FEE` items; confirm the variable numbers per year).
- Fall Enrollment part A: graduate enrollment, U.S. nonresident and total.
- Completions: nonresident master's awards, for the t+2 outcome.
- Finance: state appropriations, for the instrument.

**Panel:** `UNITID × year`, for institutions with graduate programs and at least 20 nonresident graduate students in 2010–12. Price variable: real out-of-state graduate tuition plus fees, in thousands of 2024 dollars (`T`).

**Specifications.** Cluster by `UNITID`.
1. `ln(N_nonres_grad)_{u,t} = α_u + γ_{state×t} + η·T_{u,t−1} + ε`
2. The same with `ln(nonresident master's awards)_{u,t+2}` as the outcome.
3. Event study around the first real tuition increase of at least 10% in a year (leads −3…−1, lags 0…4), not-yet-treated controls.
4. IV for public institutions: `T_{u,t−1}` instrumented by state appropriations per FTE in t−1. Report the first-stage F.

**Output** `ipeds_tuition_elasticity.csv`: columns `spec, eta_per_1k, se, n_obs, n_inst, first_stage_F`. Add rows for the implied `s = (1 − Λ)/η` at Λ ∈ {0.1, 0.3, 0.5}.

**Expected bias:** tuition rises where demand rises, which biases η toward zero (Bound et al. 2020). Report all four estimates; the model uses the range.

**Consistency check:** for each capacity quartile, compare the implied markup `s/(1 − Λ)` with the two-year net and sticker margins in `paper/tables/` (Table `tab:finance`). Report the ratio.

## 6. USCIS processing and decisions (μ_τ, σ_τ, p)

- **Current processing times:** from the official tool (egov.uscis.gov/processing-times), form I-765, category "Based on a request by a qualified F-1 academic student [(c)(3)]". Record every office shown, the time within which 50%, 80%, and 93% of cases are completed when displayed, and the retrieval date. Do not use third-party restatements.
- **History:** USCIS historical national median processing times for I-765, FY2018 to date.
- **Decisions:** USCIS Immigration and Citizenship Data, "Form I-765 by eligibility category and filing type", FY2022–FY2025, rows (c)(3)(B) and (c)(3)(C). Record receipts, approvals, denials, and pending.

**Output** `uscis_processing.csv`: columns `source, retrieved, fy_or_date, category, office, p50_months, p80_months, p93_months, receipts, approvals, denials, approval_rate`.

**Fit:** μ_τ = p50; σ_τ = (p80 − p50)/0.8416 and (p93 − p50)/1.476. Report both.

## 7. Proposed rule: CPT scope

Search the full text of FR 2026-10-08 (govinfo HTML, document 2026-20660) for "CPT" and "curricular". Write every instance with its section number to `rule_cpt_mentions.md`.

Our reading, to be confirmed against the text:
- Section III.D states that the rule's scope is specific to OPT and does not address CPT.
- The section before IV.D notes historical fraud concerns about CPT and says DHS will continue to monitor them.
- The regulatory impact analysis (VII.A, VII.B) does not analyze substitution toward CPT.

If a final rule is published, repeat the search on it.

## 8. Income tax on OPT wages

Compute federal plus state average income tax for a single filer at each LCA wage percentile and worksite state, using NBER TAXSIM or an equivalent. F-1 nonresident aliens are generally exempt from FICA during their first five calendar years, so set FICA to zero.

**Output** `tax_rates.csv`: columns `soc, level, wage_pctile, state, avg_rate`.

---

## 9. IPEDS institutional breakdown (Table 5)

**Universe:** first-major nonresident master's awards in fields eligible in 2008 (the same
universe as Table 4), 2014 and 2019, all institutions.

**Groups:**
- **Control:** IPEDS `CONTROL` (public / private nonprofit / for-profit), fixed at the 2014
  value. Institutions first observed later use their first observed value.
- **Carnegie:** Basic classification collapsed to doctoral universities / master's colleges
  and universities / other, fixed the same way.
- **Program nonresident share:** within each institution × 6-digit CIP program, the
  nonresident share of master's awards in the program's first observed year in 2014–19.
  Classify it as at least 75 percent or below 75 percent.

**Also for the Unclassified group of Table 4, in 2019:**
- the percent of its nonresident awards in cells first observed after 2014;
- the percent at for-profit institutions.

**Output** `ipeds_breakdown.csv` with columns `dimension, group, year, nr_awards, share_pct`.
Copy the shares into the `inst/...` keys of `paper/v2_numbers.tex`. Each block must sum to 100
within a year.

## 10. v2 simulation outputs

Run the v2 model (`theory/v2/parameters_v2.yaml`; reference closed forms in
`theory/v2/check_v2.py`) with all Section-B inputs of `paper/v2_numbers.tex` set to the
measured values. Unless a key says otherwise, evaluate at β = 0.8, ξ = 0.75, λ_w = 0.5, and
anchor B.

**Anchors.** Use these points in (offer probability, median residual cash):
- A = (`sevis/offer-high`, 0.75 × `sevis/buffer-p50`)
- B = (midpoint of the offer bounds, 0.50 × `sevis/buffer-p50`)
- C = (`sevis/offer-low`, 0.25 × `sevis/buffer-p50`)

**Frontier grid.** Write `calibration_v2/frontier_grid.csv` with columns
`offer_prob, median_cash_k, enroll_change_pct, access_loss_pct`.
- Use a complete rectangular grid: offer probability 0.05–0.95 in steps of 0.05, and median
  cash $2k–$100k in steps of $2k. All other parameters stay at baseline.
- Then run `python paper/build_frontier.py --print`.

**Keys to fill** (the comment above each block in `v2_numbers.tex` gives its definition and
units):

| Key family | Content |
|---|---|
| `sim/access-*`, `sim/enroll-*`, `sim/enroll-fixed-*` | Anchors A–C; `enroll-fixed` disables waiting |
| `sim/duration-B` | Fee valued through the duration semi-elasticity (Corollary, Appendix A) |
| `sim/s-duration-fit` | Logit scale that fits the historical entry response without cash/offer margins |
| `sim/wait-*`, `sim/delay-cost-B`, `sim/holdup-share-B`, `sim/price-excl-B` | Waiting and exclusion decomposition at B |
| `sim/absorb-*`, `sim/tuition-*`, `sim/enroll-{top,mid,unc}` | School responses by group |
| `sim/incid-stu`, `sim/incid-emp` | Incidence shares (schools = remainder) |
| `sim/cpt-*` | CPT substitution at ψ = 0.1, 0.25, 0.5 |
| `sim/pred-*` | Out-of-sample predictions (holdout, full window, 2016) |
| `sim/miss-*`, `sim/risk-enroll-*` | Deadline risk at σ_τ = 0.75, 1.5, 2.5 |
| `w/{opt,h1b}/{b75,b80,b85}/{stu,emp,sch,dom,fe,rev}` | Welfare components; `fe` is negative |
| `w/xi50/emp`, `w/xi90/emp` | Employer row at ξ = 0.5 and 0.9 |
| `d/{U,D,E,P,Q}/{mult,netrev,wtp-g,wtp-us,enroll}` | Designs at equal net revenue |
| `d/rbar-*`, `d/fe-diff`, `d/lus-diff` | Payroll capacity; terms of eq. (us-rank) |
| `fr/LT-D`, `fr/LT-E`, `fr/delta-{same,poor,rich}` | Break-even fraud-share inputs |

**Rules:**
- Do not store totals, ratios, or break-even shares; the manuscript computes them.
- Replace `\setvp` by `\setv` as each value becomes final.
- Run `python paper/check_v2_numbers.py --list` before rebuilding the paper.

## Validation checks to report in `calibration_v2/README.md`

1. **Spell counts by cohort** vs ICE's published annual OPT totals, as a ratio.
2. **Shares within bounds:** `share_J1_le_A0 ≤ share_J1_le_A0_30 ≤ 1 − share_no_J1`, in every cell.
3. **Median `A0 − E` between 0 and 60 days**; flag any cohort outside that range.
4. **Liquidity buffer:** the median should be non-negative given the I-20 rule. A negative median signals a living-cost or units problem; investigate before using it.
5. **LCA medians** for 15-1252 at levels I and II should sit below the PERM medians in the current draft ($8,333 / $10,500 / $12,010 quartiles). Report the gap.
6. **Tuition semi-elasticity:** the sign must be negative in at least specifications 1 and 4. If not, stop and report before calibrating.

## What not to do

- Do not use FY2015–FY2022 employer fields for offer timing.
- Do not impute recommendation, filing, or offer dates.
- Do not merge SEVIS records across years on `INDIVIDUAL_KEY`.
- Do not commit raw or expanded SEVIS files.
