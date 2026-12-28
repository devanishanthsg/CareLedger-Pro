# M02 Task 06 | Training-only boundary verification

Owner Monish. Independent review by Nishanth pending. Base d241cc64eab802a1067384368463068577fc8bbe on feature/ml-m02-data-preprocessing. [Workflow contract](preprocessing-boundaries.md). No changes to eligibility M02-04.1, [partition manifest](partition-manifest.json) M02-05.1, seed 42 or any acquisition manifest.

## Actual access counts

| Study | Training | Validation | Testing | Eligible | Predictor width |
| --- | ---: | ---: | ---: | ---: | ---: |
| Diabetes | 177,891 | 35,579 | 35,579 | 249,049 | 21 |
| Cleveland | 216 | 43 | 44 | 303 | 13 |
| Readmission | 64,786 | 12,957 | 12,959 | 90,702 | 46 |
| Total | 242,893 | 48,579 | 48,582 | 340,054 | — |

The brief's 344,054 combined figure exceeds the specified cohorts by 4,000. The first aggregate guard rejected the run. The final guard checks all nine required partition counts independently and sums actual observations. Both the [eligibility summary](eligibility-summary.json) and frozen manifest agree with 340,054. No membership edits.

The preflight replay took 166.003, 0.234 and 52.089 seconds per study respectively. The final access run took 265.080 seconds including 220.800 seconds for session setup and replay. All three assignment digests matched. Every pairwise group intersection and the separate readmission patient intersections remained empty. Four source hashes matched M01 before and after. Each study rejected validation and testing fit requests before its callback could run. A counting pass consumed each projected stream. No real-data parameter learning, model training or transformation. The original six Cleveland question marks and lab status strings remain unchanged by direct projection.

## Reproduction

From the project root substitute the external parent of raw/ for DATA_ROOT.

```powershell
.\.venv-ml\Scripts\python.exe -B -m machine_learning.preprocessing.boundaries DATA_ROOT
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests -v
```

85 baseline tests passed in 0.525 s. The initial [workflow suite](../../tests/test_preprocessing_boundaries.py) blocked an expected manifest read under its no-I/O assertion. Mocking the source lookup made this fixture fully synthetic. The final suite passed 112 tests in 0.693 s including 18 workflow and 9 [state tests](../../tests/test_transformation_state.py). Synthetic changes to held-out outcomes, extreme values, unseen categories and missingness did not affect fitted parameters. Training changes did. Direct and nested mutation, stale or copied bindings and unissued state were rejected.

Original footprint 329,200,414 logical bytes including the existing environment and external originals. No dependencies, data copies or persistent memberships added. CPU only, ₹0. See execution response for post-publication measurements. Clinical eligibility, representation, supervision and federated coordination remain separate decisions.
