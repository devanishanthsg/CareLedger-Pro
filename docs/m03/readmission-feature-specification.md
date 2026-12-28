# Hospital readmission · M03 Task 05

## Population, evidence and reuse

J. Clore, K. Cios, J. DeShazo and B. Strack (2014), [Diabetes 130-US Hospitals for Years 1999–2008](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008), UCI Machine Learning Repository, [DOI 10.24432/C5230J](https://doi.org/10.24432/C5230J). Under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) retain credit, link the license and source, and describe modifications. We keep the [pinned CSV and IDS_mapping.csv](../m01/readmission-acquisition-manifest.json) unchanged and apply cohort selection, outcome mapping and fixed encodings in memory.

[Strack et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3996476/) ([DOI 10.1155/2014/781670](https://doi.org/10.1155/2014/781670)) supplies concepts and time windows. The acquired [schema](../../machine_learning/preprocessing/schemas.py) supplies exact strings. Our protocol keeps all eligible encounters including repeated visits. It does not reproduce the paper's analytic subset.

At discharge classify recorded early return among eligible hospitalized patients with diabetes. Use [M02-04.1](../m02/eligibility-and-outcome-rules.md) unchanged. The literal &lt;30 is positive. &gt;30 and NO are negative, meaning no recorded early return by the release rule. Day 30 is unresolved. Incomplete follow-up, outside care and inability to distinguish planned returns limit interpretation. The mapping dictionary distinguishes unknown and unmapped codes. Disposition drives only the existing exclusions for death, hospice, acute transfers and uncertain destinations. These conservative exclusions affect case mix.

## Feature decisions

Task readmission, revision 1 minimal (first four rows), revision 2 expanded (all ten). See [ordered coordinates and digests](readmission-feature-verification.json). The [initial matrix](feature-eligibility-matrix.md) flagged uncertain posting times. The expanded condition retrospectively assumes a complete discharge snapshot of events occurring during the stay, including available lab results. There are no individual timestamps establishing that all totals and results were posted by discharge. Withhold this condition from operational use pending timing validation.

| Field | Source meaning and availability | Representation and limitation |
|---|---|---|
| age | Index age band in years | Ten ascending one-hot intervals [0-10) through [90-100). Retain bands, with no exact age inference. Age is sensitive. |
| number_outpatient | Outpatient visits in the year before admission | L. Network coverage affects recorded use. |
| number_emergency | Emergency visits in that same preceding year | L. Access patterns may drive differences. |
| number_inpatient | Inpatient visits in that preceding year | L. Outside admissions may be missed. |
| time_in_hospital | Admission-to-discharge days, source cohort 1–14 | L. Final stay duration is only known at discharge. |
| num_lab_procedures | Tests performed during stay | L. Test intensity and posting delays vary. |
| num_procedures | Non-laboratory procedures during stay | L. Assumes completed procedure tally at discharge. |
| num_medications | Distinct generic drugs administered during stay | L. Recording practices and administration reconciliation can differ. |
| max_glu_serum | Encounter serum glucose result band | One-hot None, Norm, >200, >300. Retain supplied bands without inferring units, boundaries or exact values. Final result timing may vary. |
| A1Cresult | HbA1c percentage band associated with encounter | One-hot None, Norm, >7, >8. The study reports occasional prior results. No guaranteed sampling time or reconstructed threshold ties. |

The lab strings encode unmeasured, source-normal and two elevated categories in declared order. The paper describes A1C bands below 7%, above 7% but below 8%, and above 8%. Never regenerate tokens from measurements. None is a literal unperformed/unmeasured category. It remains distinct from Norm. Test ordering may proxy care processes.

All L fields accept ASCII digit strings and apply log1p to compress large count differences monotonically while preserving genuine zero where valid. The stay restriction follows the published cohort. Every selected field is required. Reject missing fields, question marks, Python nulls, malformed, unknown and inapplicable tokens. No imputation or clipping. Documented negative answers elsewhere retain their original meaning. Use shared operation version 1 with no learned parameters and fixed float32 outputs. Pin the same digest for each condition across future central and distributed runs.

## Withheld fields

- number_diagnoses measures entries in the system. The paper provides no discharge cutoff for coding. Unlike procedures performed during the stay, the entry event itself may be later. Withhold it, giving 25 expanded coordinates.
- Keep diag_1 through diag_3 out. Future review could validate ICD-9-CM text by edition, preserving leading zeros, decimals, V/E prefixes and missing slots before considering a fixed family representation. Require timing evidence and a memory assessment.
- Exclude all individual drug fields, change and diabetesMed given uncertain reconciliation time. Exclude sparse weight, payer, specialty and admission lookup codes. Dictionary identifiers have no approved ordinal interpretation.
- Exclude race and gender. Age supplies broad life-stage context, but it and utilization may proxy disability, socioeconomic status or access. Review subgroup coverage and disparities with disclosure safeguards before scientific claims.
- Never project patient_nbr, encounter_id, readmitted, derived labels, disposition, groups or partition metadata. No chronology inferred from keys.

## Reproduction

Run from the project root:

```powershell
.\.venv-ml\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv-ml\Scripts\python.exe -B -m machine_learning.feature_engineering.readmission D:\CareLedger-Pro-data
```

The [pipeline](../../machine_learning/feature_engineering/readmission.py) reuses one VerifiedPartitions session. M02 replay independently checks patient sets against the original keys and compares the complete regenerated manifest. The report takes patient counts and intersections from that verified manifest. The [public supervised stream](supervised-access-refinement.md) yields same-row labels separately from chosen predictors in source order. Exhaust streams before accepting results. Never fit on validation or testing.

The shared overlap helper compares exact little-endian float32 bytes in transient counters. Shared means distinct matching patterns. Later hits count all matching encounters in the second partition, divided by that partition's encounter count for later_fraction. No record-level output. Matching representations cannot establish patient identity. Keep selections and memberships frozen.
