# M09 | Candidate integrity verification

## Public boundary

[verify_candidate(candidate, trusted, original, *, snapshot=None)](../../federated_learning/candidate_verification.py) returns True on complete agreement. A VerificationError with a fixed diagnostic rejects invalid evidence. No partial result, submitted bytes, identifiers or parameter values are returned on failure.

Supply an independently established admission.Context with an Expected operation and eligible count per site, and retain the original Contribution envelopes. The optional admission.Admission must describe this exact batch. A candidate, its verified flag or its model hash alone is insufficient.

1. Require the actual Candidate and Policy types, a bounded immutable payload and the exact Boolean success flag. Reconstruct the policy to enforce field types.
2. For a snapshot, call revalidate against the original evidence and compare the fresh admission recursively with strict types. This rejects equal-looking substitutions such as a float denominator in place of an integer.
3. Reconstruct once via [aggregate](../../federated_learning/aggregation.py). It always performs fresh admission, including a second snapshot check when supplied. This preserves quorum, parent association, count reconciliation, order and whole-batch rejection. No independent weighting path exists in the verifier.
4. Decode Candidate.state(), check against the reconstructed policy's carrier specification and configuration, re-encode the canonical bytes and recompute the model fingerprint.
5. Compare every field recursively to the reconstructed candidate with matching types and tuple order. Require exact agreement, including weights and bytes. Numerical tolerances belong to mathematical tests, never envelope comparison.

## What is bound

Policy includes task, ordered feature identity and revision, execution settings and seed. Other fields cover session, scenario, round, parent version and digest, ordered sites, total, normalized weights, aggregation policy, payload, state digest and verification status. The model SHA-256 covers canonical revision 1 model bytes only. The metadata comparison detects changes outside that digest. Even a correctly rehashed replacement model must reproduce the authorized output.

The existing envelope does not carry a signed submission manifest or each local digest. Different input batches can produce the same candidate. Verification establishes consistency with supplied evidence at the time of checking. It cannot prove unique historical origin or rule out alteration followed by restoration. Keep the original evidence and expectations trusted and stable. Repeated verification is allowed locally. Recheck at consumption if that trust boundary changes.

## Independent numerical evidence

The [synthetic runner](../../tests/m09_matrix.py) is separate from ordinary test discovery. It builds deterministic signed quarter-step arrays with zeros and site-specific intercepts. Each reference uses Fraction on the original arrays and integer counts, followed by binary64 rounding. It checks denominator, aligned weights, every coefficient and bias, dtype, dimensions, finiteness, bounds and canonical encoding. Both orders must give equal candidates and successful verification. The [Task 03 policy](numerical-aggregation.md) and subnormal tests remain unchanged.

The runner requires explicit invocation and exclusive creation of its output. The approved matrix is spent. Do not repeat it. The file guard is local and cannot enforce a distributed budget.

## Limits

This assumes trusted local execution and an intact numerical implementation. Recomputing the same algorithm is a consistency check. Separate rational tests supply independent mathematical evidence for synthetic cases only. Model hashes are not signatures. Backend authentication, trusted count evidence and durable replay prevention remain open. No guarantees of honest training, poisoning resistance, secure aggregation, differential privacy or Byzantine fault tolerance follow. M10 retains authoritative registry and version decisions.
