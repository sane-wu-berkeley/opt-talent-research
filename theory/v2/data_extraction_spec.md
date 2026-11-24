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
| 10. v2 simulation outputs | **Retired** (see Task 11) | — |
| 11. Conditional evaluation | `frontier_grid.csv`, `task11_*.csv`, block E of `paper/v2_numbers.tex` | Sections 5–6 |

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

## 10. v2 simulation outputs (retired)

Retired on November 23, 2026, after the extraction. Its anchors came from two SEVIS start-date shares that equal the authorization date in 290,390 of 290,397 spells, scaled by assumed retention fractions of the I-20 buffer, and its demand block needed a tuition-identified logit scale that failed validation check 6. Neither input measures what the anchors were meant to measure, so filling its keys would mean inventing anchor values. The 111 `sim/`, `w/`, `d/` and `fr/` keys have been removed from `paper/v2_numbers.tex`. The original text is in commit `416459a`. Task 11 replaces it.

## 11. Conditional evaluation (replaces Task 10)

**Status.** Pre-specified on November 23, 2026, before any run. To change a value, edit this section and the `task11` block of `theory/v2/parameters_v2.yaml`, and record the change and its reason in `calibration_v2/README.md`.

**What it computes.** Two kinds of result. *Floors* hold for every offer share, every distribution of cash and every offer-arrival probability (Proposition 7). *Conditional results* trace the fee's effects as functions of the offer share `o`, the self-financing share `ν` among graduates without an offer, and the arrival probability `π_w`. Nothing in Task 11 uses the SEVIS offer proxies, the buffer retention fractions or a tuition-based logit scale.

**Reference implementation.** `theory/v2/task11_conditional.py` implements every step below. Run it from the repository root. If you reimplement, match its outputs to 1e-6.

### 11.1 New inputs (empirical team)

| # | Input | Definition | Destination |
|---|---|---|---|
| 1 | Mean STEM entry wage | Position-weighted mean of `monthly_wage_2024` for the four STEM SOCs with `new >= 1`, winsorized at the weighted 99.5th percentile. The draws contain a few unit errors (maximum about $32 million a month); the quartiles are unaffected. | `lca/stem-mean`, add to `scripts/v2/registry.py` |
| 2 | STEM extension use | Share of STEM post-completion spells (`cs`, `data`, `ee`, `other_stem`, FY2008–14 graduates) with a later STEM extension, weighted by spells (`share_stem_next` in `sevis_offer_timing.csv`). | `sevis/rx-stem`, registry |
| 3 | OPT take-up | Share of F-1 master's completers with a post-completion OPT authorization, for FY2007–14 and the latest years the files allow. | README. Proposition 7 assumes equal take-up; see check 5. |
| 4 | Era wages | Level I–II STEM LCA medians and winsorized means for FY2009–12 and FY2016–18, if DOL disclosure files exist for those years. | README; sensitivity for the 2016 check |
| 5 | H-1B cap conditions | Date the regular cap was reached, or that a lottery was run, for FY2009–FY2019, from USCIS announcements. | README; context for the continuation term |
| 6 | Balanced-cell entry estimate | The pooled 2004–14 entry contrast of Table `tab:cohorts`, Panel B, re-estimated on institution × 6-digit CIP cells observed in every year 2004–14, summed to fields. | README; robustness of 0.1269 to new programs and recoding |
| 7 | Control-group check | Nonresident relative to domestic master's awards in never-listed fields, 2004–14, event time around 2008. | README; switching between fields |
| 8 | I-20 detail | Share of complete records with zero personal funds; medians of other funds and of tuition (already in `sevis_liquidity_buffer.csv`). | `sevis/pf-zero`, `sevis/other-p50`, `sevis/tuition-p50`, registry |

### 11.2 Fixed inputs and assumptions

Verified keys: `pol/fee-init-real` (F₁), `pol/fee-sub-real` (F₂), `uscis/approve-opt` (p), `uscis/approve-stem` (p₂), `uscis/historical-p50` (μ_τ), `sevis/cos-twelve` (h₁₂), `sevis/cos-stem` (h₃₆), `sevis/buffer-ge-fee` (ν reference), `tax/avg` (t), `hist/entry08` (Δln N₀₈).

