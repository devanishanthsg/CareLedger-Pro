# N09-B · Four-validator CometBFT development network

Owner-led technical self-review assisted by Codex. Independent human review deferred. Joint contract decisions pending. This isolated synthetic experiment extends [N09-A](feasibility.md) at `ba2a992de87d47f9797ccf9ed2c54172757af700`. The parent predates much of develop. Review branch divergence before integration. No other feature branch was merged.

## Reproduction boundary

Use an authorized, isolated Windows x64 workstation with the existing Go modules, virtual environment, ignored local paths and the published N11 commit already present in the local object store. Work from the repository root. Measure complete project allocation and available RAM and disk before the build and again before startup. Keep at least 1,000 MB free on each volume and in RAM. Stop before exceeding 3,000 MB total. This run reserved room for compilation and at least 300 MB of additional runtime storage. Do not install missing tools or reset a home. Use a fresh, dedicated PowerShell session.

```powershell
Set-Location blockchain
. .\scripts\environment.ps1
$env:GOPROXY = 'off'
$env:GOVCS = '*:off'
$env:GOFLAGS = '-p=2 -trimpath -mod=readonly'
$env:CLP_TEST_OUTPUT = Join-Path $env:GOTMPDIR 'go-public-n09b.json'
go mod verify
go test -count=1 -timeout 60s -v ./...
& $py -B tools/test_wire.py -v
go build -ldflags="-s -w" -o ../.local/bin/four.exe ./cmd/four
go version -m ../.local/bin/four.exe
.\scripts\four.ps1
```

Check each exit code before proceeding. Monitor reserves throughout, including compiler scratch space. Keep any pre-existing binary and test vector until ownership and provenance are established. The public Go test vector may be removed after the Python comparison. Do not invoke the single-node initializer. Use a new output path for the public vector if the example filename is already in use. Check any existing four.exe before writing a build. The runtime launcher deliberately creates a new experiment on every invocation. Within the experiment, restarts reuse precisely the original directories. Preserve the restricted home for subsequent separately authorized work.

### Dependencies

Go 1.26.12 Windows amd64, CGO off, Go module verification passed offline. The new command shares one executable across four processes. The prior executable only targets the original chain. No dependency files changed. CometBFT v0.38.27 checksum `h1:8HZKn/budpvTemBcSEMSA37yTdGA0O1hCT1v2rJg7CA=` matches go.sum and binary metadata. RPC version 0.38.26 matches this tag's [fallback constant](https://github.com/cometbft/cometbft/blob/v0.38.27/version/version.go), with ABCI 2.0.0. The application protocol is version 1. Storage uses cometbft-db v0.14.1 and GoLevelDB v1.0.1-0.20210819022825-2ae1ddf74ef7. Python 3.12.3 with cryptography 51.0.1 signs synthetic CJ1 transactions.

### Topology and lifecycle

- [PowerShell launcher](../scripts/four.ps1) creates a unique ignored home with owner and SYSTEM access only. [Runtime](../tools/four_runtime.py) checks all eight ports by simultaneous exclusive binds, generates a development-only Ed25519 coordinator, monitors the child working sets and owns their stdin and log files.
- [Go command](../cmd/four/main.go) provisions consensus keys, signing cursors, node keys, identical genesis bytes and separate LevelDB stores under v1 through v4. Every validator has power 1. The signer registry is identical. Validate the pinned topology, local keys, home paths and genesis on start. Never regenerate signing state for a restart.
- IPv4 loopback only. Each node has three persistent peers. Shared IPs are required on one host. ABCI transport filters accept loopback addresses and the other known node IDs. No public binds, seeds, PEX, unsafe RPC, gRPC, profiling or Prometheus. RPC remains a local trust boundary. Other local processes are not isolated by a loopback address.
- [Experiment](../tools/four.py) starts children incrementally, checks listener ownership, identities, ABCI and peer state, and requires the full active mesh at agreement checkpoints. The parent uses bounded polling, a 265-second experiment guard and EOF for graceful shutdown. Children also stop on interrupt or at 300 seconds. Stop and Wait precede application store close. No abrupt failure experiment.
- The ledger uses the genesis-bound chain identity in validation, replay, Info, InitChain and the existing CLP/STATE/1 document. The default single-validator chain is unchanged. Node paths, peer admission, key generation, genesis time and runtime clocks stay outside deterministic transitions. Events are ordered by sequence, maps canonically encoded and integers bounded. No external calls or model calculations enter Apply.

## Controlled run

| Checkpoint | Active | Shared height | Sequence | Observation |
|---|---|---:|---:|---|
| A | 1–4 | 1 | 0 | Common initial state and block |
| A | 1–4 | 3 then 5 | 1 then 2 | Initialization at 2, N11-compatible round at 4 |
| B | 1–3 | 7 | 3 | Round two at 6 with three precommits |
| C | 1–2 | 7 | 3 | Both mempools held the pending transaction |
| D | 1–3 | 10 | 4 | Third voter returned at 7 and original round three committed at 9 |
| E | 1–4 | 10 | 4 | Fourth voter opened at 5, caught up from its own data |
| Full restart | 1–4 | 10 then 11 | 4 | All four reopened the same state and progressed |
| Final | 1–4 | 13 | 5 | Round four committed at 12 |

