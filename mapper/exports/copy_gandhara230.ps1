# copy_gandhara230.ps1 -- generated 2026-12-25 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_gandhara230.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_gandhara230_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL070_120_gandhara230_draft.PRN'; Dst='C:\My stuff\mapper\pols\120\POL070.PRN'; Base='59110BEAA721AE0506E2B5F63F6EC38687E5E166533EFEBC470CEEBF3F1EE411' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR065_120_gandhara230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\120\PAR065.ASC'; Base='6080B347AFB9AA12D9119667E08F9A14AB238E912A3419217031B4DD2EE89A82' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR070_120_gandhara230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\120\PAR070.ASC'; Base='65E35AF12C1AEAA764099BB780AF79EB330292D12E94FB3701BBA9CED7A48614' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR075_120_gandhara230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\120\PAR075.ASC'; Base='34A03C07AD6EA118FD151798D1A599581E3FF4B0BF4829FAF9D9A3B0B613FB08' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR065_125_gandhara230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR065.ASC'; Base='DCE29B1857848BD27964E630EC5C505DB1C950C4B96AB0EA572CC6EFFA2A94A1' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR070_125_gandhara230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR070.ASC'; Base='006876C77CA9918901FFC5AFF76FE6E3EF8B53B03A0B5A10BBB1369DFD57E2B3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW070_120_gandhara230_draft.ASC'; Dst='C:\My stuff\mapper\niw\120\NIW070.ASC'; Base='F6933BDEEEAB15B0C5DF8B2C53AEF6F797A83A15B77B1896731AEB5517130D74' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\maurya_gandhara 70a.txt'; Dst='C:\My stuff\mapper\digin files\maurya_gandhara 70a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\maurya_gandhara 70b.txt'; Dst='C:\My stuff\mapper\digin files\maurya_gandhara 70b.txt'; Base='NEW' }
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
