# Training-only selection and locked confirmation

Proposed protocol pending review. No folds or models were created in Task 01. [Frozen references](model-training-plan.json) preserve M02-04.1, M02-05.1 and outer seed 42.

| Partition | Negative | Positive | Total | Permitted role |
| --- | ---: | ---: | ---: | --- |
| Training | 117 | 99 | 216 | Inner selection and locked fits |
| Validation | 23 | 20 | 43 | Confirmation after both locks |
| Testing | 24 | 20 | 44 | Reserved for M11/M12 |
| Eligible | 164 | 139 | 303 | Accounting only |

## Task 03 · selection

1. Authenticate source, assignments and specs. Use the frozen training stream in stable source order. Verify equal lengths, row alignment and labels across contexts before scoring. Keep indices in memory. Never publish membership.
2. Generate one StratifiedKFold schedule with five splits, shuffle enabled and random_state 314159 on the 216 training labels. Reuse identical indices for both contexts and every candidate. Check disjoint complements, both classes, one holdout per row and holdout sizes 43 or 44. Record actual class counts. Abort on mismatch. Row stratification cannot establish independent persons or exclude repeated patterns.
3. Fit DummyClassifier most_frequent and prior on each four-fold complement using only its labels and constant placeholder inputs. Score once per strategy on that fold's holdout. Share references across contexts. Do not estimate priors from held-out labels.
4. Cross eta0 {0.001, 0.01}, alpha {0.0001, 0.001} and epochs {10, 50}. Start every fit from zero. Use log_loss, constant step, L2, intercept, one CPU thread and seed 42. Permute aligned fit rows externally with PCG64 SeedSequence([seed,0,0,epoch]) from epoch zero. Disable internal shuffle, averaging, warm start and early stopping. With 99 positives among 216 training examples, start without weighting or resampling. Fix 0.5 throughout.
5. Score only the held-out fold. Require unique context, grid, fold and seed keys and all five finite AP values. Block incomplete or invalid candidates from triggering selection. Report every fold, counts, arithmetic mean, sample SD, minimum and maximum for comparable metrics. Rank by unrounded unweighted mean fold AP separately within each context. No pooled winner. Exact ties favor fewer epochs for cost, then larger alpha for stronger shrinkage, then lower eta0 for smaller updates.
6. Before opening validation, record both settings, source and split digests, feature order and digest, code revision, versions, seeds, threshold and selection evidence. Stop on failed checks. No adaptive grid additions.

## Task 04 · confirmation and retention

Train each locked model on all 216 rows from zero for seeds 42, 123 and 2026. Fit the two shared baselines once each on training. Confirm on the fixed 43 rows, preserving every seed result and descriptive spread. Never choose the best seed, adjust the threshold, refit on validation or access testing. Report disappointing results unchanged.

Subject to approval, retain one external seed-42 artifact per context. Allow one extra full-training reproduction per context. Require exact canonical digest, parameter round trip and confusion equality, and absolute metric differences ≤1e-12. Stop on mismatch. Verify synthetic reload in a fresh process. Use separate external paths and atomic no-overwrite writes. Publish only aggregate evidence, provenance, size, timing and digests. No parameter files in Git.

## Proposed ceiling

| Stage | Logical fits | Logistic passes |
| --- | ---: | ---: |
| Eight candidates × two contexts × five folds | 80 | 2,400 |
| Two shared references × five folds | 10 | 0 |
| Two locked contexts × three seeds | 6 | 60–300 |
| Two full-training references | 2 | 0 |
| Optional reproduction, once per context | ≤2 | ≤100 |
| Maximum | 100 | 2,800 |

Each context has four settings at each epoch budget. Inner passes equal 2 × 5 × 4 × (10 + 50). Record actual passes separately from logical fits. No automatic retries beyond the ceiling.
