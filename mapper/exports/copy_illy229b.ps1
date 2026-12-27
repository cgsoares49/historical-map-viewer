# copy_illy229b.ps1 -- generated 2026-12-27 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_illy229b.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_illy229b_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL018_130_illy229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL018.PRN'; Base='21E17EE2349565FD9E51C6EDFEA7DA310BEB39C7C26C635FFE2E3AC9DE7452A9' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_1a.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_1a.txt'; Base='40DFE319B3C015BAFD649A31BB6601FB30D1AB9FFEAF70E9B8A39B6B9213658F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL015_125_illy229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL015.PRN'; Base='46914A6ED78BDC0CA96113558C6E9507C662CB802564988EC701716D79F80D65' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_1b.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_1b.txt'; Base='1EF8E2071118994BC00E69F8A12D6B27D02360A92410DD5953030DD4CD105F52' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_illy229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='5DCBAE2786B05592838367430A613C07911D0324C062C06519F500A656E8E0EE' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_illy229b_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='B325E902BD232FAE692F0DECC57F4D03E6016F13E531EACBFD4C12D7EFED4D81' }
)
$ok = 0; $skip = 0; $bad = 0
foreach ($i in $items) {
  $name = Split-Path $i.Dst -Leaf
  if (-not (Test-Path -LiteralPath $i.Src)) { Write-Host "ERROR   $name : draft missing: $($i.Src)" -ForegroundColor Red; $bad++; continue }
  $srcH = (Get-FileHash -LiteralPath $i.Src -Algorithm SHA256).Hash
  $exists = Test-Path -LiteralPath $i.Dst
  if ($exists) {
    $dstH = (Get-FileHash -LiteralPath $i.Dst -Algorithm SHA256).Hash
    if ($dstH -eq $srcH) { Write-Host "ALREADY APPLIED  $($i.Dst)" -ForegroundColor DarkGray; $skip++; continue }
    if ($i.Base -eq 'NEW' -and -not $Force) { Write-Host "SKIPPED  $name : expected a NEW file but the target exists and differs (-Force to overwrite): $($i.Dst)" -ForegroundColor Yellow; $skip++; continue }
    if ($i.Base -ne 'NEW' -and $dstH -ne $i.Base -and -not $Force) { Write-Host "SKIPPED  $name : canonical changed since this draft was built (tell Claude to rebuild; -Force to overwrite): $($i.Dst)" -ForegroundColor Yellow; $skip++; continue }
  } elseif ($i.Base -ne 'NEW') { Write-Host "ERROR   $name : target missing: $($i.Dst)" -ForegroundColor Red; $bad++; continue }
  if ($DryRun) { Write-Host "WOULD COPY  $($i.Src)  ->  $($i.Dst)" -ForegroundColor Cyan; $ok++; continue }
  if ($exists) { New-Item -ItemType Directory -Force -Path $bk | Out-Null; $tag = ($i.Dst -replace '[:\\ ]','_'); Copy-Item -LiteralPath $i.Dst -Destination (Join-Path $bk $tag) -Force }
  New-Item -ItemType Directory -Force -Path (Split-Path $i.Dst -Parent) | Out-Null
  Copy-Item -LiteralPath $i.Src -Destination $i.Dst -Force
  $chk = (Get-FileHash -LiteralPath $i.Dst -Algorithm SHA256).Hash
  if ($chk -eq $srcH) { Write-Host "COPIED  $($i.Dst)" -ForegroundColor Green; $ok++ } else { Write-Host "VERIFY FAILED  $($i.Dst)" -ForegroundColor Red; $bad++ }
}
Write-Host ''; Write-Host "done: $ok copied/would-copy, $skip skipped, $bad errors"; if (-not $DryRun -and (Test-Path $bk)) { Write-Host "old versions saved in $bk" }
