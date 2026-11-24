# OPT, university financing, and international talent

Research materials for a proposed economics study of Optional Practical Training (OPT), university financing, and the timing of student, university, and employer decisions. The independent empirical reconstruction covers national degree completions from 2004 to 2024 and institutions from 2010 to 2024. Read the [benchmark and identification report](research_audit_2026-10-27/benchmark_and_identification_report.md) and [reproduction guide](scripts/README.md).

Start with the [research audit overview](research_audit_2026-10-27/README.md), then read the [literature review](research_audit_2026-10-27/literature_review.md), [data feasibility audit](research_audit_2026-10-27/data_feasibility_audit.md), and [empirical design assessment](research_audit_2026-10-27/empirical_design_review.md).

The [ICPSR V1 replication check](research_audit_2026-10-27/icpsr_v1_replication.md) compares the deposited panels, four eligibility workbooks and benchmark estimates with the historical reconstruction.

The [current manuscript](paper/main.pdf) and [v2 extraction and calibration report](calibration_v2/README.md) incorporate the November 23 public-data results. The prespecified tuition identification check fails. The paper reports the measured inputs, historical results and conditional welfare analysis.

## Data and reproducibility

The [private research snapshot](https://github.com/sane-wu-berkeley/opt-talent-research/releases/tag/research-snapshot-2026-11-22) contains the source data, derived panels, ICPSR V1 files, and supporting materials available on November 22, 2026. The [collaborator handoff](COLLABORATION.md) explains where to start and how to restore the data. The repository keeps large files out of Git history. The [archive inventory](research_audit_2026-10-27/tables/source_members.md) identifies the selected IPEDS releases.

The Python scripts in `research_audit_2026-10-27/` download the available public files and validate their containers, coverage, and selected fields. Run them from a separate working copy with network access and adequate disk space. Review endpoint errors in the manifests; several catalog-listed recent files could not be retrieved during the October 27, 2026 audit. Source URLs may change. The public SEVIS archive has documented limitations for employer-period matching from FY2015 and contains no 2023–2026 annual files.

## Research status

The 2016 master’s event study shows a differential increase in 2015. The analysis supports descriptive work on program growth and institutional reallocation. A causal study of authorization uncertainty requires linked application, decision, offer, and financing dates that are unavailable in the acquired public records.

The 2026 university OPT fee is a proposed rule, not an observed implementation. Its proposed $70,000 initial and $30,000 subsequent charges differ from the separate H-1B payment and from hypothetical $100,000 scenarios in earlier work. See the [official proposed rule](https://www.govinfo.gov/content/pkg/FR-2026-10-08/html/2026-20660.htm).

## Attribution

The cleaned SEVIS data were published by Violet Buxton-Walsh and Jeremy Neufeld, [OPT Observatory](https://optobservatory.org/), Institute for Progress (2025), from ICE records obtained under FOIA. IPEDS is published by the National Center for Education Statistics; Open Doors is published by the Institute of International Education. Consult their original documentation before reusing the data.

## Quantitative manuscript

**Paying before the Job Offer.** [Full economics manuscript (PDF)](paper/main.pdf) · [LaTeX sources and build instructions](paper/README.md)

[Earlier quantitative note](research_audit_2026-10-27/manuscript_draft.pdf) · [Formal theory and proofs](theory/main.pdf) · [Public input audit](research_audit_2026-10-27/calibration_input_audit.md) · [Computational appendix](research_audit_2026-10-27/production_methods.md)
