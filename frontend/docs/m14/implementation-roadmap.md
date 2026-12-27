# M14 · Fourteen-task implementation roadmap

Owner Monish · Peer reviewer Nishanth · Frontend UI only

Task 01 branches from M13 ae6c96021e458acffd128185a478293a6a2a735f while peer review remains open. Preserve both M13 pull requests. Recheck review outcomes before dependent work. G02 and G03 approval remains unconfirmed. The sequence below describes proposed work, with separate authorization required to begin later tasks.

| Task and scope | Depends on | Acceptance evidence | Excluded |
|---|---|---|---|
| 01 Visual design and interface planning | Verified M13 base | Five reviewed documents, route inventory, contrast calculations, tests and build | Source edits or asset acquisition |
| 02 Landing page redesign and animations | 01 review, font and artwork clearance before use | Responsive hero, capabilities, methodology, FAQ and launch links work with fallback type and reduced motion | Template imports, remote fonts, new libraries |
| 03 Workspace and dashboard visual refinement | 02 tokens and M13 navigation | Four choices reach correct overview, drawer and focus pass keyboard checks | Authentication or changed guards |
| 04 Hospital management | 03 admin shell | Keyboard site inspection and disconnected state, denied hospital route | Site mutations |
| 05 Healthcare prediction | 03 hospital shell | Three task descriptions and unavailable output, denied administrator route | Unapproved fields, patient data or inference |
| 06 Federated learning | 03 scope and 02 network graphic | Round view has textual equivalent and site-limited hospital scope | Training execution |
| 07 Model registry | 03 scope and 05 task labels | Accessible scoped selection and empty comparison | Model download or deployment |
| 08 Blockchain explorer | 07 model context | Read-only references wrap and unknown status is explicit | Signing or ledger writes |
| 09 Research analytics | 05–07 concepts | Table alternative and hospital-only local view, no unsourced values | Fabricated measures or individual records |
| 10 System monitoring | 03 admin shell | Manual refresh states and unknown availability accessible | Live probing or service controls |
| 11 Audit logs | 03 admin shell and 08 terminology | Filters, clear action and redacted empty view accessible | Raw logs and export |
| 12 Demonstration interactions | 04–11 interface states | Labelled local state transitions reset on workspace change and refresh | Persistent storage or simulated medical results |
| 13 Visual consistency, animation and accessibility | 02–12 | Record zoom, keyboard, contrast, screen reader and reduced-motion checks across layouts | Scope expansion or motion-only information |
| 14 Final testing and verification | 13 and review findings | Route and role matrix, test and build output, resource evidence, limitations and handover | Automatic merge or unsupported readiness claims |

## Gates for each task

- Follow [page scope](page-interface-specifications.md), [visual tokens](visual-design-specification.md), [motion rules](typography-and-motion.md) and [asset review](visual-asset-plan.md). Keep all 13 foundational components available. Preserve centralized routing, shared layouts and regression coverage.
- Use localhost only, CPU-only and ₹0. Keep frontend below 700 MB including attributable cache growth, project target 3 GB, ceiling 4 GB and free space at least 1 GB. Measure shared npm cache separately. Retain existing dependencies unless expressly approved.
- Keep Simulation Mode and research disclaimers. No secrets, patient records, tracking, external assets or clinical claims. Leave data-dependent controls unavailable until separately authorized. Backend work, authentication and new contracts require separate scope and approved architecture and communication contracts.
- Run node --test tests/architecture.test.js and npm run build from frontend. Review security, resource deltas and the full diff. Stage only assigned files. Commit with module and task number and push verified work to feature/m14-frontend-ui. Confirm matching remote hash and clean status. Stop on failures or conflicts. No force push, automatic rebase, pull request creation or merge.
