# Contract registry

Proposed v1.0 under `/api/v1` for REST operations. Internal, numerical and ledger
interfaces have their own boundaries. The other team member reviews each
primary owner's work. Both approve shared changes.

| ID | Contract | Primary owner | Boundary |
|---|---|---|---|
| C01 | Global API conventions | Nishanth | REST clients and FastAPI |
| C02 | Standard API errors | Nishanth | API to clients |
| C03 | Authentication | Nishanth | User and service login |
| C04 | Resource authorization | Nishanth | Authenticated principal to protected resource |
| C05 | Hospital management | Nishanth | Administrator to hospital service |
| C06 | Training session | Nishanth | Administrator and enrolled clients to orchestrator |
| C07 | Round lifecycle and participation | Nishanth | Orchestrator to clients and worker |
| C08 | Feature representation | Monish | Preprocessing to clients and validators |
| C09 | Model artifact format | Joint | Numerical model to CLM1 candidate bytes |
| C10 | Hospital update submission | Joint | Hospital service to submission API |
| C11 | Idempotency and receipts | Nishanth | Retried commands to durable outcomes |
| C12 | Federated algorithm semantics | Monish | Common profile to local training |
| C13 | Aggregation engine interface | Monish | Frozen parameters to weighted FedAvg |
| C14 | Global model registry | Nishanth | Registered versions to authorized clients |
| C15 | Artifact storage and verification | Nishanth | Stored bytes to verified distribution |
| C16 | Blockchain transaction | Nishanth | Python adapter to ABCI via CometBFT |
| C17 | Digital signature | Nishanth | Restricted coordinator signer to verifier |
| C18 | ABCI application | Nishanth | Consensus engine to replicated state |
| C19 | Ledger confirmation and trust | Nishanth | Committed records to publication checks |
| C20 | Submission manifest and Merkle tree | Nishanth | Frozen records to context-bound root |
| C21 | Inclusion proof | Nishanth | Authorized update to proof consumer |
| C22 | Audit event and checkpoint | Nishanth | Operational records to evidence batches |
| C23 | Transactional outbox | Nishanth | MySQL transaction to ledger dispatch |
| C24 | Background worker | Nishanth | Durable jobs to leased execution |
| C25 | Database persistence | Nishanth | Services to transactional repositories |
| C26 | Evaluation import | Monish | Aggregate research results to backend |
| C27 | Local prediction | Monish | Verified model to hospital-local inference |
| C28 | Frontend integration | Monish | FastAPI responses to React |
| C29 | Health and resources | Nishanth | Bounded operational status to dashboard |
| C30 | Shared synthetic fixtures | Joint | Synthetic inputs and expected outcomes |
| C31 | Cross-language interoperability | Nishanth | Python and Go transaction interpretation |
| C32 | Contract change management | Joint | Producer and consumer review |

See the [original report reference and review process](README.md) and
[unresolved corrections](corrections-register.md).
