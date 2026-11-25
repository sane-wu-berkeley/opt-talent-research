# Source verification: *Paying before the Job Offer* (v1.0 working paper)

Checked November 24–25, 2026; legal status is as of November 25, 2026.

**Outcomes:**

* **Verified:** the original document or authoritative record was inspected and supports the
  citation and the claim.
* **Partially verified:** part of the claim was confirmed from the original, or the original was
  seen only through an index excerpt.
* **Unverified:** the original was not inspected in this audit.
* **Not applicable:** an assumption rather than a sourced fact.

A failed tool call or an unreachable dataset was never counted as verification. Search-engine
snippets alone were not counted as verification.

## 1. Summary (updated for R5, November 25, 2026)

R5 rechecked every source that R4 left unverified. Where §2–5 below (written at R4) still say
"Unverified" for these entries, §7 supersedes them.

| Group | Entries | Verified | Partially | Unverified |
|---|---|---|---|---|
| Journal articles and books | 14 | 14 | 0 | 0 |
| Working papers | 1 | 1 | 0 | 0 |
| Federal Register, statutes, regulations, court orders, agency guidance | 20 | 20 | 0 | 0 |
| Official statistical tables and releases (NSF/NCSES, BLS) | 3 | 3 | 0 | 0 |
| Data deposits and datasets | 8 | 5 | 0 | 3 |
| USCIS web pages and data pages | 5 | 2 | 1 | 2 |
| Placement surveys, lenders, tax model | 6 | 4 | 0 | 2 |
| **Bibliography total** | **57** | **49 (86%)** | **1** | **7** |

* **New at R5:** `irs2023` (Rev. Proc. 2023-34) and `irs515` (Pub. 515), both verified.
* **Moved to verified at R5:** decision2025, uscishub, policyengine, lca2025, optobservatory
  (provenance), ipeds and usmedian.
* **Still unverified, all non-material** (§8): i765 (FY2023), iie, imfifs, uscistimes, reg,
  mpower2026 and prodigy2026.
* **Calibration inputs:** every material input is verified against its official provider. None
  differs from the calibration.

## 2. Bibliography (all 55 cited entries)

### Journal articles, books, working papers

| Key | Reference | Used for | Checked against | Outcome |
|---|---|---|---|---|
| acemoglu1999structure | Acemoglu & Pischke, JPE 107(3), 539–572, 1999 | Firms finance general training when frictions give them a stake | DOI 10.1086/250071 (LSE eprints, RePEc), 2026-11-25 | Verified |
| amuedo2026 | Amuedo-Dorantes & Shih, AEA P&P 116, 351–355, 2026 | Leading estimate replicated | DOI 10.1257/pandp.20261100, 2026-11-24 | Verified |
| beine2023 | Beine, Peri & Raux, JPubE 223, 104917, 2023 | Literature | DOI 10.1016/j.jpubeco.2023.104917 | Verified |
| bound2020 | Bound, Braga, Khanna & Turner, AEJ: Policy 12(1), 97–126, 2020 | Literature | DOI 10.1257/pol.20170620 | Verified |
| card2018firms | Card, Cardoso, Heining & Kline, JOLE 36(S1), S13–S70, 2018 | Labor-supply elasticities 3 to about 6 → β ∈ [0.75, 0.85] | DOI 10.1086/694153 | Verified |
| demirci2019 | Demirci, Economic Inquiry 57(3), 1367–1391, 2019 | Literature | DOI 10.1111/ecin.12795 | Verified |
| doran2022effects | Doran, Gelber & Isen, JPE 130(10), 2501–2533, 2022 | Replacement of lottery-lost workers (ξ) | DOI 10.1086/720467 | Verified |
| grout1984investment | Grout, Econometrica 52(2), 449–460, 1984 | Hold-up | DOI 10.2307/1911498 | Verified |
| hendren2020unified | Hendren & Sprung-Keyser, QJE 135(3), 1209–1318, 2020 | MVPF framework | DOI 10.1093/qje/qjaa006 | Verified |
| lochner2011nature | Lochner & Monge-Naranjo, AER 101(6), 2487–2529, 2011 | Credit constraints | DOI 10.1257/aer.101.6.2487 (RePEc, catalog), 2026-11-25 | Verified |
| rambachan2023more | Rambachan & Roth, REStud 90(5), 2555–2591, 2023 | Inspiration for the exploratory sensitivity (B.9) | DOI 10.1093/restud/rdad018 | Verified |
| roth1991 | Roth, AER 81(3), 415–440, 1991 | Entry-level market timing | Author's page and JSTOR record, 2026-11-25 | Verified |
| shih2017 | Shih, JPubE 156, 170–184, 2017 | Literature | DOI 10.1016/j.jpubeco.2017.10.003 | Verified |
| tirole2006 | Tirole, *The Theory of Corporate Finance*, Princeton UP, 2006 | Pledgeable income | Publisher page and library catalogs, 2026-11-25 | Verified |
| kwon2026 | Kwon, Lee & Monràs, CEPR DP 21224, 2026 | Literature | cepr.org/publications/dp21224 | Verified |

