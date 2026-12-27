# M02 Task 02 | Environment setup and verification

Monish authorized one isolated environment and nine exact versions. Nishanth's independent review is pending. Base commit 0643b21a24e618ef5bb30723af1d23bfe9727b14 on feature/ml-m02-data-preprocessing. No existing project environment was found. The root ignore rule /.venv-ml/ was verified before creation and again against installed files.

The [verification record](environment-verification.md) lists all wheel filenames, digests and reproduction steps. The offline dry run selected only the approved pins. The offline installation enforced hashes, rejected source builds and skipped bytecode compilation. No interpreter or global dependency changes. Cost ₹0.

## Results

- Bundled pip 26.1.2 reported “No broken requirements found.”
- All seven environment tests passed in 37.229 seconds including version and import checks, DataFrame CSV parsing, array arithmetic, a vector norm, standardization and a synthetic linear regression API check.
- All 16 existing M01 synthetic tests passed in 0.182 seconds.
- No model was saved. Healthcare files were read only for checksum verification. No ingestion, preprocessing, partitioning or healthcare training occurred.

## Original file SHA-256

Each digest below matched the acquisition manifest before and after verification. Originals remained outside Git.

| File | Before and after |
| --- | --- |
| diabetes_012_health_indicators_BRFSS2015.csv | `A971809D0786D2D7D7F6070F83DFE8AF9D860EA33A79E0E2701C8A49F78F9861` |
| processed.cleveland.data | `A74B7EFA387BC9D108D7D0115D831FE9B414B29AE7124F331B622B4EFA0427C8` |
| diabetic_data.csv | `0689E7EC031237DC63031B938805C48377748761A3B26ACAB621567AFA24DF97` |
| IDS_mapping.csv | `F1BB82B471CB34649352597572C9B1FB00BD27F77B9F5A22A03DC3EB1039749E` |

## Logical bytes

Starting repository 58,756,442 plus originals 41,918,542. Bootstrapped environment 12,365,906 and installed environment 228,376,991, below the planned estimate. Maximum observed wheel directory 68,632,563, removed after successful tests. Default pip cache remained 92,884,866 before and after. Transient system temp peaks were not continuously sampled. The installed environment is already included in recursive repository storage measurements. The publication response records final Git and post-commit storage evidence.

This verifies the local runtime only. The next proposed task is immutable ingestion and schema validation under separate authorization.