| Assumption | Value | Key |
|---|---|---|
| Full refund if no authorization issues (ρ = 1) | χ = p | — |
| Bargaining share β | 0.80 baseline; 0.75 in floors; grid 0.75, 0.80, 0.85 | `asm/beta*` |
| Outside option as a share of the wage γ | 0.25 baseline; 0 in floors; grid 0, 0.25, 0.5 | `asm/gamma` |
| Replacement share ξ | 0.75; grid 0.5, 0.9 | `asm/xi` |
| Filing window w; lead time lost λ_w | 5 months; 0.5 (grid 0.25, 1) | `asm/wait-w`, `asm/lambda-w` |
| Offer arrival π_w | 0.5 in scenarios; 0.25, 0.5, 0.75 in the frontier | `asm/pi-w` |
| Months added in 2008 and 2016 | 17 and 7 | `asm/months-ext08`, `asm/months-ext16` |
| Continuation per H-1B request | 72 months, no denials, no discounting | `asm/months-h1b` |
| Scenario offer shares | 25, 50, 75 percent | `asm/offer-*` |
| Latest acceptable start; processing dispersion | 4 months after earliest filing; σ_τ = 0.75, 1.5, 2.5 months | `asm/deadline`, `asm/sigma-*` |
| Payroll share for a deferred charge | 25 percent | `asm/withhold` |

### 11.3 Population and valuation

- **Draws.** STEM wage draws from input 1 (winsorized), weighted by positions. Each draw splits into a 12-month branch (weight 1 − r_x) and a 36-month branch (weight r_x), with r_x from input 2.
- **Months valued.** n = H in the OPT-window account and n = H + 72h in the continuation account, with h = h₁₂ or h₃₆ by branch.
- **Values.** The worker's private gain per month of work is u = (1 − γ)(1 − t)Y. Her value of OPT is V = un, joint surplus is S = V/β and the joint flow surplus is z = u/β. The expected retained fee is χf = pF₁. In the baseline, 36-month participants also pay p₂F₂ once employed, shared β : (1 − β).
- **Baseline valuation.** β = 0.8, γ = 0.25, after tax, continuation account, ξ = 0.75, λ_w = 0.5, subsequent charge included.
- **Floor valuation.** β = 0.75, γ = 0, before tax (t = 0 in u only), subsequent charge excluded. Compute both accounts and keep the smaller floor. Each choice lowers the floor: Proposition 7 divides a minimum loss by an upper value of the 2008 extension.

### 11.4 Filing states under the proposal (design U)

At recommendation a share o hold offers. Among the rest, a share ν can pay f; the others cannot. Offers arrive during the window with probability π_w, uniformly in time, so a waiter who gets an offer loses λ_w·w/2 months of work and one who files alone at the end loses λ_w·w.

- **Offer holder.** Participates if and only if S ≥ χf. She is treated as financed, which is conservative for exclusion because Proposition 1(b) can exclude an offer holder with little cash. She bears βχf; the employer bears (1 − β)χf.
- **No offer, cash-short (1 − ν).** Waits. With probability π_w an offer arrives and she participates if S − z·λ_w·w/2 ≥ χf. Otherwise she is excluded.
- **No offer, self-financing (ν).** Excluded if S < χf. In the hold-up band (βS < χf ≤ S) she waits as above. Otherwise she waits if and only if π_w(1 − β)χf ≥ u·λ_w·w·(π_w/2 + 1 − π_w) (Proposition 2(b)); if no offer arrives she files alone at the end when β(S − z·λ_w·w) ≥ χf, and is excluded otherwise. If she does not wait she files alone at once and bears χf.
- **Excluded graduate.** Worker loses V; employer loses (1 − ξ)(1 − β)S; FE = t(1 − ξ)Yn.
- **Delay of δ months.** Worker loses uδ; employer loses (1 − β)zδ; FE = tYδ.
- **Receipts.** χf per participant, plus p₂F₂ for 36-month participants in the baseline.

All quantities are per prospective OPT user, in thousands of 2024 dollars. Losses are nonnegative; FE is the nonnegative loss of other government revenue, so net revenue is receipts − FE.

### 11.5 Outputs

