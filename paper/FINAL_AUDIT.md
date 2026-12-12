> **December 11, 2026 update.** The November record below describes the archived v1.0 working paper. On November 30, the original authors confirmed both coding issues after rerunning their analysis. The December revision reports their interpretation separately from Wu’s independent estimates. The earlier correspondence status, file hashes and build details apply only to v1.0. See [December submission materials](SSRN_submission.md) for the revised draft.

# Final pre-publication audit: *Paying before the Job Offer* (v1.0 working paper)

Audit dates: November 24–25, 2026. Policy and legal status is as of November 25, 2026.
Baseline: branch `main`, commit `9d296b6`. Auditor: Claude (Anthropic), working at the author's
request as referee, mathematical auditor, reproducibility checker and copy editor. The original
authors of the replicated study have not reviewed or confirmed anything in this report.


## Addendum R5 (November 25, 2026): release-blocker resolution

**Release decision: PASS for content; release operation completed locally, push pending.**

* Every material input that R4 left unverified now matches its official provider (table below).
  No calibration input changed, so no headline number changed.
* Raw third-party files are not in Git and never were.
* The manuscript changed in three places:
  1. The introduction now separates the reproduced programming behavior from the interpretation
     of the workbook entries, as §2.3 already did.
  2. The tax-rate description now attributes the federal part to the IRS 2024 schedule and the
     state part to PolicyEngine. It previously credited PolicyEngine with both.
  3. The parameter table points to §4.2 for the tax sources.
* The audited changes were committed locally and tagged `v1.0-working-paper` (annotated).
* **The push was not performed.**
  * The audit environment has no SSH: github.com does not resolve for SSH, and there are no keys.
  * The repository is private (HTTPS requests return 404) and outside this session's GitHub
    access (`add_repo` was refused).
  * `RELEASE_NOTES.md` §7 lists the two commands to run from your own machine.

| R4 blocker | Primary source checked | Result |
|---|---|---|
| USCIS FY2025 I-765 approvals (χ) | Four official quarterly workbooks on uscis.gov, hashed in the browser | Byte-identical to the local files. C03B 208,535 / (208,535 + 5,196) = **97.5689%**; C03C 101,080 / (101,080 + 4,254) = **95.9614%**. All filing types; decisions in FY2025. Initial filings only: 97.65% / 95.92%. Unchanged. |
| H-1B initial-employment approval | Official Tableau export from the USCIS H-1B Employer Data Hub, FY2025 (data as of 9/30/2026) | New Employment 113,458 approvals / 3,270 denials = **97.20%** (97.16% with New Concurrent). Unchanged. |
| Tax rate | policyengine-us 2.153.1 freshly installed; independent script; IRS Rev. Proc. 2023-34 brackets | **20.505227%**, identical (federal 17.455, state 3.050). |
| LCA wages | 12 DOL OFLC quarterly files and 3 record layouts, hashed on dol.gov | All 15 byte-identical. Independent rebuild: 424,448 rows identical to the extract. p50 $8.833k, winsorized mean $9.097k, level-I share 34.83%, SOC shares as used. |
| SEVIS (IFP) | IFP README (hash unchanged); Google Drive metadata; zip CRCs; independent DuckDB recount | Zip is the only file in IFP's linked clean-data folder, with the same name, size (1,994,296,136 B) and date. Drive publishes no hash. All 40 CRCs pass. Counts reproduce within 3 of 290,397 spells (tie-breaking in `mode()`; see m21). |
| IPEDS | 202 NCES data-center files, hashed on nces.ed.gov | All byte-identical. The ICPSR deposit's master's cells equal NCES's revised (`_rv`) release in every cell for 2010 and 2014. |
| Processing-time median 2.1 mo | USCIS NAFSA Fall 2024 Q&A, Answer 7, p. 4 (official PDF) | Verified: FY2024 through August, excluding premium. |

Remaining unverified sources are all non-material: the FY2023 I-765 file, Open Doors, the IMF
mirror, the live processing-times page (Cloudflare check), the registration page and two lender
pages. `SOURCE_VERIFICATION.md` §7–8 gives the reasons.

