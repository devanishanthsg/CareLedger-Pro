# M01 Task 03A | Diabetes acquisition

Monish authorized acquisition of the three-class CSV only. Nishanth's peer review remains pending. Both are project co-owners. This record updates the acquisition status for study D in the [selection plan](dataset-acquisition-plan.md).

## Source and retrieval

Alex Teboul's [Diabetes Health Indicators Dataset](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset), version 1, derives from [CDC BRFSS 2015](https://www.cdc.gov/brfss/annual_data/annual_2015.html). The [publisher metadata](https://www.kaggle.com/api/v1/datasets/view/alexteboul/diabetes-health-indicators-dataset) reported CC0 Public Domain ([terms](https://creativecommons.org/publicdomain/zero/1.0/)), 253,680 responses and 21 predictors. The [file listing](https://www.kaggle.com/api/v1/datasets/list/alexteboul/diabetes-health-indicators-dataset) specified 22,738,151 bytes. The response count is publisher information only.

The [manifest](diabetes-acquisition-manifest.json) records the version-pinned request and both fingerprints. At 2026-12-27T16:50:08Z the single-file HTTPS download completed. The ZIP contained exactly one regular entry with the expected bare filename. No binary variant was acquired.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Temporary ZIP | 2,777,685 | `463B5430E1CEA3C518227F3179317F2E3C9CCD4F76FB7E7EA125BF87305AEE98` |
| Original CSV | 22,738,151 | `A971809D0786D2D7D7F6070F83DFE8AF9D860EA33A79E0E2701C8A49F78F9861` |

Publisher digest comparison: Not available.

These local fingerprints support repeat verification. They cannot independently authenticate the publisher. ZIP packaging may change even when CSV bytes remain identical.

## Verification and retention

The first line matched the expected ordered header with `Diabetes_012` followed by 21 distinct predictors. The unpacked member stream and extracted file had identical SHA-256 values. Extraction preserved original bytes without overwriting any file. The temporary ZIP was removed after verification. Combined staging and output occupied 25,515,836 logical bytes at peak, with no second extraction copy.

Keep one `diabetes_012_health_indicators_BRFSS2015.csv` under `raw/diabetes/brfss-2015-v1/` in the external data root. Existing Git exclusions cover repository data and dataset staging and raw paths. Never place the original in Git or send it to servers or AI services.

For a local recheck, run `Get-FileHash -Algorithm SHA256` on the retained CSV and compare with the CSV row above and the manifest size. Stop on any discrepancy, preserve the original and request review before reacquisition. Record new releases separately.

## Research boundary

All source records remain unchanged. The proposed primary comparison uses code 0 as reference and code 2 for reported diabetes. Exclusion of code 1 (prediabetes) is deferred. No row counts, label checks, profiling, preprocessing or training were performed. Audit dimensions and target vocabulary under separate authorization. Survey responses do not establish clinical validation.
