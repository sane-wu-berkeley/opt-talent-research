# Audit of `1_program.do`

**Update after receipt of V1.** The inputs listed below have been recovered. The [completed comparison](icpsr_v1_replication.md) supersedes the preliminary dependency assessment and verifies how the merge assigns cohorts.

Prepared November 22, 2026. This note records what the supplied replication program actually does. It is an audit of the code, not a successful execution or a reproduction of the paper's estimates.

## Provenance and scope

The user supplied `/Users/sanewu/Downloads/1_program.do`. An unchanged local copy is retained at `documentation/replication/1_program.do` (excluded from Git). Its SHA-256 is `78c8335f2ae0f87edfab3b32d7d65ffabaa93564d6f770414af1953e87d7920a`.

The program loads `C2004_A` through `C2023_A`, standardizes IPEDS race and award variables, and appends 20 annual files. It uses a seven-character CIP string filter intended to retain six-digit CIP rows, plus six award-level categories (associate's, bachelor's, master's, doctorate, total degrees, and total degrees/certificates). It sums the rows to **national CIP × award level × year** before estimation. The string filter also admits a space-padded aggregate code in some years, as detailed below. Although it retains `MAJORNUM` when loading files, it does not filter that variable before summing. Consequently, its counts can include both first- and second-major records; the exact implications for each award measure need to be checked against IPEDS documentation and source rows. The current 2016 pilot instead uses first-major, master's, **institution × CIP × year** rows over 2010–2019. The pilot is therefore an extension and diagnostic, not a replication of this program.

## Policy treatment and estimator

The code reads the 2008, 2011, 2012, and 2016 STEM degree lists, combines two-digit family and explicit six-digit eligibility, and assigns each CIP to its *first* eligible cohort: 2008, 2011, 2012, or 2016. It uses inverse hyperbolic sine of nonresident, other, and total completion counts as main outcomes. The estimator is Stata `csdid`, with national CIP as the panel unit, calendar year as time, first-eligible year as treatment cohort, and not-yet-treated comparisons. It requires 20 observations for a CIP × award-level panel before trimming treated cohorts to event time −5 through +6. It plots event studies for bachelor's and master's awards.

The treatment is eligibility for a STEM OPT extension by degree field. The outcomes are **awards**, not OPT participants, job starts, processing times, or wages. This design cannot directly identify the effect of the proposed university fee or the three-party welfare loss from timing uncertainty. It could serve as a historical benchmark for field-composition responses, subject to the usual policy-timing and comparison-group assumptions.

## Files and software still needed for exact execution

1. Annual `C2004_A`–`C2023_A` Stata files (or a documented conversion of the official NCES source files).
2. The four author-prepared eligibility workbooks with the names and sheets expected by the program: `nces_cip_codes_rule_2008.xlsx` (`Table 1`), `stem-list-2011.xlsx` (`Table 1`), `ICE-stem-list-2012.xlsx` (`Table 1`), and `stemList2016.xlsx` (`STEM_CIP_2016`). None was supplied with this `.do` file.
3. Stata plus the user-written `csdid`, `event_plot`, `estadd`, and `esttab` commands. The code's initial `cd` points to the author's Windows directory and must be changed for local execution.

Official NCES annual files are already in the local ignored data folder, and dated 2011, 2012, and 2016 policy PDFs are in the local ignored documentation folder. These can support an independently documented reconstruction of the treatment lists. It should be labelled an *independent reproduction* unless the four author-prepared workbooks can be obtained and checked byte-for-byte.

## Audit issues to resolve before interpreting estimates

- **First versus second majors.** Compare counts with and without `MAJORNUM==1`. Do not silently substitute one definition for the other in a claimed replication.
- **Space-padded aggregate code.** In the official NCES CSVs for 2008–2013, the institution total CIP value is `"99     "`, seven characters including spaces. The program's `length(CIPCODE)==7` filter therefore retains these aggregate rows in `ipeds_main` and the intermediate national panel. For example, official 2010 master's first-major rows at this code sum to 702,589 awards. The value is `"99"` in 2004–2007 and 2014–2023, so a true 20-year balanced CIP panel should drop it before `csdid`. Verify this exclusion in the reconstructed regression sample, and exclude the aggregate code explicitly when making descriptive totals.
- **Policy cohort construction.** Reconstruct and compare the four dated lists, including whether the 2016 cohort contains genuinely newly eligible observed CIPs. The 2016 pilot found no change among its observed 2010-CIP master's codes when comparing the 2012 and 2016 lists, but that narrower result does not settle the full 2004–2023 panel.
- **CIP revisions.** Audit 2010 and 2020 CIP changes before interpreting `N==20` as a stable field panel; a fixed code can change meaning or disappear across classifications.
- **Staggered timing.** The code calls the 2008, 2011, 2012, and 2016 eligibility changes separate treatment cohorts, even though the 2016 rule also changed extension duration and obligations for previously eligible degrees. The resulting estimate should not be described as a single 2016 policy effect.
- **Implementation checks.** The gender table lists `dd_domestic_w_12` twice where the second entry appears intended to be `dd_domestic_m_12`; verify against the published table. No source data or results were available in this audit to test whether this affects only presentation.

## Immediate research decision

Use this program as the **published benchmark specification** and preserve its choices during replication. In parallel, retain the institution-level 2016 pilot for the proposed paper's design work. The next executable step is to create a documented eligibility crosswalk from the dated primary-source lists, then build a national CIP × award × year panel from the local NCES files and reconcile it to the benchmark's sample counts. Do not report a replicated coefficient until these checks pass.
