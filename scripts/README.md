# Reproduce the independent STEM OPT analysis

Use Python 3.12. From the repository root, install the locked environment and run the five stages.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements.txt
.venv/bin/python scripts/run_pipeline.py
```

The runner uses the repository-relative paths in `common.py` and caps numerical-library threads. Stages 01–05 recover the crosswalk, build the panels, estimate national models, estimate institutional models (including annual PPML), and render the final figures and report. Raw archives are looked up in `research_audit_2026-10-27/data/ipeds/YYYY`. Stage 01 looks for dated PDFs and taxonomy exports in `documentation/policy` relative to that audit directory. Missing IPEDS archives receive at most two attempts with a 15-second wall-clock timeout apiece. A 404 ends the attempts for that file. Missing-input reasons are cached beside the archive as .unavailable files. Remove one marker to refresh that particular endpoint on a later run. The annual archive and SHA-256 table records actual local coverage. Exact reproduction uses the recorded archive fingerprints. The author workbooks are unnecessary for this independent analysis.

The local `data/benchmark` directory contains the unique-key national and school degree panels, raw-level and major-order inputs, dated crosswalk edges and eligibility flags, annual school partitions, financial covariates and complete regression outputs. Source, processed and legacy inventory CSVs remain local. Compact tables and vector figures are Git deliverables. The local panels can be opened with DuckDB or pandas. Revised and provisional release selection, overlap checks, scope, and treatment exclusions are documented in the [report](../research_audit_2026-10-27/benchmark_and_identification_report.md).

The historical interpretation in Stage 05 describes the audited release. On newer releases, inspect estimates, coverage, and the narrative before using or citing the report.

## ICPSR V1 comparison

After placing project 248186 V1 in the ignored ICPSR directory, run `python scripts/icpsr_inputs.py` followed by `python scripts/icpsr_estimates.py`. These verify count outcomes and treatment assignments and produce the [replication comparison](../research_audit_2026-10-27/icpsr_v1_replication.md). The optional `icpsr_native.py` runner requires a licensed Stata installation.

## Quantitative integration

Stage 6 uses the deposited V1 files, the earlier reconstructed institution and eligibility panels, and the public sources listed in the [calibration audit](../research_audit_2026-10-27/calibration_input_audit.md). Run `python scripts/06_production_counterfactuals.py --refresh-inputs` to rebuild the quantitative tables and figures. The historical master runner accepts `--with-theory` to include this stage. To rebuild the manuscript PDF, put Pandoc 3 and Tectonic on PATH and run `python scripts/render_quantitative_draft.py`. For the theory PDF, run `tectonic -X compile main.tex` from `theory/`.
