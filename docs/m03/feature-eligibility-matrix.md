# Predictor decisions

Use [source keys and clocks](architecture.md) for every row. I = include in proposed baseline, X = exclude, U = unresolved and withheld. Only I emits coordinates. L = log1p, O = full one-hot. All fields required unless marked ? for literal missing (reason unspecified). Fail on unexpected nulls or codes. Retain all markers upstream. See [policy](transformation-policy.md).

## D · Interview responses

Available together at interview. B means integer indicator (0 negative, 1 affirmative for the named construct). Ordinals are integer categories. No explicit missing values in this derivative. CDC variable anchors indicate likely concepts where exact transformations remain unresolved. All responses may reflect unequal diagnosis access.

| Source field | Meaning and domain | Plan | Availability, rationale and limitation |
|---|---|---|---|
| HighBP | Reported hypertension B (BPHIGH4) | X | Care contact and follow-up may drive detection |
| HighChol | Reported elevated cholesterol B (TOLDHI2) | X | Screening after diagnosis may reveal it |
| CholCheck | Recent cholesterol check B (CHOLCHK, five-year concept) | X | Surveillance and insurance proxy |
| BMI | Body mass index integer kg/m² (_BMI5 concept) | I L | Body size at interview, affected by treatment and reporting bias |
| Smoker | Lifetime smoking indicator B (SMOKE100 concept) | U | Exact recode unverified, socioeconomic proxy and diagnosis may change habits |
| Stroke | Stroke history B (CVDSTRK3) | X | Possible subsequent complication and care proxy |
| HeartDiseaseorAttack | Coronary disease or infarction history B (_MICHD) | X | Possible downstream diagnosis and ascertainment |
| PhysActivity | Recent leisure activity B (_TOTINDA) | X | Advice or disability may change activity |
| Fruits | Fruit frequency flag B (_FRTLT1) | U | Daily cut recode unconfirmed, diet advice and access |
| Veggies | Vegetable frequency flag B (_VEGLT1) | U | Daily cut recode unconfirmed, affordability and counseling |
| HvyAlcoholConsump | Heavy drinking flag B (_RFDRHV5) | U | Sex-specific recode uncertain, behavior may change |
| AnyHealthcare | Health coverage B (HLTHPLN1) | X | Diagnosis opportunity and employment proxy |
| NoDocbcCost | Cost prevented doctor visit B (MEDCOST, past year) | X | Financial burden can follow diagnosis |
| GenHlth | General health 1 excellent through 5 poor (GENHLTH) | X | Status knowledge shapes rating, cultural bias |
| MentHlth | Poor mental health days 0–30 (MENTHLTH) | X | Distress after diagnosis and reporting differences |
| PhysHlth | Poor physical health days 0–30 (PHYSHLTH) | X | Symptoms and care after diagnosis |
| DiffWalk | Walking or stair difficulty B (DIFFWALK) | X | Disability proxy and possible complication |
| Sex | Survey sex integer 0/1 (SEX) | X | Sensitive binary coding, stable relative to diagnosis but differential detection |
| Age | Age band 1–13 (_AGEG5YR) | I O | Age context independent of diagnosis decisions, sensitive and correlated with care exposure |
| Education | Schooling level 1–6 (EDUCA) | X | Often prior, social opportunity and health literacy proxy |
| Income | Household income tier 1–8 (INCOME2) | X | Access proxy, illness can reduce earnings |

## H · Cleveland

Integer except decimal oldpeak. Preserve four ca and two thal question marks. No imputation.

| Source field | Meaning and domain | Plan | Availability, rationale and limitation |
|---|---|---|---|
| age | #3 age in years | I L | Intake demographic context, sensitive referral mix |
| sex | #4 sex 0 female 1 male | X | Available at intake, sensitive referral proxy |
| cp | #9 pain 1 typical angina, 2 atypical, 3 non-anginal, 4 asymptomatic | I O | Presenting history assumed, review retrospective classification bias |
| trestbps | #10 resting pressure mmHg | I L | Admission measurement, medication may influence reading |
| chol | #12 serum cholesterol mg/dL | U | Result time relative to intake unknown |
| fbs | #16 fasting sugar above 120 mg/dL 1 yes 0 no | U | Source flag only, fasting result timing unclear |
| restecg | #19 resting ECG 0 normal 1 ST-T changes 2 probable/definite LV hypertrophy | U | Readout before cutoff unverified |
| thalach | #32 peak rate beats/min | X | Requires subsequent stress test |
| exang | #38 exertional angina 1 yes 0 no | X | Exercise response unavailable |
| oldpeak | #40 exercise ST depression relative to rest, unit unspecified | X | Post-exercise information |
| slope | #41 peak ST slope 1 rising 2 flat 3 falling | X | Needs exercise tracing |
| ca | #44 fluoroscopic vessel count 0–3 ? | X | Invasive workup overlaps endpoint |
| thal | #51 defect code 3 normal 6 fixed 7 reversible ? | U | Modality and prior availability unverified |

