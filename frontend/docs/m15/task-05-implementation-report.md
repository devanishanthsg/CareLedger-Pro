# M15 Task 05 — Federated learning visualizations

Monish · Peer reviewer Nishanth · Base 57c67ba79fccc8f51fa7d6eea50e1399b9f029e9

## Reading the views

Both /analytics and /learning remain disconnected. No session, progress, weight or result is simulated in the application. The internal display inputs below are provisional. M07–M12, G03 and G07 remain dependencies for genuine evidence.

- TrainingConvergence and RoundLine display a single global series per panel. Each observation supplies its checkpoint model, named metric and evaluation context. Sort by actual round. Reject duplicates or changed study, experiment, population, lineage, training data, protocol, seed, partition or metric convention. Round zero needs an explicit initial evaluation and valid value. Lines join adjacent defined checkpoints only. Horizontal distance follows round number. The table gives every supplied round. Missing observations remain gaps. Stopping does not establish convergence.
- Scores use the Task 03 definitions for Accuracy, Precision, Recall, F1-score, ROC-AUC and PR-AUC with a fixed fraction axis. The narrow training loss extension accepts finite objective units with a named calculation. Loss axes include zero. Loss intervals are unsupported.
- PartitionComparison reuses Task 04 DotPlot. Two distinct global federated experiments must cover IID and Non-IID at a common positive checkpoint. compareExperiments checks the partition contrast with matched seeds, definitions, evaluation population and controlled conditions. Mismatches produce feedback. Each pair covers one seed, with no inference of significance.
- ParticipationGrid displays supplied round statuses as text in a scoped table. Participated, Update accepted, Update rejected, Did not participate and Unknown remain distinct. Missing updates are unknown.
- AggregationWeights uses horizontal bars on 0–1. Only an explicitly disclosure-approved FedAvg ledger with resolved participation is eligible. Each unique site must have an accepted update for that round. Finite fractions or percentages must normalize into [0,1]. Complete sets cover all accepted sites and sum to one within absolute tolerance 1e-9. Partial sets cover a strict subset and may not exceed one beyond tolerance. No renormalization, inferred contributions, ownership or quality claims.
- ResourceChart and Bars display one definition per panel. Model download, update upload, round communication and supplied total communication use safe nonnegative integer bytes. Separate measured and estimated values, serialized payloads and network traffic. Local training, global aggregation, round duration and supplied total training use milliseconds converted from explicit s or ms. Wall clock and summed client processing remain separate. Per-round rows require unique positive rounds. Totals accept one unnumbered observation. Never sum traffic or timings. Each panel scales from zero to its own maximum. Use table numbers across panels.
- Shared Visualization supplies the legend, numerical DataTable and optional MeasurementDetails. VisualizationFeedback handles missing evidence. SVG is redundant with the table. No new animations.

## Access and limitations

The service must authorize and minimize every envelope and its nested observations. Display checks cannot authenticate a caller or verify experiment claims. Analytics requires the selected study and permitted overall or authorized global scope. The matched pair and weight displays are administrator-only. Hospital training views restrict columns to their own site and resources to scoped local training, downloads and uploads. No sample counts, new network calls, storage, exports, backend changes or packages.

## Verification

Node ran 128 tests with 128 passes including nine new cases. Vite 8.4.6 transformed 93 modules in a successful 462 ms build. JavaScript was 351.48 kB (109.05 gzip) and CSS 43.23 kB (9.54 gzip).

Chrome passed 140 existing workflow checks plus 43 targeted checks. Production preview and isolated synthetic stationery views ran at 320, 375, 768, 1024, 1280 and 1440 px. Checks included visible keyboard focus, expandable details, horizontal table scrolling, captions, scoped headers, SVG widths, reduced motion and document overflow. Zero warnings, errors or external HTTP requests were recorded. Manual screen reader review remains outstanding.

Temporary PNGs use M15-05-live for analytics, M15-05-learning for training and M15-05-synthetic for the isolated development harness, with 375 and 1440 suffixes. No fixture markers were found in production JS.

## Storage in bytes

| Area | Before | After verification before report and Git publication |
| --- | ---: | ---: |
| Project | 62553130 | 62585405 |
| Frontend | 61887556 | 61919831 |
| Source | 306661 | 321482 |
| Tests | 56952 | 64452 |
| dist | 510342 | 520296 |
| Git | 638450 | 638450 |
| node_modules | 60817233 | 60817233 |
| Shared npm cache | 926692515 | 926692515 |

D drive had 69211385856 bytes free after verification. The execution handoff records publication and post-commit sizes.