Notes on these entries:

* **Tirole.** The publisher's copyright line reads 2005; the book was published in January 2006.
  Citing 2006 is standard.
* **Rambachan & Roth.** The paper states that its sensitivity analysis is *inspired by* this
  article and is *not* HonestDiD.

### Federal Register, statutes, regulations, court orders, agency guidance

| Key | Document | Supports | Checked against | Outcome |
|---|---|---|---|---|
| ice2026 | ICE, "Optional Practical Training Fees", NPRM, 91 FR 64566–64600, Oct. 8, 2026, FR Doc. 2026-20660, ICEB-2026-0100, RIN 1653-AB01 | Fee amounts, payer, timing, refund, effective date, CPT scope, pass-through, DHS transfer estimates | govinfo HTML (URL in bib): pp. 64569, 64575–64578, RIA, reg. text 8 CFR 214.2(f)(11)(ii) | Verified (status: proposed) |
| ice2008 | DHS IFR, 73 FR 18944–18956 (Apr. 8, 2008) | 17-month extension; cap-gap | Federal Register (govinfo) | Verified |
| ice2016 | DHS final rule, 81 FR 13040–13122 (Mar. 11, 2016) | 24-month extension; training plans | Federal Register | Verified |
| weighted | DHS final rule, 90 FR 60864–60967 (Dec. 29, 2025), FR Doc. 2025-23853, USCIS-2025-0040 | Weighted selection; Level I 15.29%, Level II 30.58% vs 29.59% random | p. 60879; NPRM 90 FR 45986, Table 13; effective Feb. 27, 2026 | Verified |
| h1bnprm2026 | DHS NPRM, "Fee for Certain H-1B Petitions", 91 FR 54817–54839 (Aug. 25, 2026), FR Doc. 2026-17324, USCIS-2026-0298, RIN 1615-AD20 | $103,265; "all H-1B cap-subject petitions"; no change-of-status exception in the text | Federal Register | Verified (status: proposed) |
| dhs2026ds | DHS final rule, 91 FR 44976–45131 (July 17, 2026), FR Doc. 2026-14439 | 30-day post-completion period | Federal Register | Verified |
| presidents2026 | D. Mass. No. 1:26-cv-13799-FDS | PI Sept. 14, 2026; judgment setting aside the D/S rule Nov. 16, 2026 | Court orders | Verified (appeal possible) |
| aau2026 | D. Mass. No. 1:26-cv-14520-JEK | Stay and PI of SEVP BCMs 2608-01/02 (CPT), Nov. 17, 2026 | Court order | Verified |
| proc2025 | Proclamation 10973, 90 FR 46027–46030 | $100,000 payment | Federal Register | Verified |
| proc2026 | Proclamation of Sept. 18, 2026, FR Doc. 2026-19554 | Extension to Sept. 21, 2027 | Federal Register document | Verified |
| dmass2026 | *State of California v. Mullin* (D. Mass. June 8, 2026); 1st Cir. No. 26-1699 (July 24, 2026) | Vacatur of the implementing policy; stay pending appeal denied | Court orders | Verified (pending appeal) |
| cal_ab692 | AB 692, Ch. 703, Stats. 2025 (approved Oct. 13, 2025) | Repayment-term ban; discretionary-bonus exception | Chaptered text | Verified |
| cal_ab1697 | AB 1697, Ch. 889, Stats. 2026 (approved Sept. 30, 2026; urgency) | Inoperative in 2026; applies from Jan. 1, 2027; widened exception | Chaptered text | Verified |
| ny_trapped | NY DOL guidance, Trapped at Work Act (Labor Law art. 37, §1052(2)) | Effective for agreements from Dec. 19, 2026; signing-bonus repayment after resignation or misconduct termination only | https://dol.ny.gov/legal/taw | Verified (see §6) |
| cfr655 | 20 CFR 655.731(c)(10)(i)–(ii) | No penalties beyond liquidated damages; ACWIA fee not recoverable | eCFR | Verified |
| nlrb2025 | NLRB GC 25-05 (Feb. 14, 2025) | Rescinds GC 25-01 on stay-or-pay | NLRB memorandum | Verified |
| ftc2025 | FTC press release (Sept. 5, 2025) | FTC accedes to vacatur of the non-compete rule | FTC release | Verified |
| gao2014 | GAO-14-356 (Feb. 27, 2014; publicly released Mar. 7, 2014) | 48,642 of 126,796 OPT records without employer name (38%) | GAO report | Verified |

