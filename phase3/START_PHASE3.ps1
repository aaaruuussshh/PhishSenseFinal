$ErrorActionPreference = 'Stop'
$taskProject = Split-Path -Parent $PSScriptRoot
$taskPython = Join-Path $taskProject 'phase1_backend\.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $taskPython -PathType Leaf)) {
    throw 'Create the backend Python environment before starting Phase 3.'
}
& $taskPython -X utf8 (Join-Path $PSScriptRoot 'start_local.py') @args
if ($LASTEXITCODE -ne 0) { throw "Phase 3 launcher exited with code $LASTEXITCODE." }
