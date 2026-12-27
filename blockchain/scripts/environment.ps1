# Dot-source from blockchain/ in a dedicated PowerShell session.
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$localRoot = Join-Path $root '.local'
$py = Join-Path $root '.venv\Scripts\python.exe'
$env:GOENV = 'off'
$env:GOTOOLCHAIN = 'local'
$env:GOROOT = "$localRoot\tools\go"
$env:GOPATH = "$localRoot\path"
$env:GOMODCACHE = "$localRoot\mod"
$env:GOCACHE = "$localRoot\build"
$env:GOBIN = "$localRoot\bin"
$env:GOTMPDIR = "$localRoot\tmp"
$env:TEMP = $env:GOTMPDIR
$env:TMP = $env:GOTMPDIR
$env:APPDATA = "$localRoot\settings"
$env:LOCALAPPDATA = $env:APPDATA
$env:GOFLAGS = '-p=2 -trimpath'
$env:CGO_ENABLED = '0'
$env:GOWORK = 'off'
$env:GOMAXPROCS = '2'
$env:GOSUMDB = 'sum.golang.org'
$env:GOPROXY = 'https://proxy.golang.org'
$env:GOPRIVATE = ''
$env:GONOSUMDB = ''
$env:GONOPROXY = ''
$env:Path = "$env:GOROOT\bin;$env:Path"
$env:CLP_TEST_OUTPUT = "$env:GOTMPDIR\go-public.json"