| New ID | Severity | Finding | Outcome |
|---|---|---|---|
| m21 | Minor | The SEVIS fingerprint uses DuckDB `mode()`. Six annual spell groups have tied modes, so the pipeline's spell counts are not exactly reproducible (±3 of 290,397). | Documented. Effect below 0.001%. Not changed. |
| m22 | Minor | The tax rate was attributed to PolicyEngine alone; 17.46 of its 20.51 points come from the IRS 2024 schedule for a nonresident (no standard deduction, no FICA). | Corrected (§4.2, Table 6). Citations: IRS Rev. Proc. 2023-34 and Pub. 515. |
| m23 | Minor | The introduction stated the second coding step without §2.3's interpretation caveat. | Corrected. |

**Final PDF.**

* `paper/main.pdf`: **55 pages** (the references now end on p. 40), 747,121 bytes.
* SHA-256 `49830dea86777a15727422bf4302f4ac7b30c98231e804599402cfcbe34a48a9`.
* Built with latexmk; no warnings, no overfull or underfull boxes, no undefined references or
  citations.

**Verification suite after the final build:**

* `check_v2` 47/47; `verify_task11` 146/146; `verify.py` OK; `verify_merge_bug` OK.
* `check_v2_numbers`: 615 / 449 / 0 provisional.
* `independent_recompute`: 35/35. `rr_lp_check`: all agree.
* New scripts: `scripts/audit/uscis_rates.py`, `tax_check.py`, `lca_rebuild.py`,
  `sevis_counts.py`; checksum record `scripts/audit/primary_source_checksums.tsv` (223 files).

---

## 1. Release decision at R4 (superseded by Addendum R5): CONDITIONAL PASS

* **Manuscript.** No Critical issue was found. Eight Major and twenty Minor issues were found.
  Every Major issue and all but two Minor issues were corrected and re-verified (§4). No headline
  number changed; one printed standard error changed in the third decimal (§10). The paper has
  54 pages before and after.
* **Release operation: not performed.** No commit, tag or push was made. The audit request makes
  the release conditional on every source being verified and on a safe path to the authorized
  remote. Two blockers remain:
  1. **Material inputs not verified against originals in this audit** (§7 and
     `SOURCE_VERIFICATION.md` §5):
     * USCIS FY2025 I-765 approval shares (χ);
     * the FY2025 H-1B initial-employment approval rate, seen only through a secondary source;
     * the PolicyEngine average tax rate;
     * the local LCA, SEVIS and IPEDS extracts, which match their recorded checksums but were not
       compared with the agencies' files.
  2. **Remote not reachable and visibility not confirmed.** `origin` is
     `git@github.com:sane-wu-berkeley/opt-talent-research.git`. SSH is blocked from the audit
     environment (`kex_exchange_identification: Connection closed by remote host`). The
     repository is not visible to this session's GitHub access, so its visibility and existing
     tags could not be checked.
* **What clears the conditions.**
  1. Verify the listed inputs against the agencies' files, or label them as unverified in the
     paper.
  2. Confirm the repository's visibility and that the tag does not exist on the remote.
  3. Run the commands in `RELEASE_NOTES.md` §6.

## 2. Baseline (Phase 1)

| Item | State found |
|---|---|
| Branch / HEAD | `main` at `9d296b6` ("Final pre-circulation corrections: Nash implementability, cross-period stability, units"). Two commits ahead of `origin/main` (`5db0ef3`, `9d296b6`). |
| Tags | `v2-empirical-fallback` only. `v1.0-working-paper` does not exist locally. Remote tags could not be listed. |
| Uncommitted work at baseline, reviewed and kept | `paper/v2_numbers.tex`: the ratio keys moved into block E; values identical. `calibration_v2/frictions/bench_external.csv`: CSV re-quoting only. `calibration_v2/README.md`, `paper/README.md`, `theory/v2/README.md`: log-point wording and check counts. `paper/main.pdf` rebuilt. Untracked: `scripts/audit/independent_recompute.py`, `paper/main.fls`, `paper/main.fdb_latexmk`. |
| Baseline PDF (`git show 9d296b6:paper/main.pdf`) | 54 pages, 738,350 bytes, SHA-256 `6e823631e627bebed61653c3d8a5325b1c5006c9a1d75e43bf218d6f23f3091f` |

Earlier revision logs and verification results were treated as claims to be checked, not as
evidence.

## 3. Method

* **Text.** Every section file that `main.tex` inputs was read, together with the proofs, the
  tables and figures, `refs.bib` and the macro file `v2_numbers.tex`.
* **Policy and data sources.** These were checked against primary sources: Federal Register
  documents on govinfo and federalregister.gov, court dockets, state statutes, agency pages,
  NSF/NCSES tables, publisher and DOI records, and BLS releases (§6–7).
