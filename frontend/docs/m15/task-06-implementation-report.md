# M15 Task 06 — Blockchain overhead visualizations

Monish · Peer reviewer Nishanth · Base 1ca9c86a6bafd9eb2eec9844720eb640bfdd3d8f

## Evidence and interpretation

Blockchain Explorer and Research Analytics → Audit overhead remain disconnected. LedgerOverhead displays only explicitly authorized evidence. Its internal props are provisional. Genuine evidence still requires N09–N15, G03 and G07.

- TimingPoints uses the existing ScoreTrack SVG marker on a zero-based axis ending at the largest supplied timing within each panel. Compare numbers across panels, not marker positions. Task 03 validates elapsed seconds or milliseconds and converts seconds to milliseconds. Zero stays zero. Missing values are unavailable.
- Transaction confirmation measures submission to finality. Only supplied confirmed observations contribute timing points. Submitted, accepted, failed, pending and timed-out attempts have separate labels without timings. Supplied Median, P95 and P99 must be ordered and refer to the same positive confirmed count, documented interval and observed method. No percentile is estimated. Individual observations can cover a subset of the confirmed sample.
- Audit record verification, integrity validation and explicitly defined audit checks use separate operation panels. Failed durations retain their failure label. Incomplete spans have no plotted duration. Timing cannot prove integrity.
- Model hash verification sorts points by exact nonnegative safe integer artifact bytes. Require algorithm identifier and matching configuration. An absent outcome is unknown. The UI performs no hashing and makes no model quality claims.
- StorageSteps uses block height. Absolute ledger bytes must be nonnegative safe integers. Signed changes are separately supplied in the table. No conversion or delta estimation is applied. Duplicate heights invalidate a panel. Steps join consecutive measured heights only. Cleanup and decreases are permitted. Project and drive sizes are unrelated to this chart.

Each panel defines one experiment, source, operation, timing or storage definition, validator configuration, workload, interval, elapsed window and sample count. Conflicting observation metadata withholds the panel. Verification counts match checks and storage counts match measured snapshots. The browser cannot establish the truth of supplied provenance, statistics or finality.

## Access and presentation

Explorer remains administrator-only. Analytics requires matching study, partition and permitted scope. Hospitals can view only explicitly approved latency summaries without point records in their own or authorized global scope. A future backend must enforce authorization before sending any evidence. Legacy analytics timings cannot bypass the new validator. No new throughput or Merkle proof charts, backend changes, exports, browser persistence or network requests.

Shared Visualization provides source, legend, scoped numerical tables and expandable measurement details. SVG is redundant with the table. Status is written in text. No animation was added.

## Verification

Node passed 137 of 137 tests, including nine new cases. Vite 8.4.6 transformed 96 modules in 436 ms. JS was 358.76 kB (111.57 gzip), CSS 43.64 kB (9.60 gzip).

Chrome passed 140 existing workflow and 43 targeted checks. Production preview and an isolated synthetic stationery module ran at 320, 375, 768, 1024, 1280 and 1440 px. Checks covered keyboard focus, expandable details, table scrolling, captions and headers, point and step counts, SVG sizing, reduced motion and document overflow. Both runs logged zero warnings, errors or external HTTP requests. Manual screen reader verification remains pending.

Temporary PNGs outside Git use M15-06-explorer, M15-06-live (analytics) and M15-06-synthetic with 375 and 1440 suffixes. The production JS scan found no tested fixture markers.

## Storage in bytes

| Area | Before | After build before report and publication |
| --- | ---: | ---: |
| Project | 62614617 | 62641040 |
| Frontend | 61924920 | 61951343 |
| Source | 321482 | 332989 |
| Tests | 64452 | 71676 |
| dist | 520296 | 527988 |
| Git | 662573 | 662573 |
| node_modules | 60817233 | 60817233 |
| Shared npm cache | 926692515 | 926692515 |

D drive had 69211299840 bytes free after verification. The execution handoff includes the final hash and post-publication measurements.
