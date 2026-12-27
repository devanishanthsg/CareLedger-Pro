# M01 · Dataset selection roadmap

Owner Monish · Peer reviewer Nishanth · Proposed sequence only

| Stage | Work and exit evidence | Stop or reconsider when |
|---|---|---|
| Task 01 · Metadata review | [Candidate assessment](dataset-candidate-assessment.md), [requirements](dataset-requirements.md) and [conditional shortlist](dataset-shortlist.md) | Do not acquire data in this stage |
| Proposed Task 02 · Diabetes decision | Review 012 v1 license, pregnancy-only reference group, prediabetes handling, inclusion criteria and survey limitations. Record an explicit accept, revise or reject decision and acquisition plan. | Endpoint needs clinical confirmation or future incidence, terms change, approvals missing or insufficient space |
| Later authorized acquisition | Obtain only the approved artifact from its source. Record version, source URL, acquisition date, rights snapshot, package size and member names. | Changed release, unexpected contents, credentials requested outside the official flow or resource ceiling threatened |
| Integrity and data audit | Calculate SHA-256 for archive and retained members locally. Compare with publisher digest if supplied. Otherwise record a local reproducibility baseline, without claiming source authenticity. Verify headers, class counts, sentinels, duplicates, grouping keys, eligible population and missingness. | Digest mismatch, ambiguous mapping, unsupported populations or unmanageable leakage |
| Design review | Freeze ordered schema, units, timing, split manifests, evaluation protocol, seed list, class support rules and privacy restrictions. Review client comparability before dependent implementation. | Unsuitable class coverage, patient overlap or post-cutoff features |
| Subsequent studies | Repeat independent rights and suitability reviews for Cleveland and UCI 296. Require a site harmonization review before any heart-site pooling. Resolve readmission boundary and follow-up limitations. | Any requirement cannot be supported by the chosen source |

## Approval dependencies

The [module tracker](../module-tracker.md), [outstanding verification register](../outstanding-verifications.md) and [handoff](../monish-handoff.md) retain open decisions. Monish should record G01 confirmation. Nishanth's conditional G02 and G03 positions still require review, including the [corrections register](../../contracts/corrections-register.md). Agree on the common preprocessing profile and inference boundary before implementation. G04 repository access was exercised, while shared workflow review remains distinct. G05 integration remains open.

The project handoff proposed a shorter M01 branch name. Task 01 explicitly authorized feature/ml-m01-dataset-selection from develop, which governs this documentation task. Shared trackers and contract files were left untouched.

## Review checklist

- [ ] Monish and Nishanth approve one diabetes objective and a dated source revision.
- [ ] Record attribution, file access conditions, privacy restrictions and a storage budget including temporary expansion.
- [ ] Confirm permitted demographic uses and a minimum reporting policy for small groups.
- [ ] Confirm grouping feasibility, simulation language, paired evaluation design and local CPU constraints.
- [ ] Authorize acquisition separately. No checksum, file statistics or approval is implied by this plan.
