# M06 Task 03 · Training-only selection

Monish · review by Nishanth pending. [Full precision fold metrics, confusion matrices, timings, null reasons and summaries](readmission-cross-validation-results.json) · [Unweighted lock](readmission-selection-lock.json)

## Inner schedule

One completed grouped extraction yielded 64,786 encounters from 46,425 patients, with 57,605 negatives and 7,181 positives. Both M03 float32 matrices (13 and 25 columns) were derived from the same expanded stream and their shared columns matched exactly. Each encounter and patient was held out once. Every fitting subset was disjoint from its evaluation subset by encounter and patient. Original labels were retained for mixed groups.

StratifiedGroupKFold used three folds, shuffle enabled and seed 314159. Before fitting, the runner checked both classes and was configured to stop for a held-out size deviation above 10% relative to one third or a prevalence deviation above two percentage points from training. These operational checks did not change the schedule.

| Fold | Side | Encounters | Patients | Negative | Positive | Positive % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | fit | 43190 | 30974 | 38403 | 4787 | 11.083584 |
| 1 | held_out | 21596 | 15451 | 19202 | 2394 | 11.085386 |
| 2 | fit | 43191 | 30900 | 38404 | 4787 | 11.083328 |
| 2 | held_out | 21595 | 15525 | 19201 | 2394 | 11.085900 |
| 3 | fit | 43191 | 30976 | 38403 | 4788 | 11.085643 |
| 3 | held_out | 21595 | 15449 | 19202 | 2393 | 11.081269 |

## Shared references

| Candidate | AP 1 | AP 2 | AP 3 | Mean AP | Sample SD | ROC-AUC | Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| most_frequent | 0.110854 | 0.110859 | 0.110813 | 0.110842 | 0.000025 | 0.500000 | 0.110842 |
| prior | 0.110854 | 0.110859 | 0.110813 | 0.110842 | 0.000025 | 0.500000 | 0.098556 |

## readmission-minimal-v1

| Candidate | AP 1 | AP 2 | AP 3 | Mean AP | Sample SD | ROC-AUC | Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R01 | 0.188926 | 0.183232 | 0.200639 | 0.190932 | 0.008875 | 0.627011 | 0.095667 |
| R02 | 0.189091 | 0.183531 | 0.201205 | 0.191275 | 0.009037 | 0.627493 | 0.095667 |
| R03 | 0.188619 | 0.181973 | 0.201181 | 0.190591 | 0.009755 | 0.629152 | 0.095687 |
| R04 | 0.188802 | 0.182140 | 0.201524 | 0.190822 | 0.009848 | 0.629056 | 0.095702 |

Locked R02 at full-precision mean AP 0.191275423463295 with eta0 0.001 and alpha 0.001.

## readmission-expanded-v2

| Candidate | AP 1 | AP 2 | AP 3 | Mean AP | Sample SD | ROC-AUC | Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R01 | 0.189421 | 0.186317 | 0.202445 | 0.192727 | 0.008557 | 0.628449 | 0.095715 |
| R02 | 0.189122 | 0.185821 | 0.202716 | 0.192553 | 0.008955 | 0.627236 | 0.095736 |
| R03 | 0.187516 | 0.184624 | 0.204455 | 0.192198 | 0.010713 | 0.629616 | 0.097262 |
| R04 | 0.187338 | 0.184624 | 0.204798 | 0.192254 | 0.010948 | 0.629431 | 0.097303 |

Locked R01 at full-precision mean AP 0.19272748928383793 with eta0 0.001 and alpha 0.0001.

## Decision and scope

All candidates had three defined AP values. Each context maximized the equal arithmetic mean at full precision. No tie arose. Exact ties would favor larger alpha then smaller step. R01/R02 use 0.001 and R03/R04 use 0.01 for the step. Within each pair alpha is 0.0001 then 0.001. All start at zero with training seed 42, ten epochs, threshold 0.5 and no primary weighting. The six dummy fits were shared. Both references classified every case as negative, leaving precision undefined. The two locks were determined before [weighting](class-imbalance-sensitivity.md) and checked again afterward. No universal context winner.

Selection lock SHA-256 `1ceb917f819fbba990449e08fc25c0580267831bc1f4546bae692c1b2112dd65`. Results SHA-256 `d7a7e0d062d003e90799ec474126f2ae576678eb05bc350e3920f6f3ebc230c2`.

## Execution evidence

One sequential CPU run, one thread where controllable. 24 unweighted fits (240 passes), six weighted fits (60 passes), six reference fits. Total 36 fits and 300 logistic passes. No retries, retained parameters, processed files or outer evaluation. Authentication alone used the existing frozen replay. Baseline 327 tests passed in 19.388 s. Before and after training 335 passed in 23.010 s and 25.128 s respectively. Historical Git inventories matched 47 M04–M05 plus 16 Task 02 entries. The three legacy verification-only digests matched.

The monotonic timer recorded verification 10027.097898699998 s, extraction 15.945756100001745 s, schedule plus experiment 26.117269499998656 s and total 10069.160924299998 s. The verification and total readings are anomalously high relative to monitoring observations. A monitoring connection timed out and was resumed. The cause of the timing discrepancy is unverified. Do not use these readings for benchmarking. Peak process working set 206376960 bytes. Per-fit times surround the training call only, excluding slicing and initial state preparation. Inference covers probability generation, excluding metric calculation. Overall timing excludes imports, final file checks and writing evidence.

## Interpretation

J. Clore, K. Cios, J. DeShazo and B. Strack (2014), [Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original files preserved. M02 selects eligible discharges and maps recorded `<30` to positive and `>30` or NO to negative. M03 encodes fixed predictors. The endpoint is discharge-time retrospective classification of recorded early readmission among eligible hospitalized patients with diabetes. Exact day 30, follow-up, outside returns, planned returns and timing of laboratory availability remain uncertain. Correlated repeat encounters, historical access patterns and selection on these folds limit inference. Fold sample SD is descriptive. Independent validation, cluster-aware uncertainty and clinical utility remain unresolved.
