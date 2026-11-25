# Empirical calibration of the timing model

**Decision on November 23, 2026 (updated the same evening).** The public records support the measured historical inputs and the treatment-timing reassessment. The specified tuition test for estimating enrollment demand fails, and SEVIS work-start dates equal authorization starts, so Task 10 stopped before fitting parameters and was retired. Task 11 replaced it with a pre-specified conditional evaluation that needs neither offer dates nor a tuition elasticity: a floor on the demand response from the 2008 entry estimate (Proposition 7) and results over the full range of the offer and self-financing shares. All Task 11 checks pass (below), and its outputs are final in block E of `paper/v2_numbers.tex`.

## What the public extracts measure

| Input | Verified coverage and result | Interpretation |
|---|---|---|
| OPT employment timing | 290,397 F-1 master's post-completion spells, program ends FY2007–14, taken from FY2006–14 files. Employment and authorization starts are identical in 290,390 spells. Four work starts precede authorization, two follow it and one is missing. Median program-end to authorization interval is 39 days. | These dates measure recorded starts. The offer, recommendation, application receipt, and decision dates are absent. Neither the conditional time to recorded work nor the two start-window frequencies bound the offer process at recommendation without additional assumptions. |
| Documented funds | 717,891 complete master's program records from FY2010–22 entry cohorts. Buffer quartiles are −$3,827, $2,164 and $10,117 in 2024 purchasing power. The share at or above the real initial fee is 1.69%. | Personal plus other funds less tuition and off-campus living costs at entry. School aid and on-campus work are shown separately. Subsequent spending, family transfers and credit at graduation are unobserved. The negative lower quartile precludes fitting an ordinary lognormal to the entire signed distribution. |
| CPT and change of status | In FY2022, 148,348 of 548,240 school memberships carried active CPT. Seven linked institutions and six unmatched campuses meet the early-CPT threshold. The seven institutions account for 685 memberships. FY2008–14 H-1B request rates were about 32.7% without a later observed STEM extension and 56.8% with one. | Repeated events collapse to one membership per person, campus and file. A person can attend multiple campuses. Neither group identifies a causal continuation effect. Requests include the specified status codes and count events visible on a linked student's records in the F-1 master's extract. An absent request can reflect incomplete follow-up. |
| Wage offers | FY2023–25, 12 quarterly DOL files, 424,448 distinct certified/ certified-withdrawn full-time H-1B filings at prevailing-wage levels I–II in the eight specified occupations. Position-weighted new-employment STEM monthly quartiles are $7,500, $8,833 and $10,142. Comparison median is $7,342. | Wage floor on a filing with at least one new position, weighted by all positions on that filing. FY-specific CPI-U adjustment uses calendar-year averages. Occupation and prevailing-wage level do not identify degree, actual hire or outside earnings. [DOL disclosure data](https://www.dol.gov/agencies/eta/foreign-labor/performance) |
| Tuition | Institution and state–year fixed effects, nonresident graduate enrollment. At least 20 nonresident graduate students on average across three complete baseline years, 2010–12. Usable tuition and enrollment through 2023, award outcomes through 2024. | Lag and lead joins require the specified calendar years. Tuition equals graduate out-of-state tuition and fees (TUITION7 + FEE7). State appropriations are F1B11 in the public GASB file, divided by reported FTE. An inapplicable FTE component contributes zero. Other missing components propagate. [NCES survey files](https://nces.ed.gov/ipeds/use-the-data) |
| Processing and decisions | USCIS SCOPS displayed six months at the 80th percentile for I-765 (c)(3) on November 23, 2026. The FY2024-through-August ordinary OPT median was 2.1 months. FY2022–25 C03B and C03C receipts, approvals and denials are in the aggregate release. FY2025 approval shares are 97.57% and 95.96%. | The case-time display reported neither a contemporaneous median nor p93. The national all-other-I-765 historical series covers a different population. Both normal dispersion fits consequently lack a matched percentile pair. Approvals divided by approvals plus denials measure decisions during the year. FY2025 sums four nonoverlapping quarters and takes Q4 pending stock. FY2022–24 annual files omit pending. [USCIS case times](https://egov.uscis.gov/processing-times/) · [USCIS decisions catalog](https://www.uscis.gov/tools/reports-and-studies/immigration-and-citizenship-data) |
| Income tax | Estimated 20.51% federal plus state tax for the position-weighted new-employment STEM sample (295,801 positions in the 50 states and D.C.). | Statutory approximation for a single 27-year-old at 2024 annualized wages. No treaty relief, federal deductions or FICA. State residence at the worksite and the resident single-filer schedule are assumptions. Federal ordinary brackets and PolicyEngine-US 2.153.1 state income taxes. The state-specific distribution uses 100 equal-position strata for the aggregate; wage-percentile cells are also available. [IRS Publication 519](https://www.irs.gov/publications/p519) · [PolicyEngine US](https://github.com/PolicyEngine/policyengine-us) |

## Validation checks

1. **Spell counts.** [Annual comparison](sevis_opt_check.csv) gives 28,049 spells versus 24,838 ICE participants in 2007 and 44,661 versus 77,619 in 2014. Numerators are graduation-fiscal-year spells in a retrospective extract. ICE counts calendar-year OPT participants. Ratios span 0.575–1.129 and are descriptive. Early CPT comparisons also mix calendars and units, with a 2022 ratio of 1.142. These ratios cannot be interpreted as coverage rates.
2. **Timing inequalities.** In all 57 cohort/field and pooled cells, the start-by-authorization share is no larger than the 30-day share, which is no larger than the share with a nonmissing start. The pooled values are 99.99897% and 99.99966%. The conditional work-start series after program end is computed as 1 − S(w)/S(0). The file also supplies unconditional survival from each origin and Greenwood standard errors. Authorizations with an end before the analysis origin are ineligible for that risk set. Censoring uses the authorization end; retrospective file labels are not release timestamps.
3. **Authorization-start interval.** Median intervals fall within 0–60 days for every graduation cohort. Maximum recorded unemployment days are available in just two spells, so the extract cannot measure unemployment duration.
4. **Buffer distribution.** Of 1,217,030 linked entry programs, 1,202,799 have positive reported tuition. Joint upper-tail trimming by entry cohort retains 1,199,197, of which 717,891 have an observed buffer. Before the final complete-case restriction, 806,724 have an institutional living cost and 176,753 use a state–year median. Cost is books plus off-campus room/board plus other off-campus expenses. Missing cost observations, financial components and missing deflators remain missing. Some FY2010 entrants precede the first academic-year cost file. Trim counts by field are recorded in [the flow file](liquidity_flow.json) and can overlap. The pooled median is positive.
5. **Wage check.** New-employment software developer monthly medians are $7,754 at level I and $9,550 at level II, respectively $2,746 and $950 below the earlier pooled PERM median of $10,500. Differences also reflect the composition of sponsors. [LCA summary](lca_entry_wages.csv)
6. **Tuition identification.** The enrollment fixed-effects slope is −0.00315 (clustered SE 0.00344, 7,282 observations/751 institutions) per $1,000. The public IV slope is +37.49 (SE 2,046.75, 3,346 observations/336 institutions), with a cluster-robust first-stage F of 0.000335. The two-year-ahead awards slope is +0.00021 (SE 0.00424). The stacked tuition-jump event coefficient at event time zero is +0.01364 log points. Scaled by the contemporaneous jump differential on the common price sample, the slope is +0.00264 (SE 0.00703). Event indicators and per-dollar slopes have different units and separate columns. The public IV fails the required sign check. FE-only logit-scale translations across three assumed shares and four financial groups are diagnostics. [Regression results](ipeds_tuition_elasticity.csv) · [Margin checks](ipeds_scale_diagnostics.csv)

## Linkage and institutional composition

The FY2004 and FY2006 archive members have equal byte lengths and **different** [SHA-256 hashes](sevis_hashes.json). The specified timing window starts with the FY2006 file. Within-file individual keys never cross file boundaries. The deterministic 1% adjacent-file student-key check yielded no complete matching fingerprints. A spell fingerprint includes birth country, first U.S. entry date, school, CIP, both program dates, and authorization start. Of 639,623 candidate fingerprints, 11,284 (1.76%) collide across individuals within at least one file. All 65,180 associated annual observations are excluded. Requiring complete unambiguous links leaves 490,770 distinct spells; the graduation-window restriction leaves 294,542. The authorization-window check leaves 290,397, unchanged by the work-start-gap check. Lack of a collision cannot establish perfect linkage. For subsequent STEM and status requests, the analysis links within-file person records in each FY2006–14 snapshot containing the same unambiguous spell fingerprint. For funds, the earliest available nonconflicting program observation uses the fingerprint without the authorization date. [Spell flow](sevis_flow.json) · [Key stability](sevis_key_test.csv)

Normalized school and state matches precede a conservative, same-city, same-state fuzzy pass with threshold 92 and unique winners. The 200 largest school/campus records have a separate review file. 269,265 of 290,397 spells match an IPEDS institution (92.72%). Ambiguous campuses remain unresolved. The [school crosswalk](sevis_unitid_crosswalk.csv) and [school-year CPT summary](sevis_cpt_day1.csv) contain institutional aggregate information. The field mapping uses unambiguous NCES lineages and dated cohort codes with the January 2022 additions. The September 2008 six-digit list supplies the first-year membership; subannual changes between the April rule and the September documentation are unresolved. The pooled timing and funding statistics include unresolved field codes. [2022 designation notice](https://www.govinfo.gov/content/pkg/FR-2022-01-21/pdf/2022-01188.pdf)

Table 5 reconciles nationally to 38,271 and 59,531 nonresident awards. Among Unclassified schools in 2019, 13.85% of awards are in programs first observed after 2014 and 5.55% are at for-profits. Among all schools, 1,900 awards (3.19%) belong to cells whose initial year contained zero awards, so their baseline nonresident share was undefined. A separate category keeps both annual denominators intact. All control, Carnegie and program-composition blocks sum to 100% before rounding. [Institutional breakdown](ipeds_breakdown.csv)

## Reproduction

Use Python 3.12 and [the pinned analysis dependencies](../scripts/v2/requirements.txt). First construct the original repository's national and institution panels with its existing pipeline. Supply the Observatory ZIP at `research_audit_2026-10-27/data/sevis/clean_OPT_Observatory_data_and_docs_Jan26_update.zip`, the annual ICE participation PDF, the archived designation notices and the existing calibration inputs. From the repository root run the following modules in order. The source folder, annual reductions, person-level records, case-level wage draws and institution-year regression panel remain local.

```sh
python scripts/v2/sources.py
python scripts/v2/wages.py
python scripts/v2/ipeds.py
python scripts/v2/sevis_stage.py
python scripts/v2/spells.py
python scripts/v2/crosswalk.py
python scripts/v2/sevis_moments.py
python scripts/v2/institutions.py
python scripts/v2/official.py
# In a separate environment with policyengine-us==2.153.1, us, pandas and pyarrow
python scripts/v2/taxes.py
# Back in the analysis environment
python scripts/v2/validate.py
python scripts/v2/registry.py
python scripts/07_production_v2.py
```

The last command writes the decision and exits 2 before estimation for these data. Its inputs and [reasons](production_status.json) are preserved. The NCES 2024 single-file enrollment and charge URLs failed, and the full provisional archive timed out on both bounded requests. The partial archive is excluded. The complete 2024 awards series remains usable. The rule review covers the October proposal and its CPT passages. [Rule text concordance](rule_cpt_mentions.md)

The manuscript and mathematical checks can be rebuilt independently of the stopped fit.

```sh
python theory/v2/check_v2.py
python paper/build_frontier.py --print
python paper/check_v2_numbers.py --list
cd paper
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

The proposed early-offer frequencies lie above the grid maximum of 0.95. The three assumed residual-cash medians ($541, $1,082 and $1,623) lie below its $2,000 minimum. Expanding the grid would permit drawing those coordinates, but would leave offer timing and price response unidentified. A future production calibration needs a defensible demand design and offer/recommendation timing, or a separately specified exercise conditional on explicit behavioral assumptions. Current-month p50 and p93 remain unavailable. Scales, policy effects, welfare, MVPF, and break-even fraud shares are consequently unfilled. Historical entry and duration response estimates remain independent validation targets.

**Build verification.** The full PDF has 30 pages, 13 tables in the main text, one appendix table and three vector figures. The LaTeX and BibTeX logs have no warnings or undefined references. All 24 mathematical checks pass, including central differences on either side of the hiring deadline and at equality. Of 181 registry entries, 115 remain provisional (111 simulation entries and four unresolved calibration entries). Zero provisional entries enter the compiled manuscript. The two author-specific notes remain visible. All figures and all 30 rendered pages were inspected.

## Task 11: conditional evaluation (final)

Specification: `theory/v2/data_extraction_spec.md`, Task 11. Implementation: `theory/v2/task11_conditional.py --write --final`. Outputs: [frontier grid](frontier_grid.csv), [scenarios](task11_scenarios.csv), [floor grid](task11_floor_grid.csv), [metadata](task11_meta.json).

| Result | Value |
|---|---|
| Floor on the fall in demand (headline, β = 0.75, γ = 0, six undiscounted years per H-1B request) | 1.93 log points, a 1.91% fall (95% interval 0.29–3.58 log points) |
| Same floor under the baseline continuation / OPT window only | 2.43 / 3.91 log points |
| Same floor with the balanced-cell entry estimate (0.0379) | 0.58 log points |
| Lose OPT access, mid scenario (o = 0.5, ν = 1.69%, π_w = 0.5) | 24.6% (price 0.01%) |
| Lose OPT access over the benchmark bracket o ∈ [0.30, 0.75] | 34.4% to 12.3% |
| MVPF of upfront collection, mid (ω = 1 / ω = 0) | 2.36 / 0.30 |
| MVPF over the benchmark bracket (ω = 1 / ω = 0) | 1.55–3.35 / 0.24–0.37 |
| OPT window only (access / price / hold-up / MVPF) | 33.3% / 8.8% / 0.11% / 1.88 |
| Deferred payroll design at equal net revenue (ω = 1 / ω = 0) | 1.00 / 0.20 |

**Continuation (baseline account).** Γ(H) = h(H) · (λ_level / λ_rand) · a · Σ_{m=0}^{71} δ^{H+m}, δ = 1.05^(−1/12): SEVIS change-of-status request rates (post-selection for FY2008–14 cohorts), scaled by the DHS weighted-selection ratio for each LCA draw's wage level (15.29/29.59 = 0.52 at level I, 30.58/29.59 = 1.03 at level II), the FY2025 H-1B initial-employment approval rate (97.2%, USCIS H-1B Employer Data Hub), and six years discounted at 5% a year to the OPT start. It averages 20.5 months per prospective user, 65% of the six-undiscounted-year value (31.7 months), which the floor uses as its upper value.

**Inputs 3–7.**

| # | Input | Result | File |
|---|---|---|---|
| 3 | OPT take-up per 100 scheduled F-1 master's programs | 62.00 (FY2007–14) → 65.26 (FY2015–22); 68.00 in FY2015–19. Take-up rose, so Proposition 7 needs no rescaling. The script reproduces the FY2007–14 counts of `historical_inputs/sevis_within_release.tsv` exactly. | [task11_takeup.csv](task11_takeup.csv) |
| 4 | Era wages | LCA wage levels exist from FY2017: STEM new-position medians $7,678 (FY2017) and $8,849 (FY2018), 2024 dollars; FY2009–16 LCA files omit the level field. Valuing 2008 months at current wages ($9,097 mean) overstates the extension's worth and lowers the floor. | [historical_inputs](historical_inputs/README.md) |
| 5 | H-1B cap dates | FY2007–18 calendar; caps filled late in FY2010–13 | [h1b_cap_calendar.tsv](historical_inputs/h1b_cap_calendar.tsv) |
| 6 | Balanced-cell entry estimate | 0.0379 (SE 0.0514) on institution × CIP cells observed every year 2004–14, vs 0.1269. Floors are reported with both in the paper. | [balanced_entry_did.tsv](historical_inputs/balanced_entry_did.tsv) |
| 7 | Control-group switching | ln(nonresident/domestic) awards in 771 never-listed fields rose 0.129 (bootstrap SE 0.047) above the 2004–07 trend in 2008–14: no sign of students leaving control fields. | [task11_control_switching.csv](task11_control_switching.csv) |

**Checks (spec 11.7).** `python scripts/task11/verify_task11.py` passes 146 of 146. It does not import the implementation: it recomputes the winsorized mean wage, extension share, approval shares, tax rate and 2008 estimate from the raw extracts, reproduces the closed-form floors, all 1,323 frontier rows (exactly, and within 0.0004 points of 100(1−o)(1−ν)(1−π_w); 99.999% of draws clear every filing route at baseline), every scenario component, the deferred design (equal net revenue; MVPF = 1), payroll capacity, deadline risk and monotonicity, and checks the Proposition 7 assumptions above. `theory/v2/check_v2.py` passes 47 of 47. `scripts/v2/registry.py` now also writes `lca/stem-mean` (winsorized at p99.5; a few filings report wages in the wrong unit, up to $32 million a month), `sevis/rx-stem`, `sevis/pf-zero`, `sevis/other-p50` and `sevis/tuition-p50`, and reproduces every other key unchanged.

```sh
python scripts/task11/takeup_eras.py
python scripts/task11/control_switching.py
python scripts/v2/registry.py            # from scripts/v2
python theory/v2/task11_conditional.py --write --final
python scripts/task11/verify_task11.py
python paper/build_frontier.py
```

## Frictions phase and revision B–D (November 23–24, 2026)

**Institution-level entry (`frictions/p1_*.csv`; `scripts/frictions/inst_panel.py`, `inst_did.py`, `inst_did_es.py`).** First-major master's awards are summed by institution and year (ICPSR V1 completions files, 2004–19), so movements of programs between CIP codes within a school cancel. Exposure is the 2004–07 share of an institution's nonresident master's awards in 2008-list fields (1,410 institutions; mean 0.158; 894 with at least ten pre-period awards). With institution and state-year fixed effects and institution clusters, the log nonresident share rises 0.323 (SE 0.079) at full exposure over 2004–14 and 0.296 (SE 0.086) over 2004–19; pre-trend tests give p = 0.33 (all) and 0.46 (≥10 awards). asinh counts fail the pre-trend test (p = 0.004): exposed institutions were losing nonresident and domestic students in 2004–07. The effect is relative: domestic asinh awards fall 0.297 (SE 0.064) in the state-year specification, while Poisson domestic counts are flat. The 2011–12 additions show no robust effect. `p1_pretrend_tests.csv` stores the joint F-tests.

**SEVIS timing tests (`frictions/fx_delay.csv`, `p2_*.csv`; `scripts/frictions/`).** Program-level sample: F-1 master's programs scheduled to end in their release FY, FY2014–22 (1,025,291 programs, 195 countries, 103 graduation months). Home-currency shocks use IMF end-of-month rates (`frictions/raw/`, git-ignored mirror) over the six months before graduation; multiple-rate regimes are excluded (1.5% of programs). A ≥15% depreciation reduces starts more than 60 days after program end among authorized graduates by 1.45 pp (SE 0.43), 3.10 pp (SE 0.70) with country × FY effects; the 12-month lead is null and the 12-month lag reverses sign (+1.81 to +2.31 pp). Take-up does not respond once country × FY effects or country trends are included. Interactions with the leave-school-out delay index fail the lag placebo, as do I-20 buffer interactions (`p2_liquidity_delay.csv`); neither is used.

**External benchmarks (`frictions/bench_external.csv`, `bench_opendoors_graduate_funding.csv`).** Offer share bracket o ∈ [0.30, 0.75] (SED 2024 temporary-visa doctorates 72.5%; CMU MSCF 2025 78%/72%; NACE 2026 bachelor's >40% scaled by international/domestic employment 44.6/62.1). Self-financing bracket ν ∈ [0.017, 0.60] (I-20 documented share; Open Doors 2024/25 family funding 59.2%). Wages: LCA STEM median $106k/yr vs NSCG 2023 non-citizens ≤29 all-occupation median $75k.

**Fee-shock designs (`fees/`; `scripts/fees/`).** Australia's 485 fee doubling (1 March 2026), its July 2026 student-visa tiers, the UK 2024 health surcharge, the US $100k H-1B payment and the 2024 I-765 fee change were all rated "fails" as causal anchors (`fees/phaseA_summary.csv`); the Australian nationality-month panel stays local.

**Sensitivity rows (Task 11, block E keys `cond/x-*`).** At the mid scenario: the OPT-window account gives access loss 33.3% (price 8.8%, hold-up 0.11%) and MVPF 1.88; six undiscounted years give 24.6% and 2.72; an entry wage at the NSCG median (LCA draws rescaled by 0.708) gives 25.3% (price 0.7%) and 1.95; $100,000 or $103,265 per H-1B request gives 24.7% and 2.33. Liquidity exclusion is access less price less hold-up. Under unrationed pricing with the fee absorbed by schools, the enrollment floor is 2.58% (0.77% on continuously reported programs). `scripts/task11/verify_task11.py` reproduces every key independently (135 checks); `theory/v2/check_v2.py` checks Proposition 3(e) numerically (45 checks).

**Institution event studies.** `scripts/frictions/inst_did_es.py` (share, triple difference, asinh nonresident) and `--extra` (asinh domestic, Poisson nonresident) write `frictions/p1_event_study_robust.csv` and `frictions/p1_pretrend_tests.csv`. The share passes the pre-trend test (p = 0.33 all, 0.46 larger institutions); every count outcome fails it.

**Key export.** `scripts/frictions/export_keys.py` writes block F of `paper/v2_numbers.tex` from the CSVs above.