Two of four votes cannot form the required strict supermajority. After V3 exited, five seconds allowed earlier votes to settle. The observation covered 15.36 seconds, longer than four configured empty-block intervals of 3 s plus 600 ms commit delay each. Both nodes held height 7 and sequence 3 over 28 paired checks. The pending transaction passed preliminary admission. After V3 restarted, the observed sequence was still 3 and there was no indexed result yet. There was no replacement event or rebroadcast. The original transaction appeared once with successful execution. The 3.750 s recovery measurement begins just before V3 relaunch. Other timings begin just before initial broadcast and end at first observed successful local indexing. Polling and local scheduling are included.

### Evidence comparison

Query current application state and Info at the same height, resampling if a commit crosses that read. Compute the application hash from the canonical state. Compare full documents, sequence, validator set and block IDs across connected validators. The event includes its height. The top-level replay cursor is stored separately, so an empty block need not change the digest.

Match exact signed bytes and SHA-256 transaction ID through the index and block body, execution code zero and committed event fields including CLP/EVENT/1 digest. Reconstruct each post-state from its accepted prefix. For H use the canonical commit available after H+1. Count distinct block-ID-flag 2 precommits from known validators, excluding absent and nil votes. Compare the block ID with the successor's previous-block ID and compare H post-state to the **H+1** header application hash. Recheck earlier transaction evidence after catch-up and restart. This is TRUSTED_LOCAL_RPC. No independent validator signature or state-proof verification is claimed.

| Event | H | Voters | Seconds to index | Post-state SHA-256 |
|---|---:|---|---:|---|
| Initialize | 2 | 1, 2, 3, 4 | 0.609 | `eff575f516bdf7ba5ae1381f422cf49f025194278378c23883ecd6f324adf158` |
| Round 1 | 4 | 1, 2, 3, 4 | 0.812 | `695cf585dbcffe8a0e244edb00aa10472cbd6911c94fea054ca5f6f8afa5c6e5` |
| Round 2 | 6 | 1, 2, 3 | 0.609 | `4cf44301c78d4aeff8697b76eda38e22b8c8372a328a06e0ac0a12cbb7205d21` |
| Round 3 | 9 | 1, 2, 3 | 3.750 | `b9a6985546bf6b06065d85bce908ab90a79f32c0120272675f4c69f820fdbf2a` |
| Round 4 | 12 | 1, 2, 3, 4 | 0.609 | `d08984e3da367f843bc08c5eccf31e3386aab5fdd8b4b7c137be53f92a221117` |

### Signed inputs and N11

