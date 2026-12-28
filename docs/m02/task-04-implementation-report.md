# M02 Task 04 | Implementation report

Owner Monish. Reviewer Nishanth, approval pending. Base fba4dd5f31e1128df8b802a369691e830d054b6a. [Policy M02-04.1](eligibility-and-outcome-rules.md) defines research cohorts only.

From the project root pass the external parent of raw/ in place of DATA_ROOT.

```powershell
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests
.\.venv-ml\Scripts\python.exe -B -m machine_learning.preprocessing.eligibility DATA_ROOT
```

The [streaming implementation](../../machine_learning/preprocessing/eligibility.py) uses Task 03 validated rows, checks all original hashes before and after, validates dictionary revision and reconciles raw labels to M01. The [label functions](../../machine_learning/preprocessing/outcomes.py) never change source tuples. Only the [aggregate summary](eligibility-summary.json) persists. The binary counts below use 0 then 1.

| Study | Source | Included | Excluded | Binary 0 | Binary 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Survey | 253,680 | 249,049 | 4,631 | 213,703 | 35,346 |
| Cleveland | 303 | 303 | 0 | 164 | 139 |
| Readmission | 101,766 | 90,702 | 11,064 | 80,648 | 10,054 |

Only prediabetes was excluded from the survey. Readmission exclusions were 1,652 deaths, 771 hospice transitions, 2,128 acute transfers, 4,680 unknown and 1,833 unresolved. Raw labels &lt;30, &gt;30 and NO went from 11,357, 35,545 and 54,864 to 10,054, 32,878 and 47,770. A separate CSV count verified the 26 observed codes against all 30 policy entries and confirmed included label totals. Every source count equals included plus excluded. Each binary pair sums to included.

The unchanged baseline passed 47 tests in 39.525 s. With [15 new tests](../../tests/test_eligibility.py), 62 passed in 8.189 s. The first full eligibility command took about 17.04 s wall time. Repeating it produced identical output. No raw outputs, partitions, fitting, balancing or predictor changes. No dependencies added. Cost ₹0. Starting repository 287,198,286 bytes including the environment. Originals 41,918,542 bytes. Final publication and storage evidence are in the execution response.
