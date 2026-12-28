# copy_paxos229.ps1 -- generated 2026-12-28 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_paxos229.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_paxos229_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_paxos229_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='FC848932D3D48A3C334E29D1D684CB3E9C2A59EDFDD6135890B07D0A3611206D' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_paxos229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='8137C1CF6441A67B6D2A37CD506CC0B62E8B513D9E8FD06C4FBA533D2E1E4CD8' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\achaea0229_1.txt'; Dst='C:\My stuff\mapper\digin files\achaea0229_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\acarnania0229_1.txt'; Dst='C:\My stuff\mapper\digin files\acarnania0229_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_3b.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_3b.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL015_125_paxos229_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL015.PRN'; Base='E30B4D1CDE8F642009D43EC73798140D0F371435B5CCD497619B7AC049243D32' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR015_125_paxos229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR015.ASC'; Base='81C00E51D44E9DA07BD07FAC990CD25A0B47578A56F2B8B30B7F275B547981CA' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_3a.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_3a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\CIT020_paxos229_draft.TXT'; Dst='C:\My stuff\mapper\cities\125\CIT020.TXT'; Base='57163479328049583802E600E5090E22E46B08A3A322F306CAB2A015C4C30391' }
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
