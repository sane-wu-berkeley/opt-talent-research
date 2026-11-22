# OPT research: literature review and data feasibility audit

Prepared for Sane Wu, October 27, 2026. The existing manuscript was not revised.

## Main decision

**Proceed with a public-data replication and institutional-reallocation pilot. Do not yet estimate a causal effect of authorization uncertainty or claim a top-five contribution.**

The strongest immediately feasible design is a program-level event study/triple difference around the 2016 STEM OPT policy package, comparing nonresident and other degree completions across eligible and comparison fields. Its substantive extension would examine how institutions adjust their program mix and market shares, and whether those responses differ with pre-policy financial exposure. Such heterogeneity is not a causal estimate of financing constraints. The 2016 reform is a bundle, not a pure uncertainty intervention.

Start with 2010–2019 master's-program outcomes to allow completion lags while avoiding the pandemic. Preserve the wider downloaded historical panel for descriptive and separately specified robustness work. Historical eligibility, code changes, finance reporting and pre-trends must be audited before fitting this design.

## Read these reports

1. [Data feasibility audit](data_feasibility_audit.md): exact downloaded coverage, validation, missing years and measurement rules.
2. [Literature and novelty review](literature_review.md): twelve empirical studies, theory foundations, verified source use and unresolved access gaps.
3. [Empirical design review](empirical_design_review.md): preferred specification, estimand, competing explanations, inference, and go/no-go criteria.

## What was acquired

- **101 IPEDS data files and 101 dictionaries:** seven selected modules continuously for file years 2010–2023; completions, directory and reporting flags additionally for 2024. The public/nonprofit finance files cover fiscal years ending 2010–2023.
- **Open Doors:** six distinct historical workbook datasets through academic year 2024/25, plus Fast Facts PDFs. One academic-level workbook is also retained under an initial alias; it is not an additional dataset.
- **OPT Observatory:** the 1.99 GB compressed cleaned microdata archive, containing the requested FY2010–2022 annual files and earlier files. All substantive archive members passed CRC reading and SHA-256 hashing. The expanded content is 24.88 GB; it is retained compressed.
- **Official ICE aggregates:** 2007–2024 OPT/STEM/CPT tables and the 2024 SEVIS report.
- **Supporting sources:** dated policy documents, five successfully downloaded research PDFs, and source documentation.

The source inventory records **238 successfully downloaded resource paths, approximately 2.30 GB**, including documentation and an intentionally retained duplicate workbook alias. It also records 38 failed target paths. Those include unretrieved recent annual files, a blocked historical STEM list and a paper PDF with a certificate error. They are not silently omitted or described as zero observations.

## Why the original timing design is not yet feasible

The public SEVIS release lacks documented application/adjudication and offer-withdrawal dates. Its current documentation also reports unreliable employer–authorization pairings from FY2015 onward and no persistent cross-year person identifiers. Existing files can support carefully constructed aggregates, but cannot identify canceled employment matches or pure processing uncertainty. No 2023–2026 microdata file is in the acquired archive.

The novelty review found direct recent competition: Amuedo-Dorantes and Shih (2026) already studies OPT reforms and completions; Kwon, Lee and Monras (2026) already studies the 2016 reform and local economic outcomes. A sample update or standard event study alone does not establish a new contribution.

## Audit trail

- `audit/download_inventory.csv`: source URLs, file status, sizes and hashes.
- `audit/all_download_attempts.json`: original attempts and retries, including failures.
- `audit/ipeds_file_inventory.csv`: actual file years, rows, keys, encodings and parsing diagnostics.
- `audit/ipeds_variable_dictionary.csv`: 9,704 source variable definitions for harmonization.
- `audit/sevis_archive_inventory.json`: archive members, years, fields and validation.
- `audit/open_doors_workbook_inventory.json`: actual sheet/year coverage.
- `audit/open_doors_academic_levels_2009_10_to_latest.csv`: transparent national-count extraction with reconciliation diagnostics.

The downloaded records are source material, not a finished harmonized panel. Scripts preserve original data and produce audit outputs separately. No causal model was estimated, no institution or author was contacted, and no restricted data access was obtained.

## Next decision gate

First reproduce the closest published reform result, finish dated STEM/CIP mapping, and determine whether institutional reallocation is economically important beyond recoding and existing findings. In parallel, assess access to linked authorization and employment records for the distinctive timing mechanism. Revise the paper only after that evidence clarifies which contribution is defensible.

## Pilot update, November 22, 2026

The first 2016 measurement pilot is in [pilot_2016/README.md](pilot_2016/README.md). It builds the 2010–2019 master's completions panel, verifies the 2012 and 2016 STEM lists, and records national trend and observed school–program-cell diagnostics. These descriptive results are not a replication of the published causal estimate.
