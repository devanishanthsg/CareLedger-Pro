# M02 Task 04 | Cohort policy M02-04.1

Research protocol awaiting Nishanth's peer review. No clinical validation. The [source schemas](schema-specifications.md) and original [M01 audit](../m01/dataset-audit-summary.json) remain unchanged. These are decisions about inclusion and outcomes only. No predictors have been approved.

## Outcomes

- Diabetes. Classify reported status at interview. Source 0 (no diabetes or pregnancy-only history) maps to 0, 2 to 1. Exclude 1 as prediabetes. This contrast may simplify classification and does not establish incident or clinically confirmed diabetes. Retain repeated responses. In future partitioning group identical eligible predictor patterns together, without using labels or assuming person identity.
- Cleveland. Keep all valid rows. Map num 0 to 0 and 1–4 to 1 for recorded disease status. No long-term forecast. Retain six question marks, including four in ca and two in thal. M03 must review invasive and timing-sensitive information before feature use.
- Readmission. Score at discharge. Map the literal &lt;30 label to 1 and &gt;30 or NO to 0. Negative means no recorded early return under this labeling system. Exactly day 30 remains unspecified. Neither complete observation nor absence of outside returns is established. Planned and unplanned returns cannot be separated.

Only validated release tokens enter the aggregate pipeline. Original tuples and multicategory outcomes remain untouched. Decisions carry a separate binary value only when included. Reject unsupported targets even on excluded encounters. Preserve every eligible encounter including repeat visits, missing predictors and test-status None. No first-visit selection or chronology inferred from keys. Keep patient keys local for future patient-disjoint evaluation and encounter keys for integrity only. Exclude both from predictors and reserve disposition for eligibility.

## Discharge dictionary and decisions

The [UCI release](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008) supplies the labels and IDS_mapping.csv. Its [manifest](../m01/readmission-acquisition-manifest.json) binds the exact dictionary bytes. [Strack et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3996476/) provide study context. This all-eligible-encounter design is an independent protocol. The following decisions are project rules, not UCI mandates.

Include documented community, outpatient and specified post-acute transitions. Exclude death, hospice and short-term or critical-access hospital handoffs. Withhold coded unknowns and unresolved destinations separately. One reason per excluded encounter. Counts are measured on the full source. Zero-count entries remain specified to cover the entire reviewed dictionary. A changed dictionary, absent code or invalid label stops the run.

| Code | Destination | Basis | Decision or primary reason | Encounters |
| ---: | --- | --- | --- | ---: |
| 1 | Home | Community discharge | include | 60234 |
| 2 | Another short-term hospital | Treat as continuing hospital care | acute_transfer | 2128 |
| 3 | Skilled nursing facility | Named post-acute destination | include | 13954 |
| 4 | Intermediate care facility | Defined receiving level of care | include | 815 |
| 5 | Other inpatient institution | Acuity and continuity unclear | unresolved | 1184 |
| 6 | Home health | Home discharge with support | include | 12902 |
| 7 | Left against medical advice | Documented exit, retain despite possible follow-up bias | include | 623 |
| 8 | Home IV provider | Home discharge with support | include | 108 |
| 9 | Inpatient admission at same hospital | No clear exit | unresolved | 21 |
| 10 | Neonatal hospital aftercare | Hospital handoff with uncertain episode boundary | unresolved | 6 |
| 11 | Expired | No live discharge | death | 1642 |
| 12 | Still patient or expected outpatient return | Cannot distinguish exit from ongoing stay | unresolved | 3 |
| 13 | Home hospice | Different goals of care | hospice | 399 |
| 14 | Facility hospice | Different goals of care | hospice | 372 |
| 15 | Internal swing bed | Unclear episode separation | unresolved | 63 |
| 16 | Other institution outpatient services | Explicit outpatient transition | include | 11 |
| 17 | Same institution outpatient services | Explicit outpatient transition | include | 14 |
| 18 | NULL | No documented destination | unknown | 3691 |
| 19 | Expired at home with hospice notation | Death takes precedence | death | 8 |
| 20 | Expired in facility with hospice notation | Death takes precedence | death | 2 |
| 21 | Expired at unknown place with hospice notation | Death takes precedence | death | 0 |
| 22 | Rehabilitation facility or rehab unit | Defined rehabilitation transition, possible continuity merits sensitivity review | include | 1993 |
| 23 | Long-term care hospital | Hospital episode continuity uncertain | unresolved | 412 |
| 24 | Medicaid-certified nursing facility | Specified nursing destination | include | 48 |
| 25 | Not mapped | Destination unavailable | unknown | 989 |
| 26 | Unknown or invalid | Destination unavailable | unknown | 0 |
| 27 | Federal health facility | Care level unspecified | unresolved | 5 |
| 28 | Psychiatric hospital or unit | Transfer versus referral unclear | unresolved | 139 |
| 29 | Critical Access Hospital | Conservative hospital transfer exclusion | acute_transfer | 0 |
| 30 | Other unspecified health institution | Acuity unknown | unresolved | 0 |

Codes 2 and 29 are excluded by destination as a conservative proxy for acute transfer. The lookup does not reconstruct actual episode continuity. Unknown and unresolved withholding can change case mix. Review these choices and rehabilitation, outpatient and against-advice transitions before freezing any evaluation population. Any revision requires a new policy version and reconciliation. See [measured summary](eligibility-summary.json).
