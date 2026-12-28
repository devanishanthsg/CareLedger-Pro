# M04–M12 · Consuming verified features

## Data and identities

Use the [registry](feature-registry.json) as an inventory generated from Python. For every entry, id identifies the task, condition and revision. The ordered features array records the operation identifiers and versions, parameters, source meanings and category strings. Inputs and outputs give the full ordered projection. The SHA-256 covers canonical(spec) only. Hashing the augmented registry produces a different digest. Check the [canonical rules](shared-feature-framework.md) and verify the source and split separately.

| Module under machine_learning.feature_engineering | Minimal / expanded width | Class 0 | Class 1 |
|---|---|---|---|
| [diabetes](diabetes-feature-specification.md) | 14 / 20 | Source 0 including pregnancy-only history | Reported diabetes 2 |
| [heart](heart-feature-specification.md) | 6 / 18 | num 0 | num 1 through 4 |
| [readmission](readmission-feature-specification.md) | 13 / 25 | &gt;30 or NO | &lt;30 |

All classes use [0, 1] ordering. Diabetes code 1 is excluded. Keep M02-04.1, M02-05.1 and seed 42. The three studies have different endpoints and incompatible feature spaces. Never pool observations or aggregate parameters across them.

## Python access

From the project root in .venv-ml, construct one VerifiedPartitions(root) with the external parent of raw. This verifies the full freeze in memory. Reuse it across studies. Example for a future authorized training consumer:

```python
import json
from pathlib import Path
from machine_learning.preprocessing.boundaries import VerifiedPartitions
from machine_learning.feature_engineering import diabetes
from machine_learning.feature_engineering.compatibility import digest, require_compatible

entries = json.loads(Path("docs/m03/feature-registry.json").read_bytes())
entry = next(e for e in entries if e["id"] == "diabetes-minimal-v1")
spec = diabetes.specification("minimal")
require_compatible(diabetes.MINIMAL, spec)
if digest(spec) != entry["sha256"] or list(spec.outputs) != entry["outputs"]:
    raise ValueError("Feature mismatch")
session = VerifiedPartitions(r"D:\CareLedger-Pro-data")
for x, y in diabetes.supervised(session, spec, "training"):
    pass  # Future bounded consumer. Never log examples.
```

- Each module exposes specification(name) for minimal or expanded, transform(spec, selected) for strictly selected source strings, and supervised(session, spec, partition) for aligned float32 arrays and binary labels. Keep labels outside transformations. The pure function does not establish eligibility.
- Underlying [session.supervised(binding, partition, inputs)](supervised-access-refinement.md) takes session.binding(study), one explicit partition and an ordered tuple of approved source fields. It reads each label from the same row as the projected values. Never zip separate label and feature exports. Exhaust streams to complete provenance and count checks. Reject and discard partial work on any failure. Return only nonsensitive failure reasons. Never silently impute or drop rows.
- No fixed operation requires learning. Unknown, malformed and missing inputs fail. Literal laboratory None is an explicit category. Future learned state requires the M02 training-only fit boundary and fold-specific training subsets. Never fit on validation or testing.

## Research sequence

M04 should evaluate a lightweight binary logistic model for diabetes. Consider SGDClassifier with loss set to log_loss as a future candidate. No final estimator is selected. For FedAvg compatibility agree on a dense coefficient row [1,d], intercept [1], class order, tensor names, dtype, initialization, optimization schedule and version. Treat optimizer state separately. M05 heart work must distinguish the two assessment times. M06 readmission work must preserve repeated patient groups and audit availability at discharge.

For M07–M12 preserve intact training groups when allocating simulated clients. The current supervised stream is partition-wide. A reviewed group-aware allocation and hospital-scoped reader are still needed before local training. Never send raw examples, labels or group keys to the aggregator. Preserve the exact task, specification digest, parameter layout, outcome mapping and evaluation population for any paired centralized and federated comparison. Reject mismatches before updates or scoring, including reordered equal-width tensors. Keep separate experiments for different representations. Bind aggregate audit evidence to reviewed run and artifact versions without patient data.

[G03 C-FIX-01](../../contracts/corrections-register.md) remains open for C06, C08 and C12. Agree on authenticated delivery, trusted reference digests, acknowledgements and mismatch recovery. Local Python parity proves neither authenticity nor cross-language interoperability. No hospital isolation, model distribution, aggregation or blockchain integration is implemented here.

## Evaluation protocol

Predeclare endpoints, prediction time, independent repetitions, primary metrics and thresholds. Use training for fitting and validation for selection and calibration decisions. Keep testing sealed for the predeclared final evaluation. Report a majority baseline, precision, recall, F1, ROC-AUC and PR-AUC with explicit positive class and integration convention. Assess probability calibration with reliability curves and Brier score where support permits. Include uncertainty intervals and patient-cluster resampling for repeated encounters. Flag unstable or undefined estimates. Review subgroup coverage, ascertainment and access proxies. No performance is inferred from verification counts or overlap.
