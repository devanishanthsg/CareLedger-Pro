# M05 Task 04 · Locked fixed validation and reproduction

Monish · review by Nishanth pending. [Model cards and attribution](heart-model-card.md) · [provenance](model-artifact-manifest.json) · [reproduction](artifact-reproducibility-verification.json)

## Controls

Task 03 revision afdb0a7bd10d52396814c2d10b3938adb347744c supplied the original results and lock. Both were pinned by SHA-256. Recomputing arithmetic mean fold AP from all five held-out scores per candidate confirmed C08 separately. Minimal C06 tied exactly and lost on smaller alpha. Expanded C08 led outright. The runner fixes seed 42 before scoring and retains the original state even if another seed has higher AP. Seeds 123 and 2026 are sensitivity checks.

One authenticated partition session verified the frozen binding. A single tag per source position separates training and validation. For each authorized stream both representations derive from the same ordered tuple and label with exact six-coordinate prefix equality. Only integrity replay may inspect the full source. No testing examples were requested for experiments. Training counts [117,99], validation [23,20]. Both transforms are stateless. Every logistic fit uses a fresh zero state, a single CPU thread and deterministic external ordering. No tuning or validation refitting.

## Fixed validation · 43 observations per row

A dash indicates undefined precision with no positive decisions. Both references predict all negative, with positive probability zero or 99/216 respectively. Stepwise average precision and trapezoidal interpolation handle ties differently. Times use perf_counter around train or fit, prediction, then probability checks and metric evaluation separately.

| State | accuracy | precision | recall | specificity | f1 | brier | balanced_accuracy | roc_auc | average_precision | trapezoidal_pr_auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| most_frequent | 0.534884 | — | 0.000000 | 1.000000 | 0.000000 | 0.465116 | 0.500000 | 0.500000 | 0.465116 | 0.732558 |
| prior | 0.534884 | — | 0.000000 | 1.000000 | 0.000000 | 0.248829 | 0.500000 | 0.500000 | 0.465116 | 0.732558 |
| heart-minimal-v1 42 | 0.744186 | 0.736842 | 0.700000 | 0.782609 | 0.717949 | 0.197676 | 0.741304 | 0.739130 | 0.667843 | 0.635896 |
| heart-minimal-v1 123 | 0.720930 | 0.722222 | 0.650000 | 0.782609 | 0.684211 | 0.221595 | 0.716304 | 0.739130 | 0.659179 | 0.625763 |
| heart-minimal-v1 2026 | 0.744186 | 0.736842 | 0.700000 | 0.782609 | 0.717949 | 0.211038 | 0.741304 | 0.734783 | 0.654041 | 0.620525 |
| heart-expanded-v2 42 | 0.813953 | 0.928571 | 0.650000 | 0.956522 | 0.764706 | 0.141698 | 0.803261 | 0.860870 | 0.877605 | 0.874652 |
| heart-expanded-v2 123 | 0.790698 | 0.923077 | 0.600000 | 0.956522 | 0.727273 | 0.178760 | 0.778261 | 0.869565 | 0.886378 | 0.883745 |
| heart-expanded-v2 2026 | 0.813953 | 0.928571 | 0.650000 | 0.956522 | 0.764706 | 0.159267 | 0.803261 | 0.867391 | 0.886233 | 0.883648 |

| State | TN | FP | FN | TP | Fit s | Inference s | Scoring s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| most_frequent | 23 | 0 | 20 | 0 | 0.000486 | 0.000078 | 0.005325 |
| prior | 23 | 0 | 20 | 0 | 0.000229 | 0.000045 | 0.004788 |
| heart-minimal-v1 42 | 18 | 5 | 6 | 14 | 0.135909 | 0.000883 | 0.004577 |
| heart-minimal-v1 123 | 18 | 5 | 7 | 13 | 0.218300 | 0.001125 | 0.005101 |
| heart-minimal-v1 2026 | 18 | 5 | 6 | 14 | 0.132379 | 0.000817 | 0.004378 |
| heart-expanded-v2 42 | 22 | 1 | 7 | 13 | 0.140982 | 0.001325 | 0.004329 |
| heart-expanded-v2 123 | 22 | 1 | 8 | 12 | 0.146849 | 0.001320 | 0.004624 |
| heart-expanded-v2 2026 | 22 | 1 | 7 | 13 | 0.146625 | 0.001640 | 0.004391 |

