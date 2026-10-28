# Data feasibility audit: international education, OPT, and institutional finances

Audit date: October 27, 2026. Scope: public data relevant to the proposed research, targeting observations from 2010 through 2026. This is a source acquisition and feasibility audit, not a harmonized estimation dataset or a paper revision.

## Decision

The downloaded material supports building an institution–program–degree–year panel and auditing heterogeneous university responses to historical work-rights changes. It does not identify the welfare cost of authorization uncertainty or canceled student–employer matches. Public annual data cannot substitute for missing application, adjudication, offer and financing dates.

A complete 2010–2026 panel has NOT been obtained. There are both publication lags and retrieval gaps. Some files listed in the NCES catalog returned HTTP 404 at their download endpoints. That is a failed retrieval, not proof that the underlying data were never collected or released. The attempt logs preserve the distinction.

## Actual downloaded coverage

| Source/module | Files or observations acquired | Last observation represented | Important limits |
|---|---|---|---|
| IPEDS directory (HD) | 15 annual files, 2010–2024, plus dictionaries | Directory year 2024 | Institutional changes and campus reporting require crosswalks. |
| IPEDS completions (C_A) | 15 annual files, 2010–2024, plus dictionaries; 4,370,075 raw rows | Awards July 2023–June 2024 in C2024_A | Includes aggregate CIP rows and multiple-major categories. Do not sum every row. |
| IPEDS fall enrollment (EF_A) | 14 annual files, 2010–2023, plus dictionaries; 1,802,341 raw rows | Fall 2023 | Repeated totals, levels and attendance categories; not a comprehensive program-level enrollment panel. |
| IPEDS academic-year charges (IC_AY) | 14 annual files, 2010–2023, plus dictionaries | File year 2023 | Published charges are not individual net tuition or financial resources. |
| IPEDS public-finance (F1A) | FY2009/10–FY2022/23: 14 data files and dictionaries | Fiscal year ending 2023 | Accounting definitions, parent/child reporting and restrictions on funds matter. |
| IPEDS private nonprofit finance (F2) | FY2009/10–FY2022/23: 14 data files and dictionaries | Fiscal year ending 2023 | Do not pool unharmonized FASB and GASB fields. For-profit F3 files are outside this initial public/nonprofit design. |
| IPEDS response/imputation flags | 15 annual files, 2010–2024, plus dictionaries | File year 2024 | Needed to distinguish reporting status and parent/child arrangements; item imputation flags also remain in raw files. |
| Open Doors | Six distinct historical workbook datasets; academic level, funding, fields, leading institutions, total enrollment, origin × academic level. Also historical/current Fast Facts PDFs. | Academic year 2024/25 | Tables contain historical years before 2010, retained intact. Leading institutions are selected rankings, not a census panel. |
| OPT Observatory cleaned SEVIS release | Complete public ZIP downloaded: 1,994,296,136 compressed bytes; 24,880,681,289 bytes of non-metadata content when expanded | Annual files through FY2022 | Requested FY2010–2022 files present; earlier files retained because the source is one archive. No FY2023–2026 file in this archive. |
| Official ICE OPT/STEM/CPT annual table | 2007–2024 PDF, plus 2024 SEVIS report | Calendar year 2024 | Distinct series for employment-start timing and EAD issuance; not interchangeable with Open Doors participation stocks. |
| Policy documentation | 2016 STEM list and final rule, 2022 additions, October 2026 proposed fee text, IPEDS release documentation | Policy/publication dates through 2026 | Policy documents do not supply observed post-implementation outcomes. |

There are 101 IPEDS data ZIPs and 101 matching dictionary ZIPs. All are retained in their original downloaded containers under `data/ipeds/<file year>/`. The entire acquired source collection is approximately 2.30 GB, including the compressed microdata. It is not necessary to expand the 24.88 GB microdata archive for column selection or annual processing.

Open Doors' 2025/26 findings are scheduled for release November 16, 2026, after this audit. The NCES catalog lists some newer files, including C2025_A, but those files were not successfully retrieved here. Neither forecasted values nor interpolated values were inserted. [Open Doors announcement](https://opendoorsdata.org/open-doors-2026-annual-data-release/); [NCES catalog](https://nces.ed.gov/ipeds/datacenter/DataFiles.aspx?gotoReportId=7&surveyNumber=3&year=-1).

## Verification completed

