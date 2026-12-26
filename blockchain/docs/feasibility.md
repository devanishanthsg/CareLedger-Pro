# N09-A experiment record

**Single-validator feasibility passed under TRUSTED_LOCAL_RPC.** Two live runs and one subsequent inspection used the same initialized chain. One local process embeds the pinned node, Go application and separate GoLevelDB stores. This avoids a second distribution, ABCI listener and external process coordination. No public network, money or medical data.

## Original N09-A environment and tests

- Windows amd64, Go 1.26.12, CGO disabled, [supported Go release policy](https://go.dev/doc/devel/release). Portable toolchain and module verification details are in the [resource report](resource-report.md).
- [CometBFT v0.38.27](https://github.com/cometbft/cometbft/releases/tag/v0.38.27), ABCI 2.0, [module minimum Go 1.25.0](https://github.com/cometbft/cometbft/blob/v0.38.27/go.mod), cometbft-db v0.14.1. The [project](https://github.com/cometbft/cometbft) listed v0.38.x as supported at selection. The compiled dependency and checksum identify v0.38.27. RPC reported 0.38.26 on every start, matching the [fallback constant in this tag](https://github.com/cometbft/cometbft/blob/v0.38.27/version/version.go). No version override applied.
- CPython 3.12.3, cryptography 51.0.1. No dependency conflicts reported. Go module verification passed.
- Go passed six top-level tests including 20 named rule subtests. Python passed five tests. Zero failures or skips. The command package has no standalone tests. Its startup and stop paths were exercised live.
- Both languages independently reproduced the public fixture's canonical nested object, logical event, digest, unsigned bytes, domain signing input, complete signed bytes and transaction digest. Go verified the Python signature. Python verified the emitted Go signature. Public vector transaction hash was 03957b5ac44674d63422d425c75b243d6cd035efe98fb1548883cdc0f29d565f.
- Tested malformed encoding, field checks, progression, replay, profile mismatch, target bounds, repeatable app hash and proposal isolation. The direct FinalizeBlock test committed a cursor after seven invalid inputs while preserving the protected hash. This is a unit test, separate from the live experiment. A temporary LevelDB test exercised missing state, synchronous commit, close, reopen, replay rejection and corruption refusal.

## Original live observations

Genesis, status and validators agreed on careledger-dev and one validator. No peers. Only loopback RPC and P2P listeners were observed. Initial Info at height 1 reported sequence 0 and hash 20ccf0e41ee8a02717c3c1f6322d58cd3dd753b916c2d63ac3fd62c8ac9a0b9c.

The probe checked health, broadcast_tx_sync acceptance, indexed tx bytes, hash, height and application execution, then matched the entire signed transaction and event digest through abci_query and independently hashed the returned state against abci_info. All three indexed IDs equaled SHA-256 of their signed bytes. Transport success or mempool acknowledgment alone was insufficient.

| Event | Sequence | Height | Execution code | Seconds to confirmation |
|---|---:|---:|---:|---:|
| Initialization, version 0 | 1 | 2 | 0 | 0.406 |
| Round 1 | 2 | 3 | 0 | 0.593 |
| Round 2 after restart | 3 | 4 | 0 | 0.391 |

Exact observed values, in order. Hashes refer to synthetic bytes only.

```text
event 00000000-0000-4000-8000-0000000000c8
tx    d6239a2839d8752c24c74eb003b4efd6a2f28b9c89c376d953dfcd8efd192b7e
event_digest 9c91af715fd750a33682b156f267231dbc185c1d0b50fdc3b01424a86a74a33a
model d6c8b85dd8885e5381a607ff543725c32e0b447e7f1bd12c20b807434446bff9
app   63c11d741c3a32a3495b684e7ea917bd69c82a660b99d07d9654a79251719261

event 00000000-0000-4000-8000-0000000000c9
tx    be2c7d04dc1fcdd25592782c05c0047e7df344a0c5752ab5d9ec5676e0b21ff5
event_digest f48a5faa4a576c7db5e083406324f726b3d3943ddb5dc96b6e000e4aa390c30f
model dc62c9b53f363e8d373636f55c53e852dd6fd5612d00bba851b137f0a366c80b
app   1347ee9a4140d4f0aac33b9ebdeb16b870ac070756542b982fdaba2b5645f6c9

event 00000000-0000-4000-8000-0000000000ca
tx    8ac6c514f6d33cf2c5533ea102eca02c09911a779445b1c324acf41fd2b4948f
event_digest 51ace1b564191249a887775bfde0f227cce2dfbde94706ec945dec05b735a0d2
model 73b06be0c563877d0a0946c58ff5088a70b73d68c939b1d03a671aec8cb4754b
app   9aa1b0254d92e4b70cc57b9df75928fbd718bf5e5a0abc48937c3ffb7072f107
```

At sequence 2, CheckTx rejected a bad signature, wrong chain, re-signed duplicate event, wrong base, two submissions and skipped sequence. The mempool cache stopped an exact replay. The probe checked the full state after each failure. No failed transaction was forced into a live block.

The first process exited 0 and closed ports 5322/5323. On 5379/5380 the restored height 3, full state, app hash and sequence 2 matched precisely. Both original events remained queryable. The next valid round succeeded once. Exit 0 and port closure were verified. A later inspection on 5417/5418 recovered height 4 and all three matching indexed transactions, then exited 0 with both listeners closed.

## N09-A-R1 regression and retained-chain inspection

**N09A-F01.** Initialization now enforces the proposed G03 C06 integer range 1–100. Signed tests on fresh state accepted 1, 50, 51 and 100 and rejected 0 and 101. With a target of one, round one succeeded and round two failed without changing the application hash. The five-round fixture, three required submissions and signed format are unchanged. No long training run was needed.

**N09A-F02.** Local Go 1.26.12 reported the same CometBFT v0.38.27 dependency and [module checksum](resource-report.md) in both executables via `go version -m`. The pinned go.mod and go.sum were unchanged and offline `go mod verify` passed before and after the rebuild. The cached module's version/version.go sets TMCoreSemVer to 0.38.26, matching the observed RPC fallback. ABCI reports 2.0.0.

- Offline Go regression passed seven top-level tests (0.442 s package time) with 26 named subtests, including six new boundary cases. Python passed five tests (0.012 s) with fresh Go fixture output. Total 12 top-level passes, zero failures and zero skips. Dependency checks passed. The monitored Go test and build commands took 4.81 s and 3.61 s respectively.
- The corrected binary opened the existing chain at height 4 with one validator and zero peers. Inspection submitted no transactions. All three indexed transactions at heights 2–4 matched their signed events, digests and model commitments above with execution code zero. The latest state retained sequence 3, model version 2 and the recorded height-4 hash. The current state query does not return historical application hashes. Genesis and validator signing-state file hashes stayed unchanged. Both loopback listeners closed and the process exited 0.
- Focused review covered bounded canonical parsing, signatures, identity and sequence checks, progression, isolated proposal and pending state, read-only CheckTx and Query, synchronous persistence, replay validation, restricted keys and shutdown. Confirmation requires a successful application result and matching committed state even when an indexed transaction exists.

## Remaining verification

| Finding | Open question |
|---|---|
| N09A-F03 | Measure how full-history replay and snapshot rewriting scale. |
| N09A-F04 | Test crash injection and power-loss recovery. |
| N09A-F05 | Verify four validators, matching application hashes, quorum loss and recovery. |
| N09A-F06 | Trusted local RPC provides no independently authenticated consensus or state proof. |
| N09A-F07 | Continuous peak installation and compilation storage remains unmeasured. |
| N09A-F08 | Complete the dependency vulnerability assessment and independent security review. |

The prototype has no MySQL integration, production transactional outbox, audit checkpoint execution, Merkle proof verification or federated training. Synthetic model hashes establish neither medical model validity nor independent hospital signatures. Full G02 and G03 approval and full N09 remain pending.

## Review boundaries

- C-FIX-02 has prototype evidence for the tested CJ1 and signature vectors. C-FIX-05 has trusted local confirmation evidence. Neither has joint approval or production verification. C-FIX-01 feature distribution, 03 durable idempotency (physical design only), 04 post-freeze deactivation and 06 local inference remain open.
- Monish should check profile hashes, model identity progression, CLM1 boundaries, three-contributor semantics, public vectors and UI interpretation of unverified versus committed evidence. No ML or clinical correctness was tested.
- N09-B must verify isolated four-validator operation, application-hash agreement, quorum loss and recovery, storage growth and signer authorization. One validator proves no Byzantine tolerance. N10 must reconcile events with durable SQL outbox records, signer reservations, rejection policy, key custody and uncertain outcomes. The prototype leaves audit checkpoint execution unsupported.
- Keep N01-F01 body limits, F02 vulnerability review, F03 frontend origin, F04 scientific stack, F05 offline Swagger, F06 shared README and F07 peer review open. Preserve [all shared feasibility gates](../../docs/outstanding-verifications.md), including feature approval, CLM1, FedAvg, MySQL integration, independent security and research validation and combined storage. N03 needs separate integration decisions and authorization.
