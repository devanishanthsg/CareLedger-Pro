# M11 Task 04 Stage D • Fixed-split validation analysis

## Evidence

The pilot and C1–C5 matched six approved plans, consumed decisions and complete journals. All 59 historical and 64 current bindings verified. The historical heart seed 42 policy differs in identity from v11. Stage B established matching synthetic initial states, derived seeds and paired updates. We retained the original pilot without rerunning it.

For seeds 42, 123 and 2026 we matched frozen assignments, profiles, common optimizer configuration within each study, threshold 0.5 and three passes (three one-epoch rounds for federation). Each seed uses one shared pooled reference and both approximately IID (I) and quantity-skewed (Q) simulations. Diabetes expanded v2 has width 20, heart minimal v1 width 6 and readmission minimal v1 width 13.

Rebuilding schedules from contributor counts and comparing their digests, charge balances and completion markers gave 540/540 top-level reservations and 216/216 nested charges complete. Pilot attempts follow from its sequential terminal journal. No failed or uncertain operation was evident. The 351 fits split into 162 independent, 27 pooled and 162 federated local fits with 10,930,185 training visits. There were 54 primary aggregations and 162 verification reconstructions, 18 initializations and 54 successors. Validation used 54 independent, 9 pooled and 54 federated evaluations for 1,894,581 visits. Reserved evaluations were zero.

All 117 summaries matched their scheduled role, version and validation totals (35,579 diabetes, 43 heart and 12,957 readmission). Class totals, predicted counts, accuracy, precision, recall, specificity, F1 and balanced accuracy were checked algebraically. Non-interpolated average precision (AP), ROC-AUC, Brier and separate trapezoidal PR area passed definition, provenance and range checks only. Confusion counts cannot recover score rankings or probabilities. No predictions were made.

Canonical round trips, configurations, immutable version identities and parent links verified for 63 standalone finals and 18 four-state histories. These give 135 logical references, 135 physical payload files and 126 distinct byte contents because initial states repeat across scenarios. Final inventory comprises 54 local, 9 pooled and 18 global states. Standalone integrity rests on current serialization and provenance without independent historical file digests. Score association relies on scheduled roles and journals without individual signed attestations.

## Final scores and paired contrasts

Mean (sample SD), three optimization seeds. Local is the unweighted mean of three independent scores per seed without ensembling. F is round three. Differences precede averaging and rounding. The restricted tables retain full-precision inputs, counts defined, extrema, means, sample SDs, paired site gaps and trajectory flags. Undefined precision from no positive calls stays missing, including incomplete local triples. Zero remains a score. SD requires two defined observations.

| Study | Metric | Pool | Local I | F I | Local Q | F Q |
|---|---|---|---|---|---|---|
| Diabetes | AP | .31919 (.00409) | .30010 (.00168) | .30222 (.00110) | .29443 (.00248) | .30398 (.00219) |
| Heart | AP | .66466 (.02371) | .67584 (.01134) | .65544 (.01383) | .66939 (.02183) | .67867 (.03722) |
| Readmission | AP | .18924 (.00010) | .18638 (.00024) | .18665 (.00023) | .18331 (.00011) | .18747 (.00004) |
| Diabetes | ROC-AUC | .75370 (.00245) | .73626 (.00131) | .73800 (.00108) | .73193 (.00128) | .73942 (.00110) |
| Heart | ROC-AUC | .74565 (.01895) | .73937 (.00874) | .74348 (.01739) | .74444 (.00633) | .75072 (.01542) |
| Readmission | ROC-AUC | .61968 (.00034) | .60885 (.00015) | .60984 (.00017) | .60653 (.00055) | .61290 (.00002) |

| Study | Metric | I F−pool | I F−local | Q F−pool | Q F−local | Q F−I F |
|---|---|---|---|---|---|---|
| Diabetes | AP | −.01697 (.00434) | +.00211 (.00059) | −.01521 (.00575) | +.00955 (.00036) | +.00177 (.00143) |
| Heart | AP | −.00922 (.01221) | −.02041 (.00764) | +.01401 (.05030) | +.00928 (.02564) | +.02323 (.03888) |
| Readmission | AP | −.00259 (.00022) | +.00027 (.00001) | −.00177 (.00013) | +.00416 (.00009) | +.00082 (.00023) |
| Diabetes | ROC-AUC | −.01569 (.00248) | +.00174 (.00023) | −.01427 (.00346) | +.00749 (.00019) | +.00142 (.00129) |
| Heart | ROC-AUC | −.00217 (.01150) | +.00411 (.00874) | +.00507 (.03168) | +.00628 (.01107) | +.00725 (.03271) |
| Readmission | ROC-AUC | −.00984 (.00039) | +.00100 (.00017) | −.00679 (.00032) | +.00637 (.00057) | +.00305 (.00017) |

## Short AP trajectories and frozen expectations

