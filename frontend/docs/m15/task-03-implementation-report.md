# M15 Task 03 — Measurement validation and comparison compatibility

Monish · Reviewer Nishanth · feature/m15-research-visualization

Clean synchronized baseline 58a094ab254424548ae0dcea65301cb7fe4fe40e. Internal display conventions only. The [analytics entry point](../../src/features/analytics/measures.js) re-exports pure functions from [measurements](../../src/utils/measurements.js) and [comparison](../../src/utils/comparison.js). Existing M14 display records do not carry enough metadata to run the new checks. The production UI remains disconnected. No renderer, transport, chart or research result was added.

## Measurement rules

Use validateMeasurement on plain observations. normalizeUnit checks magnitude and scale only. validateBounds checks supplied intervals. validateMatrix validates raw count grids. Decisions include status, code and explanation. Keep finite zero. Map missing or invalid readings to unavailable, explicit undefined to the existing undefined presentation and validated values to their canonical units. Never pass rejected values through as numbers.

| Metric | Required convention | Normalized output |
| --- | --- | --- |
| Accuracy | correct/total | fraction |
| Precision, Recall, F1-score | class-counts | fraction |
| ROC-AUC | roc-integral | fraction |
| PR-AUC | average-precision or trapezoidal, never interchanged | fraction |
| Duration, Latency | nonnegative s or ms | ms |
| Data size, Communication overhead, Memory consumption | nonnegative safe integers | bytes |
| Blockchain storage growth | signed safe integer delta | bytes |
| CPU utilization | % with capacity or summed-cores basis | % |

Scores accept fraction or 0–1 in the unit interval, or % in the range 0–100. Class metrics require binary with positiveClass or macro, micro or weighted with classSet. A zero denominator or absent required classes with no reading yields undefined. A conflicting numeric value is invalid. The explicit undefined flag requires no value or bounds. A bare absent reading is missing. No string conversion, clamping or class inference. Summed-core CPU may exceed 100%. Capacity-normalized CPU cannot. No hardware assumptions.

Supply lower and upper bounds in one compatible unit with a method. Optional level is a fraction strictly between zero and one. Encode the complete interval procedure in the method reference. Both bounds must meet the metric domain and be ordered. There is no universal point-containment rule for arbitrary intervals. No interval, confidence level or significance is estimated. A confusion grid requires at least two distinct ordered labels shared by both axes, actual and predicted in explicit order, square dimensions, safe nonnegative integer cells and a matching optional sampleCount. No counts are derived from scores.

## Comparison design

validateProvenance checks required identity and design metadata. compareExperiments then validates every observation before comparing. Supply at least two arms and explicitly name one variable and one seedMode. Every arm needs task, experiment, model version, lineage, dataset, population (evaluation split or cohort reference), protocol, configuration, trainingData, method, partition and measurement with calculation. References must identify authorized, documented definitions. Protocol includes preprocessing and threshold rules. Configuration identifies controls held fixed. The model field identifies the resulting version, which can differ between arms. Distinct lineages are withheld.

- method compares Local-only, Centralized and Federated approaches. Centralized and federated arms require the same underlying training population. A smaller local training set needs subsetOf naming the reference population. Non-federated methods may explicitly declare Not applicable for partition. Applicable partition recipes must agree.
- partition compares IID and Non-IID under different documented recipes with matched training data and controls.
- round requires distinct nonnegative integer rounds within one federated experiment. Other contrasts require consistent round context.
- model requires distinct version references within the same lineage. All contrasts require distinct levels, common task, dataset, evaluation population, protocol, controls and compatible measurement definitions, including interval methods and levels.
- individual and matched accept one nonnegative integer seed per arm. Unpaired individual observations provide insufficient evidence for direct comparison. A matched design with different seeds conflicts. aggregate requires distinct seeds per arm, at least two, identical sets regardless of order and a common summary rule. Never pool repetitions or declare a winner.

## Decisions and examples

The functions return the first blocking reason. A field can identify missing metadata or the underlying measurement failure.

- Measurement statuses are valid, invalid, missing and undefined. Codes are valid, missing, undefined, shape, number, metric, unit, range, definition, bounds, matrix and total.
- Complete provenance returns valid with complete. Comparison success returns compatible with aligned. Withheld decisions return incompatible for conflicts or insufficient-evidence for missing or unusable support. Codes include design, arms, provenance, seeds, measurement, task, dataset, population, protocol, configuration, trainingData, definition, unmatched, method, partition, round, model and contrast.
- In the [synthetic stationery tests](../../tests/measurements.test.js), 25% becomes 0.25 fraction. Two versions of the same sorter on the same shelf with matched seed zero return compatible. A different shelf returns incompatible with population. An absent seed returns insufficient-evidence with seeds. Different PR integration rules return incompatible with definition. These are nonclinical test inputs.

## Verification and limits

Node tests passed 112 of 112 (91 previous and 21 new), no failures, skips, cancellations or pending tests, 2007.5545 ms. Vite 8.4.6 built 88 modules in 438 ms. Output remained 496,718 bytes, JS 329.17 kB (102.13 gzip) and CSS 41.96 kB (9.27 gzip). Source grew 13,115 bytes and tests 10,794 bytes. Shared npm cache stayed at 926,692,515 bytes. Final publication receipt records Git and project totals.

No patient data, secrets, persistence, URL parameters, exports, dependencies, backend edits or external runtime services. Inputs must already be authorized and redacted. These checks cannot authenticate evidence, establish cryptographic integrity or prove scientific validity. M11, M12, G03 and G07 remain pending. See the [evidence plan](data-requirements.md).

Chrome production preview passed 140 workflow assertions across the administrator and all three hospital workspaces. No captured console errors, warnings or external HTTP requests.
