# Task 04 • Aggregate scientific analysis

## Reproduction boundary

Use the approved [protocol](evaluation-protocol.md), [matrix](evaluation-matrix.md) and [original expectations](../m11/research-protocol.md). The analysis is a standard-library subpackage so the frozen evaluator's direct Python file set remains identical. Do not launch the evaluator. A trusted reviewer with restricted aggregate access can reproduce each study as follows.

1. Verify the M11 historical pilot and expanded plan bindings, approval, consumption, completed ledger and corresponding result plan. Use the parent plan identity for the pilot and the canonical digest of the parent identity and policy fingerprint pair for expanded sessions. Match each inventory model to its session.
2. Verify each M12 plan against the approved canonical bytes. Check each decision and journal, including consumption, source events, alternating reservations and completions, terminal counts and ordinal provenance. Extract only completed result objects.
3. Call model_evaluation.analysis.analyze with the verified study plan, a mapping keyed by (study, seed) with plan (parent identity) and scores (M11 validation mapping), the 27 M12 result objects and that study's M02 partitions metadata. Use final pass or successor three only. The 36 earlier global checkpoints belong solely to validation trajectories.
4. Key each of the three returned objects by study and serialize with analysis.encode inside protected storage. They contain population-specific summaries, paired contrasts and availability. Seed order is 42, 123, 2026. Local means require all three sites. No confusion matrices were added across models and no predictions were pooled.

## Analysis rules

C denotes pooling. LI and FI are local and global approximately IID arms. LQ and FQ are their quantity-skew counterparts. Contrasts A through E are FI−LI, FQ−LQ, FI−C, FQ−C and FQ−FI. The last comparison cancels the common pooled reference. Reserved minus validation uses matched model identities. Compute signed differences before summary. Each defined-only summary includes its denominator, values, extrema, mean and sample deviation when at least two values exist. Missing operands propagate. Lower Brier is favorable. Individual site contrasts stay restricted.

Apply the original positive AP gap, absolute mean pooled gap at most 0.02, absolute scenario change over 0.01 and paired local gap range at most 0.02 as descriptive checks only. Validation round change remains in M11. Reserved finals cannot establish round trajectories. Neither study resolves the end-to-end CPU premium by arm. No equivalence, non-inferiority or confirmatory inference follows.

At the fixed 0.5 cutoff a model can rank observations well while placing every probability below the cutoff. Precision then has no denominator. Preserve the reason and distinguish this from zero. Confusion counts validate classification scores but cannot reproduce AP, ROC-AUC, trapezoidal PR area or Brier. Their verification covers retained provenance, availability and ranges.

## Evidence review

All 81 final validation and reserved pairs reconciled. All 117 historical validation records were accounted for separately. The 15 synthetic tests passed. Independent arithmetic checked paired contrasts and sample deviations. Reordering input preserved serialized output. Four restricted deliverables passed byte readback and occupied 210,986 bytes. The analysis job took 37.991 s elapsed and 42.234 process-tree CPU s with 239,722,496 sampled peak bytes. No dataset, trained parameter file, execution grant or genuine computation was needed beyond reading existing aggregate evidence and authorization metadata.

## Limits

The three optimization seeds reuse a population. Their spread is not a confidence interval. Heart has 44 reserved rows. Earlier audits occurred and undocumented external exposure cannot be excluded. Predictor patterns cannot verify patient identity. Readmission encounters may be dependent. Simulated approximately IID allocation is imperfect and quantity imbalance cannot stand in for arbitrary label or covariate shift. Standalone digests establish current integrity without independent original file digests. Model updates can leak information despite federation. Blockchain cannot guarantee model accuracy. There is no independent clinical validation, causal evidence or deployment selection. Quantitative results remain restricted pending specific disclosure review.
