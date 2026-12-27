<#
.SYNOPSIS
One-command Docker Compose bootstrapper for Agentic Scorecard (bundled LLM + scoring-service + scoring-db).
.EXAMPLE
.\src\scripts\deploy_local_stack.ps1 -Target . -Mode byo-host
.\src\scripts\deploy_local_stack.ps1 -Target . -Mode bundled-llm
.\src\scripts\deploy_local_stack.ps1 -Action down
#>
param(
    [string]$Target = (Get-Location).Path,
    [ValidateSet("auto", "bundled-llm", "byo-host")]
    [string]$Mode = "auto",
    [ValidateSet("auto", "nvidia", "cpu")]
    [string]$Gpu = "auto",
    [ValidateSet("up", "down", "status", "config")]
    [string]$Action = "up",
    [int]$Port = 8765,
    [int]$ApiPort = 8780,
    [string]$PrimaryModel = "",
    [string]$AdversarialModel = "",
    [switch]$Foreground,
    [switch]$DryRun
)

$RepoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$env:PYTHONPATH = Join-Path $RepoRoot "src\python"
$cliArgs = @(
    (Join-Path $PSScriptRoot "deploy_local_stack.py"),
    "--target", $Target, "--mode", $Mode, "--gpu", $Gpu,
    "--action", $Action, "--port", "$Port", "--api-port", "$ApiPort"
)
if ($PrimaryModel) { $cliArgs += @("--primary-model", $PrimaryModel) }
if ($AdversarialModel) { $cliArgs += @("--adversarial-model", $AdversarialModel) }
if ($Foreground) { $cliArgs += "--foreground" }
if ($DryRun) { $cliArgs += "--dry-run" }

python @cliArgs
exit $LASTEXITCODE
