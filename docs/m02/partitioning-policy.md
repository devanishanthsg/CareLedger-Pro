# M02-05.1 | Frozen evaluation populations

This research freeze depends on [M02-04.1](eligibility-and-outcome-rules.md), pending Nishanth's peer review. It does not authorize training. The [manifest](partition-manifest.json) records aggregate evidence. Unlike the earlier planning suggestion of a local assignment registry, this task requires deterministic regeneration without persisted memberships.

## Input order and group identity

Verify the four original SHA-256 values against M01 and Task 04, and the disposition dictionary against the reviewed policy. Stream each validated file independently in original data-row order, skipping only the two actual headers in the survey and encounter studies. Cleveland is headerless. Include each eligible occurrence exactly once, including repeated observations and conflicting outcomes. Excluded rows receive no partition. Never use a group majority label.

- Survey and Cleveland use the 21 and 13 original candidate fields respectively in schema order. Omit both outcomes. For equality only, normalize validated fixed-point strings by removing redundant leading integer zeros, trailing fractional zeros, redundant decimal point, plus sign and negative zero sign. Keep the literal ? in its original position. Serialize as a compact JSON array of strings with ASCII encoding and no spaces. Use a transient SHA-256 key. This preserves equality up to negligible digest collision risk. It cannot identify different responses from one person.
- Readmission uses the exact validated local patient key. Check encounter key uniqueness across all rows, including exclusions. Neither key is a predictor or a chronology signal. Recheck eligible patient-set intersections directly on a second validated stream without relying on dense group numbers.
- Number groups from zero in order of first eligible occurrence within each study. Stratify on every eligible row's Task 04 binary label. Missing markers and source records remain unchanged.

## Allocation and replay

No earlier fixed ratio or seed was found. Use the authorized seven-fold approximation to 70/15/15. Each independent run starts scikit-learn StratifiedGroupKFold with seven splits, shuffle enabled and master random state 42. Assign test fold 0, validation fold 1 and training folds 2–6. Nominal shares are 5/7, 1/7 and 1/7. Group indivisibility and heuristic stratification can shift both size and class proportions. Reject if group support is infeasible, either class is absent from a final partition, indices are invalid, records are missing or repeated, or any pair of partitions shares groups. No performance-based selection.

For each study compute SHA-256 over exactly one unsigned byte per original data row in order, without delimiters or header bytes. Values are 0 excluded, 1 training, 2 validation, 3 testing. Only the aggregate digest is persisted. The byte position corresponds to source position, never an identifier. Never log the local byte sequence.

Run from the project root with the external parent of raw/ as DATA_ROOT.

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.preprocessing.partitioning DATA_ROOT
```

The command verifies only. Use partitioning.replay locally to receive in-memory membership after complete manifest comparison. The generation routine is for controlled candidate verification only. It cannot write or replace the manifest. Runtime measurements are deliberately separate. Any mismatch blocks reuse. Preserve prior versions and require a new explicitly approved split version for a changed cohort, grouping rule, or allocation before training.

## Later boundaries

Fit model and preprocessing state exclusively on training data. Use validation for selection and reserve testing for final evaluation. Keep repetition seeds independent of split seed 42. Use matched evaluation populations across centralized and federated comparisons. M07 may simulate clients only within training, keeping each training group intact across clients. No hospital identities are inferred.

M03 must check whether selected predictors or later transformations collapse distinct original groups into identical reduced patterns across splits. Report any such overlap and seek review without silently reassigning the test set. These checks establish separation under the defined keys only. They do not establish clinical validity, population representativeness or independence of unidentified individuals.
