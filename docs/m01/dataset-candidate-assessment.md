# M01 · Dataset candidate assessment

Owner Monish · Reviewer Nishanth · Metadata only · [Decision summary](dataset-shortlist.md)

## Comparison matrix

Counts are published observations and predictors before any project exclusions. Sizes are publisher labels or catalogue bytes, not local measurements. UCI citation years identify records, not immutable file versions. No numbered release was established for the UCI entries. Recheck and pin exact artifacts before acquisition.

| Candidate | Published records / predictors | Outcome and population | Download package | Listed member sizes | Preliminary decision |
|---|---:|---|---|---|---|
| [CDC Diabetes Health Indicators, UCI 891](https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators) | 253,680 / 21 | US survey, combined binary status | Unknown | Exact UCI artifact unknown | Reject binary for diabetes alone |
| [Diabetes Health Indicators Dataset, Teboul v1](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) | 253,680 / 21 for the three-class file | BRFSS 2015 survey status, three distinct codes | Compressed size unknown | 22,738,151 bytes for the 012 CSV | Preferred with approved label mapping |
| [Early Stage Diabetes Risk Prediction, UCI 529](https://archive.ics.uci.edu/dataset/529/early+stage+diabetes+risk+prediction+dataset) | 520 / 16 | Sylhet hospital questionnaire class | 34 KB | CSV 33.9 KB | Small fallback for a different question |
| [Heart Disease, UCI 45](https://archive.ics.uci.edu/dataset/45/heart+disease) | 303 / 13 for Cleveland | Angiographic disease status | 125.9 KB collection | Raw Cleveland 59.2 KB. Exact processed size and expanded total unknown | Conditional pilot |
| [Diabetes 130-US Hospitals for Years 1999-2008, UCI 296](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008) | 101,766 / 47 | Eligible inpatient encounters with coded diabetes | 3 MB | Main CSV 18.3 MB and mapping CSV 2.5 KB | Preferred for cohort-specific readmission |

UCI reports package download sizes. Exact compressed byte counts and total extracted footprints remain unmeasured. The two BRFSS entries are related descriptions or variants, never independent cohorts. Do not concatenate them or use one for external validation of another.

## Diabetes · survey status

**Publisher and provenance.** CDC supplies the underlying [2015 BRFSS survey documentation](https://www.cdc.gov/brfss/annual_data/annual_2015.html). UCI cites CDC Diabetes Health Indicators (2017), DOI `10.24432/C53919`. Its description mentions 35 features and three classes, its structured table specifies 21 predictors and a binary target, and its additional information links a 2014 CDC page. The linked distributor describes a 2015 derivative. Preserve these distinctions. The UCI DOI does not uniquely identify the proposed three-class file.

**Verified target.** The [UCI variable catalogue](https://archive.ics.uci.edu/api/dataset?id=891) defines Diabetes_binary as zero for no diabetes and one for prediabetes or diabetes. UCI reports no missing data. The [Teboul v1 metadata](https://www.kaggle.com/api/v1/datasets/view/alexteboul/diabetes-health-indicators-dataset) identifies three separate files. The full binary variant has 253,680 rows and the balanced binary subset has 70,692. Both conflate the positive states. The latter changes class proportions. Neither answers a diabetes-only question.

Choose `diabetes_012_health_indicators_BRFSS2015.csv` for review. Diabetes_012 codes 0 for no diabetes or pregnancy-only history, 1 for prediabetes and 2 for reported diabetes. Retain these source meanings. This measures existing self-reported status. There is no incident disease follow-up or independent clinical confirmation. [Publisher file metadata](https://www.kaggle.com/api/v1/datasets/list/alexteboul/diabetes-health-indicators-dataset) lists 22,738,151 bytes for 012, 22,738,154 for full binary and 6,347,570 for balanced binary. Total 51,823,875 bytes across all three. Only 012 is proposed.

**Scientific fit.** Binary behaviors, numeric health indicators and ordered demographic bands support compact tabular models. The full variants have class imbalance per the publisher. Verify exact counts, missing codes, duplicate patterns and any survey weighting fields later. Do not infer population prevalence from a cleaned derivative. Telephone coverage, self-report, US context, income and access patterns can affect transferability. Exclude alternative label encodings and inspect features that may reflect care after diagnosis. Avoid interpreting associations as prospective risk. No verified stable person or hospital key for grouping.

## Diabetes · symptom questionnaire

UCI published the 2020 record, DOI `10.24432/C5VG8H`. The repository credits the associated study to Islam, Ferdousi, Rahman and Bushra. Questionnaires came from Sylhet Diabetes Hospital, Bangladesh. Age, sex and symptom indicators form an integer and categorical schema. The [variable catalogue](https://archive.ics.uci.edu/api/dataset?id=529) and landing page identify a positive/negative class. No reliable future time horizon, adjudication protocol or independent diagnostic reference was established. UCI flags missingness. Verify the fields, actual class counts and repeat respondents. Recruitment at one specialist hospital, symptom-driven selection and potential overlap between label assignment and reported signs limit inference. Exclude signs collected after the intended assessment. A useful small technical exercise only if the questionnaire endpoint is independently approved.

## Heart disease · Cleveland first

UCI credits Jánosi, Steinbrunn, Pfisterer and Detrano (1989), DOI `10.24432/C52P4X`. The record lists a 1988 donation. Its wider dictionary has 76 attributes. The conventional Cleveland subset uses 13 predictors and the num target. Compare zero against values 1 through 4 for existing angiographic disease. Do not interpret severity codes as future events. Confirm valid codes before recoding.

The [UCI dictionary](https://archive.ics.uci.edu/api/dataset?id=45) includes numeric, ordered and categorical findings from history, examination and exercise testing. It flags ca and thal as incomplete. Check missing sentinels and per-class coverage. Predefine the assessment after eligible noninvasive tests and before angiography. Exclude ca, invasive findings, diagnostic labels and identifiers. Retain thal only if timing and definition are defensible. The published feature count precedes those exclusions.

**Other sites.** UCI lists Hungarian (60.7 KB), Long Beach VA (39 KB) and Swiss (24.1 KB) raw files alongside Cleveland. [Detrano et al. (1989)](https://pubmed.ncbi.nlm.nih.gov/2756873/) describe external cohorts of 425, 200 and 143 patients respectively with different disease prevalences. These are publication cohorts, not verified file counts. The UCI overview singles out processed Cleveland. Exact additional file versions, dimensions, missingness, feature coding, units, referral mix and label equivalence need inspection. Use a common subset only after verifying each site's coding and diagnosis threshold, missing-by-design variables, population overlap and class support. No pooling or direct mapping to three clients now. The small, historical angiography-referred cohort limits demographic and geographic transfer. Verify sex and age representation and class balance before splitting.

## Readmission · discharge-time study

UCI credits Clore, Cios, DeShazo and Strack (2014), DOI `10.24432/C5230J`. The 1999–2008 records span 130 US hospitals and integrated delivery networks. Eligibility requires an inpatient encounter with a diabetes diagnosis, stay of 1–14 days, laboratory testing and administered medication. This excludes many admissions, including encounters without coded diabetes.

The [UCI field catalogue](https://archive.ics.uci.edu/api/dataset?id=296) separates 47 features, two identifiers and the readmitted outcome. The categories mean a recorded return in less than 30 days, a return after more than 30 days, or no return on record. Use the supplied `<30` class as positive. Treat `>30` and the no-record category as other recorded outcomes only under an approved follow-up policy. The wording leaves exactly day 30 unresolved. Do not assert an inclusive endpoint or infer the missing boundary. No record cannot establish the absence of a return elsewhere. Verify censoring, transfers and follow-up coverage before analysis.

[Strack et al. (2014)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3996476/), DOI `10.1155/2014/781670`, retained one index admission per patient and excluded death or hospice discharges in their analysis of 69,984 encounters. This is a paper-specific cohort, not the release size. Multiple encounters can refer to one person. Use patient_nbr only as a local grouping key and encounter_id only for integrity checks. Do not assume identifier order is chronological. Site membership is not established by the catalogue.

At discharge, consider only information available before the prediction cutoff. Exclude readmitted, both IDs, future visits and retrospective coding completed later. Verify dates for discharge disposition, length of stay, medication changes and laboratory totals. An admission-time model would require a different feature set. Numeric utilization counts, diagnosis codes, medication states and categorical test results require a shared codebook. Weight is flagged missing. Profile specialty, payer, race, unknown codes and tests not performed separately. Early returns may be rare. Measure support by patient and client. Older US coding and care patterns, uneven follow-up and subgroup missingness limit generalization.

## Rights and public access

- **UCI 529, 45 and 296.** Each cited UCI page offers public download and explicitly states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Preserve supplied creators, notices, source, dataset DOI and license link. Identify transformations, avoid implied endorsement and impose no additional restrictions on licensed material. Cite accompanying papers separately.
- **UCI 891 and linked derivative.** UCI directs users to the linked source for licensing. The linked Alex Teboul v1 catalogue reports CC0 Public Domain. [CC0](https://creativecommons.org/publicdomain/zero/1.0/) does not require attribution under the dedication. Credit CDC, the survey year and Teboul for research traceability. Apply that designation only to the identified derivative. Do not assume CC BY for 891 or extend the derivative's terms to other releases. Public metadata was available without credentials. File access and any Kaggle login or platform conditions must be checked before acquisition.
- Recheck exact release rights, notices and institutional requirements before use. Public licensing does not authorize reidentification or remove privacy duties. No raw redistribution is proposed.
