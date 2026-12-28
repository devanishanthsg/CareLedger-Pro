# Reproducing M02 on Windows

Use the reviewed M02 branch or its verified commit, the [existing environment](environment-verification.md) and the four immutable originals in their [manifest locations](../m01/dataset-acquisition-plan.md). The environment is not tracked. Missing environment or data requires separate setup authorization. Do not install, regenerate or rewrite anything as part of verification.

## 1. Check inputs from the repository root

```powershell
$py = '.\.venv-ml\Scripts\python.exe'
$data = 'D:\CareLedger-Pro-data'
git status -sb
git remote get-url origin
git rev-parse HEAD
git ls-remote --heads origin feature/ml-m02-data-preprocessing
& $py -B --version
& $py -B -m pip --disable-pip-version-check check
Get-FileHash -Algorithm SHA256 docs/m02/partition-manifest.json
& $py -B -c "import sys; from machine_learning.preprocessing.ingestion import sources,fingerprints; print(fingerprints(sources(sys.argv[1])))" $data
```

Check for a clean tree and matching local/remote tips. Compare the frozen file hash and four source digests with the [verification record](task-07-implementation-report.md). Preserve the exact checkout bytes of the frozen file. Stop on unexpected changes, nonzero exit or mismatch.

## 2. Synthetic suite

```powershell
& $py -B -m unittest discover -s tests -v
```

Expect 117 passing tests at the Task 07 revision. Temporary synthetic fixtures require normal writable temporary storage. They need no external healthcare data. The existing environment smoke test exercises a tiny synthetic estimator API only. No healthcare training is part of this procedure.

## 3. Real-data verification

Use aggregate-only output. Do not redirect row streams, labels or memberships into files. This sequence compares eligibility to the pinned summary and replays partitions only once inside verify_access.

```powershell
& $py -B -c "import sys,json; from machine_learning.preprocessing import eligibility as e, partitioning as p; a=e.run(sys.argv[1]); assert a==json.loads(p.FROZEN.with_name('eligibility-summary.json').read_bytes()); print({k:(v['source'],v['included'],v['excluded'],v['binary']) for k,v in a['cohorts'].items()})" $data
if ($LASTEXITCODE) { throw 'Eligibility verification failed' }
& $py -B -m machine_learning.preprocessing.boundaries $data
if ($LASTEXITCODE) { throw 'Partition access verification failed' }
```

Use ordinary Python without optimization for the comparison assertion. Eligibility checks the sources, schemas, mappings, original labels, disposition rules and exclusions. The boundary command regenerates group-aware assignments locally, verifies the complete [frozen manifest](partition-manifest.json), checks held-out fit rejection and streams the nine permitted views. Compare counts and digests with the [report](task-07-implementation-report.md). Timings vary. Do not run the standalone partitioning command again unless diagnosing replay.

Repeat the hash and Git status checks from step 1 afterwards. Stop on discrepancy. Do not change the eligibility policy, seed or membership to make a check pass. Preserve aggregate diagnostics only and refer discrepancies to both owners. For a separately requested field-level audit, the validation module accepts the same data root. It does not replace the frozen session.
