# M07 Task 05 | Integrated verification

Monish · Nishanth review pending. Engineering evidence only. [Source inventory](integrated-verification-evidence.json) and [M08 decision register](m08-downstream-handover.md).

## Provenance and execution

Clean feature/ml-m07-hospital-simulation at 677b9b41d579d0a6cf99fe23fe6e4ad9c54444a4 matched the official origin. Used git rev-parse --show-toplevel HEAD HEAD^, git remote -v, git status -sb, git ls-remote --heads origin 'feature/ml-m0[4567]*' and git --no-replace-objects log -16 --format=%H. M04 through M06 tips matched ancestry. For each M07 publication, git diff-tree --no-commit-id --name-only -r and git show REV:PATH verified inventories of 5, 5, 4 and 7 files. All 21 matched current bytes. The JSON records newly computed SHA-256 values and a separate current package inventory.

Using git --no-replace-objects cat-file --batch on the seven publication inventories, independently rechecked all 113 source entries (10 + 8 + 13 + 16 + 16 + 23 + 27) against their own revisions. These include repeated paths across revisions. The extra current-file count in M06 was not added. Historical Git checks took 4.395 s. No private source data or model contents entered this check.

Reused Python 3.14.6, scikit-learn 1.8.0, NumPy 2.4.6 and pandas 3.0.3. Commands from the repository root:

```powershell
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests
.\.venv-ml\Scripts\python.exe -B -m unittest tests.test_hospital_simulation_integration
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests
```

Baseline 376 in 31.081 s, focused 2 in 0.128 s, final 378 in 30.309 s. All passed with zero skips. Existing regression fixtures remain unchanged. No additional fitting experiments or genuine data operations.

## Newly executed synthetic checks

[Integration tests](../../tests/test_hospital_simulation_integration.py) replayed both published synthetic fingerprints and site summaries in reverse input order. Seed 7101, whole-group-sha256 v1, decreasing size and domain-separated tie ranks remain fixed. Integer scoring minimizes normalized squared discrepancies against processed total and class mass. Independent verification checks exact key coverage, pooled counts, both classes and inclusive rational bounds of two percentage points for share and three for prevalence. Targets remain thirds and 50/30/20. No label skew experiment.

All five feature contexts across three sites and two scenarios passed through preparation, allocation, local access and closure. Synthetic negative cases reject malformed receipts and altered status, sites, group counts, class counts or shares. Existing suites reject forged, foreign, stale, wrong-context and holdout requests. Preparation failures release no usable scope. Byte-backed arrays resist source mutation. Metadata exposes only site and state plus ready task, scenario, feature and revision. No sample count. No significant bypass found within the trusted sequential caller model. Private preparation methods and Python object internals are accessible to hostile in-process code. Closed clients reject new calls but cannot retract previously issued arrays. See [interface limits](hospital-client-interface.md).

## Retained evidence only

Checked Windows ACLs and read only the approved aggregate receipts. Sizes matched 5,745 and 1,706 bytes. In-memory inspection and byte comparison took 0.00139 s. [Reconciliation](../../federated_learning/hospital_simulation_verification.py) checked the two layouts, public statuses, scenario names, context lists, timing fields, exact ratios and frozen pooled totals. Both files were byte-identical before and after inspection. No receipt contents or private hashes are published here.

M02-04.1 eligibility, M02-05.1 partitioning and outer seed 42 remain frozen. Historical training totals were 242,893 observations and 206,384 groups. Task 03 recorded six accepted allocations with in-memory replay. Task 04 recorded six reconstructions, aggregate agreement and 30 scoped checks. The second receipt records status and verified counts, so the original per-site comparison cannot be independently rerun from it. No row-level identity proof exists. No genuine reconstruction or evaluation took place.

The original nine dataset and artifact files matched historical path, size and modification-time metadata. Five model files totaled 3,645 bytes. No fresh content audit. No new private evidence, dependencies, training artifacts or services. M08 and M09 remain unstarted. Reserved testing remains protected.
