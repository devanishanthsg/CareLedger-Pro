# M06 Task 01 · Planning report

Monish · review by Nishanth pending. Planning only. The dedicated feature/ml-m06-hospital-readmission-prediction branch started from clean synchronized M05 commit 60becab1733cd4c3dd1f3c96f1fa1ee587b2f825. Neither local nor remote M06 branch existed. M04 remained at de890e3df1e3ef6a71993f15657964f4eee4ccdb.

## Evidence checked

| File | Verified SHA-256 |
| --- | --- |
| diabetic_data.csv | 0689E7EC031237DC63031B938805C48377748761A3B26ACAB621567AFA24DF97 |
| IDS_mapping.csv | F1BB82B471CB34649352597572C9B1FB00BD27F77B9F5A22A03DC3EB1039749E |
| docs/m02/partition-manifest.json | A3A783A92FB94E72C8BD1AF98F1153CDBA263D24767765CFCDA15F6CD53DDD0A |

Only source file hashes and published aggregates were used. [Cohort and patient checks](patient-grouping-and-leakage-controls.md) reconcile 101,766 source encounters and 90,702 eligible encounters across 65,044 patients. Assignment evidence was read from the frozen manifest without replay. Both [feature specifications](model-architecture.md) matched computed M03 digests, ordered registry outputs and widths 13 and 25.

The existing environment reported Python 3.14.6, sklearn 1.8.0, NumPy 2.4.6 and pandas 3.0.3. pip check found no broken requirements. The unchanged unittest suite passed 311 tests in 17.528 seconds. Initial project plus external storage was 330,410,226 bytes. Zero new dependencies, dataset copies, retained states, actual-data fits or evaluations. CPU only, ₹0.

## Decision

The public supervised stream lacks aligned patient tokens. The [roadmap](implementation-roadmap.md) makes an approved training-only interface and synthetic tests prerequisites for grouped selection. No workaround was used. The [46-fit proposal](scientific-experiment-protocol.md) awaits review, including the sensitivity analysis, independent selection rules and seed-42 retention. No model results or clinical claims are available from this task.
