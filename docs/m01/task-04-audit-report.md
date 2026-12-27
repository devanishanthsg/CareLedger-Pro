# M01 Task 04 | Local read-only audit

Monish authorized the preliminary audit. Nishanth's review remains pending. Baseline c4bd763c6d86981b3405858708d683d967b0c53c on feature/ml-m01-dataset-selection.

From the repository root, pass the external directory containing raw/ as DATA_ROOT. Use Python 3.11+ with the standard library.

```text
python -B -m unittest discover -s tests -p test_data_audit.py -v
python -B machine_learning/data_audit.py DATA_ROOT
```

Python 3.14.6 ran 16 isolated synthetic tests successfully in 0.270 s. The successful source run took 7.9605 s including both hash passes. Initial setup attempts stopped before scanning because of the root argument and digest letter case. The CLI now documents the parent directory and the verifier accepts either hexadecimal case.

The [summary](dataset-audit-summary.json) records all four before/after SHA-256 pairs. Every hash matched its acquisition manifest. The script streams one source at a time with in-memory record digests and local grouping keys. It emits aggregate JSON only. Reruns may differ in elapsed seconds. Inspect dimension flags, malformed and unexpected counts before accepting a run. A hash or parse failure blocks publication of aggregate output.

All dimensions matched. See [quality findings](dataset-quality-report.md) for distributions and limitations. No raw writes, derivative datasets, dependencies, preprocessing, partitioning or training. Initial repository size was 58,680,790 bytes and external originals occupied 41,918,542 bytes. No dataset staging space was needed. Cost ₹0.