### Official statistical tables and releases

| Key | Document | Supports | Outcome |
|---|---|---|---|
| sed2024 | NCSES, SED 2024, NSF 25-349, Table 2-2 | 72.5% definite commitments (temporary visa); 69.1; 58.5; 67.7; citizens 69.2 / 69.0 / 62.7 | Verified |
| nscg2023 | NCSES, NSCG 2023, NSF 25-322, Table 4-2 | Median salaries $75k (non-citizens ≤ 29) vs $60k (citizens); S&E 110, engineers 107 | Verified |
| bls | BLS, CPI October 2026, USDL-26-1685 (Nov. 10, 2026) | CPI-U 337.511 (Oct. 2026), used to deflate the fees | bls.gov archived release, 2026-11-25. The 2024 annual average, 313.689, was checked in two BLS-derived tables. Verified. |

### Data deposits and datasets

| Key | Dataset | Supports | Outcome | Notes |
|---|---|---|---|---|
| icpsr | Shih & Amuedo-Dorantes, openICPSR 248186 V1, DOI 10.3886/E248186V1 (May 27, 2026) | Replication; historical estimates | Verified (deposit metadata) | Local copy recorded with checksums in `research_audit_2026-10-27/download_manifest.json`; not re-downloaded. |
| optobservatory | IFP OPT Observatory, cleaned SEVIS FOIA release (Jan. 2026) | r_x, request rates, I-20 buffer, CPT, FX sample | **Unverified** | Local extract only. The root README says 2025 where the bib says 2026. |
| lca2025 | DOL OFLC LCA disclosure data FY2023–25 | Entry-wage distribution | **Unverified** | Local extract; manifest in `calibration_v2/historical_inputs/dol_source_manifest.tsv`. |
| ipeds | NCES IPEDS completions, IC, finance, enrollment | Institution panel, finance quartiles | **Unverified** | Local files, not compared with NCES. |
| i765 | USCIS I-765 by category, FY2023 | Historical decisions | **Unverified** | |
| decision2025 | USCIS I-765 by category, FY2025 Q1–Q4 | p = 97.57% (OPT), 95.96% (STEM) | **Unverified** | Material: χf. |
| iie | IIE Open Doors, primary funding source by level | 59.2% family / 36.0% U.S. institution (ν bracket) | **Unverified** | The bib year is 2026 for the "Open Doors 2025 data release"; confirm the release year. |
| imfifs | IMF IFS end-of-month rates, via the codeforIATI mirror (retrieved Nov. 23, 2026) | App. B.7–B.8 FX shocks | **Unverified** | Taken from a mirror, not from the IMF directly. |

### USCIS web pages

| Key | Page | Supports | Outcome |
|---|---|---|---|
| uscis2025h1b | USCIS, "H-1B Specialty Occupations": Proclamation guidance of Oct. 20, 2025 | $100,000 payment does not apply when a change of status, amendment or extension is granted inside the U.S. | **Partially verified.** The uscis.gov page text was seen through a search-index excerpt; fetching the page failed. Corroborated by Bloomberg Law (quoting the guidance) and by Baker McKenzie, Dorsey, Littler and university notices. |
| uscistimes | USCIS processing times, I-765 (c)(3) | 80th percentile 6.0 months (retrieved Nov. 23, 2026) | **Unverified**: dynamic page, cannot be re-observed for that date. |
| usmedian | USCIS answers, NAFSA Fall 2024 Q&A | FY2024 median 2.1 months | **Unverified**: document not retrieved. |
| reg | USCIS H-1B electronic registration page | Background | **Unverified.** The selection probabilities used come from the final rule (Verified). |
| uscishub | USCIS H-1B Employer Data Hub | 97.2% initial-employment approval, FY2025 | **Unverified primary**: seen only in NFAP's secondary analysis (2.8% denials). Material for the welfare accounts. |

### Placement surveys, lenders, tax model

