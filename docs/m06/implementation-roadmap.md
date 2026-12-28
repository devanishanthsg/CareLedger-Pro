# M06 · Implementation roadmap

Owner Monish. Reviewer Nishanth. Reuse feature/ml-m06-hospital-readmission-prediction. The [protocol](scientific-experiment-protocol.md) remains proposed. Each later task requires its own authorization.

| Task | Entry requirement | Deliverable and acceptance gate |
| --- | --- | --- |
| 01 Planning | Verified M05 completion | Document source hashes, cohort, feature bindings, grouped access gap, budget, evaluation and retention. No implementation. |
| 02 Synthetic compatibility | Review [group access](patient-grouping-and-leakage-controls.md), [model bindings](model-architecture.md), config restrictions and weighting scope | Extend only the approved public training stream and shared identity/config path. Test synthetic grouping, privacy, zero state, deterministic updates, exact weights, invalid inputs, canonical round trips and cross-task rejection. Preserve all 311 tests, historical Git provenance and three existing artifact fingerprints. No real fits. |
| 03 Grouped selection | Approved protocol, tested public stream, verified sources and frozen split | Validate all group invariants before fitting. Reconcile 36 fits and 300 passes. Publish aggregate fold evidence and two independent immutable primary locks. No fixed validation or testing. |
| 04 Locked validation | Verified locks and separate execution approval | Reconcile 10 fits and 80 passes. Report all seeds, references and limitations. Require deterministic replicas and fresh synthetic verification before accepting two external states. No test evaluation. |
| 05 Integrated handover | Immutable selection and confirmation evidence | Verify historical Git source inventories at publication revisions, evidence, legacy compatibility, three-module artifact integrity, 46 fits and 380 passes. No additional real fits or patient inference. |

## Open dependencies

M07 must maintain patient separation across simulated sites. M08 must decide handling for single-class clients rejected by the engine and approve local epoch counts and round-specific ordering independently of centralized policy. M09 must verify task, schema, classes, shapes, dtype, parent and round settings before aggregation. M10 must preserve authenticated model lineage.

M11 needs matched fresh initialization without pooled baseline weights. M12 owns reserved evaluation and patient-cluster uncertainty. G03 C-FIX-01 remains unresolved across C06, C08 and C12. Preserve existing contracts. G05 requires authenticated delivery and interoperability review before integration.