1. Downloaded ZIPs were checked as valid archives; SHA-256 fingerprints and source URLs were recorded. Every non-metadata member of the large SEVIS archive was read fully, validating ZIP CRCs and computing individual content hashes. The 18 annual CSV members have distinct hashes. The archive includes 2004 and 2006–2022, not 2005 or 2023.
2. All 101 IPEDS data files were parsed. Keys were checked as UNITID for one-record-per-school modules, UNITID × EFALEVEL for enrollment, and UNITID × CIPCODE × AWLEVEL × MAJORNUM for completions. There are zero duplicate rows under these module-specific keys. This does not certify historical institutional comparability.
3. All 101 dictionary files were parsed, yielding 9,704 variable-definition entries. Definitions are saved for harmonization; identical field names have not been assumed to imply identical meanings across years.
4. The first three tuition files, IC2010_AY–IC2012_AY, contain an extra trailing empty CSV field. A naive parser incorrectly shifts UNITID into the index. The audit detects and removes only verified extra empty fields in its parsed view. Raw ZIPs remain unchanged. UTF-8/BOM and legacy encodings are detected explicitly.
5. The Open Doors workbook inventory records actual sheet titles and year labels. One overall-enrollment sheet still has “1949-2023” in its tab name but contains data through 2024/25; coverage comes from cells, not tab labels. Broad-level counts reconcile to reported totals within a 0.000001-person numerical tolerance (one Excel total has a floating-point representation error).
6. SEVIS column presence was inspected in FY2010, FY2016 and FY2022. A nonrandom first-10,000-row sample checks whether selected columns contain values; it is explicitly not a population missingness estimate. No personal records are reproduced in the reports.

The audit has not yet reconciled every IPEDS total with published national tables, built a historical UNITID crosswalk, validated every financial variable's economic meaning, or deduplicated longitudinal SEVIS histories. Those remain required before estimation.

## Decisive SEVIS restrictions

The downloaded headers include scheduled program dates, authorization dates, employer dates and declared funding fields. They do not provide documented I-765 receipt/adjudication dates, offer dates, planned starts, withdrawals, premium-processing assignment or employer financing commitments. The difference between authorization start and program end is therefore **not processing delay**.

The current repository warns that employer records are paired with authorization periods incorrectly from FY2015 onward. This prevents reliable inference about which employer employed a person during a specific authorization period. Cross-year person IDs are not persistent, and records can contain histories rather than one current-year spell. Annual rows must not be treated as distinct annual students. Scheduled program end is not independently confirmed graduation. Declared personal funds are not measured liquid wealth. [Current repository](https://github.com/Institute-for-Progress/OPT-observatory); [dictionary](https://raw.githubusercontent.com/Institute-for-Progress/OPT-observatory/main/data/data_dictionary.md).

The archive is labeled January 2026; separately saved current repository documentation includes the later employer-pairing warning. Use the current warnings alongside the archived data. The repository README mentions `supporting_data.zip`, but the retrieved repository tree does not contain that archive. The SEVIS–IPEDS crosswalk discussed in earlier research was therefore **not independently acquired** in this audit. School names, cities and ZIPs permit a proposed linkage exercise, not an already verified link.

These restrictions still allow carefully specified school/degree authorization aggregates after a deduplication and cohort audit. They do not support the proposed individual match-cancellation design.

## Measurement and linkage rules

- Keep fiscal year, academic year, calendar year, collection year and publication date separate. A FY2022 file is not necessarily a clean graduation cohort of 2022.
- IPEDS U.S. nonresident classification is not F-1 status. The remaining recipients are not synonymous with native-born students. Open Doors uses a separate survey universe.
- OPT is post-enrollment activity: a national OPT count divided by the current year's international enrollment is not a cohort transition probability.
- The two official ICE annual series must remain separate. OPT and STEM counts overlap in unique SEVIS IDs; their sum can exceed the unique-person total.
- Finance reporting can be consolidated across campuses while enrollment/completions are campus-specific. Parent/child adjustments precede any institutional ratio.
- Endowment assets are not unrestricted cash. Tuition dependence and operating margins measure exposure, not an identified financing constraint. LCA wages would not identify employer surplus.
- Retain zeros, missingness and imputation flags separately. Program absence can mean not offered, no awards, nonresponse or a code change; do not create zero cells indiscriminately.
- Reconstruct dated STEM eligibility. A 2016 list was downloaded, but a verified pre-reform list and historical additions are still needed to separate always-eligible from newly eligible programs. The 2012 regulations.gov file returned 403. CIP revision crosswalks still require acquisition/validation before a 2010–2024 harmonized program panel can be certified.

## Access gaps and next work

**Retrieval gaps:** EF2024A, IC2024_AY, FY2023/24 finances and targeted 2025 files returned 404 at both tested filename cases. C2025_A is catalog-listed, so record it as “listed but not retrieved,” not “unreleased.” No targeted 2026 annual files were obtained. Preserve the endpoint errors in `audit/all_download_attempts.json`.

**Research-access gaps:** an institution × origin × year Open Doors census is not obtained from the public historical tables. Authorization application/decision dates and linked offers require administrative access, FOIA feasibility assessment or partner universities. No access application or message has been sent.

**Estimation readiness:** historical code mapping, institution linkage, finance harmonization, sample definition, treatment support and external replication checks come before estimating a coefficient. This audit recommends the next design; it does not report a causal result.

## Research decision

Proceed with a public-data replication and extension of historical STEM work-rights changes: relative nonresident degree production, program composition and institutional reallocation, with pre-policy financial exposure as heterogeneity. Start with a 2010–2019 master's-program pilot and keep later years for distinct descriptive/robustness work. Do not market a standard 2016 event study as novel: the literature review identifies direct competitors.

The timing-and-financing paper remains a conditional research objective. Its causal version requires linked application, decision, job-offer and financing dates plus a defensible source of variation. Without them, theoretical timing results can be developed, but empirical welfare claims should remain bounded and explicitly model-dependent.
