# M06 handover for M07–M12

Monish · review by Nishanth pending. Research baselines only. Both retained readmission states missed 1,431 of 1,436 positive validation encounters. No clinical deployment approval.

## Bind a single task and feature context

The [M03 registry](../m03/feature-registry.json) defines ordered inputs and outputs. Match the exact feature digest, task, schema revision, operation version 1, width, dtype and class order before use. The [audit inventory](integrated-verification-evidence.json) records all five external paths, hashes, shapes and configurations.

| Task | Feature ID | Width | Config | Feature SHA-256 |
| --- | --- | ---: | --- | --- |
| diabetes | diabetes-expanded-v2 | 20 | Config C | 153ceca8b0ec2aa7922debfb67a74567d15b63e37fc47a3b11bcfc4255c1c8bb |
| heart | heart-minimal-v1 | 6 | HeartConfig C08 | f5204aefc0c6c75943e2c5d9798df4fcb20e31b64a0f0db7196c8c34be4a834b |
| heart | heart-expanded-v2 | 18 | HeartConfig C08 | 9da9c93c594ea14da65bfb34d83d4578ffe40a72afc655fe6b20653db6eec9d7 |
| readmission | readmission-minimal-v1 | 13 | ReadmissionConfig R02 | 9bd1bffd02b3a75f2a32b4abe1b1a3a0c292ddc0b88d71cf72f7bfe4901116d5 |
| readmission | readmission-expanded-v2 | 25 | ReadmissionConfig R01 | e04c68f163682a9f885e9a59aed2c1db0c2fc4a34ebdd1e8712cd7663551d1de |

Under M02-04.1, survey diabetes maps 0 to negative and 2 to positive, excluding 1. Heart maps num 0 to negative and 1–4 to positive. Readmission maps `<30` to positive and `>30` or NO to negative. Respect discharge exclusions and keep repeated encounters. See [M04](../m04/downstream-handover.md) and [M05](../m05/downstream-handover.md) for the other task-specific limitations.

Use machine_learning.feature_engineering.readmission.MINIMAL (revision 1) or EXPANDED (revision 2). Both use fixed encodings without learned statistics. In order, minimal starts with ten ascending age decade indicators [0-10) through [90-100), then log1p of number_outpatient, number_emergency and number_inpatient. Expanded keeps that exact prefix and appends log1p of time_in_hospital, num_lab_procedures, num_procedures and num_medications. Append one-hot max_glu_serum (None, Norm, >200, >300), then A1Cresult (None, Norm, >7, >8). Literal None means unmeasured. Never project identifiers, groups, dispositions, outcomes or withheld fields.

## Runtime contract

Use finite dense float32 inputs. Under machine_learning.models, state.identity(spec) validates the registry. State.zero(spec, cfg) requires the task's explicit immutable configuration. State(spec, cfg, coef, intercept) owns finite float64 parameters shaped (1, width) and (1,). Use state.check(expected) before state.extract(), which returns defensive copies. logistic.probabilities(spec, state, x) emits [1−p,p] in class order [0,1]. The locked decision includes equality at 0.5.

Revision 1 binary-logistic serialization uses sorted compact UTF-8 JSON, binary64 hex and normalized signed zero. Verify the independently trusted SHA-256 and size (at most 16,384 bytes) before serialization.loads(data, expected). Require exact serialization.dumps(state) bytes and serialization.fingerprint(state). Treat a checksum as an integrity check. Authenticate the publisher separately.

From the project root, use the trusted external root and compare synthetic digests with the inventory.

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.diabetes_artifact D:\CareLedger-Pro-data --verify-only
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.heart_artifact D:\CareLedger-Pro-data --verify-only
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.readmission_artifact D:\CareLedger-Pro-data --verify-only
```

## Integration responsibilities

- **M07 · Simulation.** Restrict local views to authorized training groups from M02-05.1, seed 42. Preserve study-specific grouping, including all encounters for one patient at one site. Keep evaluation partitions separate. Use three simulated sites only. They provide no evidence of three independent clinical institutions. Prevent cross-site row access and avoid publishing memberships.
- **M08 · Local training.** Follow the [grouped contract](grouped-training-access-contract.md). Derive both contexts from one expanded stream, keep operation-local tokens outside matrices and logs, exhaust the iterator and require successful context exit before fitting. Discard partial buffers. Never join tokens across operations. This is a trusted local boundary. Fit learned transforms only on authorized training inputs. logistic.train(spec, initial, x, y, sample_weight=None) requires two classes and restarts epoch numbering. Approve single-class handling, round seeds, weighting and local epochs before implementation. Current diabetes permits 1–10 epochs, heart 10 or 50 and readmission exactly 10.
- **M09 · FedAvg.** Require one compatible task and ordered feature space, common preprocessing, class order, shapes, dtype, round, starting fingerprint and optimizer policy. Reject mixed diseases or contexts even when widths match. Agree participant eligibility and training counts before combining coefficients and intercepts. Never include validation counts.
- **M10 · Global models.** Track parent, round, participant policy, configuration, source revision and hashes, environment, seeds, canonical state digest and approval history. Require authenticated delivery, rollback and synthetic interoperability checks. Resolve G03 C-FIX-01 across C06, C08 and C12 before agreeing wire formats or mismatch handling. No contract change here.
- **M11 · Comparisons.** Predeclare matched budgets and a scientifically justified common initialization such as zeros. Pooled baselines have already used all training sites and must not automatically initialize a federated model. Keep site splits and selection evidence reproducible without publishing identifiers.
- **M12 · Evaluation.** Require a separately approved final protocol before opening reserved testing. Report undefined values with reasons, class imbalance and patient-cluster-aware uncertainty. Future imbalance treatments, calibration or threshold experiments require separate approval. No new experiments are authorized by this handover.
