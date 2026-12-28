# M04 Task 05 · Selected model reproduction

The starting checkout was clean and synchronized at 398b394e3719adcc3a23f194b2ce37e64855b0a0. The [manifest](model-artifact-manifest.json) records the exact evidence and executed source digests. Its manifest_sha256 field refers to the frozen M02 partition manifest. No digest of the Task 05 manifest itself is claimed. The artifact digest covers the complete canonical UTF-8 file with binary64 hexadecimal numbers. Treat the published digest as a reference only within an authorized trust process.

## Local procedure

From the project root in PowerShell, the first command ran once and consumed the complete training allowance. Use only the second command to check the existing file with synthetic inputs in a fresh interpreter.

```powershell
.\.venv-ml\Scripts\python.exe -B -c "import os,runpy,subprocess;runpy.run_module('machine_learning.experiments.diabetes_artifact',run_name='__main__');print(subprocess.check_output(['powershell.exe','-NoProfile','-Command',f'Get-Process -Id {os.getpid()} | Select-Object WorkingSet64,PeakWorkingSet64 | ConvertTo-Json -Compress']).decode())" D:\CareLedger-Pro-data
.\.venv-ml\Scripts\python.exe -B -m machine_learning.experiments.diabetes_artifact D:\CareLedger-Pro-data --verify-only
```

Both Task 04 evidence files were pinned before parsing. The unique expanded C seed-42 primary row agreed with the selection policy, numerical environment and immutable data bindings. Internal replay authenticated assignments. Supervised access was restricted to training and validation. One fresh zero state trained on 152,645 negative and 25,246 positive observations for ten single-epoch fits with external deterministic shuffling and one CPU thread. No validation refit, weighting, threshold tuning or test evaluation.

Exact state SHA-256 and confusion equality were mandatory before writing. Absolute tolerance 1e-12 with zero relative tolerance allows minor binary64 reduction rounding on unit-scale metrics. The maximum observed absolute difference was zero. Seed-42 AP was 0.3225318281488647 versus the earlier three-seed mean 0.3223858903741684. Only the historical individual run served as the reproduction target.

The runner flushed a temporary file in the destination directory and used a same-volume hard link for atomic publication without replacement. Existing identical bytes can be reused. Conflicts stop execution. Strict reload preserved the (1, 20) coefficients and (1,) intercept, all 35,579 validation probability pairs and decisions. A fresh process matched the synthetic identity-matrix inference digest. No parameters or individual validation outputs were exported to the repository.

## Measurements

| Phase | Seconds |
| --- | ---: |
| session | 149.622175 |
| training_features | 17.629152 |
| validation_features | 9.346805 |
| fit | 1.113150 |
| serialize | 0.001065 |
| inference | 0.005366 |
| evaluation | 0.029231 |
| retain | 0.009395 |
| restore | 0.014901 |
| reload_inference | 0.004583 |
| Total runner | 177.806244 |

Elapsed runner time excludes imports and separate process verification. End working set 158011392 bytes, peak 243806208 bytes. Repository before publication started at 288,040,256 bytes including the ML environment. External datasets occupied 41,918,542 bytes. The new external file occupies 798 bytes. Shared pip cache started at 92,884,866 bytes. No installations.

Dependency checks passed. Baseline unittest discovery passed 271 tests in 5.594 s. Extended discovery passed 277 in 5.162 s including synthetic conflict, tampering, reuse and compatibility checks. See [verification](artifact-reproducibility-verification.json) and [model card](diabetes-model-card.md). Engineering progress after publication is 5/6. Scientific approval and peer review remain pending.
