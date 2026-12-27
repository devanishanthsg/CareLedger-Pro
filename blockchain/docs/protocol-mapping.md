# Prototype protocol and recovery

This mapping uses the explicit N09-A working baseline. Complete G02 and G03 reports were unavailable. Shared decisions remain open. The development chain has one authorized coordinator, careledger-dev as chain ID and coordinator-dev as signer ID. Genesis authorizes the public key. These fixed identifiers meet the 1–64 ASCII requirement.

## CJ1 and signatures

UTF-8, no BOM or trailing bytes. Object names follow [a-z][a-z0-9_]* in ascending ASCII order. Arrays preserve order. Strings use printable ASCII and standard escapes for quotation marks and backslashes. Solidus and HTML-sensitive characters remain literal. Booleans are supported. Neither schema permits null. Integers are decimal within ±9,007,199,254,740,991. No leading zeros, negative zero, exponents, whitespace or fractions. Both implementations compare original transaction bytes to canonical re-encoding. Go uses UseNumber and disables HTML escaping. Duplicates cannot equal the single-key re-encoding. Python also rejects duplicates during parsing. Transactions have a 4,096-byte total cap and a prototype depth guard of 12. The larger local state document has its own trusted serializer.

All domain inputs are UTF-8 label, one zero byte and CJ1 bytes. SHA-256 covers that concatenation for domain hashes. The registry is CLP/FEATURE/1, CLP/CONFIG/1, CLP/SUBMISSION/1, CLP/MANIFEST/1, CLP/EVENT/1, CLP/AUDIT/1, CLP/AUDIT-BATCH/1 and CLP/STATE/1. Only event and state domain hashes are implemented here. Synthetic placeholders are SHA-256 of the explicit ASCII inputs generated in tools/wire.py.

The exact envelope contains transaction_version (1), chain_id, event_id, event_type, signer_id, sequence, payload and signature. UUIDv4 IDs are canonical lowercase, hashes are 64 lowercase hexadecimal digits. CLP/EVENT/1 covers exactly transaction_version, chain_id, event_id, event_type and payload. For CLP/TX-SIGN/1 sign the concatenation directly using ordinary Ed25519 over the envelope without signature. Keys and signatures use canonical unpadded base64url, 32 and 64 decoded bytes respectively (43 and 86 characters). Compare SHA-256 of the complete signed bytes separately to the indexed RPC ID.

- SESSION_INITIALIZED requires session_id, initial_model_id, model_version zero, model_hash, feature_contract_hash, training_config_hash, required_participants three, target_rounds and model_format_version one. G03 C06 proposes an integer target of 1–100 inclusive. The synthetic experiment uses five. The backend training configuration covered by training_config_hash owns the timeout (60–86,400 seconds) and seed (0–4,294,967,295). The chain does not receive or validate those two values separately.
- ROUND_MODEL_COMMITTED requires session_id, round_id, round_number, base_model_id, base_model_hash, result_model_id, model_version, model_hash, feature_contract_hash, training_config_hash, submission_count three, manifest_version one, manifest_hash and merkle_root. Require a new round and model, correct latest base, next version and round within target, and unchanged profile hashes.
- AUDIT_CHECKPOINT_COMMITTED returns unsupported. No checkpoint, model correctness, participant authorship or Merkle validation is claimed.

The accepted sequence starts at zero. Only the next positive safe integer can succeed. A duplicate event with the original logical digest and a conflicting reuse both fail. Failure preserves the accepted cursor. The serial client records one pending valid intent before broadcast. Negative probes use deliberately invalid requests, never outstanding business commands. A rejected or uncertain production dispatch still needs N10 reconciliation.

## ABCI 2.0

The [pinned interface](https://github.com/cometbft/cometbft/blob/v0.38.27/abci/types/application.go) uses context, typed request pointer and typed response pointer plus error. The compile-time interface assertion checks method coverage.

| Method | Behavior |
|---|---|
| Info | Return last durable height and application hash for handshake. |
| InitChain | Confirm genesis chain, signer and key against the initialized database. |
| CheckTx | Revalidate against a read-only committed snapshot. |
| PrepareProposal | Enforce byte budget and filter invalid candidates in order on a private view. |
| ProcessProposal | Simulate sequentially and reject invalid proposals without mutation. |
| FinalizeBlock | Require the next height, revalidate every transaction, return individual results and tentative app hash. |
| Commit | Synchronously persist one LevelDB value before exposing the pending state. |
| Query | Serve current committed /state without historical reads or proofs. |

BaseApplication provides the remaining methods. No state sync, snapshot provider, vote extension logic or authenticated query proofs. Consensus never reads the wall clock, random generator, network or filesystem to decide a transaction. Genesis creation, key generation and socket selection occur outside transitions.

## Recovery and limitations

CLP/STATE/1 hashes the CJ1 object containing version, chain_id, signer_id, public_key, sequence and ordered events. Each event retains height of acceptance, signed tx, digest and tx_hash. The log determines sessions, latest models and all earlier round commitments. The accepted event count is the single signer's sequence. Current block height is a separate replay cursor, so unrelated empty blocks preserve the business hash. The accepted event heights are committed.

The LevelDB value includes a corruption checksum over the serialized cursor, digest and state. Open replays retained events through the same validation, compares the reconstructed snapshot and rejects absent or damaged state or mismatched genesis. Only explicit initialization creates empty state. CometBFT reconciles Info with its local stores through the [release handshake](https://github.com/cometbft/cometbft/blob/v0.38.27/consensus/replay.go). Do not substitute a fresh chain when recovery fails. A checksum cannot authenticate hostile local edits. No crash injection, power-loss or adversarial rollback test was run.

Replaying and rewriting the short event history is a deliberate prototype simplification. Growth, concurrent signers, incremental indexes and multi-validator state synchronization need separate designs.
