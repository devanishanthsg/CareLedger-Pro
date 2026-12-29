# M09 Task 03 | Numerical implementation report

Monish · peer review pending with Nishanth

The clean original M09 baseline e7ef4b7f226937d78f9e0a75ea8177b8364255c3 matched origin. Its parent was Task 01 at 2a27ffbb50b9d886a2a936be2df11a97e1024704, following M08 at 5e0c1b10e4ff8680f7cf6e5f31019438c2971262. At resumption only the two original uncommitted Task 03 Python files were present. Historical checks covered 26 M08 manifest entries and eight M09 Task 01–02 files.

## Correction and results

The first fail-fast run stopped after 177 tests in 6.418 s with one failure in test_subnormal_rounding. The exact mean was 1.5 units of the smallest positive binary64 value. The engine correctly returned two units. Comparing that rounded value directly to the exact fraction under the general tolerance incorrectly rejected unavoidable rounding.

After explicit approval, only the test reference changed. The [numerical contract](numerical-aggregation.md) details the separate exact subnormal check. General tolerances and prior assertions remain. A new method exercises nine analytical cases with both signs, including midpoints, exact identities, cancellation and the smallest normal boundary. No production correction was needed.

| Post-correction run | Discovered | Passed | Failures | Errors | Skips | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Targeted numerical tests | 14 | 14 | 0 | 0 | 0 | 3.233 |
| Full discovery including targeted tests | 428 | 427 | 0 | 0 | 1 | 43.906 |

Both used the existing ML environment with python -B -m unittest discover -s tests -f. The targeted run added -p test_federated_aggregation.py -v. The M08 matrix flag was absent. NumericalMatrix.test_matrix_once remained the sole intentional skip. Ordinary legacy regression fits were allowed.

## Coverage of the 33 requested scenarios

- 1–9. Equal and unequal counts, three sites, authorized pair, isolated singleton, zeros, negative and fractional coefficients, independent bias.
- 10–16. Identical canonical states, fixed site order, all six permutations, count-only weights, rejected epoch and visit changes, extreme imbalance and inclusive total ceiling.
- 17–24. Finite extremes, overflow-safe means, exact cancellation residual, subnormal rounding, float64 dimensions, finiteness and convex bounds.
- 25–30. Input bytes, parent association, immutable output, forged and stale snapshots, invalid mixed batch and quorum denial.
- 31–33. All five supported profiles, independent rational oracle and repeated canonical fingerprints.

All fixtures were synthetic. No private evidence, genuine records, genuine replay or aggregation, research optimization, holdout evaluation, global replacement, persistence or new dependencies. Pre-task combined storage was 331,011,661 bytes including the environment. Final storage and publication evidence accompany the execution report.

## Next boundary

Task 04 should independently verify integrated candidate handling, provenance association, repeatability and rejection behavior across profiles and participation policies. Backend trust, signing, durable deduplication and registry decisions remain separate. No Task 04 or M10 implementation is included.
