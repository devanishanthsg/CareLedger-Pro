# M02 | Shared CPU environment proposal

Observed CPython 3.14.6, Windows AMD64, standard GIL build (Py_GIL_DISABLED = 0). Keep this interpreter. Propose one isolated local environment outside Git for all three studies, separate from backend and frontend tooling. No alternate interpreter, source builds, optional extras or GPU packages. No environment created or packages installed in Task 01.

## Candidate resolution

Official PyPI release metadata checked for Python constraints, active Windows dependencies and non-yanked wheel files. Links lead to exact release metadata. The first four wheels use cp314-cp314-win_amd64. The remaining five are platform-independent Python 3 compatible wheels.

| Proposed release | Applicable requirements or role | Compressed bytes |
| --- | --- | ---: |
| [pandas 3.0.3](https://pypi.org/pypi/pandas/3.0.3/json) | Python ≥3.11, NumPy ≥2.3.3 on 3.14, python-dateutil ≥2.8.2 and tzdata on Windows | 9876755 |
| [numpy 2.4.6](https://pypi.org/pypi/numpy/2.4.6/json) | Python ≥3.11, satisfies all three NumPy constraints | 12450334 |
| [scikit-learn 1.8.0](https://pypi.org/pypi/scikit-learn/1.8.0/json) | Python ≥3.11, NumPy ≥1.24.1, SciPy ≥1.10, joblib ≥1.3 and threadpoolctl ≥3.2 | 8096518 |
| [scipy 1.17.1](https://pypi.org/pypi/scipy/1.17.1/json) | Python ≥3.11, NumPy ≥1.26.4 and <2.7 | 37290984 |
| [joblib 1.5.3](https://pypi.org/pypi/joblib/1.5.3/json) | Python ≥3.9, scikit-learn runtime | 309071 |
| [threadpoolctl 3.6.0](https://pypi.org/pypi/threadpoolctl/3.6.0/json) | Python ≥3.9, scikit-learn runtime | 18638 |
| [python-dateutil 2.9.0.post0](https://pypi.org/pypi/python-dateutil/2.9.0.post0/json) | Requires six ≥1.5, supports 3.14 per metadata | 229892 |
| [six 1.17.0](https://pypi.org/pypi/six/1.17.0/json) | python-dateutil runtime | 11050 |
| [tzdata 2026.2](https://pypi.org/pypi/tzdata/2026.2/json) | Windows time-zone database for pandas | 349321 |

The proposed versions satisfy the declared base requirements. Metadata compatibility does not prove runtime compatibility. Later, with installation authorization, recheck interpreter tags, release advisories, hashes and binary availability. Review a binary-only resolver dry run before installation. Stop on extra or changed dependencies, missing wheels or budget pressure. Lock all direct and transitive versions and artifact hashes. Verify installed requirements, import versions, synthetic array and table operations, and the M01 regression suite. Keep reviewed lock metadata and record actual storage delta. Do not deserialize untrusted artifacts.

## Resource forecast

PyPI lists 68,632,563 compressed bytes in total. No wheels downloaded. For budgeting estimate 300–550 MB installed including environment overhead, based on roughly four to eight times compressed size. Reserve another 250 MB for installer staging and incremental caches. These are planning allowances, not measurements or guarantees. Prefer no persistent download cache for a one-time install. Measure shared cache growth separately and count incremental use once. Never clear existing caches.

The 500 MB data and artifact envelope includes 41,918,542 original bytes. Propose up to 250 MB for derived data, 150 MB for models and fitted state and 50 MB for manifests, diagnostics and temporary outputs combined. This leaves 8,081,458 bytes of margin. Reuse local partition references instead of materializing repeated full copies. Check peak temporary usage before every run.

At the starting repository size of 58.72 MB, reserving 550 MB installed, 250 MB staging/cache and the full 500 MB envelope gives about 1.36 GB including the repository. Rebudget as other modules grow. Check all affected drives, including system temp, before installation. Preserve ≥1 GB free throughout, aim for 3 GB overall and never cross 4 GB. Cost ceiling ₹0.
