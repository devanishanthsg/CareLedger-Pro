# M09 Task 02 | Implementation report

Monish · peer review pending with Nishanth

The existing M09 branch matched origin at 2a27ffbb50b9d886a2a936be2df11a97e1024704 with direct M08 parent 5e0c1b10e4ff8680f7cf6e5f31019438c2971262. Verified M01–M08 ancestry, M13–M15 remote references, 26 M08 manifest hashes and the four original M09 documents. Task 01 recorded 399 tests with 398 passing and one skip.

## Delivered

The [admission component](../../federated_learning/admission.py) implements independent expectations, complete-state validation, count and quorum enforcement and detached snapshots. The [contract](contribution-admission.md) defines the caller boundary and future revalidation. No changes to M08, Task 01 evidence, shared contracts or runtime dependencies.

## Regression evidence

The existing ML environment ran python -B -m unittest discover -s tests -f. Discovery ran 414 tests in 60.243 seconds, 413 passed, zero failures and errors, one intentional skip. The exhausted NumericalMatrix.test_matrix_once remained disabled. Ordinary legacy synthetic regression fits were authorized.

The [15 new test methods](../../tests/test_federated_admission.py) cover the 31 requested scenarios through fixtures, loops and subtests.

| Requested cases | Evidence |
| --- | --- |
| 1–5 | Full, explicitly partial, unauthorized partial, singleton and empty submissions |
| 6–10 | Unknown, unexpected and repeated sites, duplicate operation, session and round mismatches |
| 11–15 | Wrong task, feature, parent version, digest, policy and common wrong parent |
| 16–20 | Shape, dtype, finiteness, malformed canonical bytes, revision, class order, size and fingerprint |
| 21–25 | Strict counts, expected counts, inclusive ceiling and overflow, accounting, failed and pending status |
| 26–31 | Stable site order, unchanged inputs, defensive snapshots, invalid mixed batch, identical states and all five profiles |

Additional checks cover invalid trusted rosters, incompatible carriers, delta rejection and revalidation of forged snapshots. Synthetic fixtures do no fitting. No private data or receipt contents, genuine replay, new training experiments, validation, reserved testing, aggregation or global replacement were required.

## Resources and next boundary

Baseline project size 330,974,987 bytes including the existing environment. External size measured by directory metadata only. No installations, new artifacts or services. Final publication and size measurements are in the execution report. Internal numerical work awaits a separate Task 03 instruction. Backend trust and independent review remain outstanding.
