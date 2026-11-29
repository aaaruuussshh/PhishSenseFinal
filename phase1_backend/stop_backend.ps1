$ErrorActionPreference = 'Stop'
$backendDirectory = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$ownerFile = Join-Path $backendDirectory '.backend-owner.json'

function Get-BackendListeners {
    @(Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue | Sort-Object -Property OwningProcess -Unique)
}
function Get-BackendProcessInfo([int]$processId) {
    Get-CimInstance Win32_Process -Filter "ProcessId = $processId" -ErrorAction SilentlyContinue
}

$listeners = Get-BackendListeners
if (-not $listeners) {
    Remove-Item -LiteralPath $ownerFile -Force -ErrorAction SilentlyContinue
    Write-Host 'Backend already stopped; port 8000 is not LISTENING.'
    exit 0
}
if (-not (Test-Path -LiteralPath $ownerFile -PathType Leaf)) {
    $pidList = ($listeners.OwningProcess | Sort-Object -Unique) -join ', '
    throw "PORT_CONFLICT_UNVERIFIED_PROCESS: port 8000 is owned by PID(s) $pidList; no matching ownership marker exists, so nothing was stopped."
}
try { $owner = Get-Content -LiteralPath $ownerFile -Raw | ConvertFrom-Json }
catch { throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: backend ownership marker is invalid; nothing was stopped.' }
if ($owner.backendDirectory -ne $backendDirectory) { throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: ownership marker points to another directory; nothing was stopped.' }

foreach ($listener in $listeners) {
    if ([int]$owner.processId -ne [int]$listener.OwningProcess) { throw "PORT_CONFLICT_UNVERIFIED_PROCESS: PID $($listener.OwningProcess) is not the recorded backend; nothing was stopped." }
    $process = Get-BackendProcessInfo ([int]$listener.OwningProcess)
    if (-not $process -or $process.Name -notin @('python.exe', 'pythonw.exe') -or $process.ExecutablePath -ne $owner.executablePath -or
        $process.CommandLine -notmatch '(?i)-m\s+uvicorn\s+server:app' -or $process.CommandLine -notmatch '(?i)--port\s+8000') {
        throw "PORT_CONFLICT_UNVERIFIED_PROCESS: PID $($listener.OwningProcess) does not match the recorded Python/Uvicorn backend; nothing was stopped."
    }
    try { $actualStartTicks = (Get-Process -Id ([int]$listener.OwningProcess) -ErrorAction Stop).StartTime.ToUniversalTime().Ticks }
    catch { throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: process identity could not be verified; nothing was stopped.' }
    if ([long]$actualStartTicks -ne [long]$owner.processStartTimeTicks) { throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: PID has been reused by another process; nothing was stopped.' }
    $launcherPid = [int]$owner.launcherProcessId
    if ($launcherPid -ne [int]$listener.OwningProcess) {
        $launcher = Get-BackendProcessInfo $launcherPid
        if (-not $launcher -or $launcher.Name -notin @('python.exe', 'pythonw.exe') -or $launcher.ExecutablePath -ne $owner.launcherExecutablePath -or
            $launcher.CommandLine -notmatch '(?i)-m\s+uvicorn\s+server:app' -or $launcher.CommandLine -notmatch '(?i)--port\s+8000' -or
            [int]$process.ParentProcessId -ne $launcherPid) {
            throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: the listener parent does not match the recorded launcher; nothing was stopped.'
        }
        try { $launcherStartTicks = (Get-Process -Id $launcherPid -ErrorAction Stop).StartTime.ToUniversalTime().Ticks }
        catch { throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: launcher process identity could not be verified; nothing was stopped.' }
        if ([long]$launcherStartTicks -ne [long]$owner.launcherStartTimeTicks) { throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: launcher PID has been reused; nothing was stopped.' }
    }
}

$backendPid = [int]$owner.processId
Write-Host "Stopping this project's backend (PID $backendPid)."
Stop-Process -Id $backendPid -ErrorAction Stop
$launcherPid = [int]$owner.launcherProcessId
if ($launcherPid -ne $backendPid -and (Get-Process -Id $launcherPid -ErrorAction SilentlyContinue)) {
    Stop-Process -Id $launcherPid -ErrorAction Stop
}
$deadline = [DateTime]::UtcNow.AddSeconds(10)
do {
    Start-Sleep -Milliseconds 250
    $listeners = Get-BackendListeners
} while ($listeners -and [DateTime]::UtcNow -lt $deadline)
if ($listeners) { throw "Port 8000 remains LISTENING after stopping PID $backendPid. No other process was stopped." }
Remove-Item -LiteralPath $ownerFile -Force -ErrorAction SilentlyContinue
Write-Host 'Backend stopped; port 8000 is no longer LISTENING.'
