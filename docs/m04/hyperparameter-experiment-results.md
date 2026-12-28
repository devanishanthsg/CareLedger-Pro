# Diabetes validation grid · M04 Task 04

The six A rows retain the numerical results of [Task 03](baseline-experiment-results.json). B through D are new. Every row uses 177,891 training and 35,579 validation observations. Positive decisions include 0.5. All statistics use full precision before display rounding. A dash denotes an undefined metric with its reason in the [JSON](hyperparameter-experiment-results.json).

## Unweighted average precision

| Feature and grid | Rate | Alpha | Mean AP | Sample SD | Min | Max |
| --- | --- | --- | --- | --- | --- | --- |
| minimal A | 0.001 | 0.0001 | 0.302371 | 0.000403 | 0.301910 | 0.302655 |
| minimal B | 0.001 | 0.001 | 0.302510 | 0.000367 | 0.302127 | 0.302857 |
| minimal C | 0.01 | 0.0001 | 0.312845 | 0.000338 | 0.312631 | 0.313235 |
| minimal D | 0.01 | 0.001 | 0.311715 | 0.000563 | 0.311078 | 0.312145 |
| expanded A | 0.001 | 0.0001 | 0.303234 | 0.001296 | 0.301765 | 0.304219 |
| expanded B | 0.001 | 0.001 | 0.302640 | 0.001402 | 0.301037 | 0.303644 |
| expanded C | 0.01 | 0.0001 | 0.322386 | 0.000127 | 0.322303 | 0.322532 |
| expanded D | 0.01 | 0.001 | 0.320567 | 0.000256 | 0.320400 | 0.320862 |

C led both feature spaces. The provisional engineering choice is **expanded C**. Exact ties prefer fewer coordinates, then smaller learning rate, then smaller alpha. Seed 42 was fixed in advance for possible artifact creation. Sample SD summarizes ordering sensitivity on one split. This comparison establishes neither statistical significance nor clinical superiority.

## Validation metrics

Average precision uses a step sum. Trapezoidal PR area uses linear interpolation. Read both separately from decisions at 0.5.

