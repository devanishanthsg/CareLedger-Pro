# M02 | Preprocessing architecture

Planning baseline for Monish and Nishanth. Start with the [M01 handover](../m01/module-completion-report.md), [quality findings](../m01/dataset-quality-report.md) and [feature eligibility review](../m01/feature-eligibility-plan.md). G01 confirmation, G02 review and G03 agreement remain unconfirmed. This plan defines responsibilities and proposed checks. It does not establish a wire format or authorize execution.

## Independent runs

Use a separate policy, outcome, feature list, split registry, fitted state and output directory per study. Never join the studies. Use one CPU environment and process studies sequentially. Follow the existing machine_learning and tests conventions, with external configurable data and run roots. Keep originals immutable. Never write into raw/. Use bounded batches for validation, avoid copying full frames and avoid dense expansion of sparse categories.

| Stage | Inputs and operation | Exit condition |
| --- | --- | --- |
| 1. Verify | Resolve original files from the three M01 acquisition manifests. Compare byte lengths and SHA-256 before and after each run. | Stop on drift, unexpected files in the selected input set or absent lookup sections. |
| 2. Validate | Parse as source strings with automatic NA conversion disabled. Check header order, widths, identifier completeness, explicit marker rules, allowed codes and units. | Report aggregate counts, halt on unknown label semantics or structural errors. Never silently coerce invalid data. |
| 3. Define population | Apply only approved fixed eligibility and prediction cutoff rules locally. Count exclusions in a specified priority order to avoid double counting. | Reconcile source, excluded and eligible counts. Do not estimate rules from outcome associations. |
| 4. Define labels | Apply a versioned study-specific mapping in derived memory. Keep original categories untouched. | Reconcile every outcome with the approved mapping or an explicit unresolved status. |
| 5. Freeze assignment | Construct permitted groups before splitting. Assign simulated client and development, validation or test membership once per group under the approved design. | Validate disjointness, support and reproducibility before any fit. |
| 6. Fit | Learn permitted missingness treatment and representation only on training portions, repeated inside each training fold. | Bind fitted state to split, schema and policy. M03 owns final encoding and scaling. |
| 7. Apply | Transform validation and test with immutable training state. Predefine unknown-category behavior. | No refit or feedback from test. Verify output dimensions, order and types across clients. |
| 8. Record | Recheck originals, reconcile counts, emit a restricted run manifest and disclosure-reviewed summary. | Publish no raw rows, identifiers, row hashes, group assignments or fitted artifacts to Git. |

## Replay and failure handling

Before execution record an approved integer master seed and deterministic derived seeds per study, assignment stage and fold. Specify generator, stable group traversal and tie breaking. Never use process-randomized hash ordering. Retain the actual assignment registry locally under access controls because seeds alone cannot reproduce changing inputs. No seed or split proportion is selected here.

Record source manifest references and checksums, policy version and digest, code revision, runtime and wheel lock, eligibility order, label rules, cutoff, partition version, seeds, client simulation method, fold, fit scope, ordered schema digest, aggregate counts, output digests and UTC time. Keep sensitive metadata local. Suppress identifying small cells in shared reports. Replay compares deterministic fields separately from timestamps and runtime. Fail closed on a mismatch, isolate incomplete outputs and require review before replacing a frozen version.

See [dataset decisions](dataset-preprocessing-policies.md), [leakage controls](leakage-prevention-plan.md), [environment](environment-plan.md) and [roadmap](implementation-roadmap.md).
