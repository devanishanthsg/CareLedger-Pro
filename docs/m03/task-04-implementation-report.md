# M03 Task 04 · Heart features and supervised access

Monish · Nishanth review pending. Verified feature/ml-m03-feature-engineering at 6a7970609f81b99dd7a52a63bf0685c34b8261b8 locally and remotely. See [study specification](heart-feature-specification.md), [public access and reproduction](supervised-access-refinement.md), [aggregate evidence](heart-feature-verification.json) and [synthetic tests](../../tests/test_heart_features.py).

## Verification

- Existing environment passed pip check. Baseline 175 tests in 2.646 s. Final 198 in 4.434 s, OK. Added 23 tests including differently distributed synthetic clients, strict projections, tampering, alignment, diabetes migration and fit restrictions.
- One session replayed M02-04.1 and M02-05.1 with seed 42. Four source fingerprints matched. Frozen manifest SHA-256 A3A783A92FB94E72C8BD1AF98F1153CDBA263D24767765CFCDA15F6CD53DDD0A unchanged. Heart assignment matched 0fdd849c01877e1cbd9607a91939065457df738860737a826660e1deeed32abd.
- Both heart designs yielded 303 finite vectors and aligned labels, 164 negative and 139 positive. Training 117/99, validation 23/20, testing 24/20 negative/positive. No excluded or dropped records. The immutable source retains all six markers.
- Intake had 207/42/44 unique vectors. Four of 43 validation observations and seven of 44 testing observations matched training. One shared validation/testing pattern. All 303 expanded vectors were distinct. No selection or split changes followed this audit. Neither design establishes person-level independence.
- Compared the migrated diabetes report to the [published Task 03 evidence](diabetes-feature-verification.json) excluding timers. All fields matched, including assignment, both digests, overlap and 177891/35579/35579 observations in both designs.
- CPU execution 319.084 s total including 245.495 s session setup, 0.390 s per heart design and 72.806 s diabetes verification. Initial storage 287,491,017 project bytes plus 41,918,542 external bytes. No new dependency, model, record output or persisted vectors.

Review clinical chronology, sampling uncertainty and overlap independently before comparative claims. No scientific sign-off or clinical validation implied.
