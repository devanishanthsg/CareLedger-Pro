# M04 engineering completion · Task 06

Six engineering tasks complete. Scientific approval and Nishanth's peer review remain pending. No new real-data training, partition replay, model creation or reserved evaluation. M05 has not started.

## Direct Git evidence

The corrected Task 05 tip matches origin and has Task 04 as its direct parent. The earlier discrepancy was in the supplied brief. No history changes were needed. Commands in order, followed by combined output. Porcelain status emitted no lines. The final checksum covers other remote branch references.

```powershell
git remote get-url origin
git branch --show-current
git status --porcelain
git rev-parse HEAD
git rev-parse HEAD^
git ls-remote --heads origin refs/heads/feature/ml-m04-diabetes-prediction
git log -6 --format="%H %P %s"
git show --format="%H %P %s" --name-status HEAD^ HEAD
git rev-parse --show-toplevel
git remote get-url --push origin
git ls-remote --heads origin | Where-Object {$_ -notmatch "ml-m04"} | git hash-object --stdin
```

```text
https://github.com/devanishanthsg/CareLedger-Pro.git
feature/ml-m04-diabetes-prediction
283061911affac7c3c4224dd1cf14ba0acf5dff0
398b394e3719adcc3a23f194b2ce37e64855b0a0
283061911affac7c3c4224dd1cf14ba0acf5dff0	refs/heads/feature/ml-m04-diabetes-prediction
283061911affac7c3c4224dd1cf14ba0acf5dff0 398b394e3719adcc3a23f194b2ce37e64855b0a0 feat(ml): implement M04 task 05 selected model artifact and reproducibility verification
398b394e3719adcc3a23f194b2ce37e64855b0a0 f9b40269f4eca49c358d9cc8eef1d8bf5e4f481f feat(ml): implement M04 task 04 controlled model selection and imbalance experiments
f9b40269f4eca49c358d9cc8eef1d8bf5e4f481f 8f37c08035a1a6147bb3cfa552e361a3ba75f0cb feat(ml): implement M04 task 03 diabetes baseline training and validation
8f37c08035a1a6147bb3cfa552e361a3ba75f0cb ffac75a4e69fa14eb0554dfce40fdee8a4bd0b54 feat(ml): implement M04 task 02 logistic model and training foundation
ffac75a4e69fa14eb0554dfce40fdee8a4bd0b54 263533000432cbb6201ae52d7a4d222b6a3ae528 docs(ml): establish M04 diabetes model architecture and experimental protocol
263533000432cbb6201ae52d7a4d222b6a3ae528 f50e4d9d298af2bc184630360869282777c71990 test(ml): finalize M03 feature engineering verification and handover
398b394e3719adcc3a23f194b2ce37e64855b0a0 f9b40269f4eca49c358d9cc8eef1d8bf5e4f481f feat(ml): implement M04 task 04 controlled model selection and imbalance experiments

A	docs/m04/class-imbalance-sensitivity.md
A	docs/m04/hyperparameter-experiment-results.json
A	docs/m04/hyperparameter-experiment-results.md
A	docs/m04/selected-model-configuration.json
A	docs/m04/task-04-implementation-report.md
A	machine_learning/experiments/diabetes_selection.py
M	machine_learning/models/logistic.py
A	tests/test_diabetes_selection.py
A	tests/test_weighted_logistic_training.py
283061911affac7c3c4224dd1cf14ba0acf5dff0 398b394e3719adcc3a23f194b2ce37e64855b0a0 feat(ml): implement M04 task 05 selected model artifact and reproducibility verification

A	docs/m04/artifact-reproducibility-verification.json
A	docs/m04/diabetes-model-card.md
A	docs/m04/model-artifact-manifest.json
A	docs/m04/task-05-implementation-report.md
A	machine_learning/experiments/diabetes_artifact.py
A	tests/test_diabetes_artifact.py
D:/CareLedger-Pro
https://github.com/devanishanthsg/CareLedger-Pro.git
2772ef53eeb67392bbfe99917be91e5ddb22c49d
```

## Verification scope

[Integrated evidence](integrated-verification.json) distinguishes fresh file and artifact checks from historical assignment and experiment evidence. Training 177,891 plus validation 35,579 plus reserved 35,579 equals 249,049 eligible. Source and manifest hashes were measured again. Assignment authentication comes from prior verified sessions. Both registry identities, ordered transforms and class order passed regression checks.

Four dummy references and six A runs were followed by 18 B–D runs and six paired sensitivity runs. The 24 primary entries reconcile across both feature sets and three seeds. One reproduction brings the historical total to 35 and logistic passes to 310. Only unweighted means ranked. Full-precision mean validation AP selected expanded C (0.322386 rounded), with dimension, learning rate and alpha as ascending tie breaks. Seed 42 was fixed separately. Historical state fingerprints were checked as records. Only the retained state's bytes were available for direct verification.

The 798-byte artifact remained outside Git and unchanged before and after tests. Strict loading, finite shapes, canonical round trip and synthetic inference passed. The inspected verify-only branch skips training and supervised extraction. Synthetic tests reject invalid versions, duplicate keys, incompatible identities, invalid shapes, nonfinite values, oversized inputs, tampering and path conflicts. No executable deserialization. Hash matching alone establishes neither authenticity nor privacy, scientific quality or clinical validity.

Dependency checks passed. Baseline 277 tests in 5.126 s, extended 281 in 5.082 s. The standalone verify-only command took 6.3704726 s. Separate artifact inspection measured 155,078,656 bytes working set and peak. Initial repository 288,083,412 bytes including environment, external datasets 41,918,542 bytes and artifact 798 bytes. Shared pip cache 92,884,866 bytes unchanged.

## Interpretation of validation evidence

The retained model correctly classified 30,432 examples versus 30,529 for majority-only decisions. Its 445 true positives came with 542 false positives and 4,605 missed positives. At 0.5 recall was 8.81%. Higher ranking discrimination (ROC-AUC 0.754719 versus 0.5) does not imply better accuracy at that cutoff. Six hard-label metrics were recomputed from counts. ROC-AUC, AP, trapezoidal PR area and Brier were matched across published aggregate records only.

The [weighted study](class-imbalance-sensitivity.md) increased recall at substantial false-positive cost and approximately doubled expanded mean Brier loss. Weighted scores cannot be presumed calibrated. Cross-sectional self-reports, reverse causation, population selection, demographic and healthcare-access proxies limit interpretation. Prior test pattern overlap was 99.92% minimal and 97.18% expanded. Validation reuse can bias model-selection estimates. No independent test result, statistical superiority or clinical validation is claimed. See the [downstream handover](downstream-handover.md) for unresolved interfaces and evaluation gates.
