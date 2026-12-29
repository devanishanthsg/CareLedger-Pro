# M09 | Deterministic sample-weighted candidates

[aggregate(trusted, original, *, snapshot=None)](../../federated_learning/aggregation.py) accepts an independently supplied admission.Context and the original list or tuple of full-state Contribution envelopes. Without a snapshot it calls admit. With one it calls revalidate and consumes only the freshly admitted batch. An Admission object alone cannot authorize computation.

The [admission contract](contribution-admission.md) checks the Expected roster, operation, carrier, profile, parent, completion and counts. AdmissionError stops the entire batch. The default requires all expected sites. Explicit partial participation still requires the configured quorum of at least two. Missing sites contribute nothing. Accepted entries follow sim-a, sim-b, sim-c order. No deltas or singleton collaborative rounds are supported.

## Arithmetic

Sum eligible counts n_i as Python integers. Reconcile N with the admitted total and enforce 0 < N <= 2**53 - 1. Compute positive finite binary64 weights a_i = n_i / N. Require absolute error in math.fsum(weights) relative to unity at most 1e-15. Visits, epochs, timing and performance never determine weight.

For every coefficient j compute W[0,j] = sum(a_i × W_i[0,j]). Independently compute b[0] = sum(a_i × b_i[0]). The target for each coordinate is the correctly rounded sum(n_i × x_i) / N over exact input values.

- _coordinate preserves identical values and canonicalizes zero. Otherwise it divides each finite input by the largest absolute coordinate magnitude, applies normalized weights in fixed site order, uses math.fsum and rescales once.
- Cancellation can lose information even when the estimate looks plausible. _rounded_mean checks every nonconstant coordinate. Each binary64 input gives an integer numerator and power-of-two denominator via as_integer_ratio. Align denominators using the largest, multiply only integers by sample counts, add exactly and divide integers once. This bounded check has at most three terms per coordinate and at most 26 coordinates. Use the rounded quotient if the estimate differs, including overflow on rescaling. No clipping.
- Require a finite value inside the exact contributor range. Both signs of zero become positive zero, consistent with revision 1 serialization. Identical canonical inputs retain their fingerprint.

## Candidate boundary

Candidate is frozen. Its policy identifies the task and feature, and carrier(policy) resolves the trusted configuration. It retains session, scenario, round_number, parent_version, parent_sha256, ordered sites, total, weights, aggregation_policy and verified status. The common lineage comes from admission. No site-specific optimizer data is combined.

The payload contains the complete binary logistic State in canonical revision 1 bytes, bounded by 16 KiB. State.check and canonical decoding verify compatibility, finite float64 shapes and configuration. Candidate.state() returns a fresh decoded state. State.extract() returns independent arrays. The fingerprint covers only the canonical model bytes. It does not authenticate lineage or provide an authoritative successor version.

The numerical helper is private. Single-state identity testing grants no permission to bypass admission. A constructed Candidate is no proof of provenance. Future consumers must establish trust independently. Backend identity, trusted count evidence and durable replay controls remain open G03 responsibilities. Updates and counts can leak information. This method provides no differential privacy, secure aggregation or poisoning defense. M10 retains registry and version ownership.

## Verification policy

The [test oracle](../../tests/test_federated_aggregation.py) uses Fraction arithmetic directly on synthetic binary64 inputs and integer counts. General comparisons keep absolute error <= 1e-14 × S + 1e-12 × |reference| with S the coordinate maximum magnitude. Rational comparisons avoid tolerance overflow. Exact zero is checked separately. Every coordinate must also equal the correctly rounded float reference and satisfy the contributor bounds.

For a nonzero exact magnitude below the smallest normal, round the exact number of units of 2^-1074 to the nearest even integer. Require exact agreement with that representable value and error no greater than half a unit. This includes underflow to zero and carry to the smallest normal. Independent analytical tests check both signs, both tie directions, zero sign, adjacent boundary values and cancellation without using the production helper to generate answers.
