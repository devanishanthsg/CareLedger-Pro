# Run in a dedicated PowerShell session from blockchain/. Always a fresh experiment.
$ErrorActionPreference = 'Stop'
$here = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if ((Get-Location).Path -ne $here) { throw 'Run from blockchain' }
. "$PSScriptRoot/environment.ps1"
$env:GOPROXY = 'off'
$env:GOVCS = '*:off'
$name = 'clp-b-' + [guid]::NewGuid().ToString('N').Substring(0,16)
$dir = Join-Path $localRoot $name
if ((Get-Item -Force -LiteralPath $localRoot).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unexpected root' }
git check-ignore -q -- "../.local/$name/coordinator.key"
if ($LASTEXITCODE -ne 0) { throw 'Runtime must be ignored' }
New-Item -ItemType Directory -Path $dir | Out-Null
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User
icacls.exe $dir /inheritance:r /grant:r "*$($sid.Value):(OI)(CI)F" '*S-1-5-18:(OI)(CI)F' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'ACL failed' }
$acl = Get-Acl -LiteralPath $dir
$rules = $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])
if (!$acl.AreAccessRulesProtected -or $acl.GetOwner([Security.Principal.SecurityIdentifier]) -ne $sid -or
    $rules.Count -ne 2 -or (Compare-Object @($sid.Value,'S-1-5-18') @($rules.IdentityReference.Value))) { throw 'Restricted runtime required' }
foreach ($rule in $rules) {
    if ($rule.AccessControlType -ne 'Allow' -or [int]$rule.InheritanceFlags -ne 3 -or $rule.FileSystemRights -ne 'FullControl') { throw 'Invalid access' }
}
Write-Output "Restricted experiment $name"
& $py -B tools/four.py $name
if ($LASTEXITCODE -ne 0) { throw 'Experiment stopped. Inspect the restricted run evidence.' }
