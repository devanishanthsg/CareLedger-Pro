# M03 Task 03 · Diabetes verification

Monish · Nishanth review pending. Base fa700e158d8690d75c40265da70bbdc9448b0711 on feature/ml-m03-feature-engineering. See [source decisions and reproduction](diabetes-feature-specification.md) and [aggregate evidence](diabetes-feature-verification.json).

## Integrity and execution

- Python -B -m unittest discover -s tests -v in the existing ML environment. Baseline 153 in 1.714s. Final 175 in 2.850s, OK. [22 synthetic tests](../../tests/test_diabetes_features.py) include three-client parity for each design, digest replay, source tampering and same-row label alignment.
- Verified M02-04.1, M02-05.1 and seed 42. Frozen manifest SHA-256 A3A783A92FB94E72C8BD1AF98F1153CDBA263D24767765CFCDA15F6CD53DDD0A. All four sources matched. Assignment pin matched the JSON report.
- Of 253,680 source records, 4,631 prediabetes records were excluded. Both specifications produced 249,049 finite vectors each, with 213,703 negative and 35,346 positive labels. Training 177,891, validation 35,579, testing 35,579. No dropped eligible rows.
- One CPU session took 292.132 s including replay and setup 244.643 s. Within the shared pass, transformation and counting took 13.182 s minimal and 19.280 s expanded. Remaining time includes validation, streaming and reporting. No training, balancing, fitting, new dependencies or persisted rows.
- Initial project 287,452,201 bytes including environment and Git. External sources 41,918,542 bytes. Final storage and remote verification recorded after publication.

## Scientific review required

Training patterns recur in 35,557 validation and 35,551 testing observations under minimal, and 34,555 and 34,575 respectively under expanded. Shared test exposure is 99.92% and 97.18%. Original predictor-group separation survives but reduced representations have limited novelty. This constrains claims about generalization to unseen patterns. Common survey responses can belong to different people. Neither duplicate identity nor leakage is established.

Nishanth should review this limitation, demographic sensitivity, reverse causation and future comparative claims. No performance evaluation or post-audit feature or partition changes. Any new split needs separate approval and versioning. Review the private M02 adapter dependency before supervised use.
