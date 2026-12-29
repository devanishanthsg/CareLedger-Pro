# N09-A · single-validator feasibility

For the separate [N09-B four-validator experiment](docs/four-validator.md), follow its offline build and startup instructions. Leave the single-validator home untouched.

The executable embeds a real CometBFT validator and a deterministic Go ABCI 2.0 application. A Python parent owns the process and signs synthetic commitments. No backend, SQL, clinical records, model training or external peers are required. This is a local research experiment. See [evidence](docs/feasibility.md), [protocol](docs/protocol-mapping.md) and [resource report](docs/resource-report.md).

## Windows x64 setup

Run in a dedicated PowerShell session from the repository root. Keep the existing CPython 3.12.3 virtual environment. Check [resource limits](docs/resource-report.md) first. Use the existing verified portable toolchain when present. For a fresh setup verify that Git ignores .local before writing there. Create .local/tools, .local/tmp and .local/bin. Download [go1.26.12.windows-amd64.zip](https://go.dev/dl/go1.26.12.windows-amd64.zip) into .local over HTTPS. Verify length 75,203,661 bytes and SHA-256 against the [official manifest](https://go.dev/dl/?mode=json) before extraction.

```powershell
git check-ignore -v -- .local/tools/go/bin/go.exe .local/chain/coordinator.key
# Only for a fresh setup with the downloaded archive
$zip = Get-Item -LiteralPath .local/go.zip
if ($zip.Length -ne 75203661 -or (Get-FileHash $zip.FullName).Hash -ne '9c7ccefaccc9865cc5493fb02f6eddc053d45acbc6e86f30ab6c400613d7fcf4') { throw 'archive mismatch' }
tar.exe -xf .local/go.zip -C .local/tools
```

Run the following from the root. Stop on any nonzero exit. The environment script limits changes to this PowerShell process and children. Close the session when done. Never disable checksum or certificate verification. If the official proxy resets HTTP/2 streams, the tested retry used process-local GODEBUG=http2client=0.

```powershell
Set-Location blockchain
. .\scripts\environment.ps1
go version
# Only if the pinned wheels are missing
& $py -B -m pip --isolated --require-virtualenv --disable-pip-version-check --no-cache-dir install --only-binary=:all: --require-hashes --no-compile -r tools/requirements-probe.txt
& $py -B -m pip check
go list -mod=readonly -deps ./... | Out-Null
go mod verify
$env:GOPROXY = 'off'
go build -mod=readonly -ldflags="-s -w" -o ..\.local\bin\careledger-node.exe ./cmd/careledger-node
go version -m ..\.local\bin\careledger-node.exe
go test -mod=readonly -count=1 -timeout 40s -v ./...
& $py -B tools/test_wire.py -v
```

The test environment writes the Go-signed public fixture into ignored temporary storage for Python verification. Keep tests in the stated order. The public vector's predictable seed must never authorize a chain. See [Go toolchain selection](https://go.dev/doc/toolchain), [module verification](https://go.dev/ref/mod), [CometBFT release](https://github.com/cometbft/cometbft/releases/tag/v0.38.27) and [Python Ed25519](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/).

## Run and stop

From blockchain, initialize only a fresh disposable home. The script restricts the directory to the current Windows account and SYSTEM before key generation. It refuses existing state. Independent application, validator and P2P keys, LevelDB, validator signing state and logs stay inside ignored .local/chain. Never copy these into source, print secrets or reuse them outside the experiment.

```powershell
# Fresh home only
.\scripts\init-dev.ps1
& $py -B tools/probe.py experiment
# Existing completed home, including the retained N09-A evidence
& $py -B tools/probe.py inspect
```

The probe chooses two unused loopback ports per launch. It verifies listeners, genesis and validator identity. Startup, shutdown and restart are managed in one context manager. Closing the child stdin requests graceful Stop and Wait. Interrupt also requests shutdown. The node has a 180-second fallback. No separate ABCI port or background service is required. Do not run concurrent probes or clear the home to retry. Inspect validates existing commitments without submitting transactions. If a pending command exists it clears the marker only after confirmation. An unknown or rejected outcome requires operator reconciliation before another submission. No automated replacement.

The log is restricted. Share only reviewed evidence. Local RPC trusts the operator and has no remote access or independent proof guarantees. Use this on an isolated development workstation only.
