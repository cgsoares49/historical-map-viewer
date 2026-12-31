# copy_hasdrubal228.ps1 -- generated 2026-12-31 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_hasdrubal228.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_hasdrubal228_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL355_125_hasdrubal228_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL355.PRN'; Base='24A6C7B02E426D7F3393F422092D4301F229ABD59C2E443E801370F96457B821' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR355_125_hasdrubal228_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR355.ASC'; Base='F20C7C89D4D19FAC933EA1FA2EBC3B5E7A7E8AA8F7154EB1846495DAF8CFFA35' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\CIT355_hasdrubal228_draft.TXT'; Dst='C:\My stuff\mapper\cities\125\CIT355.TXT'; Base='E30B31B565806FD31C7641446F69943C03311007C94C6FAD8440EB09CC4C2AFD' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\exp carthage_oretani.txt'; Dst='C:\My stuff\mapper\digin files\exp carthage_oretani.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\carthage0228_1.txt'; Dst='C:\My stuff\mapper\digin files\carthage0228_1.txt'; Base='NEW' }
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
