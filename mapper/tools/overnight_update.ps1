# Overnight content update: detect -> master -> Quick View -> geodata -> commit/push -> dist.  Stops BEFORE wrangler deploy.
# Usage:  powershell -File "C:\My stuff\ClaudeTest\mapper\tools\overnight_update.ps1" -ContentEnd -231 [-Resume] [-DryRun]
param([Parameter(Mandatory=$true)][string]$ContentEnd, [switch]$Resume, [switch]$DryRun)
$script = Join-Path $PSScriptRoot 'overnight_update.py'
$pyargs = @($script, "--content-end=$ContentEnd")
if ($Resume) { $pyargs += '--resume' }
if ($DryRun) { $pyargs += '--dry-run' }
& python @pyargs
exit $LASTEXITCODE
