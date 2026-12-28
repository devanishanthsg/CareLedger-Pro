# M06 · Patient grouping and leakage controls

## Frozen evidence

J. Clore, K. Cios, J. DeShazo and B. Strack (2014), [Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Preserve [source files](../m01/readmission-acquisition-manifest.json) unchanged. Research processing selects discharges, maps outcomes and encodes fixed predictors.

Follow [M02-04.1](../m02/eligibility-and-outcome-rules.md) exactly. Exclude death (11, 19–21), hospice (13, 14), acute transfer (2, 29), unknown (18, 25, 26) and unresolved destination (5, 9, 10, 12, 15, 23, 27, 28, 30). Preserve the original allowlist and reject unrecognized codes. From 101,766 encounters, 11,064 exclusions leave 90,702. Preserve repeat encounters and mixed outcomes. Map literal `<30` to 1 and `>30` or `NO` to 0. Negative means no recorded early return. Exact day 30, complete follow-up and outside-network capture are unresolved. Planned and unplanned returns cannot be separated. No prospective clinical validity is established.

[Published M02-05.1 manifest](../m02/partition-manifest.json), seed 42. Assignment SHA-256 `74cf0342c949d9ec78611af4f5c475af29d10d2ac9e208e8dd92c8b9af9b7bf5`.

| Split | Encounters | Patients | Negative | Positive |
| --- | ---: | ---: | ---: | ---: |
| Training | 64,786 | 46,425 | 57,605 | 7,181 |
| Fixed validation | 12,957 | 9,330 | 11,521 | 1,436 |
| Reserved testing | 12,959 | 9,289 | 11,522 | 1,437 |
| Eligible | 90,702 | 65,044 | 80,648 | 10,054 |

All three published patient intersections are zero. There are 14,563 repeated groups and 5,536 mixed-outcome groups overall. These are aggregate checks only. No new assignment replay.

## Task 02 prerequisite

[VerifiedPartitions](../../machine_learning/preprocessing/boundaries.py) exposes binding(study) and supervised(binding, partition, inputs). The latter yields a selected predictor tuple and binary label in source order. Neither it nor predictors supplies a same-row patient token. [Grouping](../../machine_learning/preprocessing/grouping.py) already codes patient equality inside preprocessing. Separate collection or positional joins outside that boundary cannot guarantee authorized alignment.

Propose a public readmission training-only stream within VerifiedPartitions. Accept a verified readmission binding and allowlisted predictor tuple, with no caller-selected partition. Yield predictors, encounter label and an ephemeral opaque group token together from the same authorized training row. Within a session assign a unique dense token per patient in deterministic first-training-occurrence order. Discard the lookup and tokens at session close. Never emit raw keys, log tokens, export assignments or pass groups into features. Keep existing integrity, eligibility and end-of-stream checks. Reject stale or foreign bindings, restricted projections and nontraining requests. Invalidate incomplete streams before fitting.

Require synthetic tests of repeated and mixed labels, distinct patients with identical predictors, deterministic grouping, alignment, exhaustion, tampering and denied access. Use one authorized expanded projection to derive both contexts by their declared field order. Keep groups only for splitting and overlap checks. Until approved and tested, block selection. No private access or row-level fallback.

## Leakage and interpretation

Allow only the [two declared schemas](model-architecture.md). Exclude patient_nbr, encounter_id, readmitted, derived outcomes, group and partition identifiers, discharge_disposition_id, number_diagnoses, diag_1–diag_3, individual medications, change, diabetesMed and every other withheld field. Keep identity inside grouping. Numeric keys do not establish chronology.

[M03 aggregate evidence](../m03/readmission-feature-verification.json) recorded test feature-pattern matches of 98.46% minimal and 7.91% expanded. Different encounters can share identical vectors. These rates neither identify patients nor rule out leakage. Age, care access, utilization and testing practices may proxy disparities. Discharge exclusions, historical coverage and timing uncertainty limit transportability.
