# copy_attal229b.ps1 -- generated 2026-12-30 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_attal229b.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_attal229b_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL025_125_attal229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL025.PRN'; Base='17B82C86CC05E708016597BAA929E2DC1FB1F46B709858C8044CD1AEABE35583' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\pergamon0229_1.txt'; Dst='C:\My stuff\mapper\digin files\pergamon0229_1.txt'; Base='48E37EEBCE848C278120BB212FEE446292CF647AACE5BE7A6FC9BD1B913888D1' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0229_1.txt'; Dst='C:\My stuff\mapper\digin files\hierax0229_1.txt'; Base='EF93E902A7BDC3F9FA9F57F672A3ABF46D7DE7EFCFDF4366913F498B33B58CE9' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\pergamon0229_2.txt'; Dst='C:\My stuff\mapper\digin files\pergamon0229_2.txt'; Base='F1DD52445CB540C8F137F459DFF83687F7D7C84C1892648636C9B045852AD3F6' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0229_2.txt'; Dst='C:\My stuff\mapper\digin files\hierax0229_2.txt'; Base='C7563F64AEC796EFEE56A7EBC496BD86CBF3E6384C84ED7B8C1380A79A441F70' }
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
