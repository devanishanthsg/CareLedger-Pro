# M04 Task 03 · Reproduction and handover

Engine baseline `8f37c08035a1a6147bb3cfa552e361a3ba75f0cb` matched origin/feature/ml-m04-diabetes-prediction on a clean checkout. The [aggregate record](baseline-experiment-results.json) identifies the exact runner and evaluator by source byte digest. Use the revision containing that record. Python 3.14.6, NumPy 2.4.6, pandas 3.0.3, scikit-learn 1.8.0. No installations.

## Authorized invocation

Run once from the repository root in PowerShell. The final line samples Windows process memory. Rerunning consumes another experimental budget.

```powershell
.\.venv-ml\Scripts\python.exe -B -c "import os,runpy,subprocess;runpy.run_module('machine_learning.experiments.diabetes_baseline',run_name='__main__');print(subprocess.check_output(['powershell.exe','-NoProfile','-Command',f'Get-Process -Id {os.getpid()} | Select-Object WorkingSet64,PeakWorkingSet64 | ConvertTo-Json -Compress']).decode())" D:\CareLedger-Pro-data
```

One VerifiedPartitions session authenticated the frozen split by internal replay. This can inspect source records across the split. Only training and validation are requested from diabetes.supervised, which yields aligned features and outcomes. The runner rejects other partitions before reading examples. No testing features or labels were extracted for modeling.

- Source SHA-256 a971809d0786d2d7d7f6070f83dfe8af9d860ea33a79e0e2701c8a49f78f9861
- Manifest SHA-256 A3A783A92FB94E72C8BD1AF98F1153CDBA263D24767765CFCDA15F6CD53DDD0A
- Assignment SHA-256 5645d576436014944c95b9a6a8945bbdc4d6753fbc0b5ddb5826956f6f31ca66
- Eligibility M02-04.1, partition M02-05.1, split seed 42

Each float32 specification was processed separately. Training and validation extraction times in seconds follow.

- diabetes-minimal-v1 (14 coordinates), SHA-256 b38a4091ee008c81723a784045f61bad671c4bfbf176f6289cafa0be08a1c899 — 23.133 and 13.983
- diabetes-expanded-v2 (20 coordinates), SHA-256 153ceca8b0ec2aa7922debfb67a74567d15b63e37fc47a3b11bcfc4255c1c8bb — 28.402 and 15.204

Session initialization took 237.865 s within 327.220 s total runner time excluding imports and output. End working set 157356032 bytes, peak 244137984 bytes. Before training the repository occupied 287,756,246 bytes including the environment, external data 41,918,542 bytes and shared pip cache 92,884,866 bytes.

## Controls and interpretation

Four dummy fits and six fresh zero-state logistic runs completed without retries. The latter used 60 single-epoch fit calls in total. Seeds 42, 123 and 2026 controlled external ordering. One CPU thread where supported, log loss, L2 alpha 0.0001, constant rate 0.001, intercept enabled. No internal shuffle, averaging, early stopping, warm start, class weights or tuning. Validation used positive-class probabilities. Only aggregate statistics and state fingerprints leave memory.

Dependency check found no broken requirements. The baseline passed 255 tests in 6.294 s. Extended unittest discovery passed 264 in 6.792 s, including synthetic checks of partition rejection, fresh states, class counts and metric edge cases. Routine discovery never launches the full experiment.

[Validation tables](baseline-experiment-results.md) concern cross-sectional self-reports. Reverse causation, population selection, access to healthcare and demographic proxies limit interpretation. Previously documented reduced-feature test pattern overlap (99.92% minimal, 97.18% expanded) limits evidence of generalization to novel patterns. No split was changed or test performance measured. No diagnosis, future onset, causality or clinical superiority can be inferred.

Engineering tracker after publication — 3/6. Scientific review and peer approval pending. Task 04 retains the 18 remaining planned configurations. Model selection, artifact release and independent testing remain deferred.
