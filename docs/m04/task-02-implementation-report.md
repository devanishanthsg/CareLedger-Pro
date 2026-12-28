# M04 Task 02 · Engineering verification

Owner Monish. Reviewer Nishanth. M04 progress 2/6. Formal scientific review pending. No real healthcare data, training experiments, validation or testing predictions. Base ffac75a4e69fa14eb0554dfce40fdee8a4bd0b54 on feature/ml-m04-diabetes-prediction.

## Reproduction

Use the project root and the existing Python 3.14.6 environment with scikit-learn 1.8.0, NumPy 2.4.6 and pandas 3.0.3.

```powershell
.\.venv-ml\Scripts\python.exe -m pip check
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv-ml\Scripts\python.exe -B -m tests.test_logistic_training
```

Baseline 230 tests in 5.027 s. Extended suite 255 tests in 7.851 s, OK. pip check clean. Added configuration, state, optimization, inference and local artifact tests. See [engine rules](model-engine-interface.md) and [aggregate evidence](synthetic-training-verification.json). The module command reruns the eight numerical cases. The checked-in evidence adds a Windows process snapshot and the three-pass counter observation from the instrumented unit test. Timings vary.

## Observations

Four synthetic rows, both feature widths, zero and explicit nonzero parameters, one and three passes. Separate coefficient-only and intercept-only starts also matched the analytical rule. The nonzero fixture includes an inactive coordinate to exercise L2 shrinkage. Maximum absolute error versus the analytical calculation was 4.164e-17 for coefficients and 3.253e-19 for intercept (rounded upwards). Restarted versus uninterrupted maximum difference was 5.552e-17. Probability differences were zero on the measured fixture. Each restart saw t_=5 and one iteration. The twelve-step uninterrupted reference reached t_=13 in one iteration.

Same-seed bytes repeated exactly locally, including after global RNG changes. Three seeds yielded distinct weights in the controlled three-pass test. No cross-platform claim. Initial arrays and state remained unchanged. The estimator rejected a single-class fixture. This remains an M08 integration limitation.

Float64 weights plus intercept occupied 120 and 168 bytes. Canonical payloads in the one- and three-pass runs measured 682 and 797 bytes respectively, including metadata. All round trips were exact. Signed zero is normalized by policy. Only aggregate evidence was retained.

CPU only, no new packages. Eight measured training calls totaled 0.362273 s. The evidence harness took 0.943695 s including reference and repeat fits, excluding imports and memory sampling. Process working set and peak at sampling both measured 153296896 bytes. Initial project 287697804 bytes including environment, external data 41918542 bytes. Publication and final storage are reported separately.

Task 03 baseline training and validation remains pending authorization. No estimator selection, real-data metrics, client training or aggregation took place.
