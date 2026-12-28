# Evaluation and scientific limits

## Research question and credit

Classify recorded heart disease status retrospectively in the selected Cleveland diagnostic cohort. Under [M02 eligibility](../m02/eligibility-and-outcome-rules.md) retain all 303 valid records. Map num 0 to negative and 1–4 to positive, losing severity distinctions. The outcome does not measure future heart attacks or disease onset. No causal or clinical diagnostic claims.

A. Janosi, W. Steinbrunn, M. Pfisterer and R. Detrano (1989), [Heart Disease](https://doi.org/10.24432/C52P4X), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Cleveland Clinic Foundation and principal investigator Robert Detrano, M.D., Ph.D. See the [retained processed file provenance](../m01/heart-disease-acquisition-manifest.json) and [original attribute dictionary](https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/heart-disease.names). Preserve source bytes. Project changes comprise outcome binarization, predictor selection and encoding.

Intake and later workup answer separate questions. Individual measurement chronology is uncertain. Treat expanded inputs as a provisional retrospective condition. Availability in the file cannot establish prospective availability. Review referral and selection bias, age and sex proxies, limited demographic coding and sparse subgroups. Neither condition supports generalization to screening populations without external evidence.

## Scorecard for each evaluation population

Report actual n, class support and confusion counts with true rows and predicted columns [0,1]. Positive means class 1 with score ≥0.5. Reconcile counts to n. Report accuracy, recall, specificity, balanced accuracy (mean of recall and specificity), precision and direct F1 = 2TP/(2TP + FP + FN). Zero denominators yield null with a reason. F1 can be zero despite undefined precision.

Report ROC-AUC and stepwise average precision from positive scores. AP emphasizes positive retrieval and depends on prevalence. Show empirical-prior and majority references. Label optional trapezoidal PR area separately. Report binary Brier loss as mean squared probability error, without assuming calibration. Require finite scores in [0,1]. For single-class evaluation mark two-class metrics undefined and stop selection if AP is unavailable. Never average away missing folds. Separate inner selection, fixed validation and eventual testing.

## Uncertainty

One changed decision moves validation accuracy by 100/43 ≈ 2.33 percentage points and test accuracy by 100/44 ≈ 2.27. Each has only 20 positives, so one missed positive changes recall by five points. Fold SD describes heterogeneity with overlapping training complements. Seed variation describes ordering sensitivity. Neither gives a population confidence interval.

Propose 95% Wilson intervals for accuracy and class-conditional recall and specificity with explicit denominators, assuming independent Bernoulli observations within each denominator. For justified paired comparisons within a context, predeclare a common seed and resample matched outcome and score tuples together across models, for example 2,000 paired bootstrap draws with percentile bounds. Report invalid single-class draws and withhold unstable estimates. If verified groups become available resample groups together. Such intervals condition on fitted models and cannot correct selection bias or capture retraining uncertainty.

No verified person identifier establishes row independence. Inner folds may share encoded patterns. M03 previously measured test pattern overlap with training of 15.91% minimal and 0.00% expanded. Neither proves identity or independence. Keep these observations out of selection and partition design. A pattern-disjoint study requires separate approval. Freeze M11/M12 comparisons and uncertainty methods before opening testing.