| Item | Definition | Keys or file |
|---|---|---|
| (a) Floor grid | For β ∈ {0.75, 0.80, 0.85}, γ ∈ {0, 0.25, 0.5} and each account: 100 · Δln N₀₈ · E[loss at o = 1] / ΔV̄, where ΔV̄ = (1 − γ)·Ȳ·(17 + 72Δh·1{continuation}) and Δh = (h₃₆ − h₁₂). Losses at the floor valuation with that β and γ. | `cond/fg-{75,80,85}-{0,25,50}-{opt,cont}`; `cond/floor-head` = minimum; `task11_floor_grid.csv` |
| (b) Frontier | o, ν ∈ {0, 0.05, …, 1}; π_w ∈ {0.25, 0.5, 0.75}. Access loss (percent of prospective OPT users, baseline) and demand floor (floor valuation, minimum over accounts). | `calibration_v2/frontier_grid.csv`: `offer_share, selffin_share, pi_w, access_loss_pct, demand_floor_pct` |
| (c) Scenarios | lo, mid, hi: o = 0.25, 0.5, 0.75; ν = `sevis/buffer-ge-fee`/100; π_w = 0.5. Access loss, demand floor, share who delay filing, welfare components (baseline), and L^T, the global surplus lost to timing exclusion and delay net of price exclusion. At mid, also price and hold-up exclusion, and the OPT-window versions. | `cond/access-*`, `cond/floor-*`, `cond/wait-*`, `cond/w-*-{stu,emp,fe,rev}`, `cond/phi-LT-*`, `cond/{price,holdup}-mid`, `cond/{access,price,holdup}-mid-opt`; `task11_scenarios.csv` |
| (d) MVPF sensitivity | MVPF of U (ω = 1) at mid with one change each: ξ = 0.5, 0.9; γ = 0, 0.5; β = 0.75, 0.85; OPT-window account. | `cond/mvpf-mid-{xi50,xi90,g0,g50,b75,b85,opt}` |
| (e) Deferred design D | At mid, a charge f_D per participant collected from payroll once work begins, solving p·f_D·Pr(S ≥ p·f_D) − FE_D = receipts_U − FE_U. Report the charge, components and access loss; the percent of draws with f_D ≤ 25% × Y × 12 and × 36; and D's demand floor at the floor valuation with equal gross receipts. | `cond/d-{fd,stu,emp,fe,rev,access,cap12,cap36,floor}` |
| (f) Deadline risk | 100·[1 − Φ((4 − μ_τ)/σ_τ)] for σ_τ = 0.75, 1.5, 2.5. | `cond/risk-{lo,mid,hi}` |
| (g) Screening share | Δ^nb = 1 − ν_ref: non-bona fide filers value filing above χf and share the documented cash distribution. | `cond/phi-delta` |

The manuscript computes MVPFs, net revenue, the 2016 prediction, the pricing test, revenue shortfalls and φ* from these keys. Do not store them.

### 11.6 Reporting rules

1. Every number in the abstract and introduction is a floor or a statement over the full range of (o, ν).
2. Scenario values are labeled conditional, with (o, ν, π_w) in the caption.
3. No anchor points come from administrative proxies. The I-20 share appears only as a labeled reference line.
4. Write keys with `python theory/v2/task11_conditional.py --write` (provisional). After the checks in 11.7 pass, rerun with `--write --final`.
5. Never write `sim/`, `w/`, `d/` or `fr/` keys.

### 11.7 Checks to report in `calibration_v2/README.md`

*Status, November 23, 2026: all checks pass; independent verification in `scripts/task11/verify_task11.py` (59/59). Results in `calibration_v2/README.md`.*

1. **Closed form.** At γ = 0 in the continuation account, the floor equals 100·Δln N₀₈·0.75·χf/ΔV̄ to 1e-6 (the script asserts this).
2. **Frontier.** When every match clears the fee, access loss equals 100(1 − o)(1 − ν)(1 − π_w).
3. **Deferred design.** Receipts_D − FE_D equals receipts_U − FE_U to 1e-6; with no price exclusion under D, MVPF_D(ω = 1) = 1.
4. **Monotonicity.** Access loss falls in o, ν and π_w; floors fall in o.
5. **Assumptions of Proposition 7.** If input 6 gives a smaller entry estimate, report floors with it as well. If OPT take-up fell between 2008–12 and the latest years, scale floors by the ratio of take-up rates and report both. If input 7 shows a post-2008 fall in nonresident awards in control fields, report it as evidence of switching.
6. **Theory.** `python theory/v2/check_v2.py` passes all 29 checks.

## Validation checks to report in `calibration_v2/README.md`

1. **Spell counts by cohort** vs ICE's published annual OPT totals, as a ratio.
2. **Shares within bounds:** `share_J1_le_A0 ≤ share_J1_le_A0_30 ≤ 1 − share_no_J1`, in every cell.
3. **Median `A0 − E` between 0 and 60 days**; flag any cohort outside that range.
4. **Liquidity buffer:** the median should be non-negative given the I-20 rule. A negative median signals a living-cost or units problem; investigate before using it.
5. **LCA medians** for 15-1252 at levels I and II should sit below the PERM medians in the current draft ($8,333 / $10,500 / $12,010 quartiles). Report the gap.
6. **Tuition semi-elasticity:** the sign must be negative in at least specifications 1 and 4. If not, stop and report before calibrating. *(Fired on November 23, 2026: specification 4 has the wrong sign and no first stage. Demand is now disciplined by the historical response, Task 11.)*

## What not to do

- Do not use FY2015–FY2022 employer fields for offer timing.
- Do not impute recommendation, filing, or offer dates.
- Do not merge SEVIS records across years on `INDIVIDUAL_KEY`.
- Do not commit raw or expanded SEVIS files.
- Do not use the SEVIS start-date shares or the I-20 buffer as anchor points, and do not apply retention fractions to the buffer.
- Do not estimate the logit scale s, or import a tuition elasticity to compute it; Task 11 does not need it.
- Do not fill retired `sim/`, `w/`, `d/` or `fr/` keys.
