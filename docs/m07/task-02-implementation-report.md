# M07 Task 02 | Synthetic hospital allocation

Monish · Nishanth review pending. Built on f742a00eb8b3403d77fc42d84b5ed18baa1198a8. The [Task 01 proposal](scientific-partitioning-protocol.md) remains historical. All settings and measurements here are synthetic only.

## Decision and scope

[Allocator](../../federated_learning/partitioning.py) accepts only frozen Group summaries with unique opaque lowercase ASCII keys (letter first, then letters, digits or hyphens, maximum 64), two nonnegative integer class counts below 2^63 and a nonzero derived total. Booleans and rows are invalid. No data loaders, parameters, models, random global state or feature dimensions enter placement.

Approximately IID means a proxy balancing quantity and marginal prevalence. Unequal quantities alone do not demonstrate statistical non-IID heterogeneity. Label skew remains deferred. Targets in sim-a/b/c order are thirds or 50/30/20 percent. Both require absolute share error at most 2 percentage points and absolute prevalence error at most 3 points versus the pooled population, inclusively, with both classes present.

## Algorithm whole-group-sha256 v1

1. Fix seed 7101. Sort decreasing size then ascending SHA-256 of ASCII m07-v1/7101/group/KEY, then key. Rank sites analogously with domain site. This replaces proposal stream-order tie draws so permutations cannot change results.
2. For dimension d in total, negative, positive let D[d] be its full count, P[d] the processed count including the incoming group and t[i] the site fraction. The final target is t[i] D[d], without rounding. At each placement minimize the sum over sites and dimensions of ((candidate_count[i,d] − t[i] P[d]) / D[d])². Prefix targets avoid concentrating early large groups in the largest site. Final-total scoring missed tolerance on the mixed synthetic fixture during development.
3. Cancel candidate-independent terms. For incoming vector x, compare the sum over d of (30 current[i,d] − 30 t[i] P[d]) x[d] (product(D)/D[d])² using integers. First ranked site wins ties. Exclude sites exceeding the floored upper share bound or leaving too few remaining class-bearing groups to cover missing sites.
4. Invalid input raises ValueError. Infeasible identifies a necessary-condition violation (group support, largest group or total capacity). Unsatisfied indicates exhausted choices or failed final policy without proving impossibility. No retries or fallback training permission.
5. Independently rebuild site counts from original keys and candidate pairs. Verify unique exact coverage, site allowlist, both classes, group and class totals and exact rational gaps. Empty sites fail. No partial successful output.

Expected O(G log G) time for sorting and O(G) space for G bounded summaries, with three fixed sites, average constant dictionary access and ordinary machine-size counts. Integer arithmetic cost grows with bit length. Verification also sorts membership. Replay repeats allocation. No dense matrix or exhaustive search.

## Integrity and disclosure

Canonical private bytes use compact ASCII JSON, sorted object keys, ordered sites and reduced fraction strings, no trailing newline. Bind version, algorithm, scenario, seed, targets, class and tolerance policy and key-sorted tuples of key, negative, positive and site. authenticate requires exact independent replay and a trusted SHA-256 reference. verify alone checks feasibility and coverage, not provenance. Hashing confers no confidentiality or access control. Release only summaries. [Synthetic evidence](synthetic-allocation-evidence.json) includes synthetic fingerprints separately for reproducibility. Never publish genuine membership or linkable digests.

## Synthetic verification

[Tests](../../tests/test_hospital_partitioning.py) use 300 mixed groups cycling through (1,2), (2,3), (3,1) negative/positive counts. Both arms conserve 300 groups, 600 negatives and 600 positives. Approximately IID gives 399/401/400 observations with worst share and prevalence gaps 0.08334 and 0.25 percentage points respectively (first rounded up). Quantity skew gives 600/360/240 with zero gaps. Reversed order reproduces canonical bytes. Tests cover corrupted evidence, malformed summaries, support and capacity, missing/duplicate keys, empty and single-class sites, exact boundaries and excesses.

Windows sandbox temporary-file permission errors required the unchanged baseline to run with normal fixture access. Baseline 346 passed in 30.345 s. Initial focused errors led to prefix scoring and corrected boundary and capacity fixtures. Focused 12 passed in 0.157 s. Full unittest discovery 358 passed in 33.360 s. Final runs had zero failures, errors or skips.

One feasible quantity-skew scale run used 30,000 generated groups keyed s0 through s29999, each (2,1). All 90,000 observations reconciled at 45,000/27,000/18,000. Wall 1.0950982 s and process CPU 1.09375 s measured around allocate including verification, excluding fixture generation. Windows GetProcessMemoryInfo peak working set 38,948,864 bytes includes interpreter and fixtures. No membership persisted.

## Future gate

Conservation cannot prove authorized training origin or evaluation disjointness. Require separate Task 03 permission, disclosure policy and authenticated M02 replay. Preserve complete predictor-pattern groups for diabetes-expanded-v2 (20) and heart-minimal-v1 / heart-expanded-v2 (6/18). Use complete authenticated encounter groups for readmission-minimal-v1 / readmission-expanded-v2 (13/25). Keep one membership per eligible population and scenario across feature views. No site clients, evaluation, genuine allocation or aggregation here.
