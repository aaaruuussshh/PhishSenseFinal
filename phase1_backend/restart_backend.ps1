$ErrorActionPreference = 'Stop'
$backendDirectory = (Resolve-Path -LiteralPath $PSScriptRoot).Path
& (Join-Path $backendDirectory 'stop_backend.ps1')
if (-not $?) { throw 'Backend stop failed; restart was aborted.' }
& (Join-Path $backendDirectory 'start_backend.ps1')
