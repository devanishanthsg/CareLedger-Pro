# M01 Task 03B | Processed Cleveland acquisition

Monish authorized acquisition and integrity checks. Nishanth's peer review remains pending. This entry covers study H in the [acquisition plan](dataset-acquisition-plan.md).

## Attribution and scope

Janosi, A., Steinbrunn, W., Pfisterer, M., & Detrano, R. (1989). Heart Disease. UCI Machine Learning Repository. [DOI 10.24432/C52P4X](https://doi.org/10.24432/C52P4X). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No changes made. Preserve credit and license links and identify any future changes.

[UCI metadata](https://archive.ics.uci.edu/dataset/45/heart+disease) reports 303 records and 13 predictors. The processed Cleveland file has no header. The first record contained 14 comma-separated fields. The order below comes from UCI. No header was inserted.

`age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, num`

## Reproducible checks

On 2026-12-27 at 16:56:04 UTC, curl.exe fetched [processed.cleveland.data](https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data) directly over HTTPS. No archive or other cohort was downloaded. The transfer and file both measured 18,461 bytes. No member size was assumed from the collection listing. Renaming the temporary download in place preserved its hash.

SHA-256 of the original file: `A74B7EFA387BC9D108D7D0115D831FE9B414B29AE7124F331B622B4EFA0427C8`

Publisher digest comparison: Not available.

The fingerprint supports local repeatability without independently authenticating the publisher. Compare the retained file length and PowerShell Get-FileHash output with the [manifest](heart-disease-acquisition-manifest.json) before reuse. If either changes, stop and investigate before replacing anything.

One original remains under raw/heart-disease/uci-cleveland in the external data root. The [diabetes manifest](diabetes-acquisition-manifest.json) size and hash matched during acquisition. Combined external storage is 22,756,612 bytes. Keep both datasets off Git, aggregation servers and external AI services.

## Limits on use

Preserve missing markers and raw num values. The proposed contrast groups 1–4 as recorded disease against 0 as absence. No mapping, imputation, profiling or training occurred. Record counts and outcome vocabulary await audit.

This small cohort may yield sparse classes across three simulated clients. Check class support before partitioning. Define the prediction time and review the availability of test-derived fields, especially ca and thal, to avoid using information from the diagnostic workup unavailable at that time. This pilot offers no clinical validation.