| Key | Source | Supports | Outcome |
|---|---|---|---|
| cmu2025 | CMU MSCF 2025 Employment Report | 78% offer / 72% accepted; 93 seekers, 80 without permanent authorization | Verified |
| nace2026 | NACE Student Survey press release, 2026 | "More than two out of five" with an offer (44% in the release) | Verified. The paper uses the conservative "more than 40 percent". |
| interstride2025 | Interstride summary of NACE results by citizenship | 44.6% vs 62.1% employed | Verified |
| mpower2026 | MPOWER Financing repayment terms | APR 15.57% (as transcribed) | **Unverified** |
| prodigy2026 | Prodigy Finance rates guide 2026 | APR 13.1% (as transcribed) | **Unverified** |
| policyengine | PolicyEngine US 2.153.1, tax year 2024 | Average income tax 20.51% at LCA wages | **Unverified**: run not reproduced. Material for FE and MVPF. |

## 3. Substantive policy and legal claims in the text

| # | Claim (location) | Source | Outcome |
|---|---|---|---|
| 1 | The NPRM was published Oct. 8, 2026; comments closed Nov. 9; a final rule would take effect 60 days after publication (§2.1) | ice2026 | Verified |
| 2 | The school pays $70,000 before the DSO's first recommendation and $30,000 before each later one, STEM included (§2.1) | ice2026, pp. 64575–64577 | Verified |
| 3 | The obligation may be passed to the student, all students or employers; a DSO may decline to recommend (§2.1) | ice2026, p. 64578 | Verified |
| 4 | A school may request a refund only if no authorization issues; case by case; delay is not a ground (§2.1, §4.2) | ice2026, reg. text | Verified |
| 5 | CPT is outside the proposal; DHS calls CPT abuse historically prevalent (§2.1, §5.5) | ice2026, pp. 64569, 64576 | Verified |
| 6 | DHS transfer estimates $16.5bn / $8.4bn / $12.4bn and their assumptions (§5.2) | ice2026, RIA | Verified |
| 7 | Filing window 90 days before to 60 days after program end; no work before the EAD (§2.1) | 8 CFR 214.2(f)(11)(i)(B)(2), 1-1-25 edition | Verified |
| 8 | Requested start within 60 days of program end (App. B.7) | 8 CFR 214.2(f)(11)(i)(D) | Verified |
| 9 | 90-day unemployment limit (§3.5) | 8 CFR 214.2(f)(10)(ii)(E) | Verified |
| 10 | July 2026 D/S rule (30 days) enjoined Sept. 14 and set aside Nov. 16, 2026 (§2.1) | dhs2026ds, presidents2026 | Verified |
| 11 | SEVP CPT guidance of August 2026 stayed nationwide Nov. 17, 2026 (§2.1) | aau2026 | Verified |
| 12 | 2008: 17 more months; lists expanded in 2011 and 2012; 2016: 24 months with training plans (§2.1) | ice2008, ice2016 | Verified for 2008 and 2016. 2011–12: Partially verified (deposit PDFs only). |
| 13 | 2008 and 2016 list contents: general codes 15.0000 and 41.0000; families 14, 26, 27, 40 designated wholesale in 2016 (§2.3) | Official lists (deposit PDFs and ICE lists) | Verified |
| 14 | $100,000 payment: Proclamation 10973, effective Sept. 21, 2025 (§2.1) | proc2025 | Verified |
| 15 | The payment does not apply to granted changes of status inside the U.S. (Table 14 note) | uscis2025h1b | Partially verified |
| 16 | Implementing policy vacated June 8, 2026; stay denied July 24, 2026; vacatur in force in November 2026 (§2.1) | dmass2026 | Verified |
| 17 | Extension of the payment to Sept. 21, 2027 (§2.1) | proc2026 | Verified |
| 18 | Proposed $103,265 fee on every cap-subject petition, no change-of-status exception in the text, not final (§2.1, Table 14) | h1bnprm2026 | Verified |
| 19 | Weighted selection: Level I 15.3%, Level II 30.6% vs 29.6% random (§4.2) | weighted | Verified |
| 20 | FY2025 initial-employment H-1B approval rate 97.2% (§4.2) | uscishub | **Unverified** (secondary only) |
| 21 | AB 692 terms; AB 1697 changes (§3) | cal_ab692, cal_ab1697 | Verified |
| 22 | NY Trapped at Work Act scope, date and signing-bonus rule (§3) | ny_trapped | Verified |
| 23 | NLRB GC rescinded the 2024 stay-or-pay memorandum; FTC acceded to the vacatur (§3) | nlrb2025, ftc2025 | Verified |
| 24 | H-1B employers may not impose penalties for early departure beyond liquidated damages valid under state law, nor recover the ACWIA fee (§3) | cfr655 | Verified |
| 25 | GAO: 38.4% of OPT records lacked an employer name in August 2013 (§6.2) | gao2014 | Verified |
| 26 | Historical filing fees $380–$410 (App. B.7); fee 171 times the historical fee (§7) | USCIS fee schedules (not cited) | Partially verified: arithmetic 70,000/410 = 170.7 checked; fee history known, schedule not re-inspected |
| 27 | Proposed nominal fees in 2024 dollars: $65.1k and $27.9k (§4.2) | bls; ice2026 | Verified (70,000 × 313.689 / 337.511 = 65,059) |

