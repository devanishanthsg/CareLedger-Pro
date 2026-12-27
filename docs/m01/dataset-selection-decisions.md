# M01 Task 02 · Proposed dataset decisions

Owner Monish · Peer reviewer Nishanth · **Pending team approval**

This proposal narrows the [Task 01 shortlist](dataset-shortlist.md). Use the [source assessment](dataset-candidate-assessment.md) for study citations and alternatives, the [acquisition plan](dataset-acquisition-plan.md) for exact artifacts and the [field review](feature-eligibility-plan.md) for cutoff rules. No files have been acquired or filtered.

| Study | Proposed source | Published rows / predictors | Decision to review |
|---|---|---:|---|
| D | [Teboul BRFSS 2015 v1](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset), three-class member | 253,680 / 21 | First priority. Contrast reported diabetes with the source reference group. |
| H | [UCI Heart Disease](https://archive.ics.uci.edu/dataset/45/heart+disease), processed Cleveland only | 303 / 13 | Conditional small-cohort pilot for recorded angiographic disease. |
| R | [UCI Diabetes 130-US Hospitals](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008) | 101,766 encounters / 47 | Recorded early inpatient return after eligible diabetes-coded discharge. |

Counts precede exclusions, grouping and predictor review. The three cohorts remain independent. No clinical validation, future-onset claim or general all-patient outcome is supported.

## D · Status at survey

Use only the named 012 release. Require a documented survey response and an original Diabetes_012 code. Define positive as 2 (reported diabetes) and negative as 0 (no diabetes or diabetes only during pregnancy). Exclude 1 (prediabetes) from the primary contrast. Quarantine missing or unexpected labels pending reconciliation. Do not impute outcomes or substitute either binary file.

This changes the denominator and case mix. Removing a potentially intermediate group can increase apparent separation, change prevalence and shift precision or calibration. Neither the direction nor size of the effect is established. Results apply only to the retained contrast. Report excluded counts and compare subgroup support before and after exclusion. A separate three-class sensitivity analysis needs approval. Code 0 cannot be relabelled as never having had diabetes. Survey responses do not independently establish diagnosis or temporal order.

## H · Before angiography

Use processed Cleveland observations with documented num values. Map 0 to absence and integers 1 through 4 to presence of recorded heart disease. Reject unsupported labels pending review. Define the assessment after approved noninvasive findings become available and before angiography. Exclude invasive evidence, identifiers and any test not demonstrably available by the cutoff. Review missing predictors without automatically dropping complete groups of patients.

Even an equal allocation yields at most 101 observations per client before holdout. The minority class, usable cases and subgroup support per fold remain unknown. Historical referral patterns limit transfer to community screening. Keep Hungarian, Swiss and Long Beach VA data separate. Before even considering external evaluation, reconcile their units, category codes, test availability, missingness, recruitment, diagnosis criteria, patient overlap and compatible columns. Publication cohort sizes do not establish downloadable file counts. No pooling is proposed.

## R · At discharge

Use the source population from 1999–2008. Require inpatient care with diabetes recorded during the encounter, a stay of 1–14 days, laboratory testing and medication administration. Propose the first eligible live discharge per patient only if trustworthy chronology can be established. Never infer order from a numeric ID or file position. If chronology is unavailable, pause that design and obtain approval for a patient-grouped repeated-encounter analysis.

Exclude inpatient deaths and hospice discharges from the primary cohort. Exclude direct acute-care transfers where continued care cannot be separated from readmission. Hold ambiguous disposition, absent grouping keys, invalid outcomes and unresolved follow-up for review. Validate disposition meanings against the mapping file before exclusion. Do not assume planned returns are identifiable or call the endpoint unplanned. The first-encounter and death/hospice precedent is described in [Strack et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3996476/). Other exclusions here are proposals.

| Source category | Proposed coding among eligible discharges |
|---|---|
| `<30` | Positive. Recorded inpatient return in fewer than 30 days. |
| `>30` | Negative. Source describes a return after more than 30 days. |
| No record of readmission | Negative for the recorded-event endpoint only. Verify exact token and case in the release. |
| Missing, undocumented or ambiguous | Do not assign a class. Reconcile first. |

The [field dictionary](https://archive.ics.uci.edu/api/dataset?id=296) leaves exactly day 30 unspecified. Preserve source labels and do not classify that boundary independently. A no-record label cannot rule out a return elsewhere or incomplete follow-up. If follow-up is unknowable, require explicit acceptance of this recorded-label limitation before analysis. Reopen selection if a complete inclusive 30-day endpoint is mandatory.

## Evaluation agreement before training

Apply the [Task 01 protocol](dataset-requirements.md) separately per study. Record frozen group membership and label mapping before assigning clients. For R keep every encounter of one patient together across clients and outer and inner folds, including sensitivity analyses. For D and H document residual repeat-person risk if keys cannot be verified. Audit duplicates without assuming identical profiles identify one person.

Proposed reproducibility settings are split seeds 17, 29 and 43, recorded together with generator, library version and ordered input digest. For larger cohorts start with grouped, stratified 70/15/15 train, validation and test fractions where feasible. For H prefer repeated stratified outer folds with inner validation. Choose the fold count after support review. Freeze the same evaluation units for every method and partition scenario per repetition.

Simulate three clients on training units only. Start with equal, approximately IID allocations. Test unequal sizes and controlled label or covariate skew separately. Require both classes in every client training set and each evaluation slice used for two-class metrics. This is a minimum mathematical check, not evidence of adequate precision. Preapprove stronger class minima and subgroup suppression rules after count review. Reduce skew or folds or suspend the comparison if unsupported. Never repair support by moving test cases or duplicating people.

Fit imputers, category vocabularies, scaling and resampling only within training folds. Fix common feature order and compatible transformations in M03. Compare local-only, centralized research and federated runs with paired seeds, initialization, tuning budgets, training populations and held-out tests. Local training uses each client's portion. The centralized reference may use the authorized training union only in an isolated local research environment. Never upload raw records to a central server. Report per-client and pooled limitations, class support and uncertainty. No partition is certified feasible yet.