* **Computations.** The repository's verifiers and estimation scripts were re-run. The headline
  quantities were recomputed by scripts written for this audit from the stated formulas and raw
  extracts, without importing the implementation (§8).
* **PDF.** Every rendered page was inspected as an image, not only as extracted text (§9).

Severity scale:

* **Critical:** makes a headline, a proposition or a policy claim false or misleading.
* **Major:** a substantive error that must be fixed but does not overturn a headline.
* **Minor:** precision, labelling, citation or typography.

Each finding has one of four outcomes: Verified, Corrected and verified, Unverified, or Not
applicable.

## 4. Findings

### Critical

None.

### Major (all corrected and verified)

| ID | Location | Finding | Correction | Outcome |
|---|---|---|---|---|
| M1 | §5.2 | Said DHS scored $12.4 billion "with no behavioral response". The NPRM gives $16.5 billion if recommendations do not change and $8.4 billion if schools recommend only STEM-eligible students. Its primary $12.4 billion averages the two, and DHS states that it cannot predict the fall in participation (91 FR 64566). | Reports all three estimates and their assumptions. Defines a "static score" explicitly and compares receipts only with it. | Corrected and verified |
| M2 | §3, legal paragraph after Lemma 1 | New York's Trapped at Work Act was misstated. The text said repayment of a sign-on bonus is allowed only after termination for misconduct or for misrepresented duties. Under NY DOL guidance, repayment is permitted after a resignation or a termination for misconduct, and not after other terminations or where the job was misrepresented. The text also omitted the effective date: agreements made from December 19, 2026. | Restated from NY DOL guidance; citation replaced. | Corrected and verified |
| M3 | Prop. 1(e) and proof | Listed the wage among the bargaining instruments, contradicting Lemma 1, where the wage is renegotiated after authorization. The disagreement point and the graduate's self-pay option were not specified. | The wage is not an instrument; B = χg + R is the only bargained term. Generalized Nash bargaining with weights (β, 1−β) and disagreement payoffs (0, 0). Her self-pay option yields βS̄ − χf < β(S̄ − χf) and does not bind (outside-option principle). B* = min{βχf, B̄}. | Corrected and verified |
| M4 | Prop. 4(a), proof | Did not establish that a deferred rate raising U's net revenue exists, or that its price exclusion is nested in U's. | Intermediate-value argument: NR_D is continuous in c, NR_D(0) = 0 and NR_D(χf) ≥ NR_U. The smallest such c ≤ χf is the rate, and D's price exclusion is then contained in U's. The statement now names the smallest rate within payroll capacity. | Corrected and verified |
| M5 | Prop. 6, proof | Claimed slope G_k(0) at δ = 0 although programs at capacity (g = 0) are an atom where h is not differentiable. The share result was stated for expansions as well. | No-atom condition added; with an atom the one-sided derivatives are G_k(0) (left) and G_k(0⁻) (right). The result is restricted to contractions (δ_M ≤ δ_W ≤ 0). The proof shows why it fails for δ > 0. | Corrected and verified |
| M6 | Prop. 3(c), proof, §5.4 | Stated the tuition/margin split of an absorbed fee, (1−Λ*) at entry and Λ* at recommendation, as exact. It is a first-order result, and the fee is large. | "To first order", plus a curvature caveat, in the proposition, the proof and §5.4. The §5.4 sentence now separates the exact part (the school pays at recommendation, so no graduate is excluded then) from the first-order split. | Corrected and verified |
| M7 | §4.2 refunds | Said the fee "is refunded in full" when no authorization issues. The NPRM lets a school *request* a refund, decided case by case and never after an EAD issues. | States the rule. Full refund is labelled as the paper's assumption, and the no-refund value of χf is reported. | Corrected and verified |
| M8 | App. B.10 | Claimed the independent verifier "reproduces every reported output". `verify_task11.py` recomputes the inputs, the bound, the frontier and the scenario accounts. It does not recompute the Table 13 sensitivities or the Table 14 rows; it checks properties of some of them. | Claim narrowed to what the script does. The audit script `scripts/audit/independent_recompute.py` now recomputes all eight Table 13 cells and the low and high scenarios, and they agree to 10⁻⁶. | Corrected and verified |

### Minor