## 4. Data and calibration inputs (Phase 5 records)

| Input | Value | Source and table | Sample, period, units | Transformation and denominator | Type | Supports the use? | Outcome |
|---|---|---|---|---|---|---|---|
| Fees | $70k / $30k nominal | ice2026 | Proposed rule | Deflated to 2024 $ with CPI-U (313.689 / 337.511) → 65.1 / 27.9 | Measured (rule) | Yes | Verified |
| Issuance p | 97.57% / 95.96% | decision2025, categories (c)(3)(B) / (c)(3)(C) | FY2025 Q1–Q4 decisions | Approvals / (approvals + denials) | Measured | Yes; pending cases excluded | **Unverified** |
| χf | $63.5k | Derived | | p × $65.1k, full refund assumed | Derived | Assumption labelled (M7) | Arithmetic verified |
| Entry wage | mean $9.10k, median $8.83k per month | lca2025 | New-employment LCA positions, four STEM SOCs, levels I–II, FY2023–25, 2024 $ | Position-weighted; winsorized at p99.5 (unit errors) | Measured | LCA positions are sponsored jobs, which overstates the marginal graduate's wage (disclosed §4.2) | Recomputed from the extract; **extract unverified** |
| r_x | 46.8% | optobservatory | STEM master's spells FY2008–14 | Spell-weighted share with a later STEM extension | Measured | Yes | **Extract unverified** |
| H-1B request rates | 32.66% / 56.81% | optobservatory | Spells without / with an extension | Share with a change-of-status request | Measured | Requests, not approvals; the lottery is netted out (disclosed) | **Extract unverified** |
| Selection ratios | 0.52 / 1.03 | weighted | DHS projections | Level I or II probability / random probability | Measured (projection) | Yes | Verified |
| H-1B approval | 97.2% | uscishub | FY2025 initial employment | 1 − denial rate | Measured | Yes | **Unverified** |
| Discounting | 5% a year | Assumption | | Monthly δ = 1.05^(−1/12) | Assumed | | Not applicable |
| Tax | 20.51% | policyengine | Federal and state, LCA wages, tax year 2024 | Average rate | Statutory (model) | Yes | **Unverified** |
| ν reference | 1.69% | optobservatory, I-20 records | F-1 master's entrants FY2010–22 | Share with funds net of first-year costs ≥ initial fee | Measured | A paperwork floor, labelled as a reference point | **Extract unverified** |
| 2008 entry response | 0.1269 (SE 0.0551) | icpsr | National field panel 2004–14; 169 treated / 346 comparison fields | asinh counts, group–time contrasts | Estimated | Not robustly identified (disclosed) | Reproduced from the local deposit copy |
| Processing time | median 2.1 mo; p80 6.0 mo | usmedian; uscistimes | FY2024 to August; Nov. 23, 2026 | None; not combined (disclosed) | Measured | Yes | **Unverified** |
| Offer-share bracket | [0.30, 0.75] | sed2024, cmu2025, nace2026, interstride2025 | Benchmarks | 40 × 44.6 / 62.1 ≈ 29%; upper from 72.5–78% | Assumed (illustrative) | Labelled illustrative | Benchmarks verified |
| ν bracket upper | 0.60 | iie; mpower2026; prodigy2026 | 2024/25 | Ceiling from family funding | Assumed (illustrative) | Labelled illustrative | **Unverified** |
| β, γ, ξ, λ_w, π_w | .80, .25, .75, .5, .5 | card2018firms (β range); assumptions | | | Assumed / calibrated | Disclosed with sensitivity (Tables 10, 13) | Not applicable |
| GAO reference | 38.4% | gao2014 | August 2013 SEVIS | 48,642 / 126,796 | Measured | A reference point, not a bound (disclosed) | Verified |

**Reproducibility.**

