# M06 · Readmission research baselines

Discharge-time retrospective classification of recorded early readmission among eligible hospitalized patients with diabetes. These models have very low recall at 0.5. Neither is suitable for clinical decisions or deployment.

J. Clore, K. Cios, J. DeShazo and B. Strack (2014), [Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original files unchanged. M02 retains repeated eligible discharges and maps the literal `<30` label to 1 and `>30` or NO to 0. Exact day 30, out-of-network coverage, follow-up and planned returns remain unresolved.

Both [M03 contexts](../m03/readmission-feature-specification.md) use fixed float32 transformations. Minimal combines age bands and prior utilization. Expanded adds encounter counts and lab categories including literal None. Discharge availability of final results is uncertain. Age and utilization can proxy unequal access. Historical practice patterns and eligibility exclusions may limit generalization.

Both models use zero initialization, binary logistic SGD with L2, constant step 0.001, intercept, ten externally shuffled epochs and no weighting. One CPU thread. Class order [0,1], positive at or above 0.5. The [Task 03 lock](readmission-selection-lock.json) predetermines the configurations. Seed 42 was retained before scoring. Seeds 123 and 2026 supply aggregate evidence only.

## Fixed validation · shared references

| Run | Acc | Bal acc | Precision | Recall | Spec | F1 | ROC-AUC | AP | PR area | Brier | TN / FP / FN / TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| most_frequent | 0.889172 | 0.500000 | — | 0.000000 | 1.000000 | 0.000000 | 0.500000 | 0.110828 | 0.555414 | 0.110828 | 11521 / 0 / 1436 / 0 |
| prior | 0.889172 | 0.500000 | — | 0.000000 | 1.000000 | 0.000000 | 0.500000 | 0.110828 | 0.555414 | 0.098545 | 11521 / 0 / 1436 / 0 |

A dash denotes an undefined metric. Both references issue only negative decisions. Their high accuracy reflects class imbalance and they identify no positives.

## readmission-minimal-v1 · R02 · alpha 0.001

| Run | Acc | Bal acc | Precision | Recall | Spec | F1 | ROC-AUC | AP | PR area | Brier | TN / FP / FN / TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 42 | 0.889403 | 0.501654 | 0.714286 | 0.003482 | 0.999826 | 0.006930 | 0.622746 | 0.190525 | 0.192339 | 0.095792 | 11519 / 2 / 1431 / 5 |
| 123 | 0.889326 | 0.501611 | 0.625000 | 0.003482 | 0.999740 | 0.006925 | 0.623735 | 0.190805 | 0.192578 | 0.095796 | 11518 / 3 / 1431 / 5 |
| 2026 | 0.889403 | 0.501654 | 0.714286 | 0.003482 | 0.999826 | 0.006930 | 0.623649 | 0.190698 | 0.192475 | 0.095784 | 11519 / 2 / 1431 / 5 |

| Metric | Mean | Sample SD | Minimum | Maximum | Defined |
| --- | --- | --- | --- | --- | --- |
| accuracy | 0.889378 | 0.000045 | 0.889326 | 0.889403 | 3 |
| balanced_accuracy | 0.501640 | 0.000025 | 0.501611 | 0.501654 | 3 |
| precision | 0.684524 | 0.051549 | 0.625000 | 0.714286 | 3 |
| recall | 0.003482 | 0.000000 | 0.003482 | 0.003482 | 3 |
| specificity | 0.999797 | 0.000050 | 0.999740 | 0.999826 | 3 |
| f1 | 0.006928 | 0.000003 | 0.006925 | 0.006930 | 3 |
| roc_auc | 0.623377 | 0.000548 | 0.622746 | 0.623735 | 3 |
| average_precision | 0.190676 | 0.000141 | 0.190525 | 0.190805 | 3 |
| trapezoidal_pr_auc | 0.192464 | 0.000120 | 0.192339 | 0.192578 | 3 |
| brier | 0.095791 | 0.000006 | 0.095784 | 0.095796 | 3 |

Historical training-only mean fold AP was 0.191275423463295. Fixed-validation seed-42 AP was 0.190525. At threshold 0.5 this retained model found 5 of 1,436 positives, missing 1431, with 2 false positives.

## readmission-expanded-v2 · R01 · alpha 0.0001

| Run | Acc | Bal acc | Precision | Recall | Spec | F1 | ROC-AUC | AP | PR area | Brier | TN / FP / FN / TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 42 | 0.889403 | 0.501654 | 0.714286 | 0.003482 | 0.999826 | 0.006930 | 0.628317 | 0.190666 | 0.189960 | 0.095887 | 11519 / 2 / 1431 / 5 |
| 123 | 0.889326 | 0.501611 | 0.625000 | 0.003482 | 0.999740 | 0.006925 | 0.629134 | 0.190484 | 0.189790 | 0.095849 | 11518 / 3 / 1431 / 5 |
| 2026 | 0.889481 | 0.502612 | 0.666667 | 0.005571 | 0.999653 | 0.011050 | 0.631194 | 0.190627 | 0.189927 | 0.096043 | 11517 / 4 / 1428 / 8 |

| Metric | Mean | Sample SD | Minimum | Maximum | Defined |
| --- | --- | --- | --- | --- | --- |
| accuracy | 0.889403 | 0.000077 | 0.889326 | 0.889481 | 3 |
| balanced_accuracy | 0.501959 | 0.000566 | 0.501611 | 0.502612 | 3 |
| precision | 0.668651 | 0.044676 | 0.625000 | 0.714286 | 3 |
| recall | 0.004178 | 0.001206 | 0.003482 | 0.005571 | 3 |
| specificity | 0.999740 | 0.000087 | 0.999653 | 0.999826 | 3 |
| f1 | 0.008302 | 0.002380 | 0.006925 | 0.011050 | 3 |
| roc_auc | 0.629548 | 0.001483 | 0.628317 | 0.631194 | 3 |
| average_precision | 0.190592 | 0.000096 | 0.190484 | 0.190666 | 3 |
| trapezoidal_pr_auc | 0.189893 | 0.000090 | 0.189790 | 0.189960 | 3 |
| brier | 0.095926 | 0.000102 | 0.095849 | 0.096043 | 3 |

Historical training-only mean fold AP was 0.19272748928383793. Fixed-validation seed-42 AP was 0.190666. At threshold 0.5 this retained model found 5 of 1,436 positives, missing 1431, with 2 false positives.

Task 03 unweighted mean fold recall was about 0.000836 minimal and 0.001671 expanded. Balanced sensitivity was exploratory and was not repeated. AP uses stepwise recall increments. Trapezoidal PR area linearly interpolates. Sample SD describes seed variation on the same validation cases, separate from historical fold variability. Neither is a population confidence interval. M12 needs patient-cluster-aware uncertainty for correlated encounters. No reserved testing, external validation or clinical calibration claim. Never use pooled trained states to initialize a fair from-scratch federated comparison.
