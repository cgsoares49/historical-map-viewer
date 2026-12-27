# copy_illy229a.ps1 -- generated 2026-12-27 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_illy229a.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_illy229a_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL018_130_illy229a_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL018.PRN'; Base='9C98C8280EF89CCF84FF862532A51F1B760E0188959EF597E6F4F23E22252009' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_illy229a_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='7A4F51B119EC578DABAA2A20E5D6829BF14245C3A75C2D75BAD3D74AD767976A' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_1a.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_1a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL015_125_illy229a_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL015.PRN'; Base='4B1FA522B25EFCF2D6F539BD45A846D44CC41D9E1EF77F5753A39711F01E1157' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR015_125_illy229a_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR015.ASC'; Base='E119017174EB90908E96765C3CC171A5F7DEC3FDE44F9395687AEF1407979FC6' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_1b.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_1b.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_illy229a_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='FC848932D3D48A3C334E29D1D684CB3E9C2A59EDFDD6135890B07D0A3611206D' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_illy229a_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='8137C1CF6441A67B6D2A37CD506CC0B62E8B513D9E8FD06C4FBA533D2E1E4CD8' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_1c.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_1c.txt'; Base='NEW' }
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
