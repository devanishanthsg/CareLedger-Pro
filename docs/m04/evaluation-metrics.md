# M04 · Proposed evaluation rules

Use aligned binary truth y with positive class 1 and N eligible examples. Each prediction must be a finite probability p for class 1 in [0,1]. Fail the run on invalid probabilities, unknown labels or count mismatch. Hard labels use p ≥ 0.5. Scores use p across thresholds. Confusion matrix rows are actual 0,1 and columns predicted 0,1. TP and TN count correct positives and negatives. FP and FN count false positives and negatives.

| Metric | Input alongside truth | Definition | Undefined under this protocol |
|---|---|---|---|
| confusion_matrix | hard | [[TN, FP], [FN, TP]] | N=0 |
| accuracy | hard | (TP+TN)/N | N=0 |
| balanced_accuracy | hard | (recall+specificity)/2 | either class absent |
| precision | hard | TP/(TP+FP) | no predicted positives |
| recall | hard | TP/(TP+FN) | no positives |
| specificity | hard | TN/(TN+FP) | no negatives |
| F1 | hard | 2TP/(2TP+FP+FN) | denominator zero |
| ROC_AUC | score | positive-negative pair concordance with half credit for ties | either class absent |
| average_precision | score | sum of recall increments times precision at each new recall level | either class absent |
| trapezoidal_PR_AUC_optional | score | sum of recall increments times mean precision at adjacent endpoints | either class absent |
| Brier | probability | mean squared difference between p and y | N=0 |

Matrix cells are integer counts from zero to N. All other values are unitless in [0,1]. Higher is better except for Brier where zero is perfect. Report undefined as null plus reason, never silently replace with zero or omit a seed. An undefined primary result blocks ranking. Require both classes for ranking summaries even if a library returns a convention for one class.

Choose mean unweighted validation [average precision](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.average_precision_score.html) as primary because it captures positive retrieval quality under imbalance without committing to one cutoff. Sort scores descending and handle equal scores together. AP uses a step sum. Optional trapezoidal PR area linearly interpolates, so label it separately. ROC area measures ranking across classes. Hard-label metrics change with the threshold. The binary [Brier score](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.brier_score_loss.html) assesses probability error including calibration and discrimination. Add a reliability table with ten fixed equal-width bins, right endpoint included only in the last bin, reporting bin support, mean p and event fraction. Leave empty bins undefined.

Show each seed, arithmetic mean and sample standard deviation separately from sampling uncertainty. For future final comparisons propose 1000 paired bootstrap resamples of intact evaluation groups, seed 2026, with replacement. Retain each group's rows, reuse draws across arms and seeds and report 2.5th and 97.5th percentiles of mean-seed metrics and paired differences. Report invalid-draw counts and withhold intervals if fewer than 950 valid draws. Require reviewed group-aware access without publishing keys. These intervals are conditional on the freeze and cannot establish population representativeness. Respect small-cell disclosure limits.

No scores were computed. See the [protocol](experimental-protocol.md) for selection and held-out access.
