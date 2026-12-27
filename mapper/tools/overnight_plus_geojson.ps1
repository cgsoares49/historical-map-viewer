# Overnight content update (detect -> master -> Quick View -> geodata -> commit/push -> dist), then the big GeoJSON.
# Stops BEFORE wrangler deploy.
# Usage:  powershell -File "C:\My stuff\ClaudeTest\mapper\tools\overnight_plus_geojson.ps1" -ContentEnd -230 [-Resume]
param([Parameter(Mandatory=$true)][string]$ContentEnd, [switch]$Resume)

$mapper    = 'C:\My stuff\ClaudeTest\mapper'
$overnight = 'C:\My stuff\ClaudeTest\.claude\worktrees\overnight-script\mapper\tools\overnight_update.ps1'

# keep the laptop from idle-sleeping for as long as this window's process runs (a closed lid can still sleep it)
Add-Type -Name Power -Namespace Win32 -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Win32.Power]::SetThreadExecutionState([uint32]'0x80000001')

& $overnight -ContentEnd $ContentEnd -Resume:$Resume
if ($LASTEXITCODE -ne 0) { Write-Host "`nOvernight update FAILED - big GeoJSON not built." -ForegroundColor Red; exit $LASTEXITCODE }

$out = "exports\full_dataset_$(Get-Date -Format yyyy-MM-dd).geojson"
Write-Host "`nBuilding $out ..."
Push-Location $mapper
& python export_master.py --out $out
$rc = $LASTEXITCODE
Pop-Location
if ($rc -ne 0) { Write-Host "`nBig GeoJSON FAILED (the overnight update itself is fine)." -ForegroundColor Red; exit $rc }
Write-Host "`nAll done. Big GeoJSON: $mapper\$out (+ .csv). Next: npx wrangler deploy" -ForegroundColor Green
