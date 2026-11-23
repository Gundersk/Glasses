# Explicit manual launch only; no scheduler or automatic restart.
param(
    [Parameter(Mandatory=$true)][string]$Id,
    [Parameter(Mandatory=$true)][string]$Recovery
)
$ErrorActionPreference = 'Stop'
if ($Id -cnotmatch '^MT-\d{4}-\d{2}-\d{2}-[A-Za-z0-9_-]{1,40}$') { throw 'Invalid request ID' }
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$base = Join-Path $root "autonomy\workspace\requests\$Id"
if (-not (Test-Path -LiteralPath $base -PathType Container)) { throw 'Request does not exist' }
$recoveryPath = (Resolve-Path -LiteralPath $Recovery).Path
$expected = Join-Path $base 'recovery-collection\attempt-001'
if ($recoveryPath -ne $expected) { throw 'Unexpected recovery path' }
$supervisor = Join-Path $base 'supervisor'
New-Item -ItemType Directory -Force -Path $supervisor | Out-Null
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$python = Join-Path $root '.venv\Scripts\python.exe'
$logDir = Join-Path $supervisor 'runs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$process = Start-Process -FilePath $python -ArgumentList @('-m', 'autonomy.request_supervisor', $Id, '--recovery', ('"' + $recoveryPath + '"')) -WorkingDirectory $root -RedirectStandardOutput (Join-Path $logDir 'stdout.log') -RedirectStandardError (Join-Path $logDir 'stderr.log') -PassThru
Write-Output "Supervisor PID: $($process.Id)"