| Context | Metric | Defined | Mean | Sample SD | Min | Max |
| --- | --- | --- | --- | --- | --- | --- |
| heart-minimal-v1 | accuracy | 3 | 0.736434 | 0.013427 | 0.720930 | 0.744186 |
| heart-minimal-v1 | precision | 3 | 0.731969 | 0.008441 | 0.722222 | 0.736842 |
| heart-minimal-v1 | recall | 3 | 0.683333 | 0.028868 | 0.650000 | 0.700000 |
| heart-minimal-v1 | specificity | 3 | 0.782609 | 0.000000 | 0.782609 | 0.782609 |
| heart-minimal-v1 | f1 | 3 | 0.706703 | 0.019479 | 0.684211 | 0.717949 |
| heart-minimal-v1 | brier | 3 | 0.210103 | 0.011987 | 0.197676 | 0.221595 |
| heart-minimal-v1 | balanced_accuracy | 3 | 0.732971 | 0.014434 | 0.716304 | 0.741304 |
| heart-minimal-v1 | roc_auc | 3 | 0.737681 | 0.002510 | 0.734783 | 0.739130 |
| heart-minimal-v1 | average_precision | 3 | 0.660355 | 0.006976 | 0.654041 | 0.667843 |
| heart-minimal-v1 | trapezoidal_pr_auc | 3 | 0.627395 | 0.007814 | 0.620525 | 0.635896 |
| heart-expanded-v2 | accuracy | 3 | 0.806202 | 0.013427 | 0.790698 | 0.813953 |
| heart-expanded-v2 | precision | 3 | 0.926740 | 0.003172 | 0.923077 | 0.928571 |
| heart-expanded-v2 | recall | 3 | 0.633333 | 0.028868 | 0.600000 | 0.650000 |
| heart-expanded-v2 | specificity | 3 | 0.956522 | 0.000000 | 0.956522 | 0.956522 |
| heart-expanded-v2 | f1 | 3 | 0.752228 | 0.021612 | 0.727273 | 0.764706 |
| heart-expanded-v2 | brier | 3 | 0.159908 | 0.018539 | 0.141698 | 0.178760 |
| heart-expanded-v2 | balanced_accuracy | 3 | 0.794928 | 0.014434 | 0.778261 | 0.803261 |
| heart-expanded-v2 | roc_auc | 3 | 0.865942 | 0.004525 | 0.860870 | 0.869565 |
| heart-expanded-v2 | average_precision | 3 | 0.883405 | 0.005023 | 0.877605 | 0.886378 |
| heart-expanded-v2 | trapezoidal_pr_auc | 3 | 0.880682 | 0.005222 | 0.874652 | 0.883745 |

The seed means for AP were 0.660355 at intake and 0.883405 at later workup. Task 03 selection means were 0.728886 and 0.888911 respectively. The decline is descriptive. Fold scores used for selection involve different training sizes and evaluation samples. Here the same 43 observations are reused across seeds, so sample SD measures ordering sensitivity and cannot quantify population uncertainty.

## Budget and operations

Six primary fits (300 passes), two shared reference fits and two independent reproductions (100 passes) completed once. Across Tasks 03 and 04 this totals 100 logical fits and 2,800 passes. Reproduction fit durations were 0.127428 and 0.147465 s in intake then workup order. Replicas were checked in memory with exact parameter, canonical byte, digest and synthetic inference equality. No replica received real validation inputs. The runner flushed private temporary files and published original bytes by same-volume hard link without replacement. Only two files remained.

Total runner 150.092013 s excluding imports and output. Verification 148.555712 s, extraction 0.194673 s, experiment 1.284982 s. End working set 156680192 bytes and peak 205918208 bytes. Initial repository 288,381,236 bytes and external storage 41,919,340 bytes. The two files add 1,278 bytes.

The approved training budget is exhausted. To check both files without patient data or training, run from the repository root with a trusted copy of the published manifest. A matching digest alone does not authenticate the publisher.

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.heart_artifact D:\CareLedger-Pro-data --verify-only
```

Fresh-process synthetic inference digests:

```json
{"heart-minimal-v1":"43277a252e2a632c97264e3b348e3453699b8670a172d630a04023dee9573ff3","heart-expanded-v2":"5adee380bd7cb6141fbe8da2bf69058c778f6bf356cd4638c577986d71e7afc8"}
```

Original training invocation for provenance only:

```powershell
.\.venv-ml\Scripts\python.exe -B -c "import os,runpy,subprocess;runpy.run_module('machine_learning.experiments.heart_artifact',run_name='__main__');print(subprocess.check_output(['powershell.exe','-NoProfile','-Command',f'Get-Process -Id {os.getpid()} | Select-Object WorkingSet64,PeakWorkingSet64 | ConvertTo-Json -Compress']).decode())" D:\CareLedger-Pro-data --train
```

The diabetes verification-only digest remained unchanged. Shared infrastructure, historical evidence, fixed configuration and threshold were preserved. No Task 05 work was performed.
