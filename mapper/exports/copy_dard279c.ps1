# copy_dard279c.ps1 -- generated 2026-12-29 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_dard279c.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_dard279c_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL018_130_dard279c_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL018.PRN'; Base='8E0994B8B0B99A9984D8F0DFD977A81E8CA893EE4861331460CB0E32A7C98D32' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_dard279c_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='EC12D38D59FDB4E0EB7BD54A4AC9DD02494F4E54B6638F8AB137C8E45A73A502' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\dardan0229_1.txt'; Dst='C:\My stuff\mapper\digin files\dardan0229_1.txt'; Base='B5AAF7A540C41C9ED0D49C67E8F580F33F24A162E513CE6C578669E9500E3A64' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\dardan0229_2.txt'; Dst='C:\My stuff\mapper\digin files\dardan0229_2.txt'; Base='573A1128C0F70385793DD0EB04307CAAEAF5A47BB233AE2AF55CD7DCE763EB22' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\dardan0229_3.txt'; Dst='C:\My stuff\mapper\digin files\dardan0229_3.txt'; Base='NEW' }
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
