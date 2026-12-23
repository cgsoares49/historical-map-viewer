# copy_atin255.ps1 -- generated 2026-12-23 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_atin255.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_atin255_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_atin255_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='A69178C720DF6992A4F46C508CBE6DD6AF3C73D2EFD22F4CD7F203C9CDBB7EE4' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL018_130_atin255_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL018.PRN'; Base='F601C53841AAFB56646DE29D85D410D73DA6D9AD56D0FF3E770DECEBCA1B51A9' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\CST018_130_atin255_draft.PRN'; Dst='C:\My stuff\mapper\coasts\130\CST018.PRN'; Base='39A87C4DB00834D6801A9C80CAAFEAE0016D21233E8647DAD9BA59B43337F1A4' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\exp epirus_macedon 1.txt'; Dst='C:\My stuff\mapper\digin files\exp epirus_macedon 1.txt'; Base='NEW' }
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
