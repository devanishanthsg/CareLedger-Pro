# M06 Task 04 · Fixed validation and retention

Monish · Nishanth review pending. [Model cards and full tables](readmission-model-card.md) · [Validation JSON](readmission-validation-results.json) · [Manifest](model-artifact-manifest.json) · [Reproduction evidence](artifact-reproducibility-verification.json)

## Integrity and population

Started from 8ddca04e0e66fcaa72057444a2ea5b2108b4d5c4. Verified immutable lock 1ceb917f819fbba990449e08fc25c0580267831bc1f4546bae692c1b2112dd65 and CV evidence d7a7e0d062d003e90799ec474126f2ae576678eb05bc350e3920f6f3ebc230c2. Equal full-precision mean fold AP independently recovered R02 and R01 before validation. No tuning or weighted selection. Historical Git inventories matched 10 + 8 + 13 + 16 + 16 + 23 = 86 entries. Current inventory covers 27 files.

One verified M02 session authenticated frozen assignments and zero patient overlap. M02-04.1 eligibility, M02-05.1 partition, seed 42. Fully exhausted one grouped expanded training stream (64,786 encounters, 46,425 groups, 57,605 negatives and 7,181 positives), then one ordinary supervised expanded validation stream (12,957 encounters, 11,521 negatives and 1,436 positives). The 9,330 validation patient count comes from authenticated membership. No validation tokens. Both streams yielded aligned widths 13 and 25 with an exact common prefix. Internal replay served authentication only. Reserved 12,959 encounters remained unevaluated.

## Fixed budget

Six primary fits, two shared dummy fits and two independent seed-42 replicas from zero. Eight evaluations, no replica validation inference. Ten logical fits and 80 optimization passes. Including Task 03, 38 logistic fits and eight references total 46 fits and 380 passes. No retries.

## External states

| Relative to D:\CareLedger-Pro-data | Bytes | SHA-256 |
| --- | --- | --- |
| artifacts/readmission/minimal-v1/configuration-r02-seed42.model.json | 670 | 030b57b5066a69c7ca9164e05325e66d17dca2412ea9f55ed3adb1539ef46b84 |
| artifacts/readmission/expanded-v2/configuration-r01-seed42.model.json | 899 | cc01aeeb2bf4017868682e898311b6ba0a2320fed650e8a8299a4f09ff2a9c9e |

Both replicas matched coefficient and intercept bytes, state, canonical JSON, SHA-256 and synthetic output exactly. Only original seed-42 payloads were retained externally. Check expected identity and the trusted manifest before use. Synthetic fixture uses np.eye(3, width, dtype=np.float32), SHA-256 of C-order [0,1] probabilities as <f8.

## Timing in seconds

Values are monotonic wall / Python process CPU. CPU measures scheduled processing rather than elapsed time. Stage total includes preflight, verification, both extractions, experiment, publication and reload. Excludes imports, peak query and evidence writes. Experiment includes initialization, references, primaries, replicas and checks. Fit covers estimator or training calls only. Inference covers probability generation. Evaluation covers probability checks, metrics and confusion reconciliation. Replica totals include initialization and deterministic checks. Nested times are not additive.

| Stage | Wall | CPU |
| --- | --- | --- |
| authentication | 234.253053 | 228.921875 |
| training_extraction | 17.216693 | 16.796875 |
| validation_extraction | 7.721932 | 7.640625 |
| experiment | 4.419062 | 4.421875 |
| publication_and_reload | 0.098910 | 0.046875 |
| total | 263.761474 | 257.890625 |

| Run | Fit | Inference | Evaluation |
| --- | --- | --- | --- |
| most_frequent | 0.008515 / 0.000000 | 0.000171 / 0.000000 | 0.017087 / 0.015625 |
| prior | 0.004158 / 0.015625 | 0.000473 / 0.000000 | 0.015625 / 0.015625 |
| readmission-minimal-v1 42 | 0.475405 / 0.468750 | 0.002471 / 0.015625 | 0.018049 / 0.015625 |
| readmission-minimal-v1 123 | 0.455143 / 0.453125 | 0.002986 / 0.000000 | 0.018294 / 0.015625 |
| readmission-minimal-v1 2026 | 0.486297 / 0.484375 | 0.003002 / 0.000000 | 0.018694 / 0.015625 |
| readmission-expanded-v2 42 | 0.548042 / 0.546875 | 0.003857 / 0.000000 | 0.019937 / 0.015625 |
| readmission-expanded-v2 123 | 0.533536 / 0.531250 | 0.003978 / 0.000000 | 0.020774 / 0.015625 |
| readmission-expanded-v2 2026 | 0.541618 / 0.531250 | 0.004094 / 0.000000 | 0.021181 / 0.031250 |

| Reproduction | Fit wall | Fit CPU | Total wall | Total CPU |
| --- | --- | --- | --- | --- |
| readmission-minimal-v1 | 0.473800 | 0.484375 | 0.490343 | 0.484375 |
| readmission-expanded-v2 | 0.553704 | 0.562500 | 0.577711 | 0.578125 |

Peak working set 205869056 bytes. Task 03 reported 10,027.098 s authentication and 10,069.161 s total with an unresolved timing discrepancy. Avoid cross-run performance conclusions.

Overall elapsed time exceeded CPU time by 5.871 s. Short CPU intervals show coarse increments including zero readings. These clocks measure different quantities. The Task 03 timing anomaly remains unexplained.

## Verification

The unchanged baseline passed 335 tests in 23.437 s. With six new synthetic and historical tests, 341 passed before training in 26.329 s and after training in 27.265 s. The legacy verification-only commands matched all three expected digests. The following independent process matched both readmission synthetic digests without access to training or validation records.

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.readmission_artifact D:\CareLedger-Pro-data --verify-only
```

These are research baselines only. Both seed-42 models missed 1,431 of 1,436 positive encounters. See the model cards for interpretation and limits.
