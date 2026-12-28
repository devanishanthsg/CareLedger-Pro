# Diabetes baseline validation · M04 Task 03

**Average precision (AP)** is the primary ranking measure. Each run used the same 177,891 training observations (152,645 negative and 25,246 positive) and 35,579 validation observations (30,529 negative and 5,050 positive). The outcome is self-reported status. Source 0 remains negative, 1 is excluded and 2 becomes positive.

Both dummy strategies classified every validation example as negative. Most frequent assigns zero positive probability. Prior assigns the training fraction 0.1419183657408188. This changes Brier loss despite identical decisions. Their AP equals validation prevalence because all scores tie. Trapezoidal PR area interpolates between curve points and must be read separately.

At 0.5 the minimal runs detected only 5–7 of 5,050 positives and the expanded runs detected 36–56. The ranking scores therefore coexist with very low recall. No threshold adjustment was made.

## Validation by run

Run suffixes denote DummyClassifier strategy or SGDClassifier seed. The threshold includes equality at 0.5. A dash means undefined precision because there are no positive decisions. F1 still equals zero for those runs because false negatives make its denominator positive.

| Run | accuracy | precision | recall | specificity | f1 | brier | balanced_accuracy | roc_auc | average_precision | trapezoidal_pr_auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| diabetes-minimal-v1-most_frequent | 0.858062 | — | 0.000000 | 1.000000 | 0.000000 | 0.141938 | 0.500000 | 0.500000 | 0.141938 | 0.570969 |
| diabetes-minimal-v1-prior | 0.858062 | — | 0.000000 | 1.000000 | 0.000000 | 0.121791 | 0.500000 | 0.500000 | 0.141938 | 0.570969 |
| diabetes-minimal-v1-42 | 0.857669 | 0.250000 | 0.001386 | 0.999312 | 0.002757 | 0.112265 | 0.500349 | 0.732367 | 0.302655 | 0.303458 |
| diabetes-minimal-v1-123 | 0.857697 | 0.217391 | 0.000990 | 0.999410 | 0.001971 | 0.112340 | 0.500200 | 0.732226 | 0.301910 | 0.302713 |
| diabetes-minimal-v1-2026 | 0.857669 | 0.250000 | 0.001386 | 0.999312 | 0.002757 | 0.112277 | 0.500349 | 0.732812 | 0.302548 | 0.303339 |
| diabetes-expanded-v2-most_frequent | 0.858062 | — | 0.000000 | 1.000000 | 0.000000 | 0.141938 | 0.500000 | 0.500000 | 0.141938 | 0.570969 |
| diabetes-expanded-v2-prior | 0.858062 | — | 0.000000 | 1.000000 | 0.000000 | 0.121791 | 0.500000 | 0.500000 | 0.141938 | 0.570969 |
| diabetes-expanded-v2-42 | 0.858175 | 0.518519 | 0.011089 | 0.998297 | 0.021714 | 0.111049 | 0.504693 | 0.738746 | 0.304219 | 0.304077 |
| diabetes-expanded-v2-123 | 0.858090 | 0.507042 | 0.007129 | 0.998854 | 0.014060 | 0.111081 | 0.502991 | 0.737644 | 0.301765 | 0.301591 |
| diabetes-expanded-v2-2026 | 0.858090 | 0.505263 | 0.009505 | 0.998460 | 0.018659 | 0.111024 | 0.503983 | 0.738764 | 0.303717 | 0.303525 |

## Confusion counts

Rows of each matrix are actual classes and columns are predicted classes, both ordered [0, 1].

| Run | TN | FP | FN | TP | Predicted 0 | Predicted 1 |
| --- | --- | --- | --- | --- | --- | --- |
| diabetes-minimal-v1-most_frequent | 30529 | 0 | 5050 | 0 | 35579 | 0 |
| diabetes-minimal-v1-prior | 30529 | 0 | 5050 | 0 | 35579 | 0 |
| diabetes-minimal-v1-42 | 30508 | 21 | 5043 | 7 | 35551 | 28 |
| diabetes-minimal-v1-123 | 30511 | 18 | 5045 | 5 | 35556 | 23 |
| diabetes-minimal-v1-2026 | 30508 | 21 | 5043 | 7 | 35551 | 28 |
| diabetes-expanded-v2-most_frequent | 30529 | 0 | 5050 | 0 | 35579 | 0 |
| diabetes-expanded-v2-prior | 30529 | 0 | 5050 | 0 | 35579 | 0 |
| diabetes-expanded-v2-42 | 30477 | 52 | 4994 | 56 | 35471 | 108 |
| diabetes-expanded-v2-123 | 30494 | 35 | 5014 | 36 | 35508 | 71 |
| diabetes-expanded-v2-2026 | 30482 | 47 | 5002 | 48 | 35484 | 95 |

