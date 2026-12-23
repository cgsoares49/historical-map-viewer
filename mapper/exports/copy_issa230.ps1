# copy_issa230.ps1 -- generated 2026-12-23 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_issa230.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_issa230_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL018_130_issa230_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL018.PRN'; Base='9C55021B4F46F5475353270BAB8C8273C6D2EEECADF76772954A160A7B99B499' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_issa230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='3A4D60127E76A793B709657447BAF5E3B6051CF02AB8F68E7ABA075C47D0F320' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL012_130_issa230_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL012.PRN'; Base='67F4F5F5BC62842B9B3C71EFF52E8443A5D815A8D7B8BA76A8C5A028946BDD8D' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR012_130_issa230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR012.ASC'; Base='F4F5FD62F762F516DBB50AE6A693F41CF69EA41DF94B108D427DD49FD628C0C9' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0230_3a.txt'; Dst='C:\My stuff\mapper\digin files\illyria0230_3a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0230_3b.txt'; Dst='C:\My stuff\mapper\digin files\illyria0230_3b.txt'; Base='NEW' }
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
