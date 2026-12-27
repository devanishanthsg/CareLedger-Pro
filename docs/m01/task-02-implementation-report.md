# M01 Task 02 · Final proposed selection and acquisition planning

Owner Monish · Reviewer Nishanth · Planning complete, approval pending

## Decision package

- [Selection decisions](dataset-selection-decisions.md) define the three populations, prediction cutoffs, label rules, exclusions and proposed split design. The diabetes contrast excludes prediabetes by proposal only. Cleveland remains conditional. Readmission is a recorded outcome in eligible diabetes-coded discharges.
- [Feature eligibility](feature-eligibility-plan.md) assigns six review roles per study. Headers, timing and M03 engineering remain open.
- [Acquisition plan](dataset-acquisition-plan.md) records exact names, public sources, rights, expected sizes, access gates and a proposed 500 MB working envelope.
- [Manifest template](dataset-manifest-template.md) separates planned facts from actual retrieval metadata and future SHA-256 values.

This task expands the [Task 01 roadmap](dataset-selection-roadmap.md) to all three studies while preserving diabetes-first sequencing. The [prior assessment](dataset-candidate-assessment.md) remains the record of candidates and alternatives.

## Evidence and limits

Started on the clean feature/ml-m01-dataset-selection branch at `699ed137331d93c151709707eb89c322672b87ff`, matching the official remote. Existing project size was 58,607,985 logical bytes including 852,437 Git bytes. D drive free space was 69,215,358,976 bytes. Budget ₹0.

Reviewed all five Task 01 documents and the available [tracker](../module-tracker.md), [baseline](../project-baseline.md), [handoff](../monish-handoff.md), [contract registry](../../contracts/contract-registry.md) and [corrections register](../../contracts/corrections-register.md). The tracker records Nishanth's G01 approval with Monish confirmation pending. G02 remains conditional. G03 joint approval and six corrections remain open, including feature profile distribution and hospital-local inference. No approval is inferred from this commit.

Rechecked the public Kaggle catalogue and member list. Version 1, CC0, the 012 filename, published dimensions and label meanings agree with the earlier proposal. Reviewed CDC survey documentation, UCI pages, variable dictionaries and license terms. Header-only requests returned HTTP 200 for the UCI collections and processed Cleveland location without a usable member length. No file body was retrieved. HEAD responses cannot prove archive contents or later access. Kaggle file delivery was deliberately untested. Stop the affected acquisition if authentication, payment, unexpected license terms or file discrepancies arise.

No dataset, patient row, access credential, checksum, preprocessing code or model was obtained or created. No software installation, environment setup, application changes, ignore changes, builds or training. Documentation checks cover local references, expected fields, file scope, whitespace, storage and Git identity. The execution receipt provides final sizes and publication evidence. Actual missingness, sample counts after exclusions, three-client feasibility and runtime performance remain unknown.

## Review before Task 03

1. Approve or revise the survey reference group, code 1 exclusion and limitations of self-report.
2. Decide whether Cleveland supports a pilot subject to class support and pre-angiography timing checks. Keep other cohorts separate.
3. Approve discharge eligibility, index chronology, transfers, death and hospice handling, no-record interpretation, follow-up and the unresolved day-30 boundary.
4. Confirm permitted releases, institutional requirements, storage boundaries, retention, class support and shared preprocessing review. Keep raw records local and outside Git.

Proposed Task 03 is a separately authorized diabetes-only acquisition and integrity check. Hold acquisition until approval and an acceptable access route are confirmed. No Task 03 activity is included.
