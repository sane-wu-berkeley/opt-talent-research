# Historical inputs for the OPT model

**November 23, 2026.** Three results bear on the next calibration. The calendar-aligned SEVIS/IPEDS ratio is **53.97 recorded post-completion OPT authorizations per 100 nonresident master's awards**, counting each authorized program once in its scheduled-end fiscal-year release. Filed Level I–II wage offers are directly measurable for **FY2017 and FY2018**. The historical entry estimate falls from **0.1269 to 0.0379** when every institution–field pair must appear throughout 2004–14. The confidence interval for the change includes zero. These estimates are independent reconstructions from the public records.

## 1. How frequently is post-completion OPT recorded?

| Scheduled program end, federal FY | Authorized F-1 master's programs | IPEDS nonresident master's awards, AY ending in the same year | Recorded authorizations per 100 awards |
|---|---:|---:|---:|
| 2007 | 34,766 | 68,542 | 50.72 |
| 2008 | 39,846 | 73,282 | 54.37 |
| 2009 | 40,063 | 80,561 | 49.73 |
| 2010 | 44,694 | 82,312 | 54.30 |
| 2011 | 48,215 | 87,038 | 55.40 |
| 2012 | 50,357 | 89,794 | 56.08 |
| 2013 | 54,007 | 95,322 | 56.66 |
| 2014 | 60,537 | 104,574 | 57.89 |
| **Pooled** | **372,485** | **681,425** | **54.66** |

