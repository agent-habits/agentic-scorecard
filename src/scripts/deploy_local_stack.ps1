<#
.SYNOPSIS
One-command Docker Compose bootstrapper for Agentic Scorecard (bundled LLM + scoring-service + scoring-db).
#>
param(
    [string]$Target = (Get-Location).Path,
    [ValidateSet("auto", "bundled-llm", "byo-host")]
    [string]$Mode = "auto",
    [ValidateSet("auto", "nvidia", "cpu")]
    [string]$Gpu = "auto",
    [string]$PrimaryModel = "",
    [string]$AdversarialModel = "",
    [switch]$DryRun
)

$RootDir = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = Join-Path $RootDir "python"
$cliArgs = @(
    (Join-Path $RootDir "src/scripts/deploy_local_stack.py"),
    "--target", $Target, "--mode", $Mode, "--gpu", $Gpu
)
if ($PrimaryModel) { $cliArgs += @("--primary-model", $PrimaryModel) }
if ($AdversarialModel) { $cliArgs += @("--adversarial-model", $AdversarialModel) }
if ($DryRun) { $cliArgs += "--dry-run" }

python @cliArgs
exit $LASTEXITCODE
