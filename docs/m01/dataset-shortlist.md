# M01 · Conditional dataset shortlist

**Decision requested from Monish and Nishanth.** Approve each endpoint separately. No source is selected for acquisition yet. See the [source and licensing record](dataset-candidate-assessment.md) and [evaluation protocol](dataset-requirements.md).

## Ranked choices

1. **Diabetes first.** Prefer Alex Teboul's BRFSS 2015 v1 three-class file. Proposed binary endpoint is self-reported diabetes (code 2) versus the source reference group (code 0, including pregnancy-only history). Exclude code 1 from this primary contrast and report how that changes the cohort. This narrower contrast can make discrimination easier. Prespecify a sensitivity analysis retaining prediabetes separately if approved. If the requirement is future onset or clinically verified diagnosis, reopen the search. The UCI binary label cannot answer that requirement. Sylhet is a fallback only for a separate symptom-classification objective.
2. **Heart disease.** Use Cleveland alone as an exploratory existing-disease classifier. If eligible counts or minority support are inadequate for three clients, reduce the experiment scope or seek another cohort. Do not pool contributing centers to reach a desired sample count.
3. **Readmission.** Use UCI 296 for recorded early inpatient readmission among eligible diabetes-coded encounters. Recommend an eligible live discharge as the index time, with death, hospice, transfer, planned return and uncertain follow-up policies agreed before inclusion. Use patient-disjoint grouping. Reopen selection if general all-patient readmission or a precisely inclusive 30-day endpoint is required.

## Three-client and CPU assessment

All client assignments are simulations. No source currently establishes three usable hospital identities for this design. These are feasibility judgments before file inspection.

| Candidate | IID and unequal sizes | Non-IID | Common schema and local CPU |
|---|---|---|---|
| UCI 891 binary | Large apparent pool for three groups. Balanced subset changes prevalence. | Demographic or combined-label skew feasible in principle | Compact coded fields. Freeze variant and target first. Reject for diabetes-only inference. |
| BRFSS 012 v1 | Strongest diabetes candidate by source volume. Recount after code 1 exclusion. | Test mild age-band or class skew separately from client size | Shared 21 predictors before exclusions. Small linear baseline, one client at a time. |
| Sylhet | Three-way demonstration possible. Holdout and unequal splits may leave sparse cells. | Mild stratified shifts only if enough cases remain | Common symptom coding is compact. Check category meanings, missingness and ascertainment. |
| Cleveland | Only 101 rows per equal client before any exclusions or holdout. Prefer repeated folds. | Strong skew or very unequal splits may lose a class. No performance claim from tiny cells. | Lightweight numeric and categorical subset. Freeze eligible tests, units and unknown codes. Other sites remain unapproved. |
| UCI 296 | Promising volume for group-level random and unequal splits. Unique eligible patients determine actual support. | Simulate prior utilization or label skew by person. Check repeat visits and rare positives. | One diagnosis and medication dictionary. Bound sparse encoding and measure memory before scaling. |

## Storage planning

The [published sizes](dataset-candidate-assessment.md) favor structured tabular files. The preferred survey CSV alone is about 22.74 decimal MB. The main inpatient CSV is listed at 18.3 MB. Together these are roughly 41 MB before heart data, mappings, archives, extraction overhead or working copies. This is a planning subtotal, not a verified total or RAM requirement. Avoid duplicate downloads, including alternate BRFSS variants. Require an exact size check before any acquisition.
