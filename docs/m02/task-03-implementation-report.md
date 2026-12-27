# M02 Task 03 | Immutable ingestion and schema validation

Monish, pending Nishanth's review. Base 1c6fbec718fddfccf45786af903006223803d0b1. Existing isolated CPython 3.14.6 on Windows AMD64. No new packages. Cost ₹0.

From the repository root use the external parent of raw/ as DATA_ROOT.

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.preprocessing.validation DATA_ROOT
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests -v
```

The [validator](../../machine_learning/preprocessing/validation.py) streams each source for field checks and reuses the M01 audit in a second pass for reconciliation. Memory scales with distinct record fingerprints and local keys during the audit pass. Neither those sets nor derived records are saved. See [schema boundaries](schema-specifications.md) and [aggregate evidence](ingestion-validation-summary.json).

| Study | Rows × fields | Targets in source order indicated | Missing |
| --- | --- | --- | --- |
| Survey | 253,680 × 22 | 0/1/2 = 213,703 / 4,631 / 35,346 | 0 |
| Cleveland | 303 × 14 | 0/1/2/3/4 = 164 / 55 / 36 / 35 / 13 | 4 ca, 2 thal |
| Encounter | 101,766 × 50 | &lt;30 / &gt;30 / NO = 11,357 / 35,545 / 54,864 | 192,849 across 100,723 rows |

The final run took 21.7531 seconds including all four before/after SHA-256 comparisons against manifests. No malformed records, unexpected fields or M01 discrepancies. All 23,899 repeated survey occurrences and all prediabetes responses remain. Three mapping sections contained 8, 30 and 25 codes, respectively. No absent codes. Both local identifiers were complete. The audit reconciled 71,518 distinct patients and 16,773 with repeat visits. No patient-level output.

The first sandbox test invocation encountered temporary fixture permission errors. With normal Windows temporary access, 47 tests passed in 8.303 seconds, including 23 prior tests, 15 ingestion tests and 9 schema tests. No tests were removed. New coverage is in [ingestion](../../tests/test_dataset_ingestion.py) and [schemas](../../tests/test_dataset_schemas.py).

Starting footprint was 329,071,843 logical bytes including the environment and four originals. No derived dataset was written. Only source, synthetic tests and aggregate documentation belong in Git. Source checks do not resolve feature eligibility, undocumented codes or clinical validity. No filtering, label mapping, imputation, splitting, fitting or training occurred.