| ID | Location | Finding | Correction | Outcome |
|---|---|---|---|---|
| m1 | Lemma 1 proof | Reneging and enforcement wording was ambiguous. | States that κ is enforceable, and treated as collected, in every state, including after reneging. | Corrected |
| m2 | Prop. 7 proof | "Equals one only if" overstated the cross-period factor. | "Equals one when the index and the taste dispersion are the same at both dates and need not equal one otherwise". | Corrected |
| m3 | App. A.6 | Stale "(i)–(iv)", and "the bound is exact" could be read as "tight". | "(i)–(v)"; "the bound holds exactly". | Corrected |
| m4 | §3 and references | The 20 C.F.R. §655.731 citation was imprecise. | §655.731(c)(10)(i)–(ii). | Corrected and verified |
| m5 | §3 | AB 1697 was described as postponing AB 692. | AB 1697 made AB 692 inoperative in 2026, applied it to agreements made from January 1, 2027, and extended its exception to bonuses paid after employment starts (Ch. 889, Stats. 2026). | Corrected and verified |
| m6 | §2.1 | Omitted the July 2026 duration-of-status rule (30-day period) and its status. | Rule 91 FR 44976. Nationwide preliminary injunction September 14 and vacatur November 16, 2026 (D. Mass. No. 1:26-cv-13799-FDS). The 60-day window applies, subject to appeal. | Corrected and verified |
| m7 | §2.1 | Omitted the August 2026 SEVP CPT guidance and its stay. | Broadcast Messages 2608-01 and 2608-02 stayed nationwide November 17, 2026 (D. Mass. No. 1:26-cv-14520-JEK). | Corrected and verified |
| m8 | §2.1 | The $100,000 payment's status was incomplete: "guidance" vacated, no extension. | The agency *policy* implementing the payment was vacated June 8, 2026, and a stay was denied by the 1st Cir. (No. 26-1699) on July 24, 2026. The September 18, 2026 proclamation extends the payment to September 21, 2027. The vacatur was in force in November 2026. | Corrected and verified |
| m9 | §2.1 | Said changes of status are "included" in the $103,265 H-1B fee NPRM. | "With no exception for changes of status in the proposed text" (91 FR 54817; the regulation text covers all cap-subject petitions). | Corrected and verified |
| m10 | Abstract, §1, §2.3 | The replication was described as correcting "two coding errors". The paper's own evidence establishes the merge step from the deposited code and lists. The second step rests on also reading bare workbook entries 15 and 41 as the general codes 15.0000 and 41.0000. | Neutral wording separates programming behavior that the deposit establishes from interpretation: "two steps … date eligibility differently from the designation lists"; abstract: "aligns two steps of the deposited eligibility coding with the official designation lists". | Corrected |
| m11 | `refs.bib` | DOIs missing for data and articles. Federal Register details (pages, documents, dockets, RINs) were incomplete. Court orders, the D/S rule and the 2026 proclamation were not cited. The NY entry cited a secondary source. | Added DOIs and full FR citations. Added entries `dhs2026ds`, `presidents2026`, `aau2026`, `proc2026`. NY entry now cites NY DOL guidance. Data deposit now shows its DOI URL. | Corrected and verified |
| m12 | Reference list | aer.bst prints the year after the note with no punctuation. This produced duplicated or ambiguous dates, e.g. "September 5, 2025 2025", "fiscal year 2025 2026", "46027–46030 2025". | Entry fields end in a comma before the year, and trailing dates moved to `month`. The licensed `aer.bst` is unchanged. | Corrected |
| m13 | §5.5 | The U.S.-resident MVPF assumes Nash incidence for financed offer holders without saying so. | Note added: where cash and enforceable repayment cannot carry her share, the employer bears more. The global ratio is unchanged and the U.S.-resident ratio rises. | Corrected |
| m14 | Tables 10, 20 | Wide spanning headers stretched only the last column. | Equal fixed-width columns; Table 20 headers on two lines. | Corrected |
| m15 | §4.3 and App. B.10 | Control-field SE printed 0.048 by double rounding (stored 0.0475; source 0.047457). | Stored 0.04746; prints 0.047. | Corrected and verified |
| m16 | §4.2 | The CPI deflator behind "2024 dollars" was not stated: $70,000 → $65.1 thousand. | One clause and a BLS citation: CPI-U October 2026 = 337.511 (USDL-26-1685); 2024 average 313.689. | Corrected and verified |
| m17 | `paper/.gitignore` | `.fls` and `.fdb_latexmk` were not ignored. | Added. | Corrected |
| m18 | `calibration_v2/README.md` | Said "check_v2.py passes 29 of 29"; it now has 47 checks. | 47 of 47. | Corrected |
| m19 | `model_v2_standalone.pdf` | Six cross-references to sections outside the excerpt print as "??". The excerpt cannot resolve them. | None. | Open (Minor) |
| m20 | `v2_numbers.tex` | The block-E header comment still says "provisional until verified", although no key is provisional. | None; comment only, no effect on the PDF. | Open (Minor) |

