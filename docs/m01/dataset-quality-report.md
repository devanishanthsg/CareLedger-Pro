# M01 | Source quality and scientific review

The [aggregate summary](dataset-audit-summary.json) includes all field counts, percentages and file fingerprints. Counts describe original records before any eligibility rules or frozen partitions. No feature–outcome associations were assessed.

| Source | Observed / published rows | Fields | Marker cells / affected rows | Duplicate excess |
| --- | ---: | ---: | ---: | ---: |
| BRFSS | 253,680 / 253,680 | 21 + target | 0 / 0 | 23,899 |
| Cleveland | 303 / 303 | 13 + target | 6 / 6 | 0 |
| UCI 296 | 101,766 / 101,766 | 47 + two identifiers + target | 192,849 / 100,723 | 0 |

All ordered headers matched. Cleveland uses the manifest order without consuming a header. No width errors or unexpected labels occurred. Strict CSV parsing stops on broken quoting. Width failures count separately and do not enter distributions. Percentages use valid-width records. These checks do not validate every value or clinical interpretation.

Missing indicators are trimmed blank, ?, NA, N/A, NULL and NaN. Only question marks occurred. Counts do not establish that every unmarked value is observed. Duplicate excess counts occurrences after the first SHA-256 of the UTF-8 Python representation of each full parsed string list within a dataset. This includes targets and any identifiers, ignores CSV quoting differences and carries negligible collision risk. No fingerprints of rows or identifiers are exported.

## Diabetes

| Code | Count | Percent |
| --- | ---: | ---: |
| 0 | 213,703 | 84.2412 |
| 1 | 4,631 | 1.8255 |
| 2 | 35,346 | 13.9333 |

A 0 versus 2 contrast would retain 249,049 records before other rules. No rows were removed. Equal survey patterns can represent distinct people. Automatic deletion could change the distribution. Review overlap across future partitions without treating identical responses as identity. Check coded sentinels, ordinal categories, imbalance and survey coverage. Interview-time care indicators may follow diagnosis. Interpret as reported status, without prospective or population prevalence claims. Three simulated clients cannot establish real site or person separation.

## Cleveland

| num | Count | Percent |
| --- | ---: | ---: |
| 0 | 164 | 54.1254 |
| 1 | 55 | 18.1518 |
| 2 | 36 | 11.8812 |
| 3 | 35 | 11.5512 |
| 4 | 13 | 4.2904 |

The proposed contrast gives 164 versus 139. Only ca (4) and thal (2) contain markers. All other fields have zero. Resolve diagnostic timing before choosing any missingness treatment. Vessel imaging and thal test results may be unavailable at scoring or reflect the diagnostic workup. Withhold pending review. Validate categorical codes. A single small cohort with only 13 code-4 records cannot support assumptions of adequate class representation across three clients and evaluation folds. Reassess feasibility before splitting.

## Readmission

| Recorded category | Count | Percent |
| --- | ---: | ---: |
| &lt;30 | 11,357 | 11.1599 |
| &gt;30 | 35,545 | 34.9282 |
| NO | 54,864 | 53.9119 |

Question marks by field were weight 98,569, medical_specialty 49,949, payer_code 40,256, race 2,273, diag_1 21, diag_2 358 and diag_3 1,423. All others had zero. Blanket complete-case deletion would leave only 1,043 encounters. Review coverage and selection bias first. Literal None in max_glu_serum (96,420) and A1Cresult (84,748) is kept as a test-status category. Gender has three Unknown/Invalid entries counted separately.

| Lookup | Defined codes | Encounters coded unavailable, NULL, unmapped or unknown/invalid | Codes absent from dictionary |
| --- | ---: | ---: | ---: |
| Admission type | 8 | 10,396 | 0 |
| Discharge disposition | 30 | 4,680 | 0 |
| Admission source | 25 | 7,067 | 0 |

The lookup contains three independent sections. A listed code can still describe unavailable information. These counts may overlap with marker rows. Preserve the distinctions for encoding review.

Both identifiers were complete. Zero repeated encounter IDs. Of 71,518 distinct patients, 16,773 had multiple encounters. Keep each patient in one partition and one simulated client. Keep both keys local and outside predictors. Encounter numbers cannot establish clinical chronology. No reliable source hospital split follows from these fields.

Proposed endpoint is recorded inpatient return in fewer than 30 days after an eligible live discharge among hospitalized patients with diabetes. Exactly day 30 is unresolved. NO cannot rule out outside care or incomplete follow-up. Review death, hospice, transfers, planned returns, censoring and index eligibility before mapping. Reserve disposition for eligibility. Check final diagnoses, medication reconciliation, stay totals and prior-use windows against the cutoff. Evaluate group-level class support before committing to three clients.

See the [source assessment](dataset-candidate-assessment.md) and [feature review](feature-eligibility-plan.md) for source references and provisional roles.
