# M10 to M11 | Comparative experiments handover

Planning only. Monish and Nishanth must approve a new protocol and access policy
before any experiment. No current permission carries forward.

## Inputs and comparison design

1. Authenticate M01 study sources and frozen M02 eligibility, outcomes and grouped
   partitions. Verify complete streams and successful context exit. Only outer
   training can supply training examples, fitted transforms and client counts.
2. Bind M03 ordered features, digest, revision and training-only preprocessing.
   Compare one disease, prediction time and profile at a time. Never mix task
   states. Consult the [diabetes](../m04/downstream-handover.md),
   [heart](../m05/downstream-handover.md) and [readmission](../m06/downstream-handover.md)
   model decisions independently. Retained centralized models are historical
   references, not interchangeable initial states or matched new runs.
3. Preserve M07 whole-group SHA-256 allocation v1, seed 7101, sim-a/b/c order.
   iid-proxy targets 10/30 each. quantity-skew targets 15/30, 9/30 and 6/30.
   Both classes are required per site. Maximum absolute share gap is 0.02 and
   prevalence drift from the training population is 0.03. Keep identical predictor
   patterns together for diabetes and heart and entire patients for readmission.
   Use the same rows and labels for compatible profile variants. Unequal amounts
   do not establish strong label or feature shift. Additional heterogeneity needs
   separate justification and approval.

| Arm | Training scope | Proposed comparison |
| --- | --- | --- |
| Local only | Independent model per site on its assigned training groups | Score each on the same approved validation population as the other arms. Report sites separately and predeclare any training-count-weighted summary. Only report site-local evaluation if independent evaluation-site assignments are approved |
| Centralized | Separately authorized offline reference on the union of the same training groups | Quantify a pooled research reference. Never infer deployment uses pooling |
| Federated | Same allocated groups through compatible local updates and weighted FedAvg | Predeclare participation, dropout handling, aggregation weights and stopping round |

Match eligibility, starting state, preprocessing, seed pairing, evaluation population,
threshold and metric definitions wherever compatible. Record optimizer, effective
example visits, local epochs, rounds, eligible counts and any budget mismatch.
Separate protocol differences from effects of data placement. Record prevalence,
confusion counts, discrimination, calibration and undefined metrics with reasons.
Predeclare primary comparisons, missing runs and failure reporting. Use paired
group-level uncertainty where justified, clustering repeated encounters by patient.
Seed spread on shared validation data does not quantify population uncertainty.

## Proposed federated execution sequence

1. Freeze the approved lineage and initialize M10 zero with initial_record and
   Registry.initialize in a dedicated protected root.
2. Read Registry.get with the exact lineage_id and feature. Plan distribution from
   its current version and canonical fingerprint only.
3. Independently authorize each M08 Operation with session, site, scenario, policy,
   round_number, parent_version and parent_sha256. Call Registry.distribute with
   trusted authority for each approved site before releasing a restored state.
4. Obtain a live M07 HospitalClient and exact Scope. M08 train_local takes the
   canonical parent payload, operation, trusted operation and approved execution
   controls. It restores internally. The issuer must close the client even on failure,
   as specified by the current train_local source. Do not pass a decoded
   State in place of payload bytes or reuse expired handles.
5. Collect compatible completed Result envelopes as M09 full-state Contributions
   with independently checked epochs and visits. Failures supply no update.
6. Establish Context and Expected counts independently. Call admit and retain
   original envelopes only under the authorized evidence policy.
7. Call aggregate with the admitted snapshot. Weight by eligible training examples.
8. Require verify_candidate against the original evidence and trusted context.
9. Use build_manifest for separately bound contribution evidence.
10. Call Registry.publish with a stable request_id, candidate, trusted context,
    originals and manifest. Internal verification repeats. On Unconfirmed, reopen
    and reconcile the identical request before considering another advance.
11. Repeat only while the approved budget permits. Preserve failed attempt receipts.
12. Evaluate only the population and endpoints explicitly authorized for that phase.

## Authorization and resources

The M08 one-use genuine heart smoke-test authorization is consumed permanently.
Neither its receipt nor a synthetic mode is an experiment permission. Require a new
experiment-specific policy. Proposed approval binds protocol digest, owner, studies,
feature and split digests, arms, sites, seed list, participation, maximum rounds,
epochs, fits, visits, time, storage and evaluation permissions. Reserve an attempt
durably before optimizer entry, charge failures, refuse replay or exhaustion and
require review to change limits. Count centralized, local and federated attempts
separately. Registry request deduplication cannot enforce a training budget.

Measure source authentication and multi-study replay separately from preparation,
optimizer, aggregation, storage, evaluation and wall time. Replay may dominate.
Reuse a verified in-memory context only if separately authorized and isolation,
freshness and lifetime can be enforced. Avoid duplicate buffers. Record actual CPU,
peak memory, disk, elapsed time and canonical payload lengths. Network traffic
requires independent transport measurements. Keep approved aggregate evidence and
digests, excluding private memberships, individual predictions and unnecessary updates.

## Evaluation gates

[M04](../m04/module-completion-report.md) records diabetes validation and 35,579
reserved observations. [M05](../m05/module-completion-report.md) reports 44 heart
cases unevaluated. [M06](../m06/task-04-implementation-report.md) reports 12,959
reserved encounters unevaluated. These are historical statements. Reconcile subsequent
access logs before asserting any population remains untouched. Validation has already
informed earlier work. M06 reports severe missed-positive limitations, so accuracy
alone is inadequate. No clinical utility follows from these studies.

M11 should use authorized validation for development only. M12 requires separate
approval after freezing features, thresholds, models, seeds, analysis and uncertainty
rules. Never tune or repeatedly explore on reserved records. Disclose any prior
evaluation and revise the independence claim or obtain a new evaluation design.
No evaluation or experiment has been authorized by this document.