Not a finding: re-running `entry_estimands.py` rewrites `entry_estimands.tsv` with a PPML standard
error that differs at the 11th decimal. That is numerical noise; the tracked file was restored.

## 5. Mathematical audit (Phase 2)

| Result | Conclusion |
|---|---|
| Lemma 1 | Verified. θ = (1−η)(1−β)/χ + κ/(χS̄); κ is collected in every state, reneging included. |
| Prop. 1(a)–(d) | Verified. |
| Prop. 1(e) | Corrected and verified (M3). Feasibility, participation and payoff equivalence are separate statements. Participation coincides with post-offer collection iff ℓ + θS̄ ≥ f (ℓ < f). Payoffs coincide iff B̄ = χ·min{ℓ, f} + κ ≥ βχf. Counterexample in the text: S̄ = 100, f = 50, β = .8, χ = 1, κ = 30, so B̄ = 30 < 40. The employer's constraint holds at B* whenever a contract exists. |
| Reneging, repayment, refunds, commitment | Consistent. Lemma 1 allows η > 0. Prop. 1(e) and Prop. 7(v) use η = 0. χ = 1 − (1−p)ρ, with full refund assumed (M7). |
| Prop. 2 | Verified. V_W − V_N = π_w(1−β)χf − βC^w. Exclusion is not monotone in π_w for self-financers. |
| Prop. 3 | (a), (b), (d), (e) verified; (c) corrected to first order (M6). |
| Prop. 4 | Verified after M4. At equal net revenue WTP_U − WTP_D = (FE_U − FE_D) + (L_U − L_D). (b) U.S.-resident condition (7). (c) φ* = L^T/(L^T + c^nb Δ^nb). |
| Prop. 5 | Verified: boundary conditions and derivative signs, including (d) negative when μ_τ ≤ (d+D)/2 and possibly positive when μ_τ > D. |
| Prop. 6 | Corrected and verified (M5). Enrollment weighting, the atom at capacity and contractions only. |
| Prop. 7 | Verified. (a) minimum loss β·min{S̄, χf} under (v). (b) the concavity argument gives the cross-period factor [(1−Λ_fee)/s_fee]/[(1−Λ_08)/s_08], squared terms under constant-cost pricing, ≥ 1 under (iii). (c) contains neither s nor Λ. |
| Ratio, coefficient and historical response | Kept distinct in the text. The ratio is exact under (i)–(v). 0.152 is the minimum over nine specified (β, γ) scenarios at calibrated values. The historical response is not robustly identified. |
| 0.152263 vs 0.152264 | Verified independently. The analytic uniform bound (smallest numerator over largest denominator) is 0.152263. The grid minimum (41 values × two families × the (β, γ) grid) is 0.152264, attained at the upper continuation. They agree to five decimals and the analytic bound does not exceed the grid minimum. |
| Corollary 1 | Verified: 0.1269 × 7/17 = 0.052; the interval 0.008–0.097 follows from the 2008 interval. |
| Prohibited presentations | None found. The level is called a "model-conditional calibration … not an identified lower bound" (§5.1). The offer-share range is "a scenario range and not a statistical interval". Insignificant estimates are "no longer statistically significant evidence", not zero. The RR analysis is labelled "exploratory … not HonestDiD" (B.9). MVPFs are "ratios … for a discrete fee … not the marginal cost". D is "a frictionless benchmark … not … an implementable deferred schedule" (§6.1). Log points are converted with 100(1 − e^(−x/100)). |

## 6. Policy and law (Phase 4)

Status as of November 25, 2026. Details and locations are in `SOURCE_VERIFICATION.md` §3.

