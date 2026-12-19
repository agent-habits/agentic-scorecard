# One-command Windows PowerShell bootstrapper for Agentic Scorecard (@agent-habits/agentic-scorecard)
param([string]$TargetDir = ".")
Write-Host "[agentic-scorecard] Bootstrapping Agent Habits Agentic Scorecard into $TargetDir..."
$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) "agentic-scorecard-init"
if (Test-Path $TmpDir) { Remove-Item -Recurse -Force $TmpDir }
git clone --depth 1 https://github.com/agent-habits/agentic-scorecard.git $TmpDir
node "$TmpDir/src/node/bin/agentic-scorecard.mjs" --export-bundle $TargetDir
Remove-Item -Recurse -Force $TmpDir
Write-Host "[agentic-scorecard] Done!"
