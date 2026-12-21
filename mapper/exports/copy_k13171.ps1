# copy_k13171.ps1 -- generated 2026-12-21 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_k13171.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_k13171_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\CIT020_phoinike232_draft.TXT'; Dst='C:\My stuff\mapper\cities\125\CIT020.TXT'; Base='DEAB5521E079357A349596F554B971C204A8931C34B6A7713FF0D5D081E30B9D' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_k13171_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='E75A4BEE5E8EA29A2474798BCB9F153A7F0CB4FA92E40E45A6175DAD7C324E91' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_k13171_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='0BCB8D88F2432CAF10417460C9BC74170DA3A11075C14906C655B88D4A542458' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR015_125_k13171_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR015.ASC'; Base='C2CF7A3A74DB23D5F322A16C9716FBF6F18C6A22CA108E3CC29406804D9F6D20' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_k13171_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='9A931F000F006F299BE54B3E73A36B655F82FF6B84E5C831B7D85F09A7F11777' }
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
