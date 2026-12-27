# M01 · Acquisition manifest template

**Unpopulated template.** Copy one record per original archive and selected member into the approved local provenance store after authorization. Use separate R1 and R2 entries sharing one archive reference. Do not enter records, patient keys, account details, tokens, private paths or model inputs. Review a redacted copy before sharing.

| Field | Value to record |
|---|---|
| Dataset identifier and study | Pending · D, H, R1 or R2 from the [release register](dataset-acquisition-plan.md) |
| Artifact ID and role | Pending · archive, standalone file or extracted member |
| Parent archive reference | Pending · link by manifest ID or mark standalone |
| Dataset title and publisher | Pending |
| Canonical public source URL and DOI if assigned | Pending |
| Release version or snapshot identity | Pending · record unversioned explicitly when applicable |
| License name, version and public terms URL | Pending |
| Attribution text and notices | Pending · include changes and prior notices |
| Authority and approval evidence | Pending · owner, reviewer, decision reference, permitted use |
| Acquisition method and UTC date/time | Pending · actual retrieval only |
| Original filename and archive-relative member name | Pending · public names only |
| Expected size, units and metadata reference | Pending · distinguish approximate from exact |
| Actual file size in bytes | Pending acquisition |
| SHA-256 of original artifact bytes | Pending acquisition |
| Publisher digest and verification status | Pending · distinguish matched, unavailable and mismatch |
| Integrity tool and version | Pending |
| Processing restrictions | Pending · purpose, cohort, grouping, cutoff and prohibited uses |
| Privacy controls and retention review | Pending · local access class, disposal decision, no raw Git or server transfer |
| Audit status and deviations | Pending · version drift, reconciliation and reviewer disposition |

The [source assessment](dataset-candidate-assessment.md) provides citations. Never infer a digest from a filename or size. Compute SHA-256 on each unchanged artifact after authorized acquisition. Record 64 hexadecimal characters only when actually computed. Preserve the earlier manifest when a release changes. Quarantine any mismatch and obtain a fresh review. Verify actual dimensions and target vocabulary under a later audit before allowing processing.