| Item | Outcome |
|---|---|
| OPT fee NPRM | Verified. 91 FR 64566–64600, Oct. 8, 2026, doc. 2026-20660, ICEB-2026-0100, RIN 1653-AB01. Proposed, not final. Comments closed Nov. 9. Fees: $70,000 initial; $30,000 for each later recommendation, STEM included. School pays before the DSO recommendation. Refund on request if no EAD. Effective 60 days after a final rule. CPT out of scope. Pass-through allowed. |
| 2008 / 2016 rules; STEM lists | 2008 IFR (73 FR 18944) and 2016 rule (81 FR 13040) verified. 2008 and 2016 list contents verified: 15.0000 on both, 41.0000 only on the 2016 list; families 14, 26, 27, 40 designated wholesale in 2016. 2011 and 2012 expansions: dates consistent with the deposit's source PDFs; the FR notices were not re-inspected (Partially verified). |
| H-1B selection; weighted-lottery probabilities | Verified. Final rule 90 FR 60864 (Dec. 29, 2025; effective Feb. 27, 2026). Level I 15.29%, Level II 30.58% vs 29.59% random (p. 60879; NPRM Table 13). |
| H-1B approval rate (97.2%) | **Unverified** primary. Seen only in NFAP's reading of the USCIS H-1B Employer Data Hub (initial employment, FY2025). |
| $100,000 proclamation | Verified: Proclamation 10973 (90 FR 46027); D. Mass. vacatur of the implementing policy (June 8, 2026); 1st Cir. stay denied (July 24, 2026); extension proclamation (FR doc. 2026-19554). USCIS Oct. 20, 2025 change-of-status guidance: Partially verified (USCIS page text via search index; page fetch failed; corroborated by several law-firm and university notices). |
| Proposed $103,265 H-1B fee | Verified: 91 FR 54817–54839 (Aug. 25, 2026), RIN 1615-AD20, proposed. |
| CA AB 692 / AB 1697 | Verified: Ch. 703, Stats. 2025; Ch. 889, Stats. 2026 (urgency). |
| NY Trapped at Work Act | Verified against NY DOL guidance: effective for agreements from Dec. 19, 2026; §1052(2) signing-bonus exception. Discrepancy: some law-firm summaries give a later effective date. The paper follows the official guidance. |
| GAO employer-name statistic | Verified: GAO-14-356 (Feb. 27, 2014; publicly released Mar. 7), 48,642 of 126,796 (38%). |
| Filing windows, start date, unemployment | Verified: 8 CFR 214.2(f)(11)(i)(B)(2) and (D), (f)(10)(ii)(E), 1-1-25 edition (govinfo). Filing window 90 days before to 60 days after program end; start ≤ 60 days after; 90 days of unemployment (150 with STEM). The July 2026 D/S rule was set aside (m6). |
| CPT guidance | Verified: SEVP BCMs 2608-01/02, stayed Nov. 17, 2026. |

## 7. Data and calibration provenance (Phase 5)

Full records are in `SOURCE_VERIFICATION.md` §4. Summary:

| Input | Value | Type | Outcome |
|---|---|---|---|
| Fee schedule | $70k / $30k nominal; $65.1k / $27.9k in 2024 dollars | Measured (rule) + CPI | Verified (rule; CPI Oct. 2026 = 337.511, BLS USDL-26-1685; 2024 average 313.689) |
| Issuance probability p | 97.57% (OPT), 95.96% (STEM) | Measured | **Unverified** (local extract of USCIS FY2025 I-765 data; material) |
| Expected retained fee χf | $63.5k | Derived (p × fee, full refund assumed) | Arithmetic verified |
| STEM entry wage | mean $9.10k/month, median $8.83k; winsorized p99.5 | Measured | Recomputed from the local LCA extract; extract **not compared** with DOL files (material) |
| Later STEM extension share r_x | 46.8% | Measured | Recomputed from the local SEVIS extract; extract **not compared** with the IFP release (material) |
| H-1B request rates | 32.66% / 56.81% | Measured | Local SEVIS extract (as above) |
| Selection ratios | 15.29 / 30.58 / 29.59% | Measured (DHS projection) | Verified |
| H-1B approval | 97.2% | Measured | **Unverified** primary (secondary only; material for the welfare accounts, not for the 0.152 coefficient) |
| Average tax rate | 20.51% | Statutory (model) | **Unverified** (PolicyEngine 2.153.1 run not reproduced; material for FE and MVPF) |
| Self-financing reference ν | 1.69% | Measured | Local SEVIS I-20 extract (as above) |
| Historical entry response | 0.1269 (SE 0.0551) | Estimated | Recomputed from the local copy of openICPSR 248186; deposit metadata verified; local files not re-downloaded |
| Processing times | median 2.1 mo (FY2024); p80 6.0 mo | Measured | **Unverified** (USCIS Q&A not retrieved; dynamic page) |
| Offer-share bracket | [0.30, 0.75] | Assumed (benchmarks) | Benchmarks verified (SED 72.5; CMU 78/72; NACE; Interstride 44.6/62.1) |
| ν bracket upper end | 0.60 | Assumed (benchmarks) | Open Doors 59.2/36.0 and lender APRs **unverified** |
| β, γ, ξ, λ_w, π_w | .80, .25, .75, .5, .5 | Assumed / calibrated | Not applicable (assumptions; β range follows Card et al. 2018, verified) |

