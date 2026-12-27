# M02 | Seven proposed tasks in dependency order

Monish owns implementation. Nishanth reviews. Only Task 01 is in scope now. Later tasks require separate authorization. Outstanding G01–G03 and research decisions remain open.

| Task | Depends on | Scope and evidence required to exit |
| --- | --- | --- |
| 01 Architecture and environment planning | Verified M01 handover | Publish the six planning documents, verify references, storage and Git ancestry. No runtime changes. |
| 02 Isolated CPU environment | 01 and installation authorization | Recheck [wheel plan](environment-plan.md), available space and release safety. Create one approved environment, pin hashed wheels, measure cache and environment growth, verify imports and synthetic smoke tests. Stop before any source build. |
| 03 Immutable ingestion and validation | 02 and codebook review | Validate manifests, read-only paths, headers, markers, units and lookup sections independently. Test invalid schemas and hash drift with synthetic data. Reconcile aggregate counts with M01. |
| 04 Eligibility and outcome rules | 03 and approved endpoints | Implement only reviewed fixed rules from [dataset policies](dataset-preprocessing-policies.md). Test unsupported labels, timing exclusions and count reconciliation. Block unresolved cases. |
| 05 Grouping and frozen partitions | 04, approved group rules and support thresholds | Verify deterministic assignment, group isolation, class support, restricted persistence and replay. Defer unsupported client designs. No fitted state yet. |
| 06 Training-only preprocessing boundaries | 05 and approved missingness policies | Implement permitted treatment within training folds and immutable application interfaces. Prove held-out changes cannot affect fitted state. Reserve final representation and scaling for M03. No model training. |
| 07 Verification and handover | 06 | Repeat regression, leakage, integrity, resource and disclosure checks. Reproduce manifests and document unresolved contract decisions for M03. Require peer review before claiming closure. |

For each authorized change review the scoped diff, verify all applicable tests, publish only approved artifacts on the M02 branch and compare remote and local hashes. Never commit restricted outputs.