* All inputs above enter through `paper/v2_numbers.tex`.
* The recomputation scripts (`verify_task11.py`, `independent_recompute.py`) reproduce every
  derived quantity from the local extracts.
* What remains unverified is whether those extracts match the agencies' current files.

## 5. Unverified material sources (release blockers)

1. **USCIS FY2025 I-765 decisions (decision2025).** Download the FY2025 Q1–Q4 workbook from the
   USCIS Immigration and Citizenship Data page. Compare the (c)(3)(B) and (c)(3)(C) approvals and
   denials with `calibration_v2/uscis_processing.csv`.
2. **H-1B Employer Data Hub (uscishub).** Export FY2025 initial-employment approvals and denials.
   Confirm 97.2%, or replace the value.
3. **PolicyEngine (policyengine).** Re-run policyengine-us 2.153.1 for the household
   specification used in `calibration_v2/tax_rates.csv`. Confirm the 20.51% average.
4. **LCA disclosure files (lca2025).** Re-download FY2023–25 from DOL OFLC. Check the checksums
   in `calibration_v2/historical_inputs/dol_source_manifest.tsv`, or re-run
   `scripts/historical_inputs/verify.py` against fresh downloads.
5. **OPT Observatory SEVIS release (optobservatory).** Compare the local archive's checksums
   with the IFP data package of January 2026.

Non-material unverified items: IPEDS local files, Open Doors, lender APRs, processing times, the
IMF mirror and the registration page. Verify them or describe them as unverified in a later
version.

## 6. Discrepancies noted

* **NY Trapped at Work Act.** NY DOL guidance gives December 19, 2026 for agreements covered.
  Some law-firm summaries give a later date (February 13, 2027). The paper follows the official
  guidance.
* **$100,000 proclamation.** Secondary sources number the September 2026 extension proclamation
  "11069" and report a separate N.D. Cal. ruling of September 30, 2026. Neither was confirmed
  from a primary source, and the paper uses neither.
* **Open Doors entry.** It is dated 2026 in the bibliography but refers to the "Open Doors 2025"
  release.
* **NACE.** The release reports 44 percent; the paper uses "more than 40 percent", which is
  conservative and consistent with the release's headline.
* **OPT Observatory.** The root `README.md` dates it 2025; the bibliography uses the January 2026
  package.

## 7. R5 primary-source records (one per statistic)

Software:

* Device: Python 3.10.12, openpyxl 3.1.5, pandas 2.3.3, fastexcel, duckdb.
* Workspace: Python 3.13, policyengine-us 2.153.1, policyengine-core 3.37.2.
* Browser: the built-in browser pane, for sites the shells cannot reach.

Official file checksums are in `scripts/audit/primary_source_checksums.tsv`.

**1. FY2025 OPT (C03B) approval rate, 97.5689%.**

* **Files:** `i765_application_for_employment_fy2025_q1.xlsx`, `_q2.xlsx`, `_q3.xlsx` and
  `_q4_v1.xlsx` (uscis.gov/sites/default/files/document/data/). Byte-identical to the local
  copies (SHA-256 in the TSV).
* **Sheets:** I765_FY5Q1, I765_FY5Q2, I765_FY25Q3, I765_FY25Q4. Header row "EAD Eligibility
  Category"; filing types Initial, Renewal, Replacement, Not Requested and TOTAL, each with
  Receipt, Approval, Denial and Pending.
* **Filter:** category C03B ("STUDENT: POST-COMPLETION OPT"); TOTAL columns; quarters Oct
  2024–Sep 2025.
* **Formula:** Σ Approval / (Σ Approval + Σ Denial) = 208,535 / (208,535 + 5,196).
* **Notes:**
  * These are decisions in the fiscal year, not outcomes of a filing cohort. Receipts and
    pending cases are excluded.
  * Initial filings alone give 205,279 / 210,209 = 97.6547%.
  * Script: `scripts/audit/uscis_rates.py`.

**2. FY2025 STEM OPT (C03C) approval rate, 95.9614%.**

* Same files and formula; category C03C ("STUDENT: 24 MONTH STEM OPT").
* 101,080 / (101,080 + 4,254).
* Most C03C decisions are on the Renewal filing type: 81,228 approvals and 3,394 denials.

**3. FY2025 H-1B initial-employment approval rate, 97.20%.**

* **Source:** USCIS H-1B Employer Data Hub, Tableau view `H1BEmployerDataHub-Final/H1BPublic`,
  exported as CSV with filter "Fiscal Year" = 2025. The data are dated 9/30/2026. The export is
  749,796 rows in long format (Measure Names / Measure Values), 95,773,818 bytes, SHA-256
  7fa2406e….
