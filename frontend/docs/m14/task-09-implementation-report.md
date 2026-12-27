# M14 Task 09 · Research analytics

Owner Monish · Reviewer Nishanth · feature/m14-frontend-ui
Baseline a3a3aa9933166f55ec73d6db0b36de33d9d6756d

## Review flow

Open /login, choose a demonstration workspace and follow Research analytics to /analytics.
Select diabetes, heart disease or 30-day readmission, IID or Non-IID, and a scope.
The selection describes a planned experiment. The interface stays disconnected and export stays disabled.

- Administrator overall compares local-only, centralized and federated approaches. Each site view compares local-only and federated approaches.
- Hospitals A, B and C see their own site and a separate authorized global federated view. Future services must enforce authorization before providing aggregates.
- Model performance uses a 0–1 scale for accuracy, precision, recall, F1, ROC-AUC and PR-AUC. No ranking or convergence curve is inferred.
- Audit overhead distinguishes submission from finality and lists confirmation latency, throughput, artifact and Merkle verification times and storage growth.
- Resource efficiency covers training duration, CPU, peak memory, communication and disk. Build measurements below are engineering evidence only.

## Evidence boundaries

The page reuses study definitions and workspace context. Results renders disconnected, loading, empty, error and available states. The measures module defines provisional display conventions only. It rejects stale selections, duplicate or out-of-scope methods and incomplete provenance. Compared rows must agree on study, dataset version, split, positive class, partition, seed, scope and metric definitions. Each arm identifies its training configuration and model version separately. Unknown readings stay unavailable, explicitly undefined readings remain distinct and valid zero survives formatting.

M11 experiments, M12 evaluation, M15 charts and G07 validation remain pending. G02 and G03 approvals are unconfirmed. No API, patient data, persistence, new libraries or backend edits. Simulation Mode and the research disclaimer remain visible.

## Verification before publication

- Checks 1–13 passed for baseline, route, workspace identity, studies, distributions and categories.
- Checks 14–26 passed for metrics, methods, units, compatible evidence and provenance. Only tests use synthetic nonclinical readings.
- Checks 27–33 passed for stale data, feedback states, export, evidence and role boundaries.
- Checks 34–41 passed for labels, caption and scoped headers, keyboard focus, loaded Manrope and Inter, contrast, reduced motion and layout. Selected text pairs include white on forest (14.51 to 1) and forest on canvas (13.47 to 1). This is targeted coverage, without physical device or screen reader certification.
- Checks 42–49 passed for prior screens, unchanged 14-route inventory, console, tests, build, preview, dependency integrity and storage.
- Checks 50–52 are post-commit publication checks recorded in the execution response.

Chrome production preview on 127.0.0.1 port 4184 passed 196 assertions with zero console errors and zero external HTTP requests. Development smoke check used port 5184. Keyboard selection moved through all studies, changed IID to Non-IID and switched and restored scope. Desktop and mobile captures cover administrator and Hospital A in all categories.

| Width in px | Model | Audit | Resources | Document overflow |
| --- | --- | --- | --- | --- |
| 320 | 4/4 | 4/4 | 4/4 | None |
| 375 | 4/4 | 4/4 | 4/4 | None |
| 768 | 4/4 | 4/4 | 4/4 | None |
| 1024 | 4/4 | 4/4 | 4/4 | None |
| 1280 | 4/4 | 4/4 | 4/4 | None |
| 1440 | 4/4 | 4/4 | 4/4 | None |

All 47 automated tests passed, including seven analytics tests. Vite 8.4.6 transformed 76 modules in a 597 ms build. JS 313.31 kB (97.52 gzip), CSS 37.64 kB (8.36 gzip).

Source grew from 247,043 to 259,309 bytes. Tests grew from 19,048 to 23,583 bytes. Dist grew from 467,498 to 476,541 bytes. Before this report, frontend occupied 61,702,067 bytes and project 62,202,526 bytes. Shared npm cache stayed at 926,692,515 bytes. No expenditure.
