# M05 Task 02 · Compatibility and provenance

Monish · peer review by Nishanth pending. Engineering scope covers synthetic behavior only.

## Provenance correction

The former M04 test compared artifact-time SHA-256 values to evolving checkout files. Git history shows that commit 283061911affac7c3c4224dd1cf14ba0acf5dff0 first included both diabetes_artifact.py and the [manifest](../m04/model-artifact-manifest.json). Its parent 398b394e3719adcc3a23f194b2ce37e64855b0a0 is the pre-run baseline and lacks that runner. The test pins the artifact publication commit, compares the manifest to its original JSON and verifies every code_sha256 entry by checked subprocess using git --no-replace-objects show REV:PATH. Hash input is stdout bytes. No checkout or newline conversion occurs. All ten blobs matched directly. Local core.autocrlf is true and model files use text eol=lf with LF in index and checkout. Missing history, malformed revisions, absent paths and digest mismatches fail. Run with the historical objects available, including in CI.

[Task 02 measurements](synthetic-training-verification.json) separately record the M05 implementation and test hashes. Only config.py, state.py and serialization.py changed in the model package. The optimizer remained unchanged. No M04 evidence or parameter artifact was rewritten.

## Compatibility evidence

The diabetes verify-only command before and after produced the same synthetic digest recorded in the JSON. Strict load requires exact canonical reserialization. The external file stayed 798 bytes with unchanged SHA-256. Baseline discovery passed 281 tests in 5.022 s. After correcting provenance, all five diabetes integration tests passed in 1.045 s. Final discovery passed 291 in 7.534 s. pip check found no broken requirements.

Run the numerical probe from the root using the existing interpreter with -B and runpy.run_path('tests/test_heart_logistic_training.py', run_name='__main__'). Five generated rows per width, seed 17, cover both labels. Each trajectory uses seed 123, step 0.01 and alpha 0.001. Repeat fits were byte-identical and inputs and initial bytes remained intact. Each fresh estimator reported one iteration and t_ = 6. Both parameters changed. Compare every epoch to a scalar sigmoid update with a separate permutation generator. Absolute tolerance 1e-13 allows accumulated binary64 rounding and lazy shrinkage over up to 250 bounded updates. The largest observed deviation was 5.274e-16. Probability tolerance 2e-15 allows a few binary64 rounding steps. Observed maximum difference was zero.

Eight first-fit timings totaled 0.831700 s including estimator capture, excluding repeats and reference checks. Synthetic payloads occupied 525 and 755 bytes in memory. The separate probe process reported 153,833,472 bytes current and peak working set. Initial repository size 288,146,745 bytes including environment. Source and tests grew by 11,747 bytes. External storage stayed 41,919,340 bytes including the diabetes file. Shared pip cache stayed 92,884,866 bytes. CPU only, ₹0 and no installs.

No clinical records, folds, real training, heart artifacts, evaluation populations or selection were used. Scientific approval, single-class clients, federated aggregation and cross-language approval remain open. Task 03 awaits authorization.
