$ErrorActionPreference = 'Stop'

$backendDirectory = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$python = Join-Path $backendDirectory '.venv\Scripts\python.exe'
$envFile = Join-Path $backendDirectory '.env'
$ownerFile = Join-Path $backendDirectory '.backend-owner.json'

if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw "Backend virtual environment Python was not found: $python" }
if (-not (Test-Path -LiteralPath $envFile -PathType Leaf)) { throw "Backend environment file was not found: $envFile" }

function Get-BackendListeners {
    @(Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue | Sort-Object -Property OwningProcess -Unique)
}
function Get-BackendProcessInfo([int]$processId) {
    Get-CimInstance Win32_Process -Filter "ProcessId = $processId" -ErrorAction SilentlyContinue
}
function Test-OwnedBackend($listener) {
    if (-not (Test-Path -LiteralPath $ownerFile -PathType Leaf)) { return $false }
    try { $owner = Get-Content -LiteralPath $ownerFile -Raw | ConvertFrom-Json } catch { return $false }
    if ($owner.backendDirectory -ne $backendDirectory -or [int]$owner.processId -ne [int]$listener.OwningProcess) { return $false }
    $process = Get-BackendProcessInfo ([int]$listener.OwningProcess)
    if (-not $process -or $process.Name -notin @('python.exe', 'pythonw.exe') -or $process.ExecutablePath -ne $owner.executablePath) { return $false }
    if ($process.CommandLine -notmatch '(?i)-m\s+uvicorn\s+server:app' -or $process.CommandLine -notmatch '(?i)--port\s+8000') { return $false }
    try { $actualStartTicks = (Get-Process -Id ([int]$listener.OwningProcess) -ErrorAction Stop).StartTime.ToUniversalTime().Ticks } catch { return $false }
    if ([long]$actualStartTicks -ne [long]$owner.processStartTimeTicks) { return $false }
    $launcherPid = [int]$owner.launcherProcessId
    if ($launcherPid -eq [int]$listener.OwningProcess) { return $true }
    $launcher = Get-BackendProcessInfo $launcherPid
    if (-not $launcher -or $launcher.Name -notin @('python.exe', 'pythonw.exe') -or $launcher.ExecutablePath -ne $owner.launcherExecutablePath -or
        $launcher.CommandLine -notmatch '(?i)-m\s+uvicorn\s+server:app' -or $launcher.CommandLine -notmatch '(?i)--port\s+8000' -or
        [int]$process.ParentProcessId -ne $launcherPid) { return $false }
    try { $launcherStartTicks = (Get-Process -Id $launcherPid -ErrorAction Stop).StartTime.ToUniversalTime().Ticks } catch { return $false }
    return [long]$launcherStartTicks -eq [long]$owner.launcherStartTimeTicks
}

