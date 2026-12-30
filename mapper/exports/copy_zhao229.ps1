# copy_zhao229.ps1 -- generated 2026-12-30 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_zhao229.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_zhao229_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL110_125_zhao229_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL110.PRN'; Base='F35CBFF99B55A52A31CA297B1E76879CB10477B163D4D4BE837544A058A81DC8' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR110_125_zhao229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR110.ASC'; Base='A0938B1CBB8BC9C96CA3977045C790D039B8F62ADC00A73A41C19ACACD0120FF' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL115_125_zhao229_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL115.PRN'; Base='2F937ECB577DD8F02F222B8883E64B4227186EB42B2E7A388DB74BAC2281A7F3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR115_125_zhao229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR115.ASC'; Base='FD69E9D0154BBD02C3B9F328A4287DAF0CB383DB8EA4E2A77FEF3772CD384FE1' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\qin0229_1.txt'; Dst='C:\My stuff\mapper\digin files\qin0229_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\qin0229_2.txt'; Dst='C:\My stuff\mapper\digin files\qin0229_2.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\qin0229_3a.txt'; Dst='C:\My stuff\mapper\digin files\qin0229_3a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\zhao0229_1.txt'; Dst='C:\My stuff\mapper\digin files\zhao0229_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\qin0229_3b.txt'; Dst='C:\My stuff\mapper\digin files\qin0229_3b.txt'; Base='NEW' }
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
