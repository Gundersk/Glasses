# Explicit owner-authorized mission only. No Task Scheduler or boot registration.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$runtime = Join-Path $PSScriptRoot 'runtime'
$logs = Join-Path $runtime 'runs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$p = Start-Process -FilePath (Join-Path $root '.venv\Scripts\python.exe') -ArgumentList @('-m','experiments.mission_watchdog.live','--root',('"'+$root+'"')) -WorkingDirectory $root -RedirectStandardOutput (Join-Path $logs 'controller.stdout.log') -RedirectStandardError (Join-Path $logs 'controller.stderr.log') -PassThru
Write-Output "Mission controller PID: $($p.Id)"
