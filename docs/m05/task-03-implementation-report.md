# M05 Task 03 · Training-only Cleveland selection

Monish · peer review by Nishanth pending. These are inner holdout results used to choose settings. No independent performance estimate or clinical claim is implied.

## Data and access

Janosi, Steinbrunn, Pfisterer and Detrano (1989), [UCI Heart Disease](https://doi.org/10.24432/C52P4X), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Cleveland Clinic Foundation and Robert Detrano. The processed Cleveland file was unchanged. The retrospective endpoint maps num 0 to negative and 1–4 to positive. No prospective outcome was observed.

One VerifiedPartitions session replayed integrity checks and verified source, assignments and manifest against the [plan](model-training-plan.json). Only training was requested from the public supervised stream. Both M03 transformations consumed projections of the same source-ordered tuple and single label. The six shared coordinates matched exactly. Fixed log1p, identity, binary and full one-hot mappings estimate no statistics. Neither ca, thal nor num entered the inputs. Shapes were (216,6) and (216,18), both float32. Fixed validation (23 negative, 20 positive) and testing (24 negative, 20 positive) were metadata only for modeling.

## Common folds

StratifiedKFold with shuffle enabled and seed 314159 ran once. Within each fold the two subsets were disjoint complements. All 216 positions appeared exactly once in holdout. Counts are negative then positive.

| Fold | Fit | Held out |
| --- | --- | --- |
| 1 | 93 / 79 | 24 / 20 |
| 2 | 93 / 80 | 24 / 19 |
| 3 | 94 / 79 | 23 / 20 |
| 4 | 94 / 79 | 23 / 20 |
| 5 | 94 / 79 | 23 / 20 |

## Held-out average precision

| Context | Candidate | F1 | F2 | F3 | F4 | F5 | Mean | Sample SD | Min | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shared | most_frequent | 0.454545 | 0.441860 | 0.465116 | 0.465116 | 0.465116 | 0.458351 | 0.010292 | 0.441860 | 0.465116 |
| shared | prior | 0.454545 | 0.441860 | 0.465116 | 0.465116 | 0.465116 | 0.458351 | 0.010292 | 0.441860 | 0.465116 |
| heart-minimal-v1 | C01 | 0.826482 | 0.659674 | 0.639067 | 0.603255 | 0.723901 | 0.690476 | 0.087770 | 0.603255 | 0.826482 |
| heart-minimal-v1 | C02 | 0.825688 | 0.699296 | 0.648174 | 0.611070 | 0.758669 | 0.708580 | 0.085829 | 0.611070 | 0.825688 |
| heart-minimal-v1 | C03 | 0.826482 | 0.659674 | 0.639067 | 0.603255 | 0.723901 | 0.690476 | 0.087770 | 0.603255 | 0.826482 |
| heart-minimal-v1 | C04 | 0.825688 | 0.699296 | 0.648174 | 0.611070 | 0.758669 | 0.708580 | 0.085829 | 0.611070 | 0.825688 |
| heart-minimal-v1 | C05 | 0.826968 | 0.666907 | 0.644785 | 0.662991 | 0.814674 | 0.723265 | 0.089552 | 0.644785 | 0.826968 |
| heart-minimal-v1 | C06 | 0.849822 | 0.696054 | 0.625781 | 0.654915 | 0.817858 | 0.728886 | 0.099652 | 0.625781 | 0.849822 |
| heart-minimal-v1 | C07 | 0.826968 | 0.666907 | 0.644785 | 0.662991 | 0.814674 | 0.723265 | 0.089552 | 0.644785 | 0.826968 |
| heart-minimal-v1 | C08 | 0.849822 | 0.696054 | 0.625781 | 0.654915 | 0.817858 | 0.728886 | 0.099652 | 0.625781 | 0.849822 |
| heart-expanded-v2 | C01 | 0.880629 | 0.845798 | 0.876267 | 0.899021 | 0.789352 | 0.858213 | 0.042981 | 0.789352 | 0.899021 |
| heart-expanded-v2 | C02 | 0.915954 | 0.847992 | 0.883788 | 0.919708 | 0.830091 | 0.879507 | 0.039994 | 0.830091 | 0.919708 |
| heart-expanded-v2 | C03 | 0.880629 | 0.845798 | 0.876267 | 0.899021 | 0.789352 | 0.858213 | 0.042981 | 0.789352 | 0.899021 |
| heart-expanded-v2 | C04 | 0.914454 | 0.847992 | 0.883788 | 0.919708 | 0.830091 | 0.879207 | 0.039656 | 0.830091 | 0.919708 |
| heart-expanded-v2 | C05 | 0.926646 | 0.847215 | 0.886369 | 0.930551 | 0.840482 | 0.886253 | 0.042464 | 0.840482 | 0.930551 |
| heart-expanded-v2 | C06 | 0.940543 | 0.847358 | 0.860506 | 0.918683 | 0.871466 | 0.887711 | 0.039946 | 0.847358 | 0.940543 |
| heart-expanded-v2 | C07 | 0.926646 | 0.847215 | 0.886369 | 0.930551 | 0.840482 | 0.886253 | 0.042464 | 0.840482 | 0.930551 |
| heart-expanded-v2 | C08 | 0.940543 | 0.848256 | 0.860506 | 0.923783 | 0.871466 | 0.888911 | 0.040761 | 0.848256 | 0.940543 |

F1–F5 above denote fold numbers. C01–C08 enumerate step size (0.001, 0.01), alpha (0.0001, 0.001), then epochs (10, 50) with epochs varying fastest. All fits start from zero for logistic candidates. Seed 42 controls epoch order. No weights, resampling or threshold search.

## Mean metrics for shared references and locked candidates

| Context | Candidate | accuracy | precision | recall | specificity | f1 | brier | balanced_accuracy | roc_auc | average_precision | trapezoidal_pr_auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shared | most_frequent | 0.541649 | — | 0.000000 | 1.000000 | 0.000000 | 0.458351 | 0.500000 | 0.500000 | 0.458351 | 0.729175 |
| shared | prior | 0.541649 | — | 0.000000 | 1.000000 | 0.000000 | 0.248313 | 0.500000 | 0.500000 | 0.458351 | 0.729175 |
| heart-minimal-v1 | C08 | 0.753911 | 0.721010 | 0.755789 | 0.751087 | 0.736754 | 0.191039 | 0.753438 | 0.773543 | 0.728886 | 0.714137 |
| heart-expanded-v2 | C08 | 0.758879 | 0.766701 | 0.724737 | 0.783696 | 0.728140 | 0.156972 | 0.754216 | 0.880244 | 0.888911 | 0.886244 |

Both dummy strategies predict only negatives at 0.5. Prior uses each fit subset's prevalence, while most frequent assigns zero positive probability. Equal hard counts and tied rankings can therefore accompany different Brier loss. Precision is undefined without predicted positives. The dash denotes an undefined mean. [Aggregate JSON](heart-cross-validation-results.json) contains all 90 fold measurements including confusion counts, undefined reasons, timings and per-metric defined counts. Summaries use defined values only, sample SD requires two. Stepwise AP differs from trapezoidal interpolation.

## Decision and reproducibility

Select separately by highest unrounded mean of all five AP values. Exact ties prefer fewer epochs, larger alpha and then lower step size. Intake locks C08. Later workup locks C08. The [selection lock](heart-selection-lock.json) has SHA-256 9138B2FE936150A015804DCFD304E86CF7DCBBDF440B80C7FDF11E6B467DE45D. Changes after validation require explicit review. Minimal C06 and C08 tied exactly across the five fold AP values. Both used 50 epochs, so larger alpha resolved the tie. Expanded C08 had the highest mean without a tie.

The 80 primary fits used 2,400 passes. Ten shared reference fits were counted once. perf_counter measured only train or DummyClassifier.fit after slicing and initialization, excluding inference and scoring. Primary fits totaled 6.962846 s and references 0.001896 s. Session verification took 150.282990 s, extraction 0.108938 s and the fold experiment 7.737650 s. Total runner time was 158.132529 s excluding imports and output. Peak working set 206815232 bytes.

Reproduction requires separate authorization for the experimental budget. Original invocation from the repository root:

```powershell
.\.venv-ml\Scripts\python.exe -B -c "import os,runpy,subprocess;runpy.run_module('machine_learning.experiments.heart_selection',run_name='__main__');print(subprocess.check_output(['powershell.exe','-NoProfile','-Command',f'Get-Process -Id {os.getpid()} | Select-Object WorkingSet64,PeakWorkingSet64 | ConvertTo-Json -Compress']).decode())" D:\CareLedger-Pro-data
```

The 43–44 row holdouts are small and training complements overlap. Fold SD is descriptive. Selection on these scores can be optimistic. Row stratification does not establish person independence or exclude pattern overlap. Intake and later workup differ in information availability and individual chronology is uncertain. No universal winner. Task 04 has not started. No fold states or record-level outputs were saved.
