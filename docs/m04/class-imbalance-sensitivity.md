# Class imbalance sensitivity · M04 Task 04

Only the best unweighted setting within each feature space was paired by seed. Training counts [152645, 25246] give pooled class weights [0.5826951423236922, 3.523152182523964] from N/(2 × class count). Weighted mass is 177891 against N = 177891 at relative tolerance 1e-12. Each epoch indexes weights with the same permutation as inputs and outcomes. No resampling or threshold adjustment.

| Run | accuracy | precision | recall | specificity | f1 | brier | balanced_accuracy | roc_auc | average_precision | trapezoidal_pr_auc | TN | FP | FN | TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minimal C W 42 | 0.576183 | 0.224402 | 0.808515 | 0.537751 | 0.351301 | 0.245926 | 0.673133 | 0.746777 | 0.312393 | 0.313001 | 16417 | 14112 | 967 | 4083 |
| minimal C W 123 | 0.655246 | 0.250104 | 0.715050 | 0.645354 | 0.370587 | 0.210901 | 0.680202 | 0.747597 | 0.312092 | 0.312627 | 19702 | 10827 | 1439 | 3611 |
| minimal C W 2026 | 0.649737 | 0.248814 | 0.726931 | 0.636968 | 0.370733 | 0.216067 | 0.681949 | 0.748123 | 0.313207 | 0.313832 | 19446 | 11083 | 1379 | 3671 |
| expanded C W 42 | 0.585570 | 0.229084 | 0.811683 | 0.548167 | 0.357320 | 0.246161 | 0.679925 | 0.752784 | 0.320079 | 0.319949 | 16735 | 13794 | 951 | 4099 |
| expanded C W 123 | 0.668512 | 0.257235 | 0.707525 | 0.662059 | 0.377297 | 0.204918 | 0.684792 | 0.755080 | 0.321567 | 0.321437 | 20212 | 10317 | 1477 | 3573 |
| expanded C W 2026 | 0.659631 | 0.255099 | 0.728119 | 0.648302 | 0.377826 | 0.210821 | 0.688210 | 0.755342 | 0.320614 | 0.320481 | 19792 | 10737 | 1373 | 3677 |

## Weighted minus matched primary

| Run | accuracy | precision | recall | specificity | f1 | brier | balanced_accuracy | roc_auc | average_precision | trapezoidal_pr_auc | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minimal C W 42 | -0.279463 | -0.222380 | 0.737030 | -0.447607 | 0.228051 | 0.134857 | 0.144711 | 0.000011 | -0.000238 | -0.000314 | 13665 | -3722 |
| minimal C W 123 | -0.201355 | -0.185219 | 0.680396 | -0.347211 | 0.306390 | 0.100473 | 0.166593 | 0.000215 | -0.000578 | -0.000666 | 10600 | -3436 |
| minimal C W 2026 | -0.205121 | -0.190548 | 0.645149 | -0.345770 | 0.232837 | 0.104166 | 0.149689 | 0.000227 | -0.000028 | -0.000045 | 10556 | -3258 |
| expanded C W 42 | -0.269766 | -0.221777 | 0.723564 | -0.434079 | 0.209896 | 0.135816 | 0.144743 | -0.001935 | -0.002452 | -0.002452 | 13252 | -3654 |
| expanded C W 123 | -0.188538 | -0.202765 | 0.666535 | -0.329981 | 0.302024 | 0.095528 | 0.168277 | -0.000488 | -0.000756 | -0.000757 | 10074 | -3366 |
| expanded C W 2026 | -0.194946 | -0.191360 | 0.625743 | -0.330702 | 0.211266 | 0.099845 | 0.147520 | -0.000696 | -0.001689 | -0.001691 | 10096 | -3160 |

## Three-seed means

| Specification | Objective | accuracy | precision | recall | specificity | f1 | brier | balanced_accuracy | roc_auc | average_precision | trapezoidal_pr_auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| minimal C | Primary | 0.855701 | 0.440489 | 0.062640 | 0.986887 | 0.108448 | 0.111133 | 0.524764 | 0.747348 | 0.312845 | 0.313495 |
| minimal C | Weighted | 0.627055 | 0.241107 | 0.750165 | 0.606691 | 0.364207 | 0.224298 | 0.678428 | 0.747499 | 0.312564 | 0.313153 |
| expanded C | Primary | 0.855655 | 0.452440 | 0.077162 | 0.984430 | 0.129752 | 0.110237 | 0.530796 | 0.755442 | 0.322386 | 0.322255 |
| expanded C | Weighted | 0.637904 | 0.247140 | 0.749109 | 0.619509 | 0.370814 | 0.220633 | 0.684309 | 0.754402 | 0.320753 | 0.320622 |

Expanded C missed 4,533–4,843 positives per seed. Weighting reduced this to 951–1,477 but increased false positives from 243–641 to 10,317–13,794. Both feature spaces gained recall, F1 and balanced accuracy while losing precision and specificity. Mean AP fell slightly in both. ROC area barely changed. This points to a large shift in decisions at 0.5 with little change in ranking.

Weighting changes the objective and score scale. Brier loss approximately doubled, indicating poorer squared probability error. This metric alone cannot isolate calibration. Do not interpret weighted scores as calibrated disease probabilities. Keep the primary rule unchanged. Any alternative error trade-off requires separate review. No independent hospital weighting or federated aggregation was assessed.
