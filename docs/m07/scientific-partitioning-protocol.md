# Scientific partitioning protocol | proposal M07-alloc-1

No assignments or site measurements exist. Freeze this protocol before real allocation. See [architecture](hospital-simulation-architecture.md) and [private evidence](hospital-data-isolation-and-security.md).

## Fixed population

Keep [M02 policy](../m02/partitioning-policy.md) and [manifest](../m02/partition-manifest.json) unchanged. M02-04.1 eligibility, M02-05.1 split and outer seed 42 precede any hospital logic. Historical readmission counts only:

| Partition | Encounters | Patients | Positive encounters |
| --- | ---: | ---: | ---: |
| Training | 64,786 | 46,425 | 7,181 |
| Fixed validation | 12,957 | 9,330 | 1,436 |
| Reserved testing | 12,959 | 9,289 | 1,437 |

Use the existing outcome mapping. Survey 0 versus 2 excludes 1. Cleveland num 0 versus 1–4. Readmission positive is under 30 days after eligibility exclusions. Never reclassify to balance sites. Outer replay verifies source, eligibility, membership and counts. It can scan underlying sources across partitions, so obtain explicit replay permission before Task 03. No evaluation stream may be issued to the allocator. Require authenticated outer group separation and training subset proof, hence zero group intersections with both holdouts. Fail closed if that proof is unavailable.

## Atomic units before feature projection

1. Use [VerifiedPartitions](../../machine_learning/preprocessing/boundaries.py) with binding(study). [Ingestion](../../machine_learning/preprocessing/ingestion.py) sources and fingerprints and [validation](../../machine_learning/preprocessing/validation.py) read_study belong behind this boundary. No direct loading by clients.
2. For readmission exhaust grouped_training(binding, readmission.EXPANDED.inputs) inside its context. Quarantine buffered results until successful exit. Use opaque token equality only within this stream. Reduce each patient's eligible training encounters to one unit with counts (n, positive, negative), including mixed outcomes. Preserve first occurrence order and private occurrence positions. Discard tokens. Replay reconstructs units independently. Never sort by token or carry token identity across streams.
3. For diabetes and heart use supervised(binding, "training", inputs) with all original candidate names in schema order from binding.features. Exhaust before use. Reproduce [M02 grouping](../../machine_learning/preprocessing/grouping.py) by pattern on the full original 21 or 13 predictors, including missing markers and canonical numeric equality. Never use outcomes or reduced encodings as keys. Preserve repeated occurrences and conflicting outcomes together. These are record allocations with duplicate-pattern protection. Neither source supplies reliable patient identity. Different patterns may describe one person and identical patterns may describe different people.
4. Allocate once per study and scenario. Bind both minimal and expanded views to the same training occurrence sequence and site vector. Project only authorized fields after assignment. No identifiers, positions, tokens, membership or labels become features.

## Two paired scenarios

| Scenario | A, B, C target fractions of total, positives and negatives | Interpretation |
| --- | --- | --- |
| iid-proxy | 1/3, 1/3, 1/3 | Comparable volume and marginal prevalence, without assuming independent observations or equivalent covariates |
| quantity-skew | 1/2, 3/10, 1/5 | 2.5-fold largest to smallest volume tests sample weighting while retaining a meaningful small site |

Quantity skew is the minimum non-IID condition for every task. It tests unequal client sample sizes, not a shift in conditional distributions. Measure realized class differences. Optional label skew would hold sizes near thirds and vary positive mass subject to both class totals. Combined skew confounds these effects and needs a distinct hypothesis and approval. Ordinary per-class Dirichlet draws could split mixed patients. Group-constrained targets require joint fitting and may be unreachable. Avoid additional draws.

## Deterministic construction for future tests

- Record allocation seed 7101, a fixed separate namespace from 42 chosen before outcomes are inspected. Use the same seed and ordering in both arms to isolate the target change. Start a fresh NumPy PCG64(7101) per study/scenario under the pinned environment. Consume one random_raw unsigned word per unit in first training occurrence order, then one each for A, B, C. Sort units by decreasing n, ascending word, then first occurrence ordinal. Large groups go first to reduce late packing errors.
- Require three units and three distinct units carrying each class at minimum. For each site derive integer size bounds by rounding target share minus 0.02 upward after multiplying by N and target plus 0.02 downward. Require positive sizes, feasible summed bounds and a possible home for every unit. Check that each site admits some bounded size with integer positive count between 1 and size minus 1 within the prevalence band. These are necessary checks only.
- For each unit consider each whole placement. Exclude moves leaving fewer remaining class-bearing units than sites still missing that class, exceeding a size ceiling or leaving insufficient mass to meet size floors. For each candidate sum (current site count / full training count − site target) squared over all sites and all three dimensions after placement. Minimize using exact fractions. Break ties by ascending site word then A, B, C. No outcome sorting within units.
- Publish no assignment on failure. Distinguish proven impossibility from a greedy dead end or tolerance miss. Retain private aggregate diagnostics and request prospective revision with a new version. No repeated draws, seed search, oversampling, dropping, duplication or splitting. Both classes are required because current train rejects single-class input. This excludes extreme skew and may bias the feasible scenarios. M08 must resolve any alternative before relaxing the gate.

## Acceptance and comparisons

For each site record observations, unit count, patients where known, both class counts, prevalence, signed share error and absolute prevalence gap from pooled training. Report maximum pairwise prevalence gap (binary total variation) and largest/smallest size ratio. Proposed absolute gates are 2 percentage points for share and 3 points for prevalence per site. Share slack allows indivisible groups while keeping skew targets separated. Prevalence slack accommodates roughly one observation in a small site of 40 while constraining unintended label shift. These are engineering tolerances, not significance thresholds. Flag sparse minority counts for review even when feasible.

Require exactly one site per training occurrence and unit, zero cross-site overlap, zero evaluation overlap, no extras, exact union and pooled totals by class and unit, and identical replay fingerprints. Check occurrence multiplicity independently of totals. Reject any discrepancy.

Compare local-only per site under each allocation, a centralized reference on the same pooled training union, and both federated arms. Within each feature context freeze outcome, ordered encoding, precision, common zero initialization, seed schedule, optimizer policy and evaluation rules before fitting. Never warm start from retained central fits. Use fixed transformations or an approved common training-only fit with disclosed access costs. Never fit on validation. M08 must specify round restarts, weighting and exposure budgets. Match total example passes where possible and report actual passes, updates, CPU time, memory, rounds, participants and bytes each direction. Local-only has no aggregation. Account separately for central data movement.

Use identical fixed validation via a separate authorized evaluator with locked thresholds, metric definitions and undefined-metric handling. Report each local model separately from pooled central and global models. A weighted mean of local scores does not evaluate a global model. Keep testing sealed. Historical validation reuse limits independent inference. No transfer of the exhausted M06 training budget.
