> **December 11, 2026 update.** The November record below describes the archived v1.0 working paper. On November 30, the original authors confirmed both coding issues after rerunning their analysis. The December revision reports their interpretation separately from Wu’s independent estimates. The earlier correspondence status, file hashes and build details apply only to v1.0. See [December submission materials](paper/SSRN_submission.md) for the revised draft.

# Release notes: v1.0 working paper

**Paying before the Job Offer: Timing Frictions, Liquidity, and the Design of High-Skilled Visa
Fees.** Sane Wu, University of California, Berkeley. November 2026.

| Item | Value |
|---|---|
| Manuscript | `paper/main.pdf`: 55 pages, US Letter, 747,121 bytes |
| SHA-256 | `49830dea86777a15727422bf4302f4ac7b30c98231e804599402cfcbe34a48a9` |
| Commit and tag | Annotated tag `v1.0-working-paper` on the local audit commit (`git show v1.0-working-paper`) |
| Remote | `git@github.com:sane-wu-berkeley/opt-talent-research.git` (private). **Not yet pushed**; see §6. |
| Audit | `paper/FINAL_AUDIT.md` (Addendum R5: PASS), `paper/SOURCE_VERIFICATION.md`, `paper/REVISION_LOG.md` |

## 1. What changed in this release

* **Theory.**
  * Prop. 1(e): Nash bargaining over the advance only, with the disagreement point and outside
    option stated.
  * Prop. 3(c): the fee split is stated to first order.
  * Prop. 4(a): existence of the equal-revenue deferred rate is proved.
  * Prop. 6: holds for contractions only, with the atom at capacity treated.
* **Policy facts, current to November 25, 2026.**
  * DHS revenue estimates.
  * Refund terms.
  * D/S rule set aside.
  * CPT guidance stayed.
  * $100,000 payment vacated, with the stay denied, and extended to September 2027.
  * $103,265 H-1B fee NPRM.
  * California AB 692 and AB 1697.
  * New York Trapped at Work Act.
* **Replication.** The wording separates the programming behavior the deposit establishes from
  interpretation. Results are unchanged.
* **Presentation.**
  * References are complete and consistently punctuated.
  * Two tables were re-laid out.
  * The CPI deflator is stated.
  * One standard error was corrected for rounding (0.048 → 0.047).

No headline number changed. See `paper/REVISION_LOG.md` (R4).

**R5 release-blocker resolution (November 25, 2026).**

* Every material input was verified against its official provider: USCIS, the H-1B Employer
  Data Hub, DOL, NCES, IFP and a PolicyEngine rerun. None differs.
* The introduction now separates the reproduced programming behavior from interpretation.
* The tax rate's federal and state parts are attributed to their sources (IRS and PolicyEngine).
* The paper is 55 pages.

See `paper/REVISION_LOG.md` (R5).

## 2. Building the PDF

```
cd paper
latexmk -pdf main.tex        # or: pdflatex main && bibtex main && pdflatex main && pdflatex main
```

* Tested with pdfTeX 1.40.22 (TeX Live 2022) and latexmk 4.76.
* The style is the local `paper/aer.bst`, unmodified.
* Every number in the text comes from `paper/v2_numbers.tex` through `\V{...}` macros. Red
  values would mark provisional inputs; there are none.

## 3. Reproducing the numbers

**Environment.** Python 3.10 with numpy 2.2, pandas 2.3, scipy 1.15, pyarrow and pyfixest 0.60.

**Data.** The raw public extracts are not in Git: IPEDS, the ICPSR 248186 deposit, the IFP
SEVIS release and the DOL LCA files. See `README.md` and `COLLABORATION.md` for the private
research snapshot and the download scripts. Recorded checksums are in
`calibration_v2/historical_inputs/local_sources.tsv`,
`calibration_v2/historical_inputs/dol_source_manifest.tsv` and
`research_audit_2026-10-27/download_manifest.json`.

From the repository root:

