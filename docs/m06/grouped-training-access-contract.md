# M06 Task 02 · Grouped training access

Use an existing verified session and one expanded projection. The following illustrates the caller contract without executing extraction.

```python
binding = session.binding("readmission")
with session.grouped_training(binding, readmission.EXPANDED.inputs) as rows:
    for predictors, outcome, group_token in rows:
        # Buffer in memory only. Keep the token separate from the predictors.
        ...
# Only a successful context exit permits subsequent processing.
```

Only the exact ordered minimal or expanded tuple is accepted. There is no partition or raw-row argument. The binding must belong to this VerifiedPartitions instance. Existing replay, manifest, eligibility, assignment digest, schema and source checks apply. The shared validated reader scans the source and reconciles partition counts. Only eligible training rows are emitted. Labels preserve the encounter mapping of `<30` to 1 and `>30` or NO to 0. No identifiers are emitted.

For each emitted row, canonical patient equality from grouping.identifier determines a dense first-seen integer scoped to this iterator. Repeated encounters share it even with different outcomes. The lookup is transient. Never treat tokens as stable patient or hospital identities, join separate streams by token, log or export tokens, or add them to model coordinates. Caller-held copies must be discarded after splitting and checks. Ordinary supervised pairs, predictors and fitted transformations receive no tokens.

Exhaust the iterator through StopIteration. Normal early exit, including a break after the last yielded row without requesting exhaustion, fails. Full consumption verifies all partition counts, training groups and class counts, then rechecks provenance. Exit rechecks provenance and closes the iterator. Discard every buffered result on any exception. Never start optimization before successful exit. The context manager cannot constrain arbitrary trusted Python code or erase caller copies. This local workflow provides neither anonymization nor network or OS isolation.

For future Task 03, derive both matrices from that one expanded stream by selecting the approved named fields. Assert float32 widths and identical first 13 coordinates. Keep original encounter outcomes and pass groups only to the splitter. Enforce the [schedule checks](scientific-experiment-protocol.md) before training. No actual-data extraction or schedule was executed here.
