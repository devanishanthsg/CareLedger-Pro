# M11 | Proposed validation protocol

Freeze definitions before access. Use one common M02 validation fold per study for
all sites, arms, scenarios and seeds. The evaluation unit is a response, Cleveland
record or eligible encounter as defined in [the protocol](research-protocol.md).
Score class 1 probability for reported diabetes, recorded heart disease or recorded
early readmission respectively. Use positive when probability is at least 0.5,
including ties. This is a research convention. No tuning, calibration, early
stopping or clinical recommendation follows from the comparison.

## Endpoints

- Primary PR-AUC convention is non-interpolated average precision, summing precision
  times recall increments at distinct score thresholds with ties together. Record
  prevalence as reference. Do not substitute trapezoidal PR area.
- Report ROC-AUC with half credit for ties. For single-class samples mark both
  ranking measures undefined under this protocol.
- Publish approved confusion counts in TN, FP, FN, TP order. Accuracy is correct
  decisions over all records. Precision is TP/(TP+FP), recall TP/(TP+FN), F1
  2TP/(2TP+FP+FN), specificity TN/(TN+FP) and balanced accuracy the mean of recall
  and specificity. Use fractions from 0 to 1, count units for confusion entries.
  A zero denominator yields unavailable with a reason. Never substitute zero for
  undefined precision. Reject incomplete or nonfinite scores. Report defined counts.
- Report AP and mean squared probability error (Brier score) for federated rounds
  1–3 and successive changes. Compare round three with the final local and pooled
  scores. Three points describe a trajectory and cannot prove convergence.
- Report all three site scores, their arithmetic mean and paired contrasts. Keep
  per-study and per-scenario results separate. Report timing in seconds, payloads
  in bytes, CPU seconds and peak memory in MiB per the [budget](experiment-budget-and-feasibility.md).

Readmission validation has 1,436 positives among 12,957 encounters historically.
Show missed positives, precision and recall next to accuracy. Cleveland has just
43 validation records, so a single changed classification moves accuracy by about
2.33 percentage points. Report counts and avoid strong generalization claims.

## Uncertainty and access

Show each seed, mean, sample SD and range when defined. One seed has no sample SD.
Seeds share observations. For approved uncertainty analysis propose 1,000 paired
cluster bootstrap resamples with a separate locked analysis seed, preserving whole
patients for readmission and predictor-pattern groups otherwise. Apply the same
group multiplicities across arms and seeds, averaging paired seed contrasts within
each draw. Report percentile 2.5 and 97.5 bounds and invalid draw counts. Suppress
intervals if fewer than 950 valid draws. Require authorized ephemeral grouping and
in-memory scores, otherwise report descriptive results only. No extra inference.
Intervals are conditional on the split and fitted models. No independent cohort or
patient identity can be inferred from predictor patterns.

[M04](../m04/module-completion-report.md) used diabetes validation for comparison
and [reproduction](../m04/task-05-implementation-report.md). [M05](../m05/module-completion-report.md)
and [M06](../m06/task-04-implementation-report.md) report prior fixed validation
and reserved populations unevaluated at those checkpoints. Diabetes documentation
records the reserve and no new reserved evaluation at closure. Assignment integrity
checks differ from scoring. Require a fresh historical access audit before any
untouched-test claim. Prior validation use limits independent inference.

M11 permits only future approved validation development. M12 requires a separately
authorized locked final assessment. Keep reserved records out of feature, model,
hyperparameter, stopping and threshold decisions. Disclose prior use and revise
the final design if independence cannot be established.
