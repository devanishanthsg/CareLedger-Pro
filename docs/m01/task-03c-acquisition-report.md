# M01 Task 03C | Hospital readmission acquisition

Monish authorized acquisition and verification of R1 and R2 under the [acquisition plan](dataset-acquisition-plan.md). Nishanth's peer review remains pending.

## Source and attribution

Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). [Diabetes 130-US Hospitals for Years 1999-2008](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008). UCI Machine Learning Repository. [DOI 10.24432/C5230J](https://doi.org/10.24432/C5230J). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both files are unchanged. Retain credit and license links and disclose future changes.

UCI reports 101,766 encounters across 130 US hospitals and integrated delivery networks during 1999–2008. This is publisher metadata. We did not count or profile encounters.

## Verification on 27 December 2026

At 16:59:57 UTC the direct HTTPS download completed. The [manifest](readmission-acquisition-manifest.json) records the request, ordered header and SHA-256 fingerprints. The ZIP contained exactly two regular entries with bare approved filenames. Both extracted files matched their respective unpacked stream digests and lengths.

| Artifact | Actual bytes | Retention |
| --- | ---: | --- |
| UCI ZIP | 3,170,254 | Removed after verification |
| diabetic_data.csv | 19,159,383 | R1 original |
| IDS_mapping.csv | 2,547 | R2 original |

Publisher digest comparison: Not available.

Local hashes support repeat checks without independently authenticating the publisher. Compare file lengths and PowerShell Get-FileHash SHA-256 results with the manifest before reuse. Stop on mismatch and preserve prior evidence for review.

The 50-column header includes 47 features, two local identifiers and the readmitted outcome. The mapping file contains three separate code and description tables for admission type, discharge disposition and admission source. Each section had a header and at least one populated mapping. Use it only as a lookup.

## Storage and research limits

One original per file remains under raw/readmission/uci-diabetes-130-us outside Git. Peak new file storage was 22,332,184 bytes. After ZIP cleanup all four originals totaled 41,918,542 bytes. Diabetes and Cleveland sizes and digests matched their earlier manifests.

Keep patient_nbr and encounter_id unchanged for local grouping and integrity checks only. Exclude them from predictors. Keep raw files off Git, aggregation servers and external AI services.

The proposed endpoint is recorded inpatient readmission in fewer than 30 days among eligible hospitalized patients with diabetes. Preserve every category. Exactly day 30 remains unresolved. A missing return record cannot exclude care elsewhere. Review follow-up, eligibility and patient grouping before analysis. No filtering, mapping, training or clinical validation occurred.
