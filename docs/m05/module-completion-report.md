# M05 completion report

Engineering tasks 5/5. Formal peer and scientific reviews pending. Monish owns implementation and Nishanth is the peer reviewer.

| Task | Engineering result |
| --- | --- |
| 01 | Architecture and protocol documented |
| 02 | Compatibility extension and synthetic verification complete |
| 03 | Training-only selection locked separately for both contexts |
| 04 | Fixed validation and deterministic reproduction recorded, two external states retained |
| 05 | Historical verification, synthetic checks and [handover](downstream-handover.md) complete |

## New checks

Python 3.14.6, sklearn 1.8.0, NumPy 2.4.6 and pandas 3.0.3. pip check found no broken requirements. Sandbox temporary directory access errors affected the first attempt. With normal Windows temporary access the unchanged baseline passed 302/302 in 12.769 s and the suite with nine new checks passed 311/311 in 18.222 s. No skips.

The [audit](integrated-verification.json) pins publication hashes and synthetic outputs. Checked Git blobs without replacement or newline conversion against the original inventories for M04 (10), M05-02 (8), M05-03 (13) and M05-04 (16). All matched. Both selection files and all five confirmation files matched their publication bytes. Fresh verification-only processes matched both heart states and diabetes. Synthetic substitution and tampering used temporary states only.

Source and frozen manifest hashes matched. M02-04.1 eligibility, M02-05.1 split, seed 42. Recorded negative/positive inventories were 117/99 training, 23/20 validation and 24/20 reserved. Assignment digest checked against published evidence only. No memberships regenerated.

## Historical results

Recalculated unweighted mean fold AP from saved measurements. Exact ties prefer fewer epochs, larger alpha then lower learning rate. Minimal C06 tied C08 at 0.7288858521848985 and C08 won on alpha. Expanded C08 led at 0.8889106468945387. Both used eta0 0.01, alpha 0.001, 50 epochs, threshold 0.5 and no weighting.

Reconciled 90 fold matrices and eight fixed validation matrices including prior and most frequent. Count metrics use absolute tolerance 1e-12. Precision remains undefined without positive calls. Checked defined counts, means, sample SD and extrema from stored values using original routines with exact equality. ROC-AUC, AP, trapezoidal PR-AUC and Brier rely on historical bytes and summary consistency. No prediction-level reconstruction.

Fixed validation AP across seeds 42, 123 and 2026 averaged 0.660355 minimal and 0.883405 expanded. Preselected seed 42 gave TN/FP/FN/TP of 18/5/6/14 and 22/1/7/13 respectively. Expanded had fewer false positives but missed one more positive. See [full precision results](heart-validation-results.json).

| Stage | Logistic | Dummy | Total fits | Logistic passes |
| --- | ---: | ---: | ---: | ---: |
| Selection, two contexts × eight settings × five folds | 80 | 10 | 90 | 2400 |
| Confirmation, six primary plus two reproductions | 8 | 2 | 10 | 400 |
| Verification, additional actual data | 0 | 0 | 0 | 0 |
| Total | 88 | 12 | 100 | 2800 |

No additional validation or test evaluations. No new dependencies, dataset storage or retained models. Initial combined project and external storage was 330,374,697 bytes including 2,076 retained model bytes. Shared pip cache excluded.

## Limits

Small retrospective single-site sample. Three seeds share one validation set and cannot measure uncertainty across hospitals. Later workup availability and chronology are uncertain. Neither context establishes clinical utility, calibration, external generalization or future risk. The 44 reserved cases remain unevaluated. Federated training and system integration remain pending.

Source credit goes to Janosi, Steinbrunn, Pfisterer and Detrano, [UCI Heart Disease](https://doi.org/10.24432/C52P4X), Cleveland Clinic Foundation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original file unchanged. Earlier work selected and encoded predictors and collapsed severity to binary status.