| Run | accuracy | precision | recall | specificity | f1 | brier | balanced_accuracy | roc_auc | average_precision | trapezoidal_pr_auc | TN | FP | FN | TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minimal A 42 | 0.857669 | 0.250000 | 0.001386 | 0.999312 | 0.002757 | 0.112265 | 0.500349 | 0.732367 | 0.302655 | 0.303458 | 30508 | 21 | 5043 | 7 |
| minimal A 123 | 0.857697 | 0.217391 | 0.000990 | 0.999410 | 0.001971 | 0.112340 | 0.500200 | 0.732226 | 0.301910 | 0.302713 | 30511 | 18 | 5045 | 5 |
| minimal A 2026 | 0.857669 | 0.250000 | 0.001386 | 0.999312 | 0.002757 | 0.112277 | 0.500349 | 0.732812 | 0.302548 | 0.303339 | 30508 | 21 | 5043 | 7 |
| minimal B 42 | 0.857669 | 0.150000 | 0.000594 | 0.999443 | 0.001183 | 0.112603 | 0.500019 | 0.732642 | 0.302857 | 0.303675 | 30512 | 17 | 5047 | 3 |
| minimal B 123 | 0.857725 | 0.125000 | 0.000396 | 0.999541 | 0.000790 | 0.112735 | 0.499969 | 0.732665 | 0.302127 | 0.302939 | 30515 | 14 | 5048 | 2 |
| minimal B 2026 | 0.857669 | 0.150000 | 0.000594 | 0.999443 | 0.001183 | 0.112618 | 0.500019 | 0.733138 | 0.302546 | 0.303358 | 30512 | 17 | 5047 | 3 |
| minimal C 42 | 0.855645 | 0.446782 | 0.071485 | 0.985358 | 0.123250 | 0.111069 | 0.528422 | 0.746766 | 0.312631 | 0.313315 | 30082 | 447 | 4689 | 361 |
| minimal C 123 | 0.856601 | 0.435323 | 0.034653 | 0.992564 | 0.064197 | 0.110428 | 0.513609 | 0.747382 | 0.312670 | 0.313294 | 30302 | 227 | 4875 | 175 |
| minimal C 2026 | 0.854858 | 0.439362 | 0.081782 | 0.982738 | 0.137896 | 0.111901 | 0.532260 | 0.747896 | 0.313235 | 0.313876 | 30002 | 527 | 4637 | 413 |
| minimal D 42 | 0.856545 | 0.436321 | 0.036634 | 0.992171 | 0.067592 | 0.110767 | 0.514403 | 0.744825 | 0.311078 | 0.311779 | 30290 | 239 | 4865 | 185 |
| minimal D 123 | 0.856601 | 0.347059 | 0.011683 | 0.996364 | 0.022605 | 0.110855 | 0.504024 | 0.746374 | 0.311922 | 0.312555 | 30418 | 111 | 4991 | 59 |
| minimal D 2026 | 0.856123 | 0.430584 | 0.042376 | 0.990730 | 0.077159 | 0.111391 | 0.516553 | 0.746729 | 0.312145 | 0.312800 | 30246 | 283 | 4836 | 214 |
| expanded A 42 | 0.858175 | 0.518519 | 0.011089 | 0.998297 | 0.021714 | 0.111049 | 0.504693 | 0.738746 | 0.304219 | 0.304077 | 30477 | 52 | 4994 | 56 |
| expanded A 123 | 0.858090 | 0.507042 | 0.007129 | 0.998854 | 0.014060 | 0.111081 | 0.502991 | 0.737644 | 0.301765 | 0.301591 | 30494 | 35 | 5014 | 36 |
| expanded A 2026 | 0.858090 | 0.505263 | 0.009505 | 0.998460 | 0.018659 | 0.111024 | 0.503983 | 0.738764 | 0.303717 | 0.303525 | 30482 | 47 | 5002 | 48 |
| expanded B 42 | 0.858090 | 0.507937 | 0.006337 | 0.998985 | 0.012517 | 0.111260 | 0.502661 | 0.738423 | 0.303644 | 0.303451 | 30498 | 31 | 5018 | 32 |
| expanded B 123 | 0.858006 | 0.477273 | 0.004158 | 0.999247 | 0.008245 | 0.111369 | 0.501703 | 0.737165 | 0.301037 | 0.300872 | 30506 | 23 | 5029 | 21 |
| expanded B 2026 | 0.858175 | 0.537037 | 0.005743 | 0.999181 | 0.011364 | 0.111266 | 0.502462 | 0.738543 | 0.303239 | 0.303048 | 30504 | 25 | 5021 | 29 |
| expanded C 42 | 0.855336 | 0.450861 | 0.088119 | 0.982246 | 0.147424 | 0.110344 | 0.535183 | 0.754719 | 0.322532 | 0.322401 | 29987 | 542 | 4605 | 445 |
| expanded C 123 | 0.857051 | 0.460000 | 0.040990 | 0.992040 | 0.075273 | 0.109390 | 0.516515 | 0.755569 | 0.322323 | 0.322194 | 30286 | 243 | 4843 | 207 |
| expanded C 2026 | 0.854577 | 0.446459 | 0.102376 | 0.979004 | 0.166559 | 0.110976 | 0.540690 | 0.756038 | 0.322303 | 0.322172 | 29888 | 641 | 4533 | 517 |
| expanded D 42 | 0.857163 | 0.471014 | 0.051485 | 0.990435 | 0.092824 | 0.109906 | 0.520960 | 0.752916 | 0.320862 | 0.320726 | 30237 | 292 | 4790 | 260 |
| expanded D 123 | 0.857613 | 0.464286 | 0.020594 | 0.996069 | 0.039439 | 0.109746 | 0.508332 | 0.753573 | 0.320400 | 0.320268 | 30409 | 120 | 4946 | 104 |
| expanded D 2026 | 0.856629 | 0.461883 | 0.061188 | 0.988208 | 0.108061 | 0.110499 | 0.524698 | 0.754142 | 0.320440 | 0.320307 | 30169 | 360 | 4741 | 309 |

## Timing and serialized state evidence

W marks the separate [sensitivity analysis](class-imbalance-sensitivity.md). Times are seconds, sizes are bytes. A timings are historical. Evaluation for new runs includes ten reliability bins. No state was written to disk.

