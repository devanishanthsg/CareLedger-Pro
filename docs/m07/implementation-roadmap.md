# M07 internal implementation roadmap

Five work packages within M07. Monish owns implementation and Nishanth reviews. No new tracker modules. Paths after Task 01 are proposals. Each gate requires scope approval, clean provenance, zero cost, existing CPU environment, roughly 3 GB target, 4 GB hard limit and at least 1 GB free. Stop on regression, unauthorized access, contract drift or resource breach. No services, real fitting, test evaluation or dataset duplication.

## 01 · Architecture

Depends on verified M06 completion. Read tracked evidence and source, external metadata only. Produce the five files listed in the [planning report](task-01-planning-report.md) under 100,000 bytes. Require 346 passing existing tests, resolved links, model and population review, staged scope review and verified remote tip. Report byte counts and Git evidence. Stop on ancestry mismatch or need for genuine records.

## 02 · Deterministic allocator

After protocol approval, propose machine_learning/simulation/allocation.py and tests/test_hospital_allocation.py. Synthetic fixtures only, in memory with bounded group summaries. Exercise seeded ties, mixed outcomes, duplicate patterns, both scenarios, insufficient classes, impossible targets, greedy failure and canonical replay. Require exact conservation, zero overlap and repeatable expected vectors on feasible fixtures. Record synthetic test results and memory cost. Stop on token dependence, nondeterminism or need for external data.

## 03 · Authorized allocation

Requires Task 02, disclosure rules and separate written permission for source authentication and training allocation. Propose machine_learning/simulation/replay.py, tests/test_hospital_replay.py and docs/m07/allocation-evidence.md. Only trusted M02 replay may inspect underlying sources. Allocate authenticated training only, one study/scenario at a time. Exercise tamper rejection, independent replay, class gates, outer separation and paired-feature equality. Require all [protocol gates](scientific-partitioning-protocol.md). Keep receipts private and release reviewed aggregates only. Stop on missing authorization, infeasibility, sparse disclosure risk or drift. No row exports.

## 04 · Scoped clients

Requires verified receipts, [security review](hospital-data-isolation-and-security.md) and agreement on internal boundaries. Propose machine_learning/simulation/client.py and tests/test_hospital_client.py. Synthetic negative tests first. Genuine scoped training views only with renewed authorization. Bound memory to active client and approved batches. Exercise forged handles, revoked access, wrong contexts, numerical failures and cleanup. Require no cross-site reads or private metadata escapes. Record rejection matrix and lifecycle traces without payloads. Stop if G03 changes or training are needed.

## 05 · Integration and M08 handover

Requires Tasks 02–04 and review of open decisions. Propose tests/test_hospital_integration.py and docs/m07/downstream-handover.md. Use synthetic fixtures and approved aggregates by default. Private replay requires separate permission. Repeat full suite, verify all five contexts, two scenarios, three sites, deterministic equivalence, unchanged frozen splits and disclosure boundaries. Require reproducibility, resource accounting, peer review status and documented unresolved M08 policies. Archive reviewed summaries only. Stop on inconsistent receipts, leakage or unsupported handover claims.
