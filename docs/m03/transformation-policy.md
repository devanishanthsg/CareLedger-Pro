# Transformation and leakage policy

Planning only. Apply the [matrix](feature-eligibility-matrix.md) through [M02 boundaries](../m02/preprocessing-boundaries.md).

1. Open VerifiedPartitions against immutable inputs. Obtain its Binding and check study, fields, assignment, counts and versions. Require exact source projection order. Select only approved names before any calculation. Fail on absent, duplicate, forbidden or late fields. Test with synthetic target aliases, IDs, reordered columns and late values. Timing needs signed evidence beyond schema checks.
2. Bind Operation name, version and complete configuration to that session. Even for fixed transforms, consume the entire training stream in fit, returning only fixed metadata. Never derive parameters from validation, testing or client-specific support. For any later learned variant freeze training parameters once. Require inner training boundaries before cross-validation.
3. Apply only via transform with the same issued FittedState. Fully consume streams before accepting results. Reject stale assignment, altered config, foreign session, wrong operation and incomplete counts. Test that changing synthetic held-out values leaves fitted parameters unchanged. Validation supports development, testing stays sealed for final assessment.
4. Parse validated numbers in source units. L uses natural log of one plus the nonnegative numerical value, preserving zero and compressing scale without clipping. Compute in binary64 then cast to finite binary32. O emits exact binary32 zeros and one active level in specified order, including levels absent locally. Test endpoints, zero counts, unsupported categories, finite results and equal outputs across clients.

## Missingness

No imputation or row deletion. Unexpected missing, malformed, unknown or out-of-domain primary inputs block the run. For withheld fields keep ? distinct from Unknown/Invalid, dictionary unknown, unavailable, unmapped and explicitly not applicable codes. Preserve each dictionary key even when descriptions overlap. Laboratory None means unmeasured, Norm is a measured category. No, zero and negative answers retain field-specific meanings. Never infer absence from missing. If promoted, nominal fields need approved ordered domains with distinct status channels and a new version. Unseen tokens fail closed unless an explicit unknown channel is approved.

For future diagnosis work retain ICD-9-CM source strings per slot including zeros, decimals and V/E prefixes. Do not truncate to the paper's three-digit description. Require discharge timing evidence and a reviewed edition crosswalk first. Candidate compact representation per slot is one indicator each for numeric family, V prefix, E prefix and missing, after dictionary validation. Reject unresolved tokens. This loses disease detail. Compare training-only cardinality and memory before considering greater resolution. With K combined slot levels, dense storage alone costs 90,702 × K × 4 bytes. Avoid unrestricted one-hot expansion.

## Collision audit before evaluation

After freezing selection and again after encoding, compare exact selected tuples then canonical output bytes across training–validation, training–testing and validation–testing. Normalize signed zero. Use transient local buckets and verify equality on hits. Report shared unique patterns and affected counts and proportions on both sides, with small-cell suppression. No labels, row keys, persisted signatures or client exports. Keep evaluation data behind an independent audit boundary.

Repeated vectors can arise from coarse categories or discarded distinctions. They do not establish identity. Flag any overlap for scientific review of materiality and independence, document consequences and pause comparative claims until adjudicated. Never tune selection, delete or move cases in response. Any justified redesign needs explicit approval, a separately versioned freeze and rerun of dependent checks.
