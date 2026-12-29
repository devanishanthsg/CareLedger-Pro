# M09 | Proposed full-state aggregation contract

## Existing inputs and missing evidence

[train_local](../../federated_learning/local_training.py) returns a frozen Result on success. Exceptions provide no result. Constructing a Result directly proves nothing about completion. Revalidate at the boundary.

| Existing field or method | Required interpretation |
| --- | --- |
| Result.operation | [Operation](../../federated_learning/training_identity.py) binds session, site, scenario, round_number, parent_version, parent_sha256 and policy |
| operation.policy and operation.policy_id | Compare all Policy fields and fingerprint, including task, feature, revision, feature_sha256, version, experiment_seed, local_epochs, weighting, lifecycle, eta0 and alpha |
| Result.state | Full State with spec and config. State.extract() yields coefficient then intercept copies. Compare carrier config separately from the local training policy |
| Result.update_sha256 | SHA-256 of canonical state bytes alone. It does not cover count, site, parent lineage or status |
| Result.observations, epochs, visits | Example count, policy local epochs and count times epochs. Only the first determines weight |
| Result.elapsed_seconds | Diagnostic only. Never weight by time |

Future G03 and N08 must provide an independent, frozen expected-contributor specification. Include common session, scenario, round, registry parent version and trusted digest, approved feature and preprocessing specification, model configuration, serialization revision, local and aggregation policies, and roster. Per site require an authenticated principal, unique authorized execution ID, terminal success evidence and independently verified eligible example count. M08 has no durable execution ID, signed status or trusted count attestation. For tests construct expected values separately from synthetic submissions.

## Compatibility matrix

The [M03 registry](../m03/feature-registry.json) contains six schemas. The [M08 reference policy](../../federated_learning/local_training_config.py) admits five. Diabetes minimal is outside this policy.

| Task | Feature | Revision | Coefficient shape | Carrier |
| --- | --- | --- | --- | --- |
| diabetes | diabetes-expanded-v2 | 2 | (1,20) | Config |
| heart | heart-minimal-v1 | 1 | (1,6) | HeartConfig |
| heart | heart-expanded-v2 | 2 | (1,18) | HeartConfig |
| readmission | readmission-minimal-v1 | 1 | (1,13) | ReadmissionConfig |
| readmission | readmission-expanded-v2 | 2 | (1,25) | ReadmissionConfig |

Resolve Policy.reference and carrier against the frozen expectations. Check [state.identity](../../machine_learning/models/state.py), ordered feature digest and exact class order [0,1]. Require binary logistic revision 1, finite float64 coefficients and intercept (1,). No implicit reshaping, casting, padding or feature alignment. Historical carrier epochs are separate from the current one-epoch unweighted execution policy.

## Admission gates

Abort the entire candidate with an explicit reason on any failed gate. Do not silently filter, correct or substitute input.

1. Reject empty collections, unexpected sites, duplicate sites or execution IDs, unapproved attempts, stale replays, failed, cancelled, partial or unconfirmed operations. Require the [participation rule](architecture.md) after validation.
2. Match session, scenario, round, task, feature, preprocessing, policy, carrier and parent version and fingerprint exactly. Compare to the trusted parent even if all submissions agree. Identical bytes can occur across different versions.
3. Accept only full states. Reject deltas, mixed representations, unsupported revisions, invalid types, shapes, class order, NaN or infinity. Check State.check against the expected spec. Recompute the update fingerprint independently of the parent fingerprint. Reject invalid digests, malformed or noncanonical encodings and payloads beyond the existing 16 KiB limit.
4. Require exact positive built-in integer counts. Reject Boolean, zero, negative, fractional, oversized or mismatched counts. Reconcile against independent training-only M07 Summary.observations for the approved site and scenario, or equivalent trusted fixture. Group counts, prevalence, visits and dataset-wide totals cannot substitute. Require consistent epochs and visits. Verify distinct eligible site cohorts upstream without sending membership lists to M09.

## Numerical rule

For accepted sites i, let n_i be the eligible example count and w_i the complete local state. Use the accepted set only.

- N = sum(n_i), a strictly positive integer.
- a_i = n_i / N, strictly positive normalized weights summing to one in exact arithmetic.
- w_global = sum(n_i * w_i) / sum(n_i).
- For every ordered coordinate j, W_global[0,j] = sum(a_i * W_i[0,j]).
- For the bias, b_global[0] = sum(a_i * b_i[0]).

This is example weighting. Multiple local epochs do not multiply a site's influence. Readmission examples are encounters, potentially correlated within patients. A larger cohort may dominate and sample weighting does not equalize hospital influence. One epoch of local SGD followed by averaging need not reproduce centralized optimization.

Never average identity fields, carrier settings, seeds, counters, hashes, versions or optimizer history. A delta protocol would average changes relative to one parent and add that parent once. Applying that step to full states would double-count the parent. Deltas are excluded.

## Proposed deterministic numerical policy

- Freeze order sim-a, sim-b, sim-c restricted to accepted sites. Use sequential binary64 operations with a fixed summation method and no parallel reduction. Preserve input bytes and the parent.
- Sum counts as arbitrary-precision integers, checking the trusted cohort bound and a provisional total ceiling of 2^53 - 1 before conversion. Reject overflow or excess rather than truncating. Divide before multiplication. Check finite positive weights and absolute weight-sum error at most 1e-15. Keep small sites even when influence is tiny.
- Per coordinate, use the largest absolute input magnitude S as a scale. For S = 0 return canonical zero. For identical inputs preserve the common value. Otherwise divide each value by S, multiply by its normalized weight and sum in fixed order with compensated float64 summation. Rescale once. Reject any non-finite intermediate or output, including overflow on rescaling. Never clip or silently omit a contribution.
- Check each coordinate against its contributor range with a slack of 1e-14 times S in scaled units (equivalently 1e-14 on the normalized axis). For independent reference tests use absolute error at most 1e-14 × S + 1e-12 × |reference|, assessed after scaling to avoid overflow. Require exact zero for S = 0. These provisional engineering tolerances account for cancellation. They do not relax identity or integrity checks. Extreme dynamic ranges may lose tiny terms. Reject cases outside tolerance in verification.

## Output boundary

On success return a candidate full State using the trusted spec and unchanged carrier, parent reference, session and round, ordered accepted IDs, checked N, aligned weights, versioned aggregation policy identity, success outcome and numerical verification status. Keep counts, weights, contributors and state restricted. Public reporting should contain only approved coarse status and policy information.

Use [serialization.dumps, loads and fingerprint](../../machine_learning/models/serialization.py) for canonical revision 1 state bytes. Require expected-spec decoding, identical re-encoding and matching digest. Keep lineage and policy separately bound to the candidate. An identical model digest can occur in distinct rounds. On failure expose no candidate. Only M10 may advance the authoritative version.
