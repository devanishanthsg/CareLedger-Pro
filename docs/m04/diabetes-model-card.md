# Diabetes research model card · diabetes-expanded-v2-C-42

**Provisional, research only.** This local model supports reproducibility studies of reported diabetes status at survey completion. It has no clinical or production approval. Do not use it for diagnosis, treatment, or prospective risk prediction.

## Source and cohort

Alex Teboul's [Diabetes Health Indicators Dataset, version 1](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) derives from [CDC BRFSS 2015](https://www.cdc.gov/brfss/annual_data/annual_2015.html). See the [acquisition record](../m01/dataset-acquisition-plan.md). The frozen M02-04.1 population excludes prediabetes (1), retains source 0 as negative including pregnancy-only history, and maps reported diabetes (2) to positive. M02-05.1 split seed 42 provides 177,891 training and 35,579 validation observations. Reserved testing remains unopened for modeling.

## Inputs and training

The registry defines diabetes-expanded-v2 with BMI, age, sex, smoking, physical activity, fruit and vegetable consumption, and heavy alcohol consumption. These eight survey predictors yield 20 ordered float32 coordinates. The binary logistic model uses 20 float64 coefficients and one intercept. Classes are [0, 1].

Expanded C won on mean validation average precision across three seeds. Seed 42 was fixed in advance. SGDClassifier uses log loss, L2 alpha 0.0001, constant step 0.01, fresh zeros, ten externally shuffled epochs, no weighting and a positive threshold of at least 0.5.

## Validation for the retained seed

| Metric | Value |
| --- | ---: |
| accuracy | 0.85533601 |
| precision | 0.45086120 |
| recall | 0.08811881 |
| specificity | 0.98224639 |
| f1 | 0.14742422 |
| brier | 0.11034437 |
| balanced_accuracy | 0.53518260 |
| roc_auc | 0.75471893 |
| average_precision | 0.32253183 |
| trapezoidal_pr_auc | 0.32240054 |

Of 5,050 validation positives the model identified 445 and missed 4,605. It flagged 542 of 30,529 negatives. Recall is low despite a high fraction of correct negative decisions. [Weighting](class-imbalance-sensitivity.md) raised expanded mean recall from 7.72% to 74.91% but lowered precision and increased probability error. That sensitivity experiment remains separate.

## Evidence and limitations

The 798-byte local artifact matched the historical state digest and reproduced validation decisions after reload. The [manifest](model-artifact-manifest.json) records identity and provenance. A digest comparison requires a trusted reference and does not independently authenticate the model.

Cross-sectional self-report, survey selection, potential reverse causation and demographic or healthcare-access proxies limit interpretation. Previously measured expanded test-pattern overlap with training was 97.18%, limiting claims about unseen patterns. Validation reuse during selection can bias estimates. There is no prospective or clinical validation. Hospital-client training with a single class remains open for M08. Federated readiness has not been established.