[Input generator](../tools/four_wire.py) reuses the existing envelope and CLP/TX-SIGN/1 domain. The four-round session starts from the model hash and profile of the pinned [N11 JSON](https://github.com/devanishanthsg/CareLedger-Pro/blob/2c81871108fc0cf6a8a6e138f3ca62b0f654b251/contracts/fixtures/merkle-v1.json). Read-only Git access requires no checkout or import from the unmerged implementation. All three sorted entries with counts 10, 20 and 30 reproduce the first round manifest, tree and context commitment. Each later round uses new synthetic artifact, submission, update, round and base-model references. The coordinator constructs commitments, while the ledger validates envelope fields and progression. It does not validate participation evidence.

- manifest_hash = `ca15197a8f5c8175cf9b9a283653a9a23cd07a567dfe8490b5d309d9dfffdb38`
- merkle_root = `4ee4f1dbec080f34c8bf1e1ae2febccbc3f28d14edfc95d4dc340e1da5ffe0ee` (bound R)
- Raw T = `e6143092b50cac208c3591f5dc5639d1d90906666af0727459cc95461fa7fb11` stays outside the payload.

## Tests and acceptance

Ten Go test groups passed with 27 subtests, including the six original round targets 0, 1, 50, 51, 100 and 101. Five Python wire tests passed. New tests cover common genesis, path and peer isolation, signer and chain checks and deterministic transitions. The retained ABCI rejected-block test exercises FinalizeBlock and Commit directly. These are separate from the five live availability phases.

At sequence 2, live CheckTx rejected wrong chain, unauthorized signer ID, post-signing edit, invalid signature, duplicate JSON keys, unsupported version, skipped sequence, wrong previous hash, wrong count, invalid progression and conflicting event. A 4,097-byte input exceeded mempool capacity per transaction. Re-signing a previous logical event with a new sequence returned duplicate. Exact signed replay hit the cache. These 14 probes produced no state mutation. No invalid transaction was forced into a live block.

| ID | Check | Result | Evidence |
|---|---|---|---|
| B01 | Distinct validators | PASS | Four distinct consensus addresses and four additional P2P IDs, separate application signer. |
| B02 | Voting power and genesis | PASS | Four identical genesis hashes. Every validator RPC reported the same four keys with power 1. |
| B03 | Independent persistence | PASS | Four application stores, four consensus homes, separate WALs and signing states. |
| B04 | Local isolation | PASS | Eight PID-bound IPv4 loopback listeners. Peer identity and address checks, PEX off. |
| B05 | Healthy consensus | PASS | Four validators, three peers each. First common committed block at height 1. |
| B06 | Signed commitment | PASS | Five Python-signed events matched indexed bytes, successful result and application record. |
| B07 | State agreement | PASS | Same-height state, ABCI hashes and block IDs matched. H+1 headers matched H post-state. |
| B08 | One unavailable | PASS | V1–V3 committed round two at height 6 with V4 stopped. |
| B09 | Two unavailable | PASS | No block or state advance from 7 for 15.36 s, 28 observations on both nodes. |
| B10 | Quorum recovery | PASS | V3 returned. The same pending bytes committed once at 9 without rebroadcast. |
| B11 | Fourth catch-up | PASS | V4 reopened at 5 and matched peers at 10 including all four indexed events. |
| B12 | Graceful restart | PASS | All four reopened at 10, progressed to 11 and committed the next round at 12. |
| B13 | Invalid transactions | PASS | 12 invalid cases stopped before execution. The separate ABCI rejection test passed. |
| B14 | Duplicate protection | PASS | Re-signed logical replay refused by CheckTx. Exact signed replay hit mempool cache. |
| B15 | N11 binding | PASS | Pinned synthetic manifest and bound root matched the first round. Four contexts recomputed. |
| B16 | Resource limits | PASS | Measured reserves exceeded 1,000 MB. Estimated project peak below 3,000 MB. |
| B17 | Original preservation | PASS | All 48 N09-A home file fingerprints and original executable matched. |
| B18 | Cleanup | PASS | All children exited with code 0. Listeners released and closed store locks verified. |

A preliminary harness launch stopped cleanly at the first health request due to a Python name shadowing error. The corrected client ran in a fresh home. The earlier state was preserved separately. Disconnect and already-stopped messages occurred around peer outages and shutdown. All observed process exit codes were zero. The original single-validator chain stayed stopped and unchanged.

## Allocation and memory

Decimal MB. Initial workspace 1,173.72 including Git, venv, Go toolchain, dependencies, cache and retained chain. Before startup 1,206.35. After the experiment, before documentation, 1,207.37. Shared executable 25,825,280 allocated bytes. The two restricted homes consumed 981,304 and 40,976 allocated bytes. Total initial-to-post-run growth includes branch checkout, cache and runtime. The retained chain stayed at 342,984 allocated bytes.

| Validator | Peak working set MB | Application bytes | Consensus data bytes including WAL | WAL bytes | Process log bytes |
|---|---:|---:|---:|---:|---:|
| V1 | 55.87 | 41,632 | 173,256 | 98,304 | 4,096 |
| V2 | 54.15 | 41,632 | 169,160 | 94,208 | 8,192 |
| V3 | 44.82 | 41,680 | 185,776 | 98,304 | 8,192 |
| V4 | 45.09 | 41,680 | 185,784 | 102,400 | 8,192 |

The successful run recorded 611 samples. Combined simultaneous working set peaked at 195.28 MB. Minimum free RAM during consensus was 6,956.52 MB. The Go test and build commands peaked at 45.08 and 44.63 MB respectively, excluding compiler subprocesses. Minimum free RAM across the monitored workloads was 6,151.51 MB. The maximum observed logical compiler scratch size was 44.55 MB. An approximate high-water estimate of 1,256 MB combines the post-run workspace, measured external backup and report storage, previous database statistics and sampled scratch. This deliberately combines non-simultaneous values. Filesystem metadata, external database changes, unobserved transients and combined future workloads remain unmeasured. Free disk stayed above 79 GB on C and 113 GB on D at checkpoints. No conditional capacity or expenditure.

## Limits and N10 handoff

Four real validators on one laptop share the OS, administrative trust, storage, power and hardware. One unavailable validator permits progress. The protocol's one-Byzantine tolerance for four equal voters under its assumptions was not tested by equivocation. This demonstrates neither physical decentralization nor arbitrary crash recovery. Merkle membership cannot establish honest training, medical data accuracy or correct aggregation.

N10 needs an approved transaction contract, durable outbox, single signer sequence reservation, protected keys, atomic intent custody and event-ID reconciliation before retry. Match chain, signer, event, exact bytes, execution result, height, committed model, manifest digest and bound R. Treat unavailable RPC as unknown. Stop on conflicting evidence. Keep N11 enrollment, ownership and actual artifact validation external. N13 audit checkpoints remain separate. Retain independent review, resource growth, production trust, shared corrections and recovery gates. No production or full blockchain integration claim.
