# copy_attal229.ps1 -- generated 2026-12-30 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_attal229.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_attal229_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL025_125_attal229_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL025.PRN'; Base='02057DC655200DC238C4AD01FF06255394CE5F15E9B49250FDAC1E6ED5A4871E' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR025_125_attal229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR025.ASC'; Base='E6D874499830994C0E44B5A3E47AE89D08B0E399FED748F9126B1199E1DA7CA2' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR030_125_attal229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR030.ASC'; Base='A53A552F291D9EE0C1B16659409AFC805D81A800698013358B63C5C6115B16B5' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR024_130_attal229_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR024.ASC'; Base='36939BE4BEA022B20D34FF075E161FE9E7BBDECC36E4E6A17FB3A387E7912587' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\pergamon0229_1.txt'; Dst='C:\My stuff\mapper\digin files\pergamon0229_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0229_1.txt'; Dst='C:\My stuff\mapper\digin files\hierax0229_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\pergamon0229_2.txt'; Dst='C:\My stuff\mapper\digin files\pergamon0229_2.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0229_2.txt'; Dst='C:\My stuff\mapper\digin files\hierax0229_2.txt'; Base='NEW' }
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