**Calendar choice.** The fiscal-year numerator covers scheduled program ends from October 2006 to September 2014. IPEDS covers July 2006 to June 2014. Grouping SEVIS records by the July–June academic year and matching the full IPEDS window gives **367,797 / 681,425 = 53.97 per 100**. This is the preferred cross-source moment. Pooling sums the counts before division. [Annual results and both calendars](sevis_within_release.tsv) · [IPEDS reporting period](https://nces.ed.gov/statprog/handbook/ipeds_surveydesign.asp)

**Construction.** For each F-1 master's program in the annual SEVIS release corresponding to its scheduled end fiscal year, count one authorization if any record has post-completion OPT and a nonmissing OPT authorization start. Records with repeated employers, later jobs, or multiple starts contribute once per release-local person ID, school and program dates. A job record is unnecessary. Fiscal-year counts based on distinct authorized person IDs give 372,481, four fewer than the program count. The IPEDS measure sums first-major, award-level-7 nonresident degrees across six-digit fields. The field sums reproduce the independent all-field total at every reporting institution in each year. [OPT Observatory source and data dictionary](https://github.com/Institute-for-Progress/OPT-observatory) · [NCES definitions](https://nces.ed.gov/IPEDS/use-the-data/student-cohorts-and-subgroups)

**What the ratio measures.** IPEDS includes nonresident students on several visa statuses and counts conferred degrees. SEVIS records the scheduled end of an F-1 program. Program completion, visa status at conferral, and eventual authorization for each actual graduate cannot be linked from these extracts. A later-recorded authorization can also escape the cohort-year snapshot. The ratio therefore supplies a scale for observed participation. It does not identify the probability that an actual F-1 master's graduate eventually takes up OPT. Among the 600,799 scheduled F-1 master's programs observed in their own fiscal-year release, 372,485 had an authorization (62.00%). That comparison changes the denominator and answers a different question. [SEVIS variable definitions](https://github.com/Institute-for-Progress/OPT-observatory/blob/main/data/data_dictionary.md)

**Why the timing sample yields 40.29.** The existing multi-release timing sample requires complete cross-year linking fields and rejects ambiguous spell signatures. It also requires the authorization start to fall between 90 days before and 150 days after the scheduled end. Collapsing its 290,397 fiscal-cohort spells to one count per program signature gives 274,535, or 40.29 per 100 awards (40.09 using July–June). In the broader fiscal-cohort count, only 301,787 of 372,485 authorized programs have an authorization record with all the cross-release linking fields. The samples also differ in which releases contribute records. Removing the timing window within the linked sample gives 278,460, or 40.86 per 100. Its employer-date check removes zero additional programs in this window. The 40.29 and 54.66 figures measure different coverage and do not establish statistical bounds. [Linked counts](opt_authorization_ratios.tsv) · [Linkage checks](opt_linkage_sensitivity.tsv)

## 2. Historical entry wages and H-1B cap timing

Monthly medians below are in **2024 U.S. dollars**. LCA columns give the lower endpoint of the employer's offered pay range on full-time H-1B filings with a recorded prevailing-wage level of I or II. The first column weights all requested positions. The second weights only reported new positions. The last column is a separate series of prevailing-wage determinations issued for H-1B purposes, one observation per determination.

| Fiscal year | LCA offers, all occupations and positions | LCA offers, new positions in three STEM occupation groups | Prevailing-wage determinations, all occupations |
|---|---:|---:|---:|
| 2009 | Unavailable | Unavailable | Unavailable |
| 2010 | Unavailable | Unavailable | $5,428 |
| 2011 | Unavailable | Unavailable | $5,294 |
| 2012 | Unavailable | Unavailable | $5,366 |
| 2016 | Unavailable | Unavailable | $5,159 |
| 2017 | $7,635 | $7,678 | — |
| 2018 | $8,181 | $8,849 | — |

DOL's legacy and iCERT FY2009 LCA files and its FY2010–12 and FY2016 LCA workbooks omit the wage-level field. The separate prevailing-wage files measure the government-determined wage for employers requesting a determination. Their worker and employer composition can differ from the LCA population. DOL's FY2010 prevailing-wage disclosure starts January 20, 2010. A dash in the last column means the auxiliary series was unnecessary for that year. [DOL disclosure catalog](https://www.dol.gov/agencies/eta/foreign-labor/performance) · [File headers by year](wage_schema.tsv) · [Source files and hashes](dol_source_manifest.tsv)

The all-position medians use 688,028 requested positions on 368,099 filings in FY2017 and 775,768 positions on 405,759 filings in FY2018. The corresponding nominal monthly medians are $5,966 and $6,549. Restricting directly to new positions across **all occupations** gives $7,440 and $7,990 in 2024 dollars. Within wage levels, the all-position medians were $6,932 and $8,485 for Levels I and II in FY2017, and $6,712 and $8,640 in FY2018. Changes in the mix of levels contribute to the change in the pooled median.

The three STEM groups are software developers, computer systems analysts and electrical engineers, identified using period-appropriate SOC codes. A standalone data-scientist code cannot be carried back into this comparison without including other occupations. A job's prevailing-wage level is observable here. The worker's degree, OPT status, actual hiring and realized earnings are unavailable in the LCA record. The STEM new-position estimates use 144,307 and 160,044 positions, respectively. Across all occupations, six FY2017 and five FY2018 otherwise usable cases lack a usable new-position count within the reported position total. Only the new-position-weighted series excludes them on this basis. [BLS SOC classification](https://www.bls.gov/soc/2018/soc_2018_manual.pdf) · [Counts and coverage](wage_coverage.tsv)

The extraction retains certified and certified-withdrawn cases, provides an additional weighting comparable to the project's modern series (all positions on filings with at least one new job), and checks unique case IDs. Conversion uses 2,080 hours, 52 weeks, 26 biweekly periods or 12 months per year, and the annual CPI-U for the fiscal year's calendar-year label. The weighted quartile is the lowest value at which cumulative position weight reaches the target fraction. Each reported quantile passes an independent rank check. [Occupation groups, wage levels, nominal and real wages](wage_distributions.tsv) · [BLS annual CPI-U](https://www.bls.gov/regions/mid-atlantic/data/consumerpriceindexhistorical_us_table.htm)

### H-1B cap dates

Each year names the cap for employment in that fiscal year. Calendar dates are the dates by which sufficient petitions had been received. For years that filled in the opening week, a notice may establish sufficiency only as of a specified day. These dates alone do not determine selection probabilities or a particular graduate's eligibility.

| Cap FY | Regular cap reached by | U.S. advanced-degree exemption reached by |
|---|---|---|
| 2007 | May 26, 2006 | July 26, 2006 |
| 2008 | April 2, 2007 | April 30, 2007 |
| 2009 | April 5, 2008 | April 5, 2008 |
| 2010 | December 21, 2009 | July 9, 2009 |
| 2011 | January 26, 2011 | December 22, 2010 |
| 2012 | November 22, 2011 | October 19, 2011 |
| 2013 | June 11, 2012 | June 7, 2012 |
| 2014 | April 5, 2013 | April 5, 2013 |
| 2015 | April 7, 2014 | April 7, 2014 |
| 2016 | April 7, 2015 | April 7, 2015 |
| 2017 | April 7, 2016 | April 7, 2016 |
| 2018 | April 7, 2017 | April 7, 2017 |

**Timing in the model.** For FY2008, the regular pool reached its threshold April 2 and USCIS admitted filings on both April 2 and 3. For FY2009, GAO's Figure 3 reports April 5 for both thresholds from DHS records. USCIS explicitly kept both filing pools open through April 7 and announced the result April 8. A model of whether an employer could still submit should use April 7. For FY2010, July 9 is the advanced-degree threshold in the retrospective DHS series. A U.S. master's graduate could still compete for a regular-cap slot. FY2014's April 5 closure preceded the April 7 lottery. The machine-readable calendar gives each year's sources, regular-cap announcement date and last regular filing when explicit in the cited notice. [Annual calendar with sources](h1b_cap_calendar.tsv) · [GAO Figure 3](https://www.gao.gov/assets/a314508.html) · [FY2009 USCIS notice](https://assets.aila.org/files/7045edef-e76a-41e3-9d89-c1f04af4311f/08040830.pdf) · [FY2014 USCIS notice](https://content.govdelivery.com/accounts/USDHSCIS/bulletins/748d24)

## 3. Entry effects among continuously reported master's programs

| Sample, 2004–14 | Institution–CIP pairs | Six-digit fields | Entry DiD | CIP-clustered SE | 95% CI |
|---|---:|---:|---:|---:|---:|
| Original national benchmark | 40,770 | 764 | 0.1269 | 0.0551 | [0.0189, 0.2349] |
| All programs, restricted to the fields surviving the balance check | 40,390 | 708 | 0.1005 | 0.0531 | [−0.0036, 0.2045] |
| Programs observed in every year | 18,080 | 708 | **0.0379** | **0.0514** | **[−0.0629, 0.1388]** |
| First-major counts only, programs observed every year | 18,080 | 708 | 0.0343 | 0.0515 | [−0.0667, 0.1352] |
| Programs reporting positive total awards every year | 14,649 | 646 | 0.0480 | 0.0519 | [−0.0536, 0.1496] |

The treated fields gained eligibility in 2008, 2011 or 2012. Controls were unlisted through 2014. The original estimator compares each treated cohort's change from the last pre-entry year with the corresponding change for controls. It pools years zero through six after entry or through 2014, whichever comes first, weighting each cohort–year by its treated-field count. The outcome is the inverse hyperbolic sine of national nonresident master's completions in a field. An estimate in these units has no common percentage interpretation near zero.

The restricted sample requires the same institution and literal six-digit CIP to be observed at the master's level in all eleven years. Actual reported zeros are retained. Each included institution–CIP pair supplies all eleven observations. After combining reported major orders as in the benchmark, the restriction leaves 198,880 cell-years in 220 treated and 488 control fields. Counts are summed to national fields before the outcome transformation, preserving the original unit and estimator. Unrestricted sums reproduce the deposited counts for every available field–year. A check restricted to unchanged, unambiguous CIP-2000/CIP-2010 codes retains the same balanced sample. [Estimates and paired comparisons](balanced_entry_did.tsv) · [Support by cohort](balanced_entry_support.tsv) · [ICPSR V1 deposit](https://www.openicpsr.org/openicpsr/project/248186/version/V1/view)

The decline of **0.0890** decomposes into 0.0264 when 56 entire fields drop out and 0.0626 when intermittent programs are removed within the surviving fields. Paired inference uses the difference of the two influence scores within each CIP, retaining their covariance. The 95% interval for the full change is **[−0.1862, 0.0083]** (two-sided p = 0.073), and for the within-common-fields change it is [−0.1497, 0.0246]. The estimates fall for all three cohorts, from 0.1121 to 0.0313 (2008), 0.2318 to 0.0864 (2011) and 0.1324 to 0.0410 (2012). [Cohort estimates](balanced_entry_cohorts.tsv)

**Interpretation.** The headline magnitude depends substantially on programs that do not appear under the same code throughout the window. The restriction removes both genuine entries or closures and programs that change reporting codes. An incumbent eligible program can still receive students reclassified from another code. In addition, eleven-year survival is determined partly after treatment. Distinguishing strategic relabeling from new educational capacity would require program histories or administrative code-change records. For model validation, the 0.1269 all-program contrast and the 0.0379 continuing-program contrast discipline different margins.

## Reproduction

From the repository root, use the project's Python 3.12 empirical environment with the dependencies in `scripts/v2/requirements.txt` and `requests`. The existing stage-1 eligibility and ICPSR classification files, the local ICPSR V1 deposit, the staged SEVIS DuckDB and the NCES archives are the inputs. The SEVIS stages are `scripts/v2/sevis_stage.py` and `scripts/v2/spells.py`. The classification builders are `scripts/01_eligibility.py` and `scripts/icpsr_inputs.py`. The original source archive and analysis inputs are identified in the [local checksum manifest](local_sources.tsv).

```sh
python scripts/historical_inputs/dol_files.py
python scripts/historical_inputs/historical_wages.py
python scripts/historical_inputs/cap_dates.py
python scripts/historical_inputs/entry_and_takeup.py
python scripts/historical_inputs/verify.py
```

Large workbooks, agency notices and record-level inputs stay in the local data directories. The TSVs contain aggregate results, schemas, sources or checksums. The extraction scripts operate independently of the manuscript and Task 11.