Push-Location -LiteralPath $backendDirectory
try {
    foreach ($listener in (Get-BackendListeners)) {
        if (-not (Test-OwnedBackend $listener)) {
            $process = Get-BackendProcessInfo ([int]$listener.OwningProcess)
            throw "PORT_CONFLICT_UNVERIFIED_PROCESS: port 8000 is owned by PID $($listener.OwningProcess) ($($process.Name)); it was not stopped."
        }
        $stalePid = [int]$listener.OwningProcess
        Write-Host "Stopping this project's previous backend (PID $stalePid)."
        Stop-Process -Id $stalePid -ErrorAction Stop
        $ownerBeforeStop = Get-Content -LiteralPath $ownerFile -Raw | ConvertFrom-Json
        $launcherPid = [int]$ownerBeforeStop.launcherProcessId
        if ($launcherPid -ne $stalePid -and (Get-Process -Id $launcherPid -ErrorAction SilentlyContinue)) {
            Stop-Process -Id $launcherPid -ErrorAction Stop
        }
        $deadline = [DateTime]::UtcNow.AddSeconds(10)
        do {
            Start-Sleep -Milliseconds 250
            $stillListening = Get-BackendListeners | Where-Object OwningProcess -eq $stalePid
        } while ($stillListening -and [DateTime]::UtcNow -lt $deadline)
        if ($stillListening) { throw "The previous backend PID $stalePid did not release port 8000 within 10 seconds." }
    }

    Remove-Item -LiteralPath $ownerFile -Force -ErrorAction SilentlyContinue
    $env:PYTHONUTF8 = '1'
    $backend = Start-Process -FilePath $python -ArgumentList @('-m', 'uvicorn', 'server:app', '--host', '0.0.0.0', '--port', '8000') -WorkingDirectory $backendDirectory -NoNewWindow -PassThru
    Start-Sleep -Milliseconds 400
    $processInfo = Get-BackendProcessInfo $backend.Id
    if (-not $processInfo -or $backend.HasExited) { throw "Uvicorn exited before startup completed (exit code $($backend.ExitCode))." }

    $deadline = [DateTime]::UtcNow.AddSeconds(15)
    $serverProcess = $null
    do {
        $listeners = Get-BackendListeners
        if ($listeners) {
            $listenerProcesses = @($listeners | ForEach-Object { Get-BackendProcessInfo ([int]$_.OwningProcess) })
            $serverProcess = $listenerProcesses | Where-Object {
                $_.Name -in @('python.exe', 'pythonw.exe') -and
                $_.CommandLine -match '(?i)-m\s+uvicorn\s+server:app' -and
                $_.CommandLine -match '(?i)--port\s+8000' -and
                ([int]$_.ProcessId -eq $backend.Id -or [int]$_.ParentProcessId -eq $backend.Id)
            } | Select-Object -First 1
            $foreignListeners = @($listeners | Where-Object { [int]$_.OwningProcess -ne [int]$serverProcess.ProcessId })
            if ($serverProcess -and -not $foreignListeners) { break }
            if (-not $serverProcess -or $foreignListeners) {
                Stop-Process -Id $backend.Id -ErrorAction SilentlyContinue
                throw 'PORT_CONFLICT_UNVERIFIED_PROCESS: another process claimed port 8000 during startup; that process was not stopped.'
            }
        }
        if ($backend.HasExited) {
            throw "Uvicorn exited during startup (exit code $($backend.ExitCode))."
        }
        Start-Sleep -Milliseconds 250
    } while ([DateTime]::UtcNow -lt $deadline)

    if (-not $serverProcess) {
        Stop-Process -Id $backend.Id -ErrorAction SilentlyContinue
        throw 'Uvicorn did not begin listening on port 8000 within 15 seconds.'
    }

    $serverStartTicks = (Get-Process -Id ([int]$serverProcess.ProcessId) -ErrorAction Stop).StartTime.ToUniversalTime().Ticks
    $launcherStartTicks = (Get-Process -Id $backend.Id -ErrorAction Stop).StartTime.ToUniversalTime().Ticks
    [ordered]@{
        backendDirectory = $backendDirectory
        processId = [int]$serverProcess.ProcessId
        processStartTimeTicks = $serverStartTicks
        executablePath = $serverProcess.ExecutablePath
        launcherProcessId = $backend.Id
        launcherStartTimeTicks = $launcherStartTicks
        launcherExecutablePath = $processInfo.ExecutablePath
    } | ConvertTo-Json | Set-Content -LiteralPath $ownerFile -Encoding utf8

    Write-Host "PhishSense backend is running in this terminal (server PID $($serverProcess.ProcessId)). Press Ctrl+C to stop it."
    $backend.WaitForExit()
    if (Test-Path -LiteralPath $ownerFile) {
        try { $savedOwner = Get-Content -LiteralPath $ownerFile -Raw | ConvertFrom-Json; if ([int]$savedOwner.launcherProcessId -eq $backend.Id) { Remove-Item -LiteralPath $ownerFile -Force } } catch { }
    }
    if ($backend.ExitCode -ne 0) { throw "Uvicorn exited with code $($backend.ExitCode)." }
} finally { Pop-Location }
