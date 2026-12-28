# M04 · Proposed experiment protocol

## Frozen evidence

Classify reported diabetes status at BRFSS 2015 survey completion. Code 0 includes pregnancy-only history and maps to negative. Exclude code 1 prediabetes. Map 2 to positive. Class order [0,1]. Keep [M02-04.1](../m02/eligibility-and-outcome-rules.md), [M02-05.1](../m02/partition-manifest.json) and split seed 42. Full digests are pinned in the [plan](model-training-plan.json).

| Partition | Negative | Positive | Total | Allowed use |
|---|---:|---:|---:|---|
| Training | 152645 | 25246 | 177891 | Fitting and training summaries |
| Validation | 30529 | 5050 | 35579 | Development decisions |
| Testing | 30529 | 5050 | 35579 | Sealed until M11–M12 final protocol |
| Eligible | 213703 | 35346 | 249049 | Population accounting only |

Use [registry](../m03/feature-registry.json) order. Both float32 conditions start with log1p of released BMI and one-hot Age codes 1 through 13. Expanded appends binary Sex, Smoker, PhysActivity, Fruits, Veggies and HvyAlcoholConsump in that order. Reject missing, unknown and extra inputs. Maintain separate runs, artifacts and parameter spaces.

Future use follows the [handover](../m03/model-training-handover.md). VerifiedPartitions(root) takes the external parent of raw. Obtain session.binding(study) for diabetes. session.supervised(binding, partition, inputs) selects ordered raw tuples with same-row labels. Prefer diabetes.supervised(session, spec, partition) for aligned feature vectors. Use specification(name), digest(spec) and require_compatible(expected, candidate) against the registry before any fit. transform(spec, selected) accepts strictly selected source strings. Exhaust streams and validate counts before accepting work. Reject partial data or provenance changes. Never persist example arrays. Within one spec cache a bounded training array in RAM for permutations, release before switching. The largest training input at float64 needs 177891 × 20 × 8 bytes before labels and copies.

## Bounded proposal, subject to review

A. Use training labels only to choose the majority and estimate each prior as class count divided by training size. Compare most_frequent and prior once per feature condition. Imbalance makes accuracy insensitive to missed positives. Counts are descriptive and supply no performance evidence.

B. For each specification start with unweighted SGD log_loss, constant eta0=0.001, alpha=0.0001, L2, intercept enabled. Use ten externally shuffled epochs per run, no internal shuffle, averaging, warm start or early stopping. Start fresh at zero. Use one partial_fit per complete epoch with classes [0,1] on the first. Task 02 must verify equivalence to the proposed one-pass restart path before federated comparisons. Optional centralized lbfgs reference once per condition using the [architecture settings](model-architecture.md), tol=0.0001. Exclude this comparator from SGD selection.

C. Cross eta0 in {0.001, 0.01} with alpha in {0.0001, 0.001}. Repeat each with seeds 42, 123, 2026. These control training order independently of the frozen split. Use NumPy SeedSequence([seed, 0, 0, epoch]) with PCG64 and zero-based epoch for centralized training. Fix one CPU thread and record versions. Stage B counts toward the 24 SGD runs. No adaptive search. Block selection if any required run fails or yields invalid output. Report convergence warnings and withhold unconverged references.

D. Optional sensitivity only after approval. Repeat the best unweighted setting per condition across all three seeds with shared weights N_train/(2 × n_class_train), derived only from pooled training counts. Document authorization for aggregate disclosure, publish the exact approved constants and weighting objective to every participant and verify equality. No independent local balancing, sampling or SMOTE. Keep these six runs separate from primary ranking. Maximum 36 fits including four dummy, two batch references, 24 primary and six sensitivity runs.

E. Before development, specify scientifically admissible conditions and any mandatory reporting strata. Rank admissible unweighted configurations by mean validation [average precision](evaluation-metrics.md) across all seeds. Exact ties favor smaller dimension, then smaller eta0, then smaller alpha. Report both conditions and seed spread. Never pick a lucky seed. Freeze the winner's settings, three training-only replicas, threshold and evidence. No retraining on validation or testing. Keep the threshold at 0.5. A later tuning experiment requires a prior amendment defining validation-only grid, objective and ties.

F. M11–M12 should freeze matched centralized, local and federated arms before opening testing. Match feature digest, population, initialization, training budget, reporting and seeds. Compare each arm on the same eligible evaluation population under approved access. Keep training groups intact and grant each hospital only its own approved training slice. Current partition-wide readers require future client scoping. No selection, recalibration or redesign from testing.

## Limits

[Published overlap](../m03/integrated-verification.json) shows 99.92% minimal and 97.18% expanded test pattern matches to training. These do not prove respondent identity or leakage. They limit unseen-pattern claims. Never use them to select a configuration. A separately approved sensitivity study could group connected original groups sharing an encoded pattern, check component sizes and class support, then version a separate split and independent evaluation plan if feasible.

Survey selection, self-report, exclusion of prediabetes and incomplete access to diagnosis limit transportability. Existing diagnosis may alter weight or behavior. Age, sex and access proxies warrant subgroup review even after exclusions. No incident disease, causal, prevalence or clinical diagnostic claims.
