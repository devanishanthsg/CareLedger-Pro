# Cleveland heart disease · two research model cards

**Retrospective classification of recorded status only.** Neither state is approved for clinical use. The two models assume different available information. Both use C08 and the predeclared seed 42. No validation score determined retention.

## Population and source

A. Janosi, W. Steinbrunn, M. Pfisterer and R. Detrano (1989), [Heart Disease](https://doi.org/10.24432/C52P4X), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Cleveland Clinic Foundation and principal investigator Robert Detrano. See [M01 source](../m01/heart-disease-acquisition-manifest.json). The original processed file is unchanged. The study selects predictors, encodes them and maps num 0 to negative and 1–4 to positive, losing severity distinctions. All 303 observations are eligible. Fit on 216 only, confirm on 43 and reserve 44 for M11/M12.

## Intake · heart-minimal-v1

Age, chest pain category and resting blood pressure produce six ordered coordinates. Intended for research on information available before exercise testing and invasive assessment. Seven float64 parameters occupy 56 raw bytes and 524 canonical bytes. On fixed validation the retained model identified 14/20 positives and flagged 5/23 negatives. AP 0.667843, ROC-AUC 0.739130, Brier 0.197676.

## Later workup · heart-expanded-v2

Adds sex, chol, fbs, restecg, thalach, exang, oldpeak and slope, giving 18 coordinates. Requires laboratory, ECG and exercise measurements. Exact individual chronology remains uncertain. Nineteen float64 parameters occupy 152 raw bytes and 754 canonical bytes. The retained model identified 13/20 positives and flagged 1/23 negatives. AP 0.877605, ROC-AUC 0.860870, Brier 0.141698.

## Use and limitations

Both exclude ca, thal and the outcome. Fixed M03 transforms emit float32 features. The shared binary logistic engine starts at zero, with log loss, intercept, L2 alpha 0.001, constant step 0.01 and 50 shuffled epochs. Class order [0,1], positive at or above 0.5. No weighting, resampling or adjustment after selection. See [manifest](model-artifact-manifest.json) for file identity and [fixed validation](heart-validation-results.json) for all measurements.

One validation decision changes accuracy by 2.33 percentage points and one positive changes recall by five points. Referral selection, demographic proxies, uncertain independence and limited sample size constrain generalization. M03 reported test-pattern overlap of 15.91% minimal and 0.00% expanded. Neither establishes independent persons. There is no independent final test estimate, prospective onset prediction, causal interpretation or clinical calibration claim. No universal winner is designated. Scientific and peer review pending.