## 8. Computation (Phase 6)

**Environment.** Linux VM on the author's machine. Python 3.10.12, numpy 2.2.6, pandas 2.3.3,
scipy 1.15.3, pyarrow 25.0.1, pyfixest 0.60.0; statsmodels absent. pdfTeX 1.40.22 (TeX Live
2022/Debian), latexmk 4.76. The suite was re-run after the last numerical edit.

| Script | Result |
|---|---|
| `theory/v2/check_v2.py` | 47/47 passed |
| `scripts/task11/verify_task11.py` | 146/146 passed (about 12 s). Does not import the implementation. Coverage is as stated in M8. |
| `scripts/historical_inputs/verify.py` | Exit 0: counts, support, DiD decomposition, wage quantiles and weights, cap calendar, local checksums. |
| `research_audit_2026-10-27/scripts/verify_merge_bug.py` | Exit 0. Fixing both steps gives balanced cohorts {0: 739, 2008: 195, 2011: 37, 2012: 65}. 86 family-15/41 codes, 13 never listed. |
| `paper/check_v2_numbers.py` | 615 keys defined, 449 used, 0 provisional, 0 undefined |
| `scripts/historical_inputs/entry_estimands.py` | Reproduces Table 9 exactly: asinh 0.1269 (0.0551); log 0.1501 (0.0493); PPML 0.0872 (0.0650); 2008 cohort 0.1121 / 0.1442 / 0.1422 / 0.0966. |
| `research_audit_2026-10-27/scripts/joint_test_coding.py` (seed 20261124, 999 draws) | Reproduced. Domestic change −0.0930 (0.0289), corr. 0.517, p = 0.004; merge only −0.0816 (0.0256); nonresident +0.0325 (0.0401), p = 0.398. |
| `scripts/frictions/rr_sensitivity.py` (seed 7, 20,000 draws) | Outputs reproduced exactly. |
| `scripts/audit/rr_lp_check.py` (new) | Closed-form RM and SD identified sets agree with linear programs at every M̄ ∈ {0, .1, .5, 1, 2} and M ∈ {0, .01, .05}, for the institution share and the field asinh and log outcomes. |
| `scripts/audit/independent_recompute.py` (new) | 35/35 agree. Wage mean 9.097412; r_x 46.802143; 0.152264 / 0.152263; 1.932229 log points = 1.913681%. Mid scenario: access 24.590335, accounts 106.671672 / 15.469381 / 5.647902 / 57.348933, MVPF 2.362449 / 0.299208. Low / high: 36.880200 / 12.300469; MVPF 3.672750 / 1.551472. Table 13: 2.698679, 2.190631, 2.779697, 1.976646, 2.389113, 2.339249, 1.884275, 2.716933. Deferred 1.000004 / 0.200000; equal net revenue 51.701032; shortfall 29.374139%; φ* 41.739629%; estimands 0.126896, 0.112149, 0.150064, 0.142193. |

**Verifier integrity.**

* `verify_task11.py` and `independent_recompute.py` recompute from raw extracts and formulas. They
  compare against `v2_numbers.tex`; they are not hard-coded to it.
* The RR implementation is a closed-form, parametric approximation. The paper discloses this
  (B.9), and the LP check confirms the identified sets.

## 9. PDF (Phase 7)

* **Build.** `latexmk -pdf main.tex` exits 0. No LaTeX or BibTeX warnings, no overfull or
  underfull boxes, no undefined references or citations.
* **Fonts and metadata.** All 37 fonts are embedded and subset. Title "Paying before the Job
  Offer", author "Sane Wu", pdfTeX-1.40.22, US Letter, PDF 1.5.
