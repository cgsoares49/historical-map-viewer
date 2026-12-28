# copy_rome229c.ps1 -- generated 2026-12-28 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_rome229c.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_rome229c_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR015_125_rome229c_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR015.ASC'; Base='A15474FD3A023424D2C0296B710B128D2685D563366196128A8B691A1B788E3E' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_rome229c_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='B38210894718CECDD9B8BF1FCD69A5FF85C906CE5528BACD1AEC54B796A31CA6' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR012_130_rome229c_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR012.ASC'; Base='179E40D8CDFC89D59D2686DCB35B4C97BBE923838CE596AE439051F0D0030277' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_rome229c_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='FF44BB7CCB2A6C847F58EE9231A7A47F666737B27EAC1EA92C1116F8D95DDBED' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\CIT020_rome229c_draft.TXT'; Dst='C:\My stuff\mapper\cities\125\CIT020.TXT'; Base='49C0D52A7BB6076B34D5C689C4C7BFA2FB678DBCB0815374AFD92F1C4099C9AB' }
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
