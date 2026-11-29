param([string]$Python = 'python', [string]$AndroidDatabase)
$ErrorActionPreference = 'Stop'
$consoleScript = Join-Path $PSScriptRoot 'console.py'
if ($AndroidDatabase) {
    & $Python $consoleScript --android-db $AndroidDatabase
} else {
    & $Python $consoleScript
}
