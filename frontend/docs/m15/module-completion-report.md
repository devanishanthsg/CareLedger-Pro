# M15 Research Visualization · Module completion

Owner Monish · Reviewer Nishanth

| Area | Status |
|---|---|
| Frontend implementation | Complete for 19 mandatory and 3 optional capabilities |
| Verification | 160 automated tests and 459 browser assertions passed. See [Task 09](task-09-implementation-report.md). |
| Peer review | Under peer review. Nishanth's decision remains pending. |
| Genuine measurement integration | Pending. No connected research source, scientific approval or production authorization. |

## Inventory reconciliation

The [original inventory](visualization-inventory.md) describes planned research questions. The following is the verified frontend coverage. Populated checks used isolated stationery fixtures only. Each fixture group was exercised at six widths and 200% zoom. The [handover](integration-handover.md) lists the remaining inputs and access decisions by ID.

| ID | Priority | Actual display | Evidence |
|---|---|---|---|
| ML1 | Mandatory | Accuracy dots | Verified · ML fixture |
| ML2 | Mandatory | Precision dots | Verified · ML fixture |
| ML3 | Mandatory | Recall dots | Verified · ML fixture |
| ML4 | Mandatory | F1-score dots | Verified · ML fixture |
| ML5 | Mandatory | ROC-AUC summary dots | Verified · ML fixture |
| ML6 | Mandatory | Count matrix with declared axes | Verified · ML fixture |
| ML7 | Mandatory | Matched method comparisons | Verified · ML fixture |
| ML8 | Optional | PR-AUC summaries | Verified · ML fixture |
| FL1 | Mandatory | Global score and loss lines | Verified · FL fixture |
| FL2 | Mandatory | Matched IID and Non-IID dots | Verified · FL fixture |
| FL3 | Mandatory | Round-by-site status grid | Verified · FL fixture |
| FL4 | Mandatory | Accepted FedAvg shares | Verified · FL fixture |
| FL5 | Mandatory | Communication volume bars | Verified · FL fixture |
| FL6 | Mandatory | Training duration bars | Verified · FL fixture |
| BC1 | Mandatory | Confirmation percentiles and observations | Verified · BC fixture |
| BC2 | Mandatory | Audit check duration | Verified · BC fixture |
| BC3 | Mandatory | Size-grouped model verification | Verified · BC fixture |
| BC4 | Optional | Proof depth and timing | Verified · optional fixture |
| BC5 | Mandatory | Ledger height steps | Verified · BC fixture |
| BC6 | Future | Finalized transaction throughput | Deferred |
| RE1 | Mandatory | CPU timeline | Verified · RE fixture |
| RE2 | Mandatory | Memory timeline and observed peak | Verified · RE fixture |
| RE3 | Optional | Signed disk change | Verified · optional fixture |
| RE4 | Future | API latency percentiles | Deferred |

## Differences to review

- ML1–5 and ML8 expose supplied scores, intervals and definitions through the table and provenance. Support counts, thresholds and prevalence still require upstream evidence. ML6 respects either declared axis order. ML7 does not infer a best model.
- FL1 shows one trajectory per panel. FL2 compares a matched pair at one checkpoint. FL5 separates transfer definitions into panels. FL6 uses duration bars rather than the planned points. These panels support observation-level reading without adding overlapping measurements.
- BC3 groups by exact size. BC5 uses height. RE1–2 use elapsed milliseconds. RE3 accepts supplied changes only. These are the implemented alternatives within the project brief.
- Several planning rows proposed administrator-only access. Later briefs allow scoped hospital summaries. Review the [release matrix](integration-handover.md) before any service integration. All release flags remain provisional.

## Peer review checklist

- [ ] Compare the M15 branch with the verified M14 baseline. Confirm dependency pins and routes remain unchanged.
- [ ] Exercise each visualization family with isolated evidence. Confirm tables, units, zero, undefined, gaps, axes and uncertainty.
- [ ] Check cohort and seed alignment, site membership, duration boundaries, finality, CPU basis and logical versus allocated storage.
- [ ] Review count suppression, local and global release decisions and stale state after switching or exiting.
- [ ] Review narrow screens, keyboard use, zoom and reduced motion. Arrange physical-device and spoken screen-reader testing.
- [ ] Confirm G03, G07 and G08 ownership and document review findings before approval. No automatic merge.

M01 is the proposed next module after review and separate authorization. No M01 implementation is included.