```
python theory/v2/check_v2.py                               # 47/47
python scripts/task11/verify_task11.py                     # 146/146
python scripts/historical_inputs/verify.py                 # exit 0
python research_audit_2026-10-27/scripts/verify_merge_bug.py
python paper/check_v2_numbers.py                           # 0 provisional, 0 undefined
python scripts/audit/independent_recompute.py              # 35/35, independent of the implementation
python scripts/audit/rr_lp_check.py                        # RR identified sets vs linear programs
```

* **Seeds.** `joint_test_coding.py` uses 20261124 (999 draws); `rr_sensitivity.py` uses 7
  (20,000 draws).
* **Harmless difference.** `scripts/historical_inputs/entry_estimands.py` reproduces Table 9.
  It also rewrites `entry_estimands.tsv` with a PPML standard error that differs at the 11th
  decimal; this is numerical noise.

## 4. Interpretation guardrails

* **0.152 is a ratio.** It is model-conditional and holds under Proposition 7 (i)–(v). It is not
  an identified lower bound.
* **The level is not robust.** The 1.93 log-point level scales a historical response that is not
  robustly identified.
* **Offer-share range.** The range is a scenario bracket, not a confidence interval.
* **MVPFs.** These are discrete-fee ratios, not marginal values.
* **Deferred benchmark.** It is frictionless, not an implementable schedule.
* **Parallel-trends sensitivity.** This is an exploratory approximation, not HonestDiD inference.

## 5. Known limitations

* **Unverified, non-material sources.** Seven bibliography entries remain unverified: Open Doors,
  the IMF mirror for the B.7 appendix exercise, two lender pages, the live USCIS
  processing-times page, the registration page and the FY2023 I-765 file. Reasons are in
  `paper/SOURCE_VERIFICATION.md` §8.
* **SEVIS counts.** The spell counts reproduce within 3 of 290,397, because of tie-breaking in
  `mode()`.
* **Standalone excerpt.** `paper/model_v2_standalone.pdf` is an excerpt. Its cross-references to
  sections outside it print as "??".
* **Replication correspondence.** The original authors have acknowledged the reconciliation
  materials and are investigating. They have not confirmed the correction, and the paper implies
  no endorsement.

## 6. Data redistribution

* **Third-party files are not in this repository.** No raw third-party file is tracked or in
  Git history.
* **Files without redistribution permission.** Permission to redistribute could not be
  established for:
  * the ICPSR 248186 deposit (no license on its DOI record);
  * the IFP OPT Observatory files (no repository license).

  They must not be added to a public release.
* **Private snapshot.** The GitHub release `research-snapshot-2026-11-22` is a private research
  archive. Keep it private.
* **Retrieving the data.** Users download every source from its provider:
  * `download_manifest.json`, `calibration_v2/historical_inputs/local_sources.tsv` and
    `dol_source_manifest.tsv` give the URLs.
  * `scripts/audit/primary_source_checksums.tsv` gives the SHA-256 of each official file as of
    November 25, 2026.
* **Restricted downloads.**
  * The ICPSR deposit needs a free openICPSR login (DOI 10.3886/E248186V1).
  * The IFP data are linked from github.com/Institute-for-Progress/OPT-observatory.

## 7. Completing the release (push)

* **Already done in the audit environment:** all release blockers are resolved, and the audited
  changes are committed and tagged locally.
* **Why the push wasn't done:** the environment has no SSH access to GitHub, and the repository
  is private. From your own machine, in the repository:

```
git log --oneline -1 && git show --stat v1.0-working-paper | head -20   # review
git ls-remote --tags origin v1.0-working-paper                            # must print nothing
git push origin main
git push origin v1.0-working-paper
git ls-remote origin refs/heads/main refs/tags/v1.0-working-paper        # verify
sha256sum paper/main.pdf    # 49830dea86777a15727422bf4302f4ac7b30c98231e804599402cfcbe34a48a9
```

**If the remote already has `v1.0-working-paper`.** The push is rejected. Do not force it:
compare that tag with yours and choose a new tag name. `main` is ahead of `origin/main` by the
earlier commits `5db0ef3` and `9d296b6` plus the audit commit, so the push is a fast-forward.

Do not upload to SSRN until the tag is on the remote.
