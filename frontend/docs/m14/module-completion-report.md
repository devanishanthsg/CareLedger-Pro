# M14 — Frontend UI implementation

**Under peer review** · Owner Monish · Reviewer Nishanth

All fourteen implementation tasks have reached the frontend handoff. Nishanth's decision is pending. See the [verification matrix](task-14-implementation-report.md) and [local setup](../../README.md).

## Task register

| Task | Delivered scope |
| --- | --- |
| 01 | Visual specifications, asset and motion plans, interfaces and roadmap |
| 02 | Original responsive landing, study cards, methodology, FAQ and launch |
| 03 | Four demo identities, role dashboards, sidebar, mobile drawer and shortcuts |
| 04 | Simulated directory, local participation changes and reset |
| 05 | Three prediction studies and schema-driven form safeguards |
| 06 | Federated workflow and local configuration preview |
| 07 | Study registry, scope, metadata and version presentation |
| 08 | Ledger history and verification views |
| 09 | Experiment selection, comparable measures and provenance |
| 10 | Monitoring, explicit units, service health and separate resource policy |
| 11 | Read-only audit records, filters, paging and details |
| 12 | Authorized links, memory-only study continuity and exit reset |
| 13 | Shared tokens, responsive styles, focus, accessible names and motion |
| 14 | Regression, browser, resource and security checks and updated documentation |

## Runtime and evidence

React 19.3.1, React DOM 19.3.1 and React Router DOM 7.18.8. Vite 8.4.6 and @vitejs/plugin-react 6.4.0 for development and build. Plain CSS, local Manrope and Inter, local SVG and Node's test runner. No new packages for final verification. Cost ₹0.

All 14 paths, four workspaces, allowed and denied navigation, study continuity, logout and history were exercised. 78 Node tests and 444 Chrome and Edge assertions passed. Build output was 492,103 bytes. The handoff baseline used 61.77 MB frontend and 62.36 MB overall including Git. Shared npm cache was 926.69 MB outside the project. Source and build size stayed unchanged. See the publication receipt for final documentation and Git growth.

## Peer review checklist

- [ ] Reproduce the full test run, production build and loopback preview.
- [ ] Follow both administrator workflows and all three site workflows. Check access denial, switching, Back and exit.
- [ ] Verify the three study choices, unavailable model inputs and disabled execution. Confirm missing readings remain distinct from zero.
- [ ] Check ledger evidence, audit read-only behavior and disabled export. Confirm simulation and research disclaimers.
- [ ] Review keyboard navigation, mobile drawer, responsive tables and zoom. Arrange physical-device and spoken screen-reader review.
- [ ] Review the feature branch diff, dependency pins and storage budget. Record findings and an explicit review decision.

## Integration boundaries

No genuine authentication, hospital isolation, server data, model training, clinical predictions, blockchain verification or live monitoring is claimed. G02 and G03 remain unconfirmed. Future services must enforce authorization and redaction. Dataset schemas, model versions, verified experiments and audit evidence must come from approved sources.

Recommended next module after review is M15 visualization, subject to evidence availability and contract approval. No M15 implementation is included.
