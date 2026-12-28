# M02 Task 05 | Frozen partition verification

Monish, pending Nishanth's review. Base 44dc5154137274f34161bb39f1b01a8e76341646. The [policy](partitioning-policy.md) and [manifest](partition-manifest.json) describe M02-05.1 bound to M02-04.1. No cohort rules were changed.

## Measured results

| Study | Partition | Records | Share % | Groups | Negative | Positive | Positive % |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| diabetes | training | 177891 | 71.428113 | 159743 | 152645 | 25246 | 14.191837 |
| diabetes | validation | 35579 | 14.285944 | 31950 | 30529 | 5050 | 14.193766 |
| diabetes | testing | 35579 | 14.285944 | 31923 | 30529 | 5050 | 14.193766 |
| heart | training | 216 | 71.287129 | 216 | 117 | 99 | 45.833333 |
| heart | validation | 43 | 14.191419 | 43 | 23 | 20 | 46.511628 |
| heart | testing | 44 | 14.521452 | 44 | 24 | 20 | 45.454545 |
| readmission | training | 64786 | 71.427311 | 46425 | 57605 | 7181 | 11.084185 |
| readmission | validation | 12957 | 14.285242 | 9330 | 11521 | 1436 | 11.082812 |
| readmission | testing | 12959 | 14.287447 | 9289 | 11522 | 1437 | 11.088819 |

| Study | Eligible | Unique groups | Repeated groups | Mixed groups | Largest group |
| --- | ---: | ---: | ---: | ---: | ---: |
| diabetes | 249049 | 223616 | 12032 | 1536 | 59 |
| heart | 303 | 303 | 0 | 0 | 1 |
| readmission | 90702 | 65044 | 14563 | 5536 | 39 |

Repeated means two or more eligible observations. Mixed means both binary outcomes in the same group. These counts differ from the earlier full-record duplicate audit and the unfiltered encounter population. Every class count summed to the Task 04 total. Excluded source positions were 4,631 survey, zero Cleveland and 11,064 encounters. No eligible row was absent or assigned twice. Each of the three pairwise group intersections was empty in each study. A separate readmission pass comparing original eligible patient keys also found three empty intersections.

Seven folds shift nominal training share up 1.429 percentage points and each evaluation share down 0.714 points relative to 70/15/15. Actual shares differ slightly from seven-fold proportions because assignments are discrete and groups remain intact. The largest absolute partition positive-rate deviations from cohort prevalence were approximately 0.0014, 0.6371 and 0.0042 percentage points for survey, Cleveland and readmission respectively. No model performance was used.

## Feasibility and limits

Cleveland has 216 distinct training patterns with 117 negatives and 99 positives. An even three-way allocation could mathematically support 72 records per client with 39 negatives and 33 positives. These are arithmetic averages only. No clients were built. Heterogeneous assignment could reduce support. M07 must check actual class and group counts before any comparison. Validation and test have only 20 positives each, so one changed positive prediction could move sensitivity by five percentage points. No clinical reliability claim follows.

The survey lacks respondent keys. Identical patterns cannot establish identity. Grouped readmission retains mixed outcomes and repeated visits. Results describe simulated evaluation populations only. Review source eligibility and reduced-feature overlap with M03 before training.

## Execution evidence

The baseline passed 62 tests in 8.029 s. Full unittest discovery passed 85 in 0.600 s including [grouping](../../tests/test_grouping.py) and [partitioning](../../tests/test_partitioning.py) tests. The existing isolated CPU environment was reused. No packages were installed. Cost ₹0. Initial repository size including the environment was 287,234,284 bytes. Four external originals occupied 41,918,542 bytes. Only aggregate metadata was saved. No model fitting, hospital assignment or derived record files.

Durations below measure each study from validated streaming through group construction, allocation and reconciliation, including the independent patient check where applicable. They exclude process startup and common pre/post file hashing.

| Study | Generation seconds | Replay seconds |
| --- | ---: | ---: |
| Survey | 170.177 | 165.924 |
| Cleveland | 0.220 | 0.212 |
| Readmission | 52.690 | 52.360 |

Full replay verified M02-05.1 including source hashes, versions, all aggregate counts and all three assignment digests. See [group construction](../../machine_learning/preprocessing/grouping.py) and [replay](../../machine_learning/preprocessing/partitioning.py). No membership lists or row keys were written.