| Run | Fit | Inference | Evaluation | Parameters | Serialized | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| minimal A 42 | 1.309334 | 0.005186 | 0.038975 | 120 | 683 | 844822697f1fd74e25a222371c8957bf5fae85589442f6d033a7a3ee30b64509 |
| minimal A 123 | 1.295944 | 0.004934 | 0.044230 | 120 | 684 | a74342bbc4162ba928f0fdad89b9ad822a8b62efd2211f95fe2475c03c0357d1 |
| minimal A 2026 | 1.258396 | 0.005283 | 0.039207 | 120 | 685 | 16b332fc7a60afefdaf1c65b80547ad2a4ea241f26f8cbd0ebd0fb4fcb99bcb3 |
| minimal B 42 | 1.272738 | 0.005788 | 0.046443 | 120 | 683 | e5a46733daa22da4be4f33d26dbfa5a45f974facd402703bd78a57352f4a8741 |
| minimal B 123 | 1.278611 | 0.005101 | 0.042361 | 120 | 684 | ccdac0ecc42f2d75a5d6abe84a5f067d5cc2fc8e5c951d0ca7d4f9165bbcba13 |
| minimal B 2026 | 1.265044 | 0.004632 | 0.042926 | 120 | 685 | bc0c487b51527b794986448bca0ad8eea930152a12c90e4cdcbe0216bca3dc82 |
| minimal C 42 | 1.293821 | 0.004917 | 0.045661 | 120 | 683 | cae57862853289bcbba46324524e5ae230c6ce60b34bbb533e84693a47d5b4cb |
| minimal C 123 | 1.356796 | 0.005920 | 0.047662 | 120 | 684 | 5b74adb4b409c731ed602031dddd61e2f03592a457040106559be40ab4ac5d7c |
| minimal C 2026 | 1.314710 | 0.005405 | 0.042987 | 120 | 685 | 42947c450a9d20c15a054d5559e41c564e13f7575093fcf310720b0492c558d5 |
| minimal D 42 | 1.348178 | 0.004762 | 0.043175 | 120 | 683 | 7fb7623d12bbc7f01dd7fa45bde553f34830d3286285764ec893b54855011e4e |
| minimal D 123 | 1.318832 | 0.006271 | 0.051402 | 120 | 684 | 4442081f4914b3b3ffa4d7abd604e3312ebf468ce3fbc91b3e0aedd2af3ac296 |
| minimal D 2026 | 1.354787 | 0.005207 | 0.043544 | 120 | 685 | f54e02757244113ddb50f20ea9b51262033540f7e343d17bf24d462f6f55c943 |
| expanded A 42 | 1.378229 | 0.006235 | 0.049275 | 168 | 798 | 4310472e100014cbf2b29970d149d7ec0ac50a169d865ed49cea0c8e44b9b92a |
| expanded A 123 | 1.397496 | 0.006678 | 0.042523 | 168 | 799 | d4f97656ce91be2373cc86bef3790bf557e9fdb39738ac1e7a42418242004d28 |
| expanded A 2026 | 1.398713 | 0.007042 | 0.043751 | 168 | 800 | a237d8a5b4232e463117a5151764cb30518e43259cc903d3556b3714c9c57190 |
| expanded B 42 | 1.396354 | 0.006321 | 0.056247 | 168 | 798 | 3b1760975bc126577e07f54ee23a7a2a2f0f098a64ef5316252fbb3e80fcf407 |
| expanded B 123 | 1.793629 | 0.007586 | 0.053137 | 168 | 799 | 851a2371ec9b3013528c1e1297bd46adb96baa05b3623ea3661ac265ab70228f |
| expanded B 2026 | 1.482357 | 0.008272 | 0.057433 | 168 | 800 | 31e56845f24920dcbaf87ba9c0c802c27e6edf261c152c7eb2eb319aeb39a556 |
| expanded C 42 | 1.320049 | 0.008060 | 0.055571 | 168 | 798 | 2831f38ca526eb603948a463f95a6e0e6c1328daba5cd3f0cd824d053d6f0abb |
| expanded C 123 | 1.260408 | 0.007412 | 0.052430 | 168 | 799 | 7ab307d906c438d824571c55a13a7bc9bb202f04e92367b57c0aeaa59778770e |
| expanded C 2026 | 1.312478 | 0.007510 | 0.044573 | 168 | 800 | 325643e1b7832a75852265d1b54892cb251e08d1d523a6be2430413960653c39 |
| expanded D 42 | 1.094524 | 0.005849 | 0.035625 | 168 | 798 | f9fab193c68bc8e156e8c1b1ae810ca062b70678442ae2d795c232349fa0bbcb |
| expanded D 123 | 1.193802 | 0.006962 | 0.041653 | 168 | 799 | 7e46d8cd06a8118884267fcbf75a318b61e8130fe7670a983107a23935bf23db |
| expanded D 2026 | 1.212709 | 0.005177 | 0.036601 | 168 | 800 | ff7ebc71f3ffb4bc99e5350aa7d0900515cef535d2a4a37bd79c52a4bca29f26 |
| minimal C W 42 | 1.382746 | 0.005423 | 0.047503 | 120 | 683 | eb49f0b421a63fbefc649804fb5a9ee46db548a6ee16d5eaa4ddc26bd19615f0 |
| minimal C W 123 | 1.356843 | 0.006114 | 0.048214 | 120 | 684 | 635b18d7acbfa60c1a93548f0e58f966d255952f95d682c11210a5e9c5eef50a |
| minimal C W 2026 | 1.365710 | 0.005586 | 0.045418 | 120 | 685 | 323d035279e757b6cc4f4f3fd6244c01a31e46015d4342dfa8c9a69a2e0fe5af |
| expanded C W 42 | 1.134142 | 0.005217 | 0.034968 | 168 | 798 | ae7fea4757bfb5a24f1256f533058409e71f74c04ff800a3fcc9631c183b10bd |
| expanded C W 123 | 1.119015 | 0.004952 | 0.033405 | 168 | 799 | 96fb63bc4e42a03f5dc4c0a0d09f2d7cf64f96e3c6916fdc8823f1de42c6069d |
| expanded C W 2026 | 1.024967 | 0.006785 | 0.033725 | 168 | 800 | 990177245e73143d659843d10a3cd74e5a2fc664bfc1a6865642e0f76b4de42e |

The aggregate JSON shares source, split, environment and code identifiers across runs. A uses the Task 03 code and timing provenance linked above. New runs include reliability triples [support, mean score, positive fraction] in ten equal-width bins from zero to one, left-inclusive with one included in the last bin. Empty bins have null means.
