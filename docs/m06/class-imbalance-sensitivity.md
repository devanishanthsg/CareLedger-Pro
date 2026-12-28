# M06 · Paired sensitivity within training

Only sample weighting changed. Both contexts reused their selected grid point, seed 42, zero start, epochs, threshold and fold indices. Weights are n / (2 × class count) from fitting labels alone. The shared optimizer applies one permutation to rows, labels and weights. Each class received half the fitting mass within floating-point tolerance. Evaluation was unweighted.

[Paired evidence by fold and metric](readmission-cross-validation-results.json) includes both values, weighted minus unweighted differences and defined-pair summaries. Dashes denote undefined measurements. No substitution into the primary lock is permitted.

| Fold | Negative weight | Positive weight | Mass per class |
| --- | ---: | ---: | ---: |
| 1 | 0.5623258599588574 | 4.511176101942762 | 21595 |
| 2 | 0.5623242370586398 | 4.511280551493629 | 21595.5 |
| 3 | 0.5623388797750176 | 4.510338345864661 | 21595.5 |

## readmission-minimal-v1 · R02

| Metric | Unweighted mean | Weighted mean | Mean paired change | Defined pairs |
| --- | ---: | ---: | ---: | ---: |
| accuracy | 0.889127 | 0.686630 | -0.202497 | 3 |
| precision | 0.268519 | 0.172228 | -0.096291 | 3 |
| recall | 0.000836 | 0.480157 | 0.479321 | 3 |
| specificity | 0.999861 | 0.712369 | -0.287492 | 3 |
| f1 | 0.001666 | 0.253509 | 0.251843 | 3 |
| brier | 0.095667 | 0.234322 | 0.138655 | 3 |
| balanced_accuracy | 0.500348 | 0.596263 | 0.095915 | 3 |
| roc_auc | 0.627493 | 0.629527 | 0.002034 | 3 |
| average_precision | 0.191275 | 0.190170 | -0.001105 | 3 |
| trapezoidal_pr_auc | 0.193347 | 0.192352 | -0.000995 | 3 |

## readmission-expanded-v2 · R01

| Metric | Unweighted mean | Weighted mean | Mean paired change | Defined pairs |
| --- | ---: | ---: | ---: | ---: |
| accuracy | 0.889158 | 0.689840 | -0.199318 | 3 |
| precision | 0.436508 | 0.173068 | -0.263440 | 3 |
| recall | 0.001671 | 0.474592 | 0.472921 | 3 |
| specificity | 0.999792 | 0.716674 | -0.283118 | 3 |
| f1 | 0.003327 | 0.253250 | 0.249924 | 3 |
| brier | 0.095715 | 0.222250 | 0.126535 | 3 |
| balanced_accuracy | 0.500732 | 0.595633 | 0.094902 | 3 |
| roc_auc | 0.628449 | 0.635712 | 0.007263 | 3 |
| average_precision | 0.192727 | 0.193150 | 0.000423 | 3 |
| trapezoidal_pr_auc | 0.192382 | 0.192792 | 0.000410 | 3 |

## What changed at threshold 0.5

Across disjoint held-out folds, minimal detected 6 of 7,181 positives with 8 false positives. Weighting detected 3,448 with 16,569 false positives. Expanded detected 12 with 12 false positives. Weighting detected 3,408 with 16,321 false positives. These sums describe counts only. The tables use equal fold means, including for precision.

Recall, F1, balanced accuracy and ROC-AUC increased in both contexts. Accuracy, precision and specificity fell and Brier loss rose. Stepwise AP and linearly interpolated PR area fell slightly for minimal and rose slightly for expanded. The small ranking changes do not establish generalization or calibration. The same folds were used for selection and sensitivity. Weighted scores are exploratory and have no established clinical probability interpretation. No threshold search or outer evaluation occurred.
