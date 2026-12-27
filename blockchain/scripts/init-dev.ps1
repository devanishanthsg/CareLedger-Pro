# Run from blockchain/. Never reuse a home from another chain.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath '..').Path
$homeDir = Join-Path $root '.local\chain'
if ((Get-Location).Path -ne (Join-Path $root 'blockchain')) { throw 'Run from blockchain' }
if (Test-Path -LiteralPath $homeDir) { throw 'Existing home preserved' }
git check-ignore -q -- ../.local/chain/coordinator.key
if ($LASTEXITCODE -ne 0) { throw 'Home must be ignored' }
New-Item -ItemType Directory -Path $homeDir | Out-Null
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
icacls.exe $homeDir /inheritance:r /grant:r "*$($sid):(OI)(CI)F" '*S-1-5-18:(OI)(CI)F' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'ACL setup failed' }
& ..\.venv\Scripts\python.exe -B tools\probe.py init
if ($LASTEXITCODE -ne 0) { throw 'Initialization failed' }
