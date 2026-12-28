# Module tracker

40 original modules, comprising 15 for Nishanth, 15 for Monish and 10 shared.
N01–N03 are integrated. N04 and N05 each have an integrated foundation.
N05-B is part of N05. N09-A is separate prototype evidence within N09.
Earlier module evidence describes the checks at that stage.

## Nishanth

| ID | Module | Status |
|---|---|---|
| N01 | Backend architecture | IMPLEMENTED and integrated. Nishanth's owner review passed with Codex assistance. Monish's independent review is deferred. [FastAPI foundation](../backend/README.md) includes typed configuration, v1 health, C02 errors, request IDs, safe logging, CORS and OpenAPI. Windows Python 3.12.3, pip check clean, 46 passed, 0 failed, 0 skipped. Live loopback verified both health routes, docs, schema, 404 and shutdown. Training unavailable, dependency checks and N04 body limits pending. |
| N02 | Database design | DESIGN COMPLETE and integrated — Owner review passed with Codex assistance. Monish's independent review is deferred. Nishanth owns the [reference DDL, ERDs, dictionary, transactions, indexes, estimates and test plan](../database/README.md). N02-R1 aligns CLM1, profile, manifest and ledger limits with the G03 working baseline. Static checks passed for 23 tables and 69 future cases including G05-F01. C-FIX-03 physical design only. Shared ML, ledger and recovery decisions open. MySQL execution, migrations and runtime verification pending N03. |
| N03 | Database integration | IMPLEMENTED and integrated in [PR #6](https://github.com/devanishanthsg/CareLedger-Pro/pull/6). [N03-R1 evidence](../database/docs/n03-integration.md) covers MySQL 8.0.44, SQLAlchemy, Alembic and FastAPI. 46 regressions, 12 new offline tests and 27 live tests passed. Owner-led review with Codex. Independent review, 8.4 LTS, restart and recovery verification deferred. |
| N04 | REST API development | PARTIAL. [PR #7](https://github.com/devanishanthsg/CareLedger-Pro/pull/7) integrated the request admission foundation. The 26 proposed business operations, multipart parsing and individual part limits remain open. |
| N05 | Authentication | PARTIAL. [N05-B](n05-b-integration.md) implemented and integrated in PR #8. Both runs passed 280 tests including 30 live MySQL cases. Owner review passed. Independent review deferred. Shared contracts, public endpoints, account bootstrap, abuse protection, write approval and end-to-end client testing remain open. |
| N06 | Role-based access control | NOT_STARTED |
| N07 | Hospital management | NOT_STARTED |
| N08 | Federated training orchestration | NOT_STARTED |
| N09 | CometBFT blockchain network | N09-A single-validator feasibility verified in [PR #3](https://github.com/devanishanthsg/CareLedger-Pro/pull/3), published separately. Independent review deferred. Full N09 and N09-B remain open. |
| N10 | Blockchain transaction management | NOT_STARTED |
| N11 | Merkle tree system | NOT_STARTED |
| N12 | Model integrity verification | NOT_STARTED |
| N13 | Audit trail | NOT_STARTED |
| N14 | Backend security testing | NOT_STARTED |
| N15 | Performance and resource optimization | NOT_STARTED |

N09-A covers early feasibility and single-validator development. N09-B covers
the full network and four-validator research. Both are subdivisions of N09.

## Monish

| ID | Module | Status |
|---|---|---|
| M01 | Dataset selection | NOT_STARTED |
| M02 | Data preprocessing | NOT_STARTED |
| M03 | Feature engineering | NOT_STARTED |
| M04 | Diabetes prediction | NOT_STARTED |
| M05 | Heart disease prediction | NOT_STARTED |
| M06 | Readmission prediction | NOT_STARTED |
| M07 | Hospital simulation | NOT_STARTED |
| M08 | Local training | NOT_STARTED |
| M09 | FedAvg aggregation | NOT_STARTED |
| M10 | Global model management | NOT_STARTED |
| M11 | Comparative experiments | NOT_STARTED |
| M12 | Model evaluation | NOT_STARTED |
| M13 | Frontend architecture | NOT_STARTED |
| M14 | User interfaces | NOT_STARTED |
| M15 | Visualization | NOT_STARTED |

## Shared

| ID | Module | Status |
|---|---|---|
| G01 | Requirements | Nishanth approved, Monish confirmation pending |
| G02 | Architecture | Conditionally approved by Nishanth, peer review and feasibility pending |
| G03 | Communication contracts | Conditionally approved by Nishanth, shared approval and six corrections pending |
| G04 | Repository setup | Local foundation prepared, remote synchronization and shared review pending |
| G05 | Integration | [G05-R3](development-workflow.md#g05-r3-prerequisite-review) completed the N03 prerequisites. End-to-end integration remains open. |
| G06 | End-to-end testing | NOT_STARTED |
| G07 | Research validation | NOT_STARTED |
| G08 | Resource optimization | NOT_STARTED |
| G09 | Documentation | NOT_STARTED |
| G10 | Final demonstration and viva | NOT_STARTED |

Review [outstanding verifications](outstanding-verifications.md) before changing
approval or implementation status.