| Study | Round 1 | Round 2 | Δ2−1 | Δ3−2 | Δ3−1 |
|---|---|---|---|---|---|
| Diabetes I | .26164 (.00126) | .28596 (.00061) | +.02431 (.00176) | +.01626 (.00093) | +.04057 (.00233) |
| Diabetes Q | .26414 (.00090) | .29131 (.00263) | +.02717 (.00216) | +.01267 (.00471) | +.03984 (.00303) |
| Heart I | .68149 (.03182) | .67460 (.04162) | −.00689 (.06334) | −.01916 (.05530) | −.02606 (.03036) |
| Heart Q | .67064 (.01611) | .68337 (.02655) | +.01273 (.02904) | −.00470 (.05078) | +.00803 (.05327) |
| Readmission I | .13047 (.00174) | .18180 (.00008) | +.05133 (.00181) | +.00485 (.00018) | +.05618 (.00188) |
| Readmission Q | .14490 (.00100) | .18377 (.00033) | +.03886 (.00098) | +.00371 (.00036) | +.04257 (.00103) |

Applying the [original exploratory checks](research-protocol.md) to signed means before taking magnitudes gave these outcomes.

- F exceeded local AP in five comparisons. Heart I fell below local despite higher ROC-AUC.
- All six absolute mean gaps from pooling met the 0.02 ceiling. Pooling led except on heart Q. This establishes neither equivalence nor significance.
- Only heart exceeded 0.01 absolute change in the pooled gap between scenarios. Its large variability and small validation population limit interpretation.
- Final mean AP exceeded initial AP except on heart I. Both heart scenarios showed individual reversals. Heart Q lost part of its mean gain in round three. Diabetes and readmission improved throughout with smaller second gains. Three rounds cannot establish convergence.
- Only heart Q failed the 0.02 range ceiling for paired F−local AP across seeds.
- The CPU premium over pooling remains indeterminate. End-to-end CPU by arm was unavailable.

## Costs and communication

The six supervisor measurements sum to 2,319.161 s elapsed and 2,276.375 CPU s. Independently summing the rounded batch reports yields 2,319.160 s elapsed, consistent within rounding. The private phase records alone cannot reproduce supervisor overhead.

| Run | Job wall s | Preparation s | Seed wall / CPU s in execution order | Sampled peak bytes | Tracked peak bytes |
|---|---|---|---|---|---|
| Pilot | 286.608 | included | 276.430 / 260.000 | 241819648 | incomplete |
| C1 | 367.495 | 254.155 | 23.317 / 17.781 and 24.527 / 18.719 | 246927360 | 61208 |
| C2 | 347.733 | 279.071 | 26.006 / 20.344 | 262660096 | 34989 |
| C3 | 430.757 | 350.913 | 36.161 / 29.922 | 276115456 | 37223 |
| C4 | 424.565 | 301.235 | 29.473 / 24.109 and 26.159 / 20.531 | 266186752 | 66481 |
| C5 | 462.002 | 326.531 | 34.552 / 28.578 and 34.510 / 28.562 | 272351232 | 70898 |

Pilot authentication took 255.628 s, transformation 0.335 s and allocation 0.032 s. Its 31,878-byte checkpoint sample preceded results. Expanded shared preparation includes authentication once per batch and dominated elapsed time. Separate authentication costs cannot be inferred. Recorded wall phases total 111.098 s fitting, 17.655 s validation, 19.988 s initialization and 99.714 s publication including aggregation and registry work. No finer aggregation split is supported. Pre-analysis restricted M11 storage was 309,423 logical bytes. The two table-generation runs used 15.997 and 17.212 s wall, 12.813 and 12.828 CPU s and at most 157,929,472 process peak bytes. Tables added 164,175 bytes.

Canonical lengths matched 18 uploads and 18 downloads per disease-seed. Entries below combine directions. Each cell divides equally across six scenario-round pairs and equally again by direction.

| Study | 42 | 123 | 2026 | Total bytes |
|---|---|---|---|---|
| Heart | 18864 | 18900 | 18936 | 56700 |
| Readmission | 24120 | 24156 | 24192 | 72468 |
| Diabetes | 28728 | 28764 | 28800 | 86292 |

Uploads and downloads each total 107,730 bytes, or 215,460 combined. This excludes envelopes, encryption and network latency. No transmission savings were measured.

## Interpretation and disclosure

Seeds vary optimization on the same partitions. Study endpoints and prevalence differ, so cross-disease AP rankings would mislead. Repeated encounters can be dependent. Predictor-pattern grouping cannot establish patient isolation. Simulated quantity imbalance establishes neither label nor covariate shift. The coordinator receives updates without raw records, but updates can leak information. This ML study verifies no blockchain integration, novelty, clinical validity or independent test performance.

Disclosure review passed for study-level AP and ROC-AUC means, sample deviations, paired summaries, engineering counts, costs and limitations. Site details, individual metrics, other metric tables, counts by outcome, private identifiers, authorization evidence and model material remain restricted.
