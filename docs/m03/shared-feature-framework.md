# Shared fixed feature framework · M03 Task 02

[Schema](../../machine_learning/feature_engineering/schemas.py) · [execution](../../machine_learning/feature_engineering/transformations.py) · [compatibility](../../machine_learning/feature_engineering/compatibility.py)

## Synthetic use

```python
from machine_learning.feature_engineering.schemas import Feature, Specification
from machine_learning.feature_engineering.transformations import vector
from machine_learning.feature_engineering.compatibility import digest, require_compatible

paint = Feature("ink", "category", "paint color", "one_hot",
                ("red", "blue", "missing", "unknown"), ("red", "blue"),
                missing_token="?", unknown_slot=True)
spec = Specification("palette", "1", (paint,), 4)
assert vector(spec, {"ink": "blue"}).tolist() == [0, 1, 0, 0]
```

Construct a reviewed Specification with a task, positive dotted revision (e.g. 1 or 1.2), ordered features, exact dimension and float32 (default) or float64. Each Feature declares source name, kind, units or category meaning, operation, ordered outputs and applicable parameters. Operation version 1 only. Frozen slotted objects copy ordered lists into tuples of immutable values. No free-form options, unordered vocabularies or duplicate names. Names and tokens are exact, case-sensitive, printable NFC strings without surrounding whitespace.

## Fixed rules

- Category inputs are strings. Binary maps the first declared token to zero and the second to one. Use one_hot for more states. One-hot emits all declared levels in order followed by a missing coordinate if enabled, then an unknown coordinate only for unknown_slot. An unseen well-formed token otherwise fails. Include literal "None" in the vocabulary to preserve not performed. Python None, booleans and malformed tokens fail. No case conversion or numeric code normalization.
- Missing fields fail unless allow_absent. A missing_token is a single exact string matched before conversion. Missing and absent share the declared missing channel when both enabled. Numeric missingness requires a fixed replacement in input units and appends a flag after the transformed value. Reserve tokens outside the valid observed domain. Zero cannot be a numeric missing marker. Binary has no reserved states.
- Integer and real inputs accept finite Python int or float and strict signed decimal strings with optional fraction and exponent. Integer strings must equal their converted integral value exactly. Identity passes through, scale multiplies by a finite nonzero factor, affine then adds a finite offset. log1p accepts nonnegative values only. Arithmetic uses binary64 before output conversion. Account for normal floating point rounding when approving units and ranges. No data-derived thresholds or clipping.
- vector takes only the selected mapping. Each call allocates one new NumPy vector in feature order. No record retention, vocabulary discovery or learning. Output IDs are available through spec.outputs. Caller remains responsible for provenance, scientific timing and detecting misleading aliases.

## Research boundary

Use verified_vectors(session, spec, partition) with an existing [VerifiedPartitions](../m02/m03-handover.md) session. Known study names must use the M02 eligible projection. The adapter selects declared keys by binding positions and passes only those values into vector. It consumes validated source strings as supplied. Future study definitions must reconcile exact source spellings, including integral decimal strings, with category declarations. Exhaust streams and discard partial work on any error. No persistent matrices.

This fixed path supersedes the [planning suggestion](transformation-policy.md) to fit metadata for fixed transforms. No artificial state is needed. Future learned transformations still require M02 Operation, training-only fit and same-session FittedState validation. No production endpoint or hospital isolation is provided.

## Compatibility contract

canonical serializes every dataclass field including defaults, task, version, ordered features and their output arrays, policies, op_version, dimension and dtype. UTF-8 without BOM, sorted ASCII object keys, compact JSON separators, NFC text, ordered arrays, JSON booleans and null, integer dimension and no nonfinite numbers. Numeric parameters use 16 lowercase hex digits for big-endian IEEE binary64 after zero sign normalization. digest hashes these bytes with SHA-256. [Golden test](../../tests/test_feature_compatibility.py) pins a synthetic example.

require_compatible compares task, revision, ordered output names, width, dtype and digest, raising ValueError on disagreement. Repeat before accepting updates or evaluating. This checks local feature semantics only. Source provenance, split, model tensors, learned state and authenticated distribution need separate checks. Cross-language parity, authenticity and clinical validity remain unverified.

[C-FIX-01](../../contracts/corrections-register.md) remains open across C06, C08 and C12. G03 partners must agree on authenticated specification delivery, trusted version and digest pinning, acknowledgements, blocking mismatches and safe resynchronization. See the [integration plan](federated-feature-specification.md). No contracts were edited.
