# Storage and process observations

All MB and GB are decimal. No paid services, expenditure ₹0. Before installation the N09-A baseline after switching branches used 41,078,928 allocated file bytes. Free bytes on C and D were 80,375,504,896 and 114,731,798,528 respectively. No suitable Go or CometBFT executable was found. The project uses an isolated D-volume toolchain, Go path, module and build caches, temporary workspace, executables and chain. No global cache cleanup or permanent PATH changes.

## Planning and checkpoints

The official archive was 75.204 MB. Before extraction the ZIP directory listed 236,582,207 bytes across 15,066 entries. A 4,096-byte allowance per entry gave under 299 MB. The verified archive was removed after extraction. The staged storage plan allowed roughly 360 MB for extraction, then checked modules before compilation. With about 721 MB attributed after dependency resolution, roughly 829 MB remained under 1,550 MB for compiled cache, temporary objects and runtime. A planning allowance of 340 MB each for cache and temporary objects plus 60 MB for binary and runtime fits that remainder. These are estimates. Build and dependency guards sampled free space, reserved headroom and bounded elapsed time. No actual continuous peak is claimed.

Windows FileStandardInfo allocation sizes for files, excluding directory metadata. Checkpoints overlap and must not be summed. Live open-file observations use logical size. Free values are decimal GB rounded down to two places.

| Checkpoint | Observation | C free | D free |
|---|---|---:|---:|
| Download | Archive verified at 75,203,661 bytes | 80.37 | 114.65 |
| Extraction | Go allocated 257,425,624 bytes | 80.37 | 114.39 |
| Python wheels | Venv grew from 40,728,352 to 52,593,336 allocated bytes | 80.37 | 114.46 |
| CometBFT download | Main module ZIP 52,573,151 bytes, module cache 115,334,096 allocated | 80.36 | 114.34 |
| Dependencies | Modules 448,209,352 and build cache 3,433,576 allocated | 80.36 | 114.00 |
| During compilation | Sampled build cache 178,536,800 and temporary files 181,290,896 allocated | 80.36 | 113.65 |
| Node build | Executable 25,788,416 allocated, cache 291,425,200 | 80.36 | 113.69 |
| Initial automated tests | Cache 300,093,544 allocated | 80.35 | 113.68 |
| Initialization | Home 5,584 allocated | 80.35 | 113.68 |
| First live run | Open home 175,046 logical | 80.35 | 113.68 |
| Restart | Open home 230,498 logical, closed 272,840 allocated | 80.35 | 113.68 |
| Additional inspection | Home 294,272 allocated, application subset 13,000 allocated and node log 223,261 logical | 80.35 | 113.68 |

## Retained costs after inspection

- Go 1.26.12 Windows amd64 [archive verification](https://go.dev/dl/) SHA-256 9c7ccefaccc9865cc5493fb02f6eddc053d45acbc6e86f30ab6c400613d7fcf4.
- CometBFT v0.38.27 from the official Go module proxy, h1:8HZKn/budpvTemBcSEMSA37yTdGA0O1hCT1v2rJg7CA=. The 41 cached module ZIPs total 165,992,211 logical bytes within 448,969,544 allocated module-cache bytes. Build cache 301,360,968 allocated. Interrupted downloads were retried with normal verification.
- Verified PyPI wheels cryptography 51.0.1, cffi 2.0.0 and pycparser 3.0 were 3,968,981, 183,557 and 48,172 bytes. [Pinned hashes](../tools/requirements-probe.txt). The 11,864,984-byte environment increase includes 11,019,600 for cryptography and approximately 845,384 for transitive packages and metadata.
- The single binary includes node and ABCI. Logical size 25,784,832 bytes. No additional standalone binary or ABCI process. Temporary directory 4,096 allocated after inspection.
- Ignored .local total 1,033,954,184 allocated bytes, including caches, binary, runtime, development measurement helpers and temporary files. With the venv delta and about 0.1 MB of source the attributable checkpoint was about 1,046 MB. Whole repository including prior venv and Git at the pre-documentation checkpoint was 1,086,992,304 allocated bytes. About 1.91 GB remains to the preferred 3 GB. Keep 1 GB free on each volume. The conditional 4 GB ceiling is not an allocation target.
- For four validators sharing tools and binary, four copies of this tiny final home would total about 1.18 MB. This multiplication excludes peer traffic, larger blocks, long-running stores, WAL, independent state and log growth. Four-validator feasibility and the combined ML, frontend and MySQL footprint remain unverified.

## Process observations

| Run | Startup through first healthy height (seconds) | Working set bytes near stop | Sampled process peak bytes | CPU seconds at sample |
|---|---:|---:|---:|---:|
| First | 0.953 | 31,272,960 | 31,272,960 | 0.328125 |
| Restart | 0.531 | 38,146,048 | 38,146,048 | 0.328125 |
| Inspect | 0.563 | 36,438,016 | 36,438,016 | 0.21875 |

CPU times include user and kernel time for the embedded process. Startup includes readiness polling. These single runs are development observations only.

## N09-A-R1 offline regression

Reused the installed toolchain, caches, virtual environment and chain. No new dependencies or paid services. Measurements include Git and ignored files. The final row precedes the documentation commit.

| Checkpoint | Project allocated bytes | Go build cache bytes | Chain home bytes |
|---|---:|---:|---:|
| Before regression | 1,087,106,592 | 301,360,968 | 294,272 |
| After tests and rebuild | 1,091,964,576 | 306,214,856 | 294,272 |
| After retained-chain inspection | 1,092,013,288 | 306,214,856 | 342,984 |

Net growth was 4,906,696 bytes. The project used 1,092.01 MB, with 1,050.93 MB above the pre-N09-A baseline. This stayed below the 1,550 MB review threshold and the 3,000 MB project preference at these checkpoints. Free storage after inspection was 80.34 GB on C and 113.67 GB on D, above the 1 GB reserve on each. These observations do not establish continuous peaks.
