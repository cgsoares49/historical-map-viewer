# copy_rome229.ps1 -- generated 2026-12-28 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_rome229.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_rome229_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR012_130_rome229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR012.ASC'; Base='695D29654F892EFEADB5DB4D060AB64FE62D659CD1218B39EF6F8AA034235CD1' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL015_125_rome229_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL015.PRN'; Base='DD9B6DFB19D6BE8C27414E386363EBB2785F7159B10545AFC91A50BB1D0F5A9F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rome0229_1a.txt'; Dst='C:\My stuff\mapper\digin files\rome0229_1a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rome0229_1c.txt'; Dst='C:\My stuff\mapper\digin files\rome0229_1c.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR015_125_rome229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR015.ASC'; Base='EC28276AA6AC95E775482BD7CFC19B67E365D06870B9F62EE6B04677F98744E2' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_rome229_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='DFB2164A9A73317381340E52A00A0A12A9AC386370AF6EC9C882C511F259A2E3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rome0229_1b.txt'; Dst='C:\My stuff\mapper\digin files\rome0229_1b.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_rome229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='068089F77DD0956D31DB451FA7217A9D694AB646619CA9B6A86C3CEAC984148E' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL018_130_rome229_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL018.PRN'; Base='771F5CC55C3F1548A1E21695357996FB16D88CB0E6C76069048EA51BCEC25510' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rome0229_2.txt'; Dst='C:\My stuff\mapper\digin files\rome0229_2.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_rome229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='78E3190511767969E17653D667351779D78931E1A136E714DC12499033939B26' }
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
