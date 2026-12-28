# M03 technical handover | Verified M02 inputs

Owner Monish · independent reviewer Nishanth · scientific approval pending. [Reproduction](reproduction-guide.md) and [evidence](task-07-implementation-report.md). This is an interface handover only. No M03 feature selection has occurred.

## Starting point

| Study key | Provisional width | Exclusions from this view | Scientific constraint |
| --- | ---: | --- | --- |
| diabetes | 21 | Original and derived outcomes | Reported status at interview. The reference includes pregnancy-only history. No stable respondent key. Review care after diagnosis and coded sentinels. |
| heart | 13 | Original and derived outcomes | Recorded Cleveland status. Review ca and thal before pre-angiography use. Only 43 validation and 44 test observations, 20 positives each. |
| readmission | 46 | Both keys, disposition, original and derived outcomes | Hospitalized patients with diabetes. Recorded early readmission only. A negative does not establish absence of future or outside returns. Review discharge rules, planned returns, follow-up and unresolved day 30. |

Widths are source projections, not final model dimensions. Use the [current study rules](eligibility-and-outcome-rules.md) and [field review](../m01/feature-eligibility-plan.md). Keep the studies separate.

## Current API

Import modules under `machine_learning.preprocessing`. Use the external parent of raw/ for root. The signatures below omit self for bound methods.

| Module | Interface and contract |
| --- | --- |
| [schemas.py](../../machine_learning/preprocessing/schemas.py) | `SCHEMAS[study]` gives source fields, rules, target, identifiers and version. Source candidates still include the encounter disposition. Use the restricted binding for feature work. |
| [ingestion.py](../../machine_learning/preprocessing/ingestion.py) | `sources(root)`, `fingerprints(paths)`, `mappings(path)`, `rows(path, schema)` locate, verify and stream immutable source strings. A raw row includes restricted fields. |
| [validation.py](../../machine_learning/preprocessing/validation.py) | `validated_rows(path, schema, tables=None)`, `read_study(root, name)`, `validate(root)`. The study reader checks provenance around a complete stream. Validation produces aggregate evidence. |
| [outcomes.py](../../machine_learning/preprocessing/outcomes.py) and [eligibility.py](../../machine_learning/preprocessing/eligibility.py) | `outcome(study, token)`, `decide(study, token, disposition=None)`, `summarize(study, records)`, `run(root)`. Decision.binary and Decision.reason are separate from the unchanged row. Keep labels out of unsupervised callbacks. |
| [grouping.py](../../machine_learning/preprocessing/grouping.py) | `collect(study, validated)` builds local positions, labels and dense groups from all validated rows in source order. Do not log or persist these arrays. |
| [partitioning.py](../../machine_learning/preprocessing/partitioning.py) | `replay(root)` returns memberships and durations after full manifest verification. Use the session instead when accessing predictors to avoid a second allocation. |
| [boundaries.py](../../machine_learning/preprocessing/boundaries.py) | `VerifiedPartitions(root)`, then `binding(study)`, `predictors(binding, partition)`, `fit(operation, *, partition="training")`, `transform(operation, state, partition)`. Use exact partition names training, validation, testing. `verify_access(root)` runs aggregate verification. |
| [transformation_state.py](../../machine_learning/preprocessing/transformation_state.py) | `Operation(binding, name, version, config, learn, apply)`. The learner receives (rows, config), consumes all training tuples and returns parameters. Apply receives (row, parameters, config). Fit issues a FittedState with binding, operation, version, config, parameters, training_count and fit_partition. Use the same operation and session for apply. |

## Synthetic usage

The following examples use only generated test inputs. The second snippet runs inside the [integration fixture](../../tests/test_preprocessing_integration.py) after setUp has substituted temporary sources and reference artifacts. Never use fixture substitutions for the real manifest.

```python
from machine_learning.preprocessing.eligibility import decide
assert decide("diabetes", "1.0").reason == "prediabetes"
assert decide("heart", "4").binary == 1
assert decide("readmission", "NO", "1").binary == 0
```

```python
from machine_learning.preprocessing.boundaries import VerifiedPartitions
from machine_learning.preprocessing.transformation_state import Operation

session = VerifiedPartitions(self.root)  # SyntheticWorkflow fixture only
binding = session.binding("heart")
op = Operation(binding, "synthetic-count", "1", {},
               lambda rows, config: {"n": sum(1 for _ in rows)},
               lambda row, params, config: params["n"])
state = session.fit(op)
assert state.training_count == 10
assert list(session.transform(op, state, "validation")) == [10, 10]
```

Do not construct a replacement binding, mix sessions or copy a fitted state for reuse. Nested mappings and sequences are frozen. Unsupported objects, mutable arrays and nonfinite parameters require a separate future design. Exhaust streams so end checks run. Never retain partial results on failure.

## M03 decision sequence

1. Confirm endpoint, timing, available measurements and scientifically justified inclusion for every field. Record rationale before inspecting evaluation outcomes. Keep identifiers and eligibility-only fields restricted.
2. Specify per-field missing and unknown handling, diagnosis strings and leading zeros, categorical vocabularies, numeric treatment, units, feature order and final dimensions. Preserve laboratory None separately from missing markers.
3. Check whether projection or transformation makes previously distinct source patterns identical across splits. Report aggregate overlap for review. Never move rows silently. If the cohort or freeze must change, require explicit approval and a new version.
4. Fit learned state on training only. Validation supports development and selection. Reserve testing for final evaluation. Add inner-fold fit boundaries before cross-validation. Separate training repetition seeds from split seed 42. Define safe versioned model and preprocessing formats before persistence. No executable deserialization.
5. M07 must allocate only intact training groups to simulated hospitals. Keep compatible evaluation populations for centralized and federated comparisons. Require identical feature coordinates, meaning and parameter dimensions before FedAvg. Reject incompatible independently learned states. Use a fixed representation or a reviewed privacy-aware coordination method for shared training statistics. Plain summaries do not guarantee privacy. Never send raw hospital records to the aggregation server. Resolve [C-FIX-01](../../contracts/corrections-register.md) with G03 and M07–M10 before integration.

These controls guard trusted workflow use. Arbitrary Python callbacks, direct filesystem access and production hospital isolation need separate controls.