* **Formula:** "New Employment Approval" / ("New Employment Approval" + "New Employment Denial")
  = 113,458 / 116,728 = 97.199%.
* **Notes:**
  * Continuing employment is excluded; it is reported separately (Continuation 118,193 / 1,963).
  * Including New Concurrent gives 114,804 / 118,158 = 97.162%.
  * These are first decisions in the fiscal year, per the Data Hub's own description.
  * The archived static file page lists files only through FY2023.

**4. Average income-tax rate, 20.505227%.**

* **Inputs:** `calibration_v2/lca_wage_draws.parquet` (SHA-256 abc04569…), restricted to new
  employment, the four STEM SOCs and 50 states + DC (295,801 positions).
* **Strata:** within each state, 100 equal position-weight quantiles; weights are state
  positions / 100.
* **Federal part, 17.4554 points:** 2024 Schedule X brackets 10/12/22/24/32/35/37% at
  11,600 / 47,150 / 100,525 / 191,950 / 243,725 / 609,350 (IRS Rev. Proc. 2023-34, Table 3),
  applied to gross wages. There is no standard deduction for nonresident aliens (IRS Pub. 4152)
  and no FICA for F-1 OPT employment (IRS Pub. 515). The India treaty deduction is not modelled.
* **State part, 3.0498 points:** PolicyEngine `state_income_tax`, 2024, single resident aged
  27.
* **Reproduction:** `scripts/audit/tax_check.py` reproduces the value to machine precision.

**5. LCA wage statistics.**

* **Files:** `LCA_Disclosure_Data_FY2023_Q1` … `FY2025_Q4.xlsx` and the record layouts FY2023–25
  Q4 (dol.gov/sites/dolgov/files/ETA/oflc/pdfs/). All 15 are byte-identical.
* **Variables:** CASE_NUMBER, CASE_STATUS, VISA_CLASS, FULL_TIME_POSITION, PW_WAGE_LEVEL,
  SOC_CODE, WAGE_RATE_OF_PAY_FROM, WAGE_UNIT_OF_PAY, TOTAL_WORKER_POSITIONS, NEW_EMPLOYMENT,
  WORKSITE_STATE.
* **Filters:**
  * CASE_STATUS in {Certified, Certified - Withdrawn};
  * VISA_CLASS = H-1B; full-time; wage level I or II;
  * eight SOCs: 15-1252, 15-1211, 15-2051 and 17-2071 (STEM), plus 13-1161, 13-2051, 13-1111
    and 13-2011;
  * annualized by unit, deflated to 2024 dollars with the CPI-U annual averages 304.702 (2023),
    313.689 (2024) and 321.943 (2025, BLS);
  * last record per CASE_NUMBER; positive wage and positions.
* **Headline sample:** NEW_EMPLOYMENT ≥ 1 and the four STEM SOCs. Weights are
  TOTAL_WORKER_POSITIONS: all positions on a filing with any new employment.
* **Results:**
  * 424,448 rows, identical to the extract.
  * 295,994 positions; p25 7.500, p50 8.833083, p75 10.141667 ($k/month).
  * Capped at the weighted p99.5, 16.25, before averaging; the raw mean of 17.63 reflects filings
    in the wrong wage unit. Winsorized mean 9.097412.
  * Level-I position share 34.83%.
  * SOC shares: 15-1252 78.76%, 15-2051 13.28%, 15-1211 5.92%, 17-2071 2.04%.
* **Script:** `scripts/audit/lca_rebuild.py`.
* **Caveat:** the fiscal-year wages are deflated with calendar-year averages, an approximation
  of under 1%.

**6. SEVIS extract.**

* **Provenance:** IFP's README (SHA-256 3685c639…, unchanged since Oct. 28, 2026) links a
  "clean data" Google Drive folder. Its only file is
  `clean_OPT_Observatory_data_and_docs_Jan26_update.zip`: 1,994,296,136 bytes, modified
  2026-01-15, last modified by "violet". The local copy has the same name and size.
  * Drive exposes no checksum for this file, so a byte-level comparison would need a 2 GB
    re-download.
  * The zip passes CRC checks on all 40 members.
* **Sample restrictions:** post-completion OPT authorization rows with an OPT start date in
  FY2006–14 annual files.
* **Linkage:** one row per file × person id × school × program end × OPT start. The fingerprint
  is (birth date, entry date, school, CIP, program start, program end, OPT start). Fingerprints
  appearing twice in one file are excluded.
