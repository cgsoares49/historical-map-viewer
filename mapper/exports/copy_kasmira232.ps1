# copy_kasmira232.ps1 -- generated 2026-12-21 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_kasmira232.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_kasmira232_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR070_120_kasmira232_draft.ASC'; Dst='C:\My stuff\mapper\polareas\120\PAR070.ASC'; Base='F5C384B9B7BC8EA6E87D783D9D4540C6C41EC3384CABEDAF0F2D9E9AB3A7770A' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR075_120_kasmira232_draft.ASC'; Dst='C:\My stuff\mapper\polareas\120\PAR075.ASC'; Base='FB048F82A529338EEFB208B9970C090E83D35D9A3F6BC59415A13E798C63E4B9' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR070_125_kasmira232_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR070.ASC'; Base='1AD94921447D9C19798A4A2FB43B0923F4149D0F004E447CE909DBB8F0E3423A' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL070_120_kasmira232_draft.PRN'; Dst='C:\My stuff\mapper\pols\120\POL070.PRN'; Base='0B77C6307C57964FAE2FE708E209DD90857D66E995464C4FB02BECFAC779E8D8' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL075_120_kasmira232_draft.PRN'; Dst='C:\My stuff\mapper\pols\120\POL075.PRN'; Base='8F9FD2B6DDD03FC824A1ABD356FB160A7D51F8327AFFA588996C617BC3A6237B' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL070_125_kasmira232_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL070.PRN'; Base='C3CE15AE3D5999C8E948B9E76C9A78232ADBB03DDECE49E1BD87843D7E0AA6E9' }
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
