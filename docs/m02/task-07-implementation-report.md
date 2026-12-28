# M02 Task 07 | Integrated verification

Owner Monish · peer reviewer Nishanth (pending). Baseline 7e66dbbdb24732c6e8c069732395516900f0b738 on feature/ml-m02-data-preprocessing. See [closeout](module-completion-report.md), [reproduction](reproduction-guide.md) and [handover](m03-handover.md).

## Results from original files

The full result of eligibility.run matched the [Task 04 summary](eligibility-summary.json). The verified session reproduced [M02-05.1](partition-manifest.json) using eligibility M02-04.1, seed 42 and seven shuffled stratified group folds. Test is fold 0, validation fold 1 and training folds 2–6.

| Study | Source | Excluded | Eligible | Negative | Positive | Train | Validate | Test | Width |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Diabetes | 253,680 | 4,631 | 249,049 | 213,703 | 35,346 | 177,891 | 35,579 | 35,579 | 21 |
| Cleveland | 303 | 0 | 303 | 164 | 139 | 216 | 43 | 44 | 13 |
| Readmission | 101,766 | 11,064 | 90,702 | 80,648 | 10,054 | 64,786 | 12,957 | 12,959 | 46 |

Totals derived from the nine measured views give 242,893 training, 48,579 validation and 48,582 testing observations, or 340,054 overall. Studies remain separate. Each eligible position occurred once. Both classes were present everywhere. All nine pairwise source-group intersections and three independent patient intersections were zero. All six held-out fit requests were rejected before callback execution. Projected fields excluded targets, local keys, eligibility disposition and grouping or membership metadata. No real-data fit or parameter computation occurred.

## SHA-256 evidence

All four source files matched their acquisition manifests. Replay matched these aggregate assignment digests. The file digest below refers to the unchanged frozen manifest itself.

| Object | SHA-256 |
| --- | --- |
| Original diabetes | `a971809d0786d2d7d7f6070f83dfe8af9d860ea33a79e0e2701c8a49f78f9861` |
| Original heart | `a74b7efa387bc9d108d7d0115d831fe9b414b29ae7124f331b622b4efa0427c8` |
| Original readmission | `0689e7ec031237dc63031b938805c48377748761a3b26acab621567afa24df97` |
| Original mapping | `f1bb82b471cb34649352597572c9b1fb00bd27f77b9f5a22a03dc3eb1039749e` |
| Assignment diabetes | `5645d576436014944c95b9a6a8945bbdc4d6753fbc0b5ddb5826956f6f31ca66` |
| Assignment heart | `0fdd849c01877e1cbd9607a91939065457df738860737a826660e1deeed32abd` |
| Assignment readmission | `74cf0342c949d9ec78611af4f5c475af29d10d2ac9e208e8dd92c8b9af9b7bf5` |
| Manifest | `A3A783A92FB94E72C8BD1AF98F1153CDBA263D24767765CFCDA15F6CD53DDD0A` |

## Tests and measured time

The unchanged baseline passed 112 tests in 0.688 s. Final discovery passed 117 in 1.869 s. The [five new tests](../../tests/test_preprocessing_integration.py) redirect source locations and trust anchors to generated fixtures, exercising the existing algorithms without the external datasets. They cover full replay, retention and exclusion, missing strings, no new output files, training-only fit and immutable apply across extreme held-out changes, invalid schema, stale source and tampered manifest. The synthetic estimator API smoke check from Task 02 is unchanged.

On CPU the integrated run took 316.032 s. Eligibility used 16.829 s. One verified session and its access checks used 299.202 s including 249.659 s setup and replay. No second real-data partition allocation. Runtime excludes interpreter startup. Peak RAM was not measured.

Existing CPython 3.14.6 environment reused. pip check found no broken requirements. Initial repository 287,328,335 bytes including the 228,376,991-byte environment, plus 41,918,542 external bytes. No new packages, healthcare copies, derived membership files or model artifacts. Cost ₹0. Final Git hashes, storage and post-publication integrity checks belong in the execution response.
