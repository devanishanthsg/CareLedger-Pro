# Task 04 implementation and reproduction

Parent f9b40269f4eca49c358d9cc8eef1d8bf5e4f481f was clean and synchronized with origin/feature/ml-m04-diabetes-prediction. Published Task 03 JSON SHA-256 f7de29c31287d951452a62ac1d27d30c831ed197dc7263934bdaddfb8effe6aa. Checks covered engine settings, runner and evaluator digests, eligibility, classes, seed summaries, source, environment, split and feature identities. Baseline AP was about 0.14194 and expanded seed 42 had counts [30477, 52, 4994, 56] in TN, FP, FN, TP order.

Both approved feature spaces were eligible for provisional engineering comparison. Only the same frozen validation set was scored. Internal integrity replay authenticates assignments across the source. The supervised reader only received training and validation requests. No test evaluation, refitting on validation, threshold search, new transformations or model export.

- Source a971809d0786d2d7d7f6070f83dfe8af9d860ea33a79e0e2701c8a49f78f9861
- Manifest A3A783A92FB94E72C8BD1AF98F1153CDBA263D24767765CFCDA15F6CD53DDD0A
- Assignment 5645d576436014944c95b9a6a8945bbdc4d6753fbc0b5ddb5826956f6f31ca66
- M02-04.1, M02-05.1, split seed 42
- Python 3.14.6, NumPy 2.4.6, pandas 3.0.3, scikit-learn 1.8.0

## Execution

The command below ran once from the project root. It consumes the full new budget. Routine tests use synthetic examples only.

```powershell
.\.venv-ml\Scripts\python.exe -B -c "import os,runpy,subprocess;runpy.run_module('machine_learning.experiments.diabetes_selection',run_name='__main__');print(subprocess.check_output(['powershell.exe','-NoProfile','-Command',f'Get-Process -Id {os.getpid()} | Select-Object WorkingSet64,PeakWorkingSet64 | ConvertTo-Json -Compress']).decode())" D:\CareLedger-Pro-data
```

One session initialized in 238.212 seconds. Sequential float32 extraction times below are training then validation in seconds.

- diabetes-minimal-v1 (14), b38a4091ee008c81723a784045f61bad671c4bfbf176f6289cafa0be08a1c899 — 23.549 / 13.867
- diabetes-expanded-v2 (20), 153ceca8b0ec2aa7922debfb67a74567d15b63e37fc47a3b11bcfc4255c1c8bb — 442.678 / 15.833

Total elapsed runner time 766.890 s excluding imports and output. Expanded training extraction was unusually long. The cause is unverified. These elapsed times are unsuitable for comparing computational efficiency. End working set 160432128 bytes, peak 248315904 bytes. Repository started at 287832450 bytes, external datasets 41918542 bytes, shared pip cache 92884866 bytes. CPU only, no installs.

Each run starts from zero with float64 parameters. Fixed log loss, L2, constant rate, intercept, one thread where supported, no internal shuffle, averaging, warm start or early stopping. Each of ten public single-epoch fits receives the preceding coefficients and intercept. PCG64 ordering uses SeedSequence([seed, 0, 0, epoch]). Only optional sample weights change between matched arms. State serialization is unchanged and does not encode the weighting method. Retain the separate run metadata.

18 new primary plus six sensitivity runs used 240 passes without retries. With six prior logistic runs and four dummy references the cumulative count is 34. Centralized batch references remain deferred. See [grid and costs](hyperparameter-experiment-results.md), [paired effects](class-imbalance-sensitivity.md) and [provisional settings](selected-model-configuration.json).

## Verification and limits

pip check found no broken requirements. Baseline unittest discovery passed 264 tests in 6.431 s. Extended discovery passed 271 in 7.435 s, including an analytical two-epoch comparison with absolute tolerance 2e-15, weight rejection, synthetic grid, access and tie checks.

Self-report, survey selection, reverse causation, access and demographic proxies limit interpretation. Prior test pattern overlap (99.92% minimal and 97.18% expanded) limits novel-pattern claims. Reusing one validation population for selection can inflate estimates. No prospective, causal or clinical claims. Single-class client support remains open for M08. No FedAvg integration.

After publication 4/6 engineering tasks complete. Peer and scientific review pending. Task 05 owns artifact creation and reproduction after review.