## R · Discharge

R drug rows refer to the named source product. M = nominal prescription status No (unprescribed), Steady (unchanged dose), Up or Down (dose direction). T = encounter treatment known retrospectively, final reconciliation by discharge unverified and practice-dependent. Preserve literal names without correcting them. Counts are integers. Lookup keys are nominal strings.

| Source field | Meaning and domain | Plan | Availability, rationale and limitation |
|---|---|---|---|
| race | Race category ? | X | Registration attribute, sensitive and incompletely documented |
| gender | Gender Male/Female/Unknown/Invalid (last two words one token) | X | Registration attribute, sensitive and limited categories |
| age | Age decade [0,10) through [90,100) years | I O | Index demographic context, sensitive coverage proxy |
| weight | Weight bands ? | U | Timing unclear, paper pounds versus local kg annotation, severe missingness |
| admission_type_id | Admission type lookup | U | Admission concept, final administrative coding time unclear |
| admission_source_id | Admission source lookup | U | Referral context, later corrections possible |
| time_in_hospital | Stay days | U | Interval ends at discharge, final day-count posting unclear |
| payer_code | Payer token ? | X | Billing at uncertain time, coverage proxy |
| medical_specialty | Admitting specialty token ? | U | Admission concept, sparse documentation and posting uncertain |
| num_lab_procedures | Lab test count | U | Final encounter total may lag discharge |
| num_procedures | Nonlab procedure count | U | Procedure coding may lag |
| num_medications | Distinct generic medication count | U | Final administration tally may lag |
| number_outpatient | Prior-year outpatient visits | I L | Pre-index ambulatory use, network capture bias |
| number_emergency | Prior-year emergency visits | I L | Pre-index acute use, access bias |
| number_inpatient | Prior-year inpatient visits | I L | Prior admissions, incomplete outside history |
| diag_1 | Primary ICD-9 diagnosis ? | U | Final coding time unverified |
| diag_2 | Secondary ICD-9 diagnosis ? | U | Possible later abstraction |
| diag_3 | Additional secondary ICD-9 diagnosis ? | U | Coding lag and incomplete slots |
| number_diagnoses | Recorded diagnosis count | U | May include delayed coding |
| max_glu_serum | Serum glucose category None/Norm/>200/>300 | U | Final maximum availability unclear |
| A1Cresult | A1C category None/Norm/>7/>8 | U | Result may arrive late |
| metformin | metformin M | U | T |
| repaglinide | repaglinide M | U | T |
| nateglinide | nateglinide M | U | T |
| chlorpropamide | chlorpropamide M | U | T |
| glimepiride | glimepiride M | U | T |
| acetohexamide | acetohexamide M | U | T |
| glipizide | glipizide M | U | T |
| glyburide | glyburide M | U | T |
| tolbutamide | tolbutamide M | U | T |
| pioglitazone | pioglitazone M | U | T |
| rosiglitazone | rosiglitazone M | U | T |
| acarbose | acarbose M | U | T |
| miglitol | miglitol M | U | T |
| troglitazone | troglitazone M | U | T |
| tolazamide | tolazamide M | U | T |
| examide | examide M | U | T |
| citoglipton | citoglipton M | U | T, identity differs from paper spelling, no alias assumed |
| insulin | insulin M | U | T |
| glyburide-metformin | glyburide-metformin M | U | T |
| glipizide-metformin | glipizide-metformin M | U | T |
| glimepiride-pioglitazone | glimepiride-pioglitazone M | U | T |
| metformin-rosiglitazone | metformin-rosiglitazone M | U | T |
| metformin-pioglitazone | metformin-pioglitazone M | U | T |
| change | Diabetes therapy change Ch/No | U | T, dose or drug change |
| diabetesMed | Any diabetes prescription Yes/No | U | T, prescription timing unclear |

## Restricted inventories

- D · Diabetes_012 and binary status.
- H · num and mapped status.
- R · encounter_id and patient_nbr for restricted bookkeeping only, discharge_disposition_id for eligibility only, readmitted and binary return indicator. Exclude future encounters, follow-up and post-discharge fields.
- All · forbid outcome aliases and derivatives, inclusion reasons, identifiers, row positions, fingerprints, group keys, assignment tags, partition identifiers and client identity. Use a positive allowlist.
