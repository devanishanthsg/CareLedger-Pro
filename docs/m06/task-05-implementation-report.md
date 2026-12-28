# M06 Task 05 · Integrated engineering verification

Owner Monish. Reviewer Nishanth pending. Scientific approval pending. Clinical deployment unapproved. [Verification evidence](integrated-verification-evidence.json) · [Downstream handover](downstream-handover.md).

## What was checked

Clean synchronized baseline 39207434f6ed31f2f64739a6d991f9354d122ef0 on feature/ml-m06-hospital-readmission-prediction. Python 3.14.6, scikit-learn 1.8.0, NumPy 2.4.6 and pandas 3.0.3. No broken requirements. From the project root:

```powershell
.\.venv-ml\Scripts\python.exe -B -m pip check
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests
```

341 tests passed in 28.761 seconds before changes. 346 passed in 29.785 seconds afterward, with zero failures, errors or skips. Five new tests check immutable publication, aggregate validation, invalid evidence, partition and budget reconciliation and missing-state rejection. Existing synthetic tests cover payload tampering, substitutions and forbidden training access.

Checked Git bytes with git --no-replace-objects show REV:path and SHA-256. Original inventories matched M04 (10), M05 (8, 13, 16), M06 Tasks 02 and 03 (16, 23), and M06 Task 04 (27). The latter also matched current files. All five Task 04 evidence files matched their publication bytes. The three original manifests resolved five canonical states totaling 3,645 bytes. All passed strict config, identity, shape, float64 finiteness, byte round trip and synthetic checks. The [handover](downstream-handover.md) lists the commands. No parameters were exported.

Hashed the original CSV, mapping and frozen manifest as bytes. M02 metadata reports 64,786 training encounters (46,425 patients, 7,181 positive), 12,957 validation (9,330 patients, 1,436 positive) and 12,959 reserved (9,289 patients, 1,437 positive). Zero pairwise patient overlap and the assignment fingerprint are historical evidence. No membership replay or healthcare-row extraction occurred.

## Reconciliation of published results

Task 03 lock and CV hashes matched. Recomputing equal means of three saved unweighted fold APs confirmed minimal R02 (0.191275423463295, alpha 0.001) and expanded R01 (0.19272748928383793, alpha 0.0001). Both used step 0.001, ten epochs and threshold 0.5. Historical primary seeds were 42, 123 and 2026 with seed 42 predetermined for retention.

Both retained models identified only 5 of 1,436 positives and missed 1,431. Both had 11,519 true negatives and two false positives. Accuracy 88.9403% mainly reflects imbalance. Recall 0.3482% and balanced accuracy 50.1654% show why these are research baselines only. Reference precision stays null because neither reference predicted positives.

Count-derived accuracy, precision, recall, specificity, F1 and balanced accuracy reconciled within absolute tolerance 1e-12 across six primary and two reference rows. Checked three-seed defined counts, means, sample SD, minima and maxima for all ten metrics in both contexts. Ranking and probability scores were checked for provenance, range and summary consistency only. No prediction-level recomputation. Stepwise average precision differs from trapezoidal integration of the PR curve. Recorded seed-42 ROC-AUC was 0.622746 minimal and 0.628317 expanded. Mean validation AP of 0.190676 versus 0.190592 shows no clear expanded advantage.

| Historical stage | Logistic | References | Fits | Passes |
| --- | ---: | ---: | ---: | ---: |
| Task 03 selection and sensitivity | 30 | 6 | 36 | 300 |
| Task 04 validation and reproduction | 8 | 2 | 10 | 80 |
| Task 05 new actual-data work | 0 | 0 | 0 | 0 |
| Total | 38 | 8 | 46 | 380 |

Budget exhausted. No additional search, reweighting, training, validation or reserved testing. No additional model or dataset storage. Starting combined storage 330,492,341 bytes.

## Remaining limits

Repeated encounters are dependent. All seeds share the same validation sample and seed spread supplies no patient-population confidence interval. Historical utilization and care access disparities, incomplete follow-up, outside returns and uncertain laboratory availability constrain interpretation. Clinical calibration remains unestablished. Task 03's unexplained timing anomaly prevents reliable cross-run benchmarking. Imbalance handling, calibration, patient-cluster-aware uncertainty and reserved evaluation need separately approved protocols.

Engineering scope covers planning, compatibility, selection, validation and this verification handover. Full approval requires Nishanth's review and later scientific gates. No M07 implementation.
