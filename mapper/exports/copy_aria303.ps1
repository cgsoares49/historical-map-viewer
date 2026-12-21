# copy_aria303.ps1 -- generated 2026-12-21 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_aria303.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_aria303_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL060_120_aria303_draft.PRN'; Dst='C:\My stuff\mapper\pols\120\POL060.PRN'; Base='6AB11A2EB380EBD3253C0907F7AAA38581E406D62B35D96F6231DA795DC6BF0C' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL065_120_aria303_draft.PRN'; Dst='C:\My stuff\mapper\pols\120\POL065.PRN'; Base='D5A4DE39F2591CD9DC9B794F19237A8850B534E0EA1F4379763D9545DFD53143' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR060_120_aria303_draft.ASC'; Dst='C:\My stuff\mapper\polareas\120\PAR060.ASC'; Base='894987AFE82A5E3F0C9EB88D9776FFDD0295D6B456F68CC817D4C8A5CC063C7E' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR065_120_aria303_draft.ASC'; Dst='C:\My stuff\mapper\polareas\120\PAR065.ASC'; Base='C77155F03C17761777080DA4544C31FFC9E7B88BE69A312C82DBFBD798291BB2' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR055_125_aria303_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR055.ASC'; Base='A7D9A524D881753A8CD3A0592331008DCCAB86EA923B46FB5E5E2D4723F135B0' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR060_125_aria303_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR060.ASC'; Base='CEDB9380937DDD2F9E84322BBB34735C9B3612478078C1B688FF408DA85E5654' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR065_125_aria303_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR065.ASC'; Base='714D891206731551BC54E1AFEA62EBB695EDD58CC19780142BE9D5D7FCFCBF3F' }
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
