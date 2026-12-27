# M15 Task 07 — Resource efficiency visualizations

Monish · Peer reviewer Nishanth · Base 768f3684c66076b907115e71c4229def1e69092b

## Reading the charts

ResourceTrends presents operational windows on System Monitoring and historical experiments under Research Analytics → Resource efficiency. Both production routes remain disconnected. The separate planning card retains the 3 GB project target, 4 GB working limit, 1 GB free buffer, 700 MB frontend allocation, local CPU and ₹0 budget. These limits say nothing about available CPU or RAM.

- SampleLine shares native SVG rendering with training convergence. Elapsed time uses integer milliseconds from the observation start. A window spans zero through the stated duration. Ordered points join only at exactly one declared sampling interval. Absent cadence means points only. Explicit missing or undefined observations interrupt the line. No resampling.
- CPU uses explicit percent units and either capacity normalization (0–100) or a summed-core basis (nonnegative, potentially over 100). Process and system scopes remain distinct.
- Memory requires nonnegative safe integer bytes and a resident or virtual definition. The chart uses MiB (bytes divided by 1,048,576). Decimal MB uses 1,000,000 bytes. Original byte counts remain in the numerical table. No process summation.
- The latest observed value, its elapsed time, valid count and ringed peak come from defined samples. Tied peaks are marked in both SVG and table. Sampling may miss spikes. A mean appears only when supplied with a method, matching sample count and compatible unit and range. Time weighting needs a documented rule. The UI does not reconstruct or independently verify the supplied mean.
- Task 03 validation rejects invalid values. Duplicate times, mixed definitions and conflicting observation metadata withhold the series. A comparison uses separate charts with shared axes only for distinct experiments sharing a design, source, workload, configuration, scope, environment, duration, protocol, cadence and measurement conventions. No efficiency ranking.
- At most 500 observations per run, four runs per metric and eight panels per view. Oversized inputs are withheld without truncating peaks. The shared Visualization shell provides the legend, source, scoped numerical table and expandable provenance.

## Access and dependencies

Only administrator context may display operational windows. Research data must match study, distribution and permitted evaluation scope. Hospital releases additionally require explicit approval. The service must authorize data and supply safe display labels without restricted host or process identifiers. Internal props are provisional. M08, M09, M11, M12, N15, G03, G07 and G08 remain dependencies. No monitoring, polling, browser hardware access, backend changes or new dependencies. Disk and API charts remain deferred.

## Verification

Node passed 145 of 145 tests including eight new cases. Vite 8.4.6 transformed 100 modules in 438 ms. JavaScript was 364.98 kB (113.69 gzip) and CSS 44.13 kB (9.65 gzip).

Chrome passed 140 existing workflow and 43 targeted checks. Production preview and an isolated synthetic stationery module ran at 320, 375, 768, 1024, 1280 and 1440 px. Checks included focus visibility, keyboard scrolling, disclosure controls, captions, table headers, point and peak counts, responsive SVG sizing, reduced motion and page overflow. Both runs reported zero console warnings, errors and external HTTP requests. Manual screen reader verification remains pending.

Temporary PNGs outside Git use M15-07-monitor, M15-07-live (analytics) and M15-07-synthetic at 375 and 1440 px. No tested fixture markers were found in production JavaScript.

## Storage in bytes

| Area | Before | After build before report and publication |
| --- | ---: | ---: |
| Project | 62665770 | 62690077 |
| Frontend | 61955740 | 61980047 |
| Source | 332989 | 343651 |
| Tests | 71676 | 78616 |
| dist | 527988 | 534693 |
| Git | 682906 | 682906 |
| node_modules | 60817233 | 60817233 |
| Shared npm cache | 926692515 | 926692515 |

D drive had 69211226112 bytes free after verification. The execution report records post-publication sizes and the final hash.
