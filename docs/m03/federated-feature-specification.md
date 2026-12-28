# Proposed common feature specification

Draft v1 per task. Each entry below expands left to right in [source units](feature-eligibility-matrix.md). O appends a dot and the literal source level in ascending listed order. R uses the exact half-open band strings with no spaces. L emits one field. Prefix every ID with task and a dot.

| Task ID | Output identifiers in order | Width d |
|---|---|---:|
| diabetes | BMI.L, Age.O levels 1 through 13 | 14 |
| heart | age.L, cp.O levels 1 through 4, trestbps.L | 6 |
| readmission | age.O ten decades from [0,10) through [90,100), number_outpatient.L, number_emergency.L, number_inpatient.L | 13 |

Require a self-contained manifest with task and endpoint, cutoff, schema revision, source release and checksums, ordered input definitions, types, units, categories, eligibility and split versions and binding identity. Expand every output ID explicitly with index, float32 dtype, transformed units (dimensionless log of numerical value or indicator), width, missing and unknown rejection rules, [L and O](transformation-policy.md) version 1, numerical precision, category arrays and complete config. Include protocol and any approved shared parameter digest. Change version and digest for any semantic change.

For canonical bytes use UTF-8 without BOM, NFC strings, unique ASCII keys sorted recursively in byte order, ordered arrays, compact JSON, literal non-ASCII, escape quotes and backslashes, forbid control characters, integers in minimal decimal and no floating literals. Specify any future real constants as fixed-width lowercase IEEE-754 hex strings with precision. SHA-256 the payload excluding its own digest and signatures. Require matching golden byte and digest fixtures. Authenticate the approved reference separately. A hash alone cannot establish trust.

## Compatibility gate

M07 assigns intact training groups only. All three hospitals, central baseline and evaluator pin the same specification per task. Require model family/version, ordered tensor names, shapes and dtypes. Example binary linear head has weight [1,d] and bias [1]. For other architectures require input width d and exact full tensor agreement before averaging. Equal width alone misses swapped categories.

[C-FIX-01](../../contracts/corrections-register.md) remains unresolved across C06, C08 and C12. Joint G03 and M07–M10 review must allocate responsibility for authenticated spec delivery, state provenance, revision negotiation, client acknowledgement and rejection reporting. Proposed sequence only:

1. Backend pins approved bytes and model identity per run. Each client recomputes and checks before local work. Keep session-bound state local.
2. Bind every update to task, run, round, schema and state digests and tensor contract. Server rejects missing, stale or mismatched metadata before aggregation. Halt the affected comparison, report a nonsensitive reason and require approved resynchronization.
3. Evaluator independently checks the same identities before scoring. Test swapped levels, changed units, stale parameters and same-width different schemas. No silent remapping, raw rows, executable state or statistics transfer. No shared contract changed.
