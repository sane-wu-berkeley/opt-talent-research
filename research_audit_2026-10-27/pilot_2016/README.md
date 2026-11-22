# 2016 STEM OPT measurement pilot

Prepared November 22, 2026. This is a data and design diagnostic, not a causal estimate or a revision of the paper.

## What is complete

`build_2016_pilot_panel.py` reads IPEDS Completions files for 2010–2019 and the dated DHS STEM-designated degree lists. It keeps first-major, six-digit-CIP, master's (`AWLEVEL=07`) award rows. The resulting local, compressed panel has **359,706 observed institution × CIP × year rows**, **2,427 UNITIDs**, and **1,147 observed six-digit CIP codes**. It preserves reported zeros and IPEDS status flags. It does not create artificial zero rows for school–program combinations absent from the files.

The official [2012 DHS list](https://www.ice.gov/sites/default/files/documents/Document/2014/stem-list.pdf) has 422 explicit six-digit codes. Of these, 220 are outside the four core series. The [2016 DHS list](https://www.ice.gov/sites/default/files/documents/stem-list-archived.pdf) names the core series 14, 26, 27, and 40 at the two-digit level and explicitly lists 220 additional codes. Those 220 match the 2012 codes outside the core series exactly. No additional core-series code absent from the 2012 list appears in the master's completion panel. Thus the fixed 2016 eligibility flag is unambiguous for these observed 2010-CIP codes. **This does not certify historical eligibility in 2010–2011**, when earlier 2011/2012 list expansions matter.

IPEDS reports *awards*, not necessarily unique graduates, and its U.S. nonresident category is not the F-1 visa population. The panel uses `CTOTALT` and `CNRALT`; other awards are `CTOTALT − CNRALT`. For 2014–2019, every school with both a `CIPCODE=99` master's total and detailed rows reconciles exactly for total and nonresident awards. Earlier files do not contain that aggregate row for this award-level filter, so the same direct check is unavailable for 2010–2013. See [IPEDS survey methods](https://nces.ed.gov/ipeds/survey-components/ipedssurveymethodologyprint?section=2).

## First descriptive checks

| Year | Eligible-field nonresident awards | Comparison-field nonresident awards | Log relative nonresident/other ratio |
|---:|---:|---:|---:|
| 2012 | 36,554 | 53,136 | 1.739 |
| 2014 | 42,968 | 61,602 | 1.642 |
| 2015 | 55,562 | 62,408 | 1.849 |
| 2016 | 71,998 | 65,046 | 2.041 |
| 2019 | 80,107 | 58,393 | 2.097 |

The national relative ratio moves by **0.207 log points from 2014 to 2015** and **0.193 log points from 2015 to 2016**. A simple before/after comparison at 2016 would therefore assign a pre-existing acceleration to the reform. This pattern does not by itself refute a more carefully conditioned event study, but it raises the importance of pre-trend, field-demand, and anticipation diagnostics.

Between 2012 and 2019, eligible-field nonresident awards rise by 43,553. In school × six-digit-CIP cells observed in both years, the net increase is 21,194; cells observed only in 2019 contribute 24,421 and cells observed only in 2012 subtract 2,062. These are **observed-cell accounting categories**. Appearance or disappearance can reflect true program entry/exit, zero/absent reporting, changes in UNITID, or reclassification. It is premature to call the 24,421 awards new programs or interpret the decomposition causally.

The [2016 final rule](https://www.govinfo.gov/content/pkg/FR-2016-03-11/pdf/2016-04828.pdf) changed a 17-month STEM extension to 24 months and introduced other requirements. The policy effect, if identified, is the effect of that package. The [2026 OPT fee notice](https://www.govinfo.gov/content/pkg/FR-2026-10-08/html/2026-20660.htm) is a separate proposed policy; this historical panel cannot estimate its effect or the welfare cost of authorization uncertainty.

## Reproduce and inspect

Run with the bundled Python runtime or another environment with `pandas` and `pypdf`:

```bash
python build_2016_pilot_panel.py
```

The script requires the locally downloaded IPEDS ZIPs and the 2012/2016 DHS PDFs at the paths in the code. It saves the full panel locally as `masters_program_panel_2010_2019.csv.gz`, excluded from Git, and publishes these compact diagnostics:

- `panel_metadata.json`: source hashes, code counts, scope and warnings.
- `yearly_eligibility_summary.csv`: year × fixed-eligibility award counts and missingness.
- `ipeds_reconciliation.csv`: detailed rows versus reported institution totals where available.
- `national_relative_trend.csv`: the descriptive ratio series.
- `observed_cell_decomposition_2012_2019.csv`: endpoint accounting.

The November 22 [replication access note](replication_access_note.md) records the separate search for the exact published package and the acquisition of official 2003–2009 NCES files.

## Next research gate

1. Obtain and read the complete [Amuedo-Dorantes and Shih (2026)](https://www.aeaweb.org/articles?id=10.1257/pandp.20261100) methods and [replication files](https://www.openicpsr.org/openicpsr/project/248186/version/V1/view). The deposit catalog confirms a 2003–2023 study period and lists `1_program.do` and annual IPEDS files, but downloading a file redirected to ICPSR login in this audit. The full article also required publisher access. The present pilot does **not** reproduce their 14–15% estimate.
2. Resolve the 2011/2012 eligibility changes, confirm the 2016 school and program universe, and audit UNITID continuity and code switching. Pre-specify a stable-incumbent and an all-observed-cell sample.
3. Test conditional pre-trends and inference at the level of policy exposure; compare broad-field awards and institutional market shares. Proceed to a causal model only if these checks support it.
4. For the distinctive timing and welfare question, seek linked recommendation, application, decision, offer and actual-start dates. Public IPEDS aggregates cannot supply those dates.