## Variation across training seeds

Arithmetic means and sample standard deviations use three independent initializations with identical starting values and different shuffle orders. These describe seed sensitivity on one split. They provide no population confidence interval.

### diabetes-minimal-v1

| Metric | Mean | Sample SD | Min | Max |
| --- | --- | --- | --- | --- |
| accuracy | 0.857678 | 0.000016 | 0.857669 | 0.857697 |
| precision | 0.239130 | 0.018827 | 0.217391 | 0.250000 |
| recall | 0.001254 | 0.000229 | 0.000990 | 0.001386 |
| specificity | 0.999345 | 0.000057 | 0.999312 | 0.999410 |
| f1 | 0.002495 | 0.000454 | 0.001971 | 0.002757 |
| brier | 0.112294 | 0.000041 | 0.112265 | 0.112340 |
| balanced_accuracy | 0.500300 | 0.000086 | 0.500200 | 0.500349 |
| roc_auc | 0.732468 | 0.000306 | 0.732226 | 0.732812 |
| average_precision | 0.302371 | 0.000403 | 0.301910 | 0.302655 |
| trapezoidal_pr_auc | 0.303170 | 0.000400 | 0.302713 | 0.303458 |

### diabetes-expanded-v2

| Metric | Mean | Sample SD | Min | Max |
| --- | --- | --- | --- | --- |
| accuracy | 0.858119 | 0.000049 | 0.858090 | 0.858175 |
| precision | 0.510275 | 0.007195 | 0.505263 | 0.518519 |
| recall | 0.009241 | 0.001993 | 0.007129 | 0.011089 |
| specificity | 0.998537 | 0.000286 | 0.998297 | 0.998854 |
| f1 | 0.018144 | 0.003853 | 0.014060 | 0.021714 |
| brier | 0.111051 | 0.000029 | 0.111024 | 0.111081 |
| balanced_accuracy | 0.503889 | 0.000855 | 0.502991 | 0.504693 |
| roc_auc | 0.738385 | 0.000642 | 0.737644 | 0.738764 |
| average_precision | 0.303234 | 0.001296 | 0.301765 | 0.304219 |
| trapezoidal_pr_auc | 0.303064 | 0.001306 | 0.301591 | 0.304077 |

## Measured costs

Times in seconds. Evaluation includes probability checks. Parameter and serialized sizes are bytes. Only logistic states were serialized, entirely in memory.

| Run | Fit | Inference | Evaluation | Parameters | Serialized | State SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| diabetes-minimal-v1-most_frequent | 0.016379 | 0.000301 | 0.028974 | — | — | — |
| diabetes-minimal-v1-prior | 0.016352 | 0.001083 | 0.027535 | — | — | — |
| diabetes-minimal-v1-42 | 1.309334 | 0.005186 | 0.038975 | 120 | 683 | 844822697f1fd74e25a222371c8957bf5fae85589442f6d033a7a3ee30b64509 |
| diabetes-minimal-v1-123 | 1.295944 | 0.004934 | 0.044230 | 120 | 684 | a74342bbc4162ba928f0fdad89b9ad822a8b62efd2211f95fe2475c03c0357d1 |
| diabetes-minimal-v1-2026 | 1.258396 | 0.005283 | 0.039207 | 120 | 685 | 16b332fc7a60afefdaf1c65b80547ad2a4ea241f26f8cbd0ebd0fb4fcb99bcb3 |
| diabetes-expanded-v2-most_frequent | 0.016232 | 0.000314 | 0.028275 | — | — | — |
| diabetes-expanded-v2-prior | 0.013946 | 0.001044 | 0.026284 | — | — | — |
| diabetes-expanded-v2-42 | 1.378229 | 0.006235 | 0.049275 | 168 | 798 | 4310472e100014cbf2b29970d149d7ec0ac50a169d865ed49cea0c8e44b9b92a |
| diabetes-expanded-v2-123 | 1.397496 | 0.006678 | 0.042523 | 168 | 799 | d4f97656ce91be2373cc86bef3790bf557e9fdb39738ac1e7a42418242004d28 |
| diabetes-expanded-v2-2026 | 1.398713 | 0.007042 | 0.043751 | 168 | 800 | a237d8a5b4232e463117a5151764cb30518e43259cc903d3556b3714c9c57190 |

See the [full precision results](baseline-experiment-results.json) for configurations and the [implementation report](task-03-implementation-report.md) for provenance and limitations. No model was selected or evaluated on the reserved partition.
