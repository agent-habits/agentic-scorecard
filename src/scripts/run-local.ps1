<#
.SYNOPSIS
Run local dev agentic-scorecard from inside ANY repository directory (targets local $ScorecardRoot, NOT GitHub).
.EXAMPLE
Set-Location /path/to/your-repo
& /path/to/agentic-scorecard/src/scripts/run-local.ps1 -Live -Serve
#>
param(
    [string]$Target = (Get-Location).Path,
    [ValidateSet("lite", "standard", "comprehensive", "full-catalog")]
    [string]$Profile = "comprehensive",
    [switch]$Live,
    [string]$MaxBatches = "4",
    [switch]$Serve,
    [int]$Port = 8765,
    [switch]$InitWorkspace
)

$ScorecardRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$env:PYTHONPATH = Join-Path $ScorecardRoot "src\python"
$TargetPath = (Resolve-Path $Target).Path

if ($InitWorkspace) {
    python -m agentic_scorecard --target "$TargetPath" --init-workspace
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$cliArgs = @("-m", "agentic_scorecard", "--target", $TargetPath, "--profile", $Profile, "--feedback-report", "--max-batches", $MaxBatches)
if ($Live) { $cliArgs += "--llm-live" }
if ($Serve) { $cliArgs += @("--serve-self", "--port", "$Port") }

python @cliArgs
exit $LASTEXITCODE
