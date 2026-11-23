# Research handoff · November 22, 2026

**Start with the [ICPSR V1 replication comparison](research_audit_2026-10-27/icpsr_v1_replication.md).** On the authors’ 1,036 balanced fields, changing first-eligible years while holding awards fixed moves the pooled total-degree coefficient from 0.1487 to 0.0603 in inverse-hyperbolic-sine awards. The count reconstruction matches all 27 outcomes across 130,207 deposited rows. The estimate was recomputed in Python. A native Stata 18+ run and comparison to the printed tables remain open.

The [identification report](research_audit_2026-10-27/benchmark_and_identification_report.md) covers the independent NCES analysis, including the pre-2016 increase in nonresident master’s completions. The [code-level disagreements](research_audit_2026-10-27/tables/icpsr_disagreements.md) and [estimates](research_audit_2026-10-27/tables/icpsr_pooled.md) can be reviewed directly in GitHub.

## Data snapshot

The [private GitHub release](https://github.com/sane-wu-berkeley/opt-talent-research/releases/tag/research-snapshot-2026-11-22) holds the data alongside the matching version of the code. Each tar archive preserves paths relative to the repository root.

| Asset | Contents |
|---|---|
| `icpsr-v1.tar.gz` | All 32 author-deposited inputs, programs, documentation and intermediate panels. |
| `analysis-panels.tar.gz` | Independent national and institution panels, crosswalks, model outputs, and ICPSR comparison data. |
| `ipeds-sources.tar.gz` | NCES survey files and dictionaries. |
| `supporting-materials.tar.gz` | Policy sources, literature, Open Doors materials, research documentation, and local audit and pilot outputs. |
| `sevis-source.zip.part-*` | The original OPT Observatory ZIP in numbered parts. This archive is optional for the IPEDS and ICPSR analysis. |
| `SHA256SUMS`, `research-files.json` | Checksums of the downloadable assets and a path, size, and SHA-256 inventory of the original research files. |

For the ICPSR comparison alone, extract **icpsr-v1** and **analysis-panels** into the repository root. See the [reproduction instructions](scripts/README.md) for the Python and Stata entry points.

To restore the full snapshot from a fresh clone, use an account with access to the repository. Run the following in the repository root:

```sh
assets=$(mktemp -d)
gh release download research-snapshot-2026-11-22 --dir "$assets"
(cd "$assets" && shasum -a 256 -c SHA256SUMS) &&
for bundle in "$assets"/*.tar.gz; do tar -xzf "$bundle" || break; done
```

After successful checksum verification and extraction, reassemble the original SEVIS archive:

```sh
cat "$assets"/sevis-source.zip.part-* > research_audit_2026-10-27/data/sevis/clean_OPT_Observatory_data_and_docs_Jan26_update.zip
```

The JSON inventory can be used to confirm the reconstructed ZIP and every extracted file with `shasum -a 256`. Machine caches, installed dependencies and transient download-session records are excluded.
