# M15 Task 08 — Optional research visualizations

Monish · Peer reviewer Nishanth · Base 085e94a02809ce83bff0c8f029e6856d50eb1d57

## Optional scope review

BC4 Merkle proof verification duration and RE3 disk storage growth now accept provisional display inputs. PR-AUC rendering passed tests for average precision and trapezoidal integration. Finalized transaction throughput and API latency percentiles remain deferred. No network, proof processing, monitoring, backend or dependency changes.

## Interpretation

- BC4 uses the existing LedgerOverhead point plot and shared Visualization shell. The administrator explorer and administrator audit analytics accept explicitly authorized observations only. Depth and optional sibling-hash count are distinct nonnegative safe integers. Each attempt retains its outcome. Seconds become milliseconds through Task 03 validation. Genuine zero is valid. Incomplete timings are withheld. Failed checks may exit early. Unknown status remains unknown. Elapsed time cannot prove verification success.
- A single proof run may omit its algorithm. Multiple runs require distinct experiment labels and matching scheme, supplied algorithm, timing definition, source, workload, configuration, validators, window, sample count and scope. The shared axis uses the largest valid duration. The declared sample count covers attempts.
- RE3 uses DiskGrowth in ResourceTrends with the shared Bars renderer. Negative changes extend left of zero and positive changes right. The exact signed change and absolute end size are both in the table. Byte values must be safe integers. End sizes cannot be negative. Missing or explicitly undefined readings remain distinct. Increasing, nonoverlapping elapsed millisecond intervals are sorted. No intervals, totals or endpoint differences are inferred.
- Categories are Frontend, Project, Blockchain, Dependencies, Generated artifacts and Cache. Logical file length and allocated disk space are separate bases. Comparisons require distinct experiments and matching category, scope, basis, baseline, definition, source and interval boundaries. Never sum overlapping footprints.
- Only a complete overall logical footprint with a measured final end size qualifies for a policy comparison. Frontend uses 700 MB and Project uses the 3 GB target and 4 GB working limit in decimal units. The separate 1 GB safety buffer applies to free space. No growth bar represents a limit.
- Limits are 500 observations per series, four comparable runs per metric and eight panels per view. Oversized optional inputs receive feedback without truncation.

## Access and limitations

Production remains disconnected. Operational disk views require administrator context. Hospital research panels require a matching study, partition, local or authorized global scope and explicit release approval. Dedicated host, path and proof payload fields are never rendered. Storage labels containing path separators are rejected. Future services must authorize requests and supply public labels. These display checks cannot establish authenticity. N11, N12, N14, N15, G03, G07 and G08 remain dependencies.

## Verification

Node passed all 155 tests including ten new tests. Vite 8.4.6 transformed 102 modules in 457 ms. JS was 370.97 kB (115.65 gzip), CSS 44.13 kB (9.64 gzip).

Chrome passed 140 workflow and 49 targeted checks. Production preview and isolated synthetic stationery views ran at 320, 375, 768, 1024, 1280 and 1440 px. Checks covered focus visibility, keyboard scrolling, expandable details, scoped headers, captions, SVG sizes, zero lines, reduced motion and document overflow. Both runs reported zero warnings, errors and external HTTP requests. Manual screen reader verification remains pending.

Temporary PNGs outside Git use M15-08-explorer, M15-08-monitor, M15-08-live (analytics) and M15-08-synthetic at 375 and 1440 px. Production JS contained none of the scanned fixture markers.

## Storage in bytes

| Area | Before | After build before report and publication |
| --- | ---: | ---: |
| Project | 62718869 | 62742178 |
| Frontend | 61984285 | 62007594 |
| Source | 343651 | 352929 |
| Tests | 78616 | 86656 |
| dist | 534693 | 540684 |
| Git | 707460 | 707460 |
| node_modules | 60817233 | 60817233 |
| Shared npm cache | 926692515 | 926692515 |

D drive had 69211136000 bytes free after verification. The execution handoff includes final post-publication sizes and commit identity.
