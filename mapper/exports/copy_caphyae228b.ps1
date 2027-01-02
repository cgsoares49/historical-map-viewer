# copy_caphyae228b.ps1 -- generated 2027-01-02 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_caphyae228b.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_caphyae228b_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_caphyae228b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='CAF23FD1EB361156EB4901961811391DD6657EEEBD6F323BD9231DAFDFBE8AA3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_caphyae228b_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='74803E14E8C1957F70CFCBD36EA509515BEB0F8F2A7C217721BAC466044FFFF9' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\sparta0228_1.txt'; Dst='C:\My stuff\mapper\digin files\sparta0228_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\sparta0228_2.txt'; Dst='C:\My stuff\mapper\digin files\sparta0228_2.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\sparta0228_3.txt'; Dst='C:\My stuff\mapper\digin files\sparta0228_3.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\sparta0228_4.txt'; Dst='C:\My stuff\mapper\digin files\sparta0228_4.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\achaea0228_2.txt'; Dst='C:\My stuff\mapper\digin files\achaea0228_2.txt'; Base='NEW' }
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
