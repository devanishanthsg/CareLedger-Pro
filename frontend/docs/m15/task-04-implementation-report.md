# M15 Task 04 — Machine learning evaluation

Monish · Peer review by Nishanth · Base a4ce8001b9d23b06e705711ead98b3372d1f1c45

## Reading the view

On /analytics, select one study, partition and evaluation scope. Model performance currently reports a disconnected source. M11, M12, G03 and G07 remain pending. These displays support research only. No score, sample count or interval is estimated by the UI.

ResearchAnalyticsPage passes the current workspace to Results. The workspace allowlist, scope, selected study, partition, methods and shared metadata must agree before the view receives records. Hospital views permit their own scope and authorized global Federated results only. The future service must authorize and minimize data before delivery. Browser checks cannot enforce isolation.

## Display and validation

- Evaluation adapts internal analytics rows to Task 03. ScoreTrack and DotPlot draw Accuracy, Precision, Recall, F1-score, ROC-AUC and the existing PR-AUC summary on fixed linear axes from 0 to 1 with quarter ticks. Shapes match the shared legend. There is no winner selection or ROC curve.
- validateMeasurement normalizes explicit percentages and fractions and calls validateBounds for supplied intervals. The visible table retains exact numbers, interval endpoints, method and optional level. Unavailable, undefined and genuine zero are distinct. Invalid readings suppress the affected metric.
- Single scores require validateProvenance. For each complete multi-method metric, compareExperiments checks the entire group under a matched-seed method design. Dataset, population, protocol, lineage, partition recipe, controlled settings, training relationships, definitions and uncertainty conventions must support the comparison. Incomplete arms suppress the comparison. The current adapter covers individual seeded runs only.
- ConfusionMatrix uses validateMatrix and DataTable. The first declared axis labels rows and the second labels columns. Distinct class labels, square dimensions, nonnegative safe integer counts and consistency with any supplied total are required. The displayed total sums the cells. A single matrix can stand alone. Multiple matrices require at least one compatible score comparison.
- Visualization hides redundant SVG from assistive technology. Captions and scoped headers identify cells. Tables scroll locally with keyboard focus. Loading, empty, disconnected and error views clear prior results. No new animation was introduced.

## Verification before publication

Node ran 119 tests with 119 passes, including seven new analytics cases. A new assertion initially included matrix cells in the score count. It now checks the score table separately. Vite 8.4.6 transformed 90 modules in a successful 452 ms build. JS was 342.03 kB (106.25 gzip), CSS 42.73 kB (9.43 gzip).

Chrome passed 140 workflow and 35 targeted checks across two runs. Production preview and an isolated development module were checked at 320, 375, 768, 1024, 1280 and 1440 px. Study changes, unavailable state, SVG sizing, tick separation, marker visibility, table focus and scrolling, reduced motion and document overflow were checked. Neither run recorded warnings, errors or external HTTP requests. No manual screen reader evaluation was performed.

Temporary screenshots outside Git use M15-04-live and M15-04-synthetic with 375 and 1440 suffixes. Synthetic stationery examples exercise separate rendering cases and have no experimental interpretation. The production JS scan found no fixture or harness markers. No dependency, backend, persistence, export or network changes.

## Storage in bytes

| Area | Baseline | After build before report and Git publication |
| --- | ---: | ---: |
| Project | 62505831 | 62530983 |
| Frontend | 61858278 | 61883430 |
| Source | 299349 | 306661 |
| Tests | 52736 | 56952 |
| dist | 496718 | 510342 |
| Git | 620429 | 620429 |
| node_modules | 60817233 | 60817233 |
| Shared npm cache | 926692515 | 926692515 |

D drive free space was 69211459584 bytes after build. See the execution handoff for the final Git hash and post-publication measurements.
