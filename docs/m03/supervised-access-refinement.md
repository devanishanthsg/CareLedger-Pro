# Public supervised access · M03 Task 04

[VerifiedPartitions](../../machine_learning/preprocessing/boundaries.py) now provides supervised(binding, partition, inputs). Pass a session-issued binding, an explicit training, validation or testing string and a nonempty tuple of unique source names from binding.features. Each item is an ordered tuple of selected values paired with the binary outcome. No supplied memberships, callbacks, identifiers or annotated raw records.

The session checks binding identity, source fingerprints, frozen manifest and assignment digest. It pairs one immutable tag with one validated source row in strict source order. The existing eligibility decision uses that row's target and, where needed, disposition. Exclusion must match membership. The same row supplies the selected predictors. All split counts and provenance are checked again on exhaustion. Discard partial results on failure. Never accept an unfinished stream as verified.

The two task adapters expose supervised(session, spec, partition). They convert only the selected tuple to a mapping and pass it to the approved transform. Labels travel separately. The shared layer controls M02 predictor eligibility. Task-level allowlists further exclude timing-sensitive variables. No fit interface or scientific policy changed.

This supersedes the private session dependency described in [Task 03](diabetes-feature-specification.md). The [diabetes adapter](../../machine_learning/feature_engineering/diabetes.py) and [heart adapter](../../machine_learning/feature_engineering/heart.py) both use public methods. Each partition stream scans its source, trading repeated validation for bounded memory and explicit access. The combined verification reuses one session and one master replay. The nested diabetes session timer covers binding retrieval only.

Training remains the only fit partition. Reserve validation for development and explicitly request testing only for authorized verification or final evaluation. This is a trusted local research boundary. It cannot enforce user authorization or prevent malicious callers from reading local files.

## Reproduction

From the repository root run:

```powershell
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv-ml\Scripts\python.exe -B -m machine_learning.feature_engineering.heart D:\CareLedger-Pro-data
```

The second command emits aggregate JSON only. Compare with [recorded evidence](heart-feature-verification.json) ignoring durations. For each specification count distinct exact little-endian float32 byte strings in temporary partition counters using the diabetes overlap helper. Shared counts measure distinct intersections. Later hits sum matching observations in the second named partition, and later_fraction divides by that partition's size. Exact byte comparison is sensitive to rounding and signed zero. No keys are published or persisted. Matching encodings cannot prove shared identity and must never trigger silent reassignment.
