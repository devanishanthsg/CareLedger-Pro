# Frozen M12 matrix v1

Use [M02](../m02/partition-manifest.json) eligibility M02-04.1, split M02-05.1, seed 42, testing fold 0, exact source and assignment digests, original binary outcomes and grouping (predictor patterns for diabetes and heart, whole patients for readmission).

| Batch | Study | Profile | Width | Rows and transforms | Models | Visits |
|---|---|---|---:|---:|---:|---:|
| E1 | Heart | heart-minimal-v1 | 6 | 44 | 27 | 1,188 |
| E2 | Readmission | readmission-minimal-v1 | 13 | 12,959 | 27 | 349,893 |
| E3 | Diabetes | diabetes-expanded-v2 | 20 | 35,579 | 27 | 960,633 |

For each seed (42, 123, 2026), use one shared pooled final and three local plus one round-three global per scenario (approximately IID and quantity skew). Nine per seed gives 54 local, nine pooled and 18 global. All 81 restricted references and current canonical payloads verified against M11 after NTFS checks. Standalone digests establish current integrity only. Original independent historical digests were unavailable. No copies. 48,582 rows × 27 = 1,311,714 visits.

## Source caps per batch

One VerifiedPartitions replay, five full fingerprint passes (two replay, one construction, two stream checks), two selected passes around one testing stream. Replay traverses each source once plus a readmission patient check. The selected study adds one traversal. Synthetic M02 fixtures confirmed these counts and one transformation per selected row.

| Batch | Diabetes streams | Heart streams | Readmission streams | Dictionary loads | Dictionary hashes |
|---|---:|---:|---:|---:|---:|
| E1 | 1 | 2 | 2 | 1 | 5 |
| E2 | 1 | 1 | 3 | 2 | 7 |
| E3 | 2 | 1 | 2 | 1 | 5 |

Zero training, validation or grouped extractions, optimizer fits and aggregations. Scope existing supervised testing to one M12 capability. No M02 policy changes. Limit each batch to 1,800 s, 1 GiB tree working set, one numerical thread, 10 MB temporary and 1 MiB private aggregate evidence (27 compact records plus journal). Target 3 GB combined, hard limit 4 GB, preserve 1 GiB free. Follow the [protocol](evaluation-protocol.md).
