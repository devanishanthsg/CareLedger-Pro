# M10 Task 01 | Architecture report

Monish · independent review assigned to Nishanth

The clean local M09 branch matched the official GitHub tip a053b754d27b1a69498ee376b1efd0e13fc511d2. Verified ancestry through M01–M09, including M08 at 5e0c1b10e4ff8680f7cf6e5f31019438c2971262, and checked remote M13–M15 references. Both historical manifests matched Git. Reconciled 26 M08 entries, 18 prior M09 publication files and four M09 closure entries. Created feature/ml-m10-global-model-management directly from M09 after confirming absence locally and remotely.

## Deliverables

- [Architecture](architecture.md) separates the proposed single-writer prototype from MySQL authority, records responsibilities, open agreements and a five-task roadmap.
- [Lifecycle](model-lifecycle-specification.md) covers five supported profiles, version zero, identity, candidate evidence and advancement.
- [Artifact integrity](artifact-and-integrity-specification.md) covers canonical bytes, contribution provenance, staging, retrieval, distribution and recovery.
- [Verification plan](verification-plan.md) specifies 25 future checks. No lifecycle experiment was run.

## Regression and constraints

Existing ML environment, CPU only, fail-fast unittest discovery with call profiling. Ran 437 tests in 70.528 s. 436 passed, zero failures or errors and one intentional skip, NumericalMatrix.test_matrix_once. The M08 opt-in was absent. The M09 experiment runner remained outside discovery. Existing legacy synthetic numerical unit tests were authorized.

Ordinary regressions made 51 direct aggregation calls (39 successes and 12 expected rejections) and 42 verification calls (three successes and 39 expected rejections). Verification included 32 nested aggregation calls (28 successes and four expected rejections). These are regression calls only. Historical matrix evidence was preserved.

Baseline project storage was 331,146,083 bytes including the existing environment. The shared pip cache was 92,884,866 bytes separately. External sizing used directory metadata only. Final publication and storage measurements accompany the execution report.

No genuine records, private evidence or receipt contents were read. No new research fits, evaluations, artifact files, lifecycle implementation, registry writes, services, dependencies or shared contract changes. Approval is pending for the proposed identities, storage guarantees, provenance format and integration rules. Task 02 and M11 remain outside scope.