* **Further restrictions:** complete fingerprints; program end FY2007–14; OPT start between 90
  days before and 150 days after program end.
* **Counts, independent / pipeline:**

  | Count | Independent | Pipeline |
  |---|---|---|
  | Annual rows | 1,767,843 | 1,767,843 |
  | Collisions | 11,284 | 11,284 |
  | Distinct fingerprints | 639,620 | 639,623 |
  | Complete unambiguous | 490,767 | 490,770 |
  | Program-end window | 294,539 | 294,542 |
  | Final | 290,394 | 290,397 |

* **The 3-spell gap:** six groups have tied modes in a fingerprint field, which `mode()` breaks
  arbitrarily. The effect on any moment is below 0.001 percentage points.
* **Script:** `scripts/audit/sevis_counts.py`.

**7. IPEDS and the ICPSR deposit.**

* 202 NCES data-center files are byte-identical to the local copies.
* The deposit's master's first-major six-digit cells equal NCES's revised (`_rv`) release in every
  matched cell for 2010 (31,508) and 2014 (35,304), for nonresident and total awards.
* The deposit adds 2- and 4-digit CIP summary rows.
* The deposit files match their recorded checksums (`local_sources.tsv`, checked by
  `verify.py`). They cannot be re-downloaded here because openICPSR serves a bot-verification
  page.

**8. Processing time, 2.1 months.**

* USCIS answers to NAFSA Fall 2024 questions (official PDF, 241,648 bytes, SHA-256 17185d37…).
* Answer 7, p. 4: the median OPT processing time was 1.2 months in 2023 and 2.1 months in FY2024
  through August 2024, excluding premium cases.

## 8. Remaining unverified entries and why none is material

* **i765 (FY2023).** Background decision counts only; enters no calibrated number.
* **iie (Open Doors 59.2/36.0).** Sets the upper end of the illustrative ν bracket; all results
  are reported over every ν.
* **mpower2026 and prodigy2026 (APRs).** Descriptive benchmark text only.
* **imfifs (IMF via the codeforIATI mirror; the bibliography discloses the mirror).** Enters
  only the Appendix B.7 exchange-rate exercise. The paper labels it suggestive and does not rely
  on it. A primary check would need the IMF IFS series "national currency per U.S. dollar, end of
  period, monthly" from data.imf.org.
* **uscistimes (80th percentile 6.0 months).** One comparison sentence in §5.3. The live page is
  behind a Cloudflare bot check, which was not bypassed.
* **reg (H-1B registration page).** Background only; the selection probabilities come from the
  verified final rule.

## 9. Redistribution permissions (R5)

* **ICPSR 248186.** DataCite record 10.3886/E248186V1 has an empty `rightsList`, i.e. no
  license. The deposit's readme states only that "the authors … have the rights to redistribute
  the data that is included in the replication package". It grants nothing to third parties.
  openICPSR's terms page could not be loaded (bot check).
  * **Conclusion:** redistribution permission is not established, so the deposit files must not
    be in a public release.
* **IFP OPT Observatory (SEVIS FOIA, cleaned).** The GitHub repository has no license (API
  `license: null`) and asks users to cite it.
  * **Conclusion:** IFP's files are not redistributable without permission. Aggregates computed by
    the author (e.g. `calibration_v2/sevis_cpt_day1.csv`) are the author's own tables.
* **USCIS, DOL OFLC, NCES IPEDS, BLS, IRS.** These are works of the U.S. Government and are
  generally not subject to copyright. They are still excluded from Git because of their size.
* **Open Doors (IIE).** Only a handful of transcribed statistics are in the repository
  (`calibration_v2/frictions/bench_opendoors_graduate_funding.csv`, 2 KB); no IIE files.
* **Git history.** No raw dataset was ever committed. `git log --all` lists 293 paths, none of
  them raw data, and no blob in history exceeds 2 MB.
* **Release assets.** The README and `COLLABORATION.md` describe a *private* GitHub release,
  `research-snapshot-2026-11-22`, containing source data and the ICPSR V1 files. It could not be
  inspected, because the session has no repository access, and it was not modified.
  * Keep it private. It is a private research archive, not a redistributable replication package.
* **Redistributable package.** Code; derived aggregates; `download_manifest.json`,
  `local_sources.tsv`, `dol_source_manifest.tsv` and `scripts/audit/primary_source_checksums.tsv`
  (source URLs and SHA-256s); the download scripts in `research_audit_2026-10-27/` and
  `scripts/v2/`. Users retrieve the third-party files themselves (`RELEASE_NOTES.md` §3).
