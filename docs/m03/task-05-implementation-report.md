# M03 Task 05 · Hospital readmission verification

Monish · Nishanth review pending. Verified local and remote feature/ml-m03-feature-engineering at 2c9eb7460d55f6c7ebee02e8598a1e87dd1a69d1. See [rationale and reproduction](readmission-feature-specification.md), [aggregate evidence](readmission-feature-verification.json) and [synthetic tests](../../tests/test_readmission_features.py).

## Engineering checks

- Existing ML environment, pip check clean. Baseline 198 tests in 4.081 s. Extended suite 217 in 5.435 s, OK. The 19 additions include repeated encounters, same-row label checks, fixed laboratory channels, digest replay, three-client parity and no persistence.
- Four source hashes matched. M02-04.1 and M02-05.1 seed 42 preserved. Manifest SHA-256 A3A783A92FB94E72C8BD1AF98F1153CDBA263D24767765CFCDA15F6CD53DDD0A. Assignment matched the pinned digest in the evidence file.
- 101,766 original encounters less 11,064 exclusions yielded 90,702 encounters across 65,044 patients. M02 replay verified zero patient intersections. Both specifications retained 80,648 negatives and 10,054 positives without invalid or nonfinite vectors.
- Single CPU session initialization 252.323 s, minimal verification 24.642 s, expanded 29.158 s, total 306.127 s. Initial project bytes 287,544,415 including environment and Git. External data 41,918,542 bytes. No new dependencies, training or persistent feature data.

## Review priorities

Of 12,959 test encounters, 12,759 matched training encodings in the minimal condition and 1,025 in the expanded condition. The minimal condition has little coverage of unseen patterns for evaluation. Shared patterns across distinct patients do not establish duplication. No post-audit changes to membership or predictors. Review repeated-measure dependence, demographic and access proxies, discharge availability and follow-up before comparative claims. Diagnosis count remains withheld. Engineering verification carries no clinical or scientific sign-off.