* **Visual check.** All 54 pages were rendered at 90 dpi and inspected. They are clean apart
  from the issues fixed above (m12, m14).
* **Final file.** `paper/main.pdf`: 54 pages, 746,171 bytes, SHA-256
  `d3f8cd9ff0de4692236d4b63e86729d4c62d8b87ac766a5eb972ac5324fe7e43`. It is built from the
  audited working tree.
* **Standalone excerpt.** `paper/model_v2_standalone.pdf` was rebuilt: 21 pages, SHA-256
  `6f3e899ddd95a1f6942797e78de1e32bb875a23b2468f43a228d891a49c4a88d`. It has six expected
  undefined cross-references (m19).

## 10. Headline results, before and after

| Quantity | Baseline 9d296b6 | Final |
|---|---|---|
| Prop. 7 coefficient (grid minimum / analytic bound) | 0.152 (0.152264 / 0.152263) | unchanged |
| Headline demand bound | 1.93 log points = 1.91% (95%: 0.29–3.58 log points) | unchanged |
| Lose OPT access, mid (bracket o ∈ [0.30, 0.75]) | 24.6% (12.3–34.4%) | unchanged |
| MVPF global / U.S. residents, mid | 2.36 / 0.30 | unchanged |
| MVPF over the bracket | 1.55–3.35 / 0.24–0.37 | unchanged |
| Deferred benchmark | 1.00 / 0.20 | unchanged |
| Receipt shortfall when the demand fall reaches enrollment, mid | 29% | unchanged |
| Break-even non-bona fide share at $100k, mid | 42% | unchanged |
| Domestic coefficient: change / corrected value | −0.093 (SE 0.029, p = 0.004) / 0.051 (SE 0.031) | unchanged |
| Control-field deviation | 0.129 (SE 0.048) | 0.129 (SE 0.047) |
| Pages | 54 | 54 |

## 11. Security and release checks (Phase 9)

| Check | Result |
|---|---|
| Staged changes | None staged. Working tree: 18 modified tracked files (`paper/REVISION_LOG.md` included), two new audit scripts (`scripts/audit/`), two new audit documents (`paper/FINAL_AUDIT.md`, `paper/SOURCE_VERIFICATION.md`) and `RELEASE_NOTES.md`. |
| Credentials and tokens | Pattern scan of every tracked file and the new scripts found no API keys, tokens, passwords, private keys or credentials. |
| Personal data | Only the author's institutional e-mail on the title page and the `aer.bst` author's address in its header. |
| Correspondence | None tracked; no e-mail drafts or letters in the repository. |
| Raw or restricted data | None tracked. Tracked data are derived aggregates; the largest is `calibration_v2/sevis_cpt_day1.csv`, 1.8 MB of school-year aggregates. |
| Redistribution | The private GitHub release `research-snapshot-2026-11-22` (README, `COLLABORATION.md`) holds source data and ICPSR V1 files. Confirm the openICPSR 248186 license and the source terms before making that release or the repository public. |
| `.gitignore` | Root file excludes data directories, `*.csv` (with explicit exceptions), parquet, dta, zip, caches and virtual environments. `paper/.gitignore` excludes LaTeX artifacts, now including `.fls` and `.fdb_latexmk`. |
| Remote and visibility | `origin` = `git@github.com:sane-wu-berkeley/opt-talent-research.git`; unreachable from the audit environment. Visibility not confirmed; the README describes the snapshot as private. **Blocker.** |
| Tag | `v1.0-working-paper` absent locally; remote state unknown. |
| PDF matches source | Yes (§9). |
| Critical / Major issues | None open. |
| Material sources | Not all verified (§1). **Blocker.** |
| Release operation | Stopped before commit, tag and push, as the audit request requires. |

## 12. Remaining limitations

* The demand level rests on a historical response that is not robustly identified. Only the
  ratio is model-free in the shares, and it is conditional on Prop. 7 (i)–(v).
* The offer share, the self-financing share and the arrival probability are not observed. The
  results are a frontier with illustrative brackets.
* The welfare accounts assume Nash incidence (Prop. 7(v)), full refunds when no EAD issues,
  replacement ξ = 0.75 and a 5 percent discount rate.
* The RR analysis is an exploratory approximation, not HonestDiD inference; the `honestdid`
  package was not used.
* The inputs listed in §7 as unverified were not checked against original agency files in this
  audit.
* The replication discussion has not been reviewed by the original authors.
