# M06 · Proposed scientific experiment protocol

Awaiting peer and scientific approval. No real-data execution authorized by this plan. Use the [model](model-architecture.md) and [patient controls](patient-grouping-and-leakage-controls.md) together.

## Selection within training only

After the grouped access gate passes, use StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=314159) on 64,786 training encounters. Supply original encounter labels and aligned patient tokens. Keep mixed labels within their patient group. Generate one schedule for all models, sensitivity arms and references. Require exactly three folds, no patient intersection across fit and held-out subsets within any fold, both classes on each side, each encounter held out once and each of 46,425 patients in precisely one held-out fold. Check complementary counts and report aggregate class and patient counts. Stop on any violation. Do not seek another seed or use row splits.

Fit each context independently from zero with seed 42, no weights and threshold 0.5.

| Candidate | Constant step | L2 alpha | Epochs |
| --- | ---: | ---: | ---: |
| R01 | 0.001 | 0.0001 | 10 |
| R02 | 0.001 | 0.001 | 10 |
| R03 | 0.01 | 0.0001 | 10 |
| R04 | 0.01 | 0.001 | 10 |

Require three distinct finite held-out average precision (AP) scores per candidate. Rank by highest full-precision arithmetic mean of fold AP, weighting folds equally. Exact ties prefer larger alpha then smaller step. Lock one primary per context and preserve fold evidence and configuration hashes before validation. No universal context winner.

## Imbalance and sensitivity

About 11.08% of eligible encounters are positive. High accuracy alone can conceal missed returns. Fit DummyClassifier with strategies most_frequent and prior on each fitting subset only. Share the two reference results across contexts per fold. Evaluate positive probabilities and hard calls consistently.

After primary selection, repeat only each context's locked candidate with matched folds, seed, starting state and threshold. For class c use weight n / (2 × n_c) from the current fitting labels alone. Check both classes and total weight n. Never use held-out, validation or testing counts. Evaluate without weights. Report paired weighted minus unweighted fold differences for recall, precision, specificity, F1, balanced accuracy, AP, ROC-AUC and Brier. Preserve undefined pairs and explain reasons. Weighting changes the optimization objective. Scores may be miscalibrated. This exploratory comparison cannot replace the primary choice without explicit protocol approval.

## Locked confirmation and evaluation

Fit each locked unweighted configuration on the full training split at seeds 42, 123 and 2026. Fit two shared references on training only. Evaluate these eight runs on fixed validation once each. Reproduce each seed-42 primary once from zero for byte and synthetic comparison only. Retain seed 42 regardless of scores. No further tuning, threshold searches, resampling, extra repeats or test access.

Use [binary_metrics.evaluate(labels, positive, threshold=0.5)](../../machine_learning/evaluation/binary_metrics.py) on class-1 probabilities. Report confusion [[TN, FP], [FN, TP]], predicted counts, accuracy, balanced accuracy, precision, recall, specificity, F1, ROC-AUC, AP, trapezoidal PR-AUC and Brier score. AP weights precision by recall increments. Trapezoidal PR-AUC linearly interpolates between curve points. Preserve null and reason for zero denominators, including no predicted positives for precision. Balanced accuracy and ranking metrics require both classes. Never replace undefined values with zero.

Record training and inference duration separately with a monotonic timer and peak process working-set bytes. Save aggregate results only. Report defined counts, mean, sample SD when at least two values exist, minimum and maximum separately across folds and across validation seeds. Neither measures a population confidence interval. Repeated encounters are correlated. M12 must predefine patient-cluster-aware uncertainty, keeping each patient's encounters together, before reserved evaluation.

## Proposed hard budget

| Task | Primary | Weighted | Reproduction | Shared dummy | Fits | Logistic passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 03 selection | 24 | 6 | 0 | 6 | 36 | 300 |
| 04 validation | 6 | 0 | 2 | 2 | 10 | 80 |
| Total | 30 | 6 | 2 | 8 | 46 | 380 |

Selection uses 4 × 3 × 2 primaries, 2 × 3 sensitivities and 2 × 3 references. Confirmation uses 2 × 3 primaries, two replicas and two references. The 38 logistic fits each take ten passes. A pass covers the respective fitting subset, so inner and full-training passes have different workloads. Tasks 01, 02 and 05 add zero real-data fits. Task 02 is synthetic only.
