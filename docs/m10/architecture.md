# M10 | Global Model Management architecture

Monish · review by Nishanth pending. These are proposed local engineering interfaces. No registry, model, endpoint or shared contract is created by this specification.

## Operating boundary

Use one trusted Python process and one writer. Build on the existing numerical stack and standard-library pathlib, hashlib, json, tempfile and os facilities. Use bounded memory, immutable files and one local head per lineage outside Git. Avoid a second database, queue or distributed storage service. The local head governs only an isolated engineering run. MySQL remains the future authoritative registry. Never allow concurrent local and backend version authorities for one session.

| Responsibility | Proposed handoff |
| --- | --- |
| Initialization | M10 resolves approved policy and delegates canonical zero construction to M08 |
| Artifact validation | Check bounded bytes, trusted digest, schema, carrier and re-encoding before use |
| Version identity | Assign a lineage and monotonically increasing sequence independently of content reuse |
| Candidate validation | Reuse M09 admission and fresh verification with frozen evidence from N08 |
| Provenance | Derive a separate versioned contribution document from those exact admitted entries |
| Advancement | M10 validates the current parent and request identity before any head change |
| Storage | Deduplicate immutable content within the authorized scope and retain version records |
| Retrieval | Resolve a published version and verify history, eligibility and content |
| Distribution | Return a bounded internal result to authorized callers for M08 restoration |
| Backend integration | N02/N03 own MySQL design and integration. N08 coordinates trusted rounds. N12 verifies integrity. N10/N13 own ledger transactions and audit. G03 defines contracts and G05 integrates the system |

See [lifecycle](model-lifecycle-specification.md), [storage and integrity](artifact-and-integrity-specification.md) and [future tests](verification-plan.md).

## Existing dependencies and integration decisions

The [M09 handover](../m09/m10-handover.md) and [closure](../m09/module-closure-report.md) establish the local candidate contract. The [N02 dictionary](../../database/docs/data-dictionary.md), [transaction rules](../../database/docs/transactions.md) and [N03 integration notes](../../database/docs/n03-integration.md) describe a separate MySQL and FastAPI boundary. N03 documents local synthetic integration with independent review deferred. No database connection or schema change is required for planning.

| G03 area | Observed difference and decision required |
| --- | --- |
| C07 | M08 Operation has separate uint32 round and parent version. N02 requires result version = round_no = base_version + 1 with a separate attempt. Map explicitly and reject incompatible contexts. M09 allows approved pairs. T08 freezes three participants and blocks incomplete rounds. Never submit a partial local result to that flow |
| C09 | Local revision 1 canonical JSON and proposed CLM1 have different bytes. N02 describes CLM1 length 50 + 8d under a 16,384-byte cap. Agree on conversion, signed bytes, digest domains, class order and cross-language golden vectors before interchange |
| C10 | Map simulated sites and session names to authenticated identities. Bind execution, update and submission IDs, count evidence and status. SQL limits each update count to 10,000,000. M09's larger total ceiling does not supersede it |
| C11/C25 | Agree on durable request receipts, access control, transaction isolation, conflicting retries, crash recovery and retention. Preserve original outcomes |
| C13 | T08 freezes entries by canonical UUID order before aggregation. M09 computes in sim-a/b/c order. Preserve a bijection and both orders. Agree on contribution evidence, signatures, disclosure and manifest digest conventions |
| C14 | global_models uses session_id plus unsigned SMALLINT model_version and an external public UUID. Agree on mapping session identity, version exhaustion, publication privileges and ledger recovery. Do not expose internal SQL keys |

N02's unique producing round and session/version constraints complement transactional checks. T12 registers intent and pending ledger work. T15 permits AVAILABLE only after confirmation and verified bytes. T16 advances the experiment. Local publication cannot claim these transitions. Keep [all G03 corrections](../../contracts/corrections-register.md) open, including feature delivery, CJ1 compatibility, durable retries, post-freeze disablement, RPC trust and local inference. Resolve these with Nishanth before deployment.

## Provisional roadmap

1. **Architecture and lifecycle specification.** Review these boundaries, failure cases and test criteria.
2. **Initialization and canonical identity.** Verify zero states and artifact identities for five synthetic profiles after approval.
3. **Acceptance and advancement.** Verify fresh evidence binding, deterministic provenance, idempotency and conflicts.
4. **Local registry and recovery.** Test staged publication, retrieval, internal distribution, restoration and interruption handling in isolation.
5. **Closure and M11 handover.** Reconcile verification evidence, resources, limitations and integration decisions before handover.
