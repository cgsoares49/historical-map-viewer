# copy_attal228.ps1 -- generated 2027-01-02 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_attal228.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_attal228_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL025_125_attal228_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL025.PRN'; Base='4DACBDC7EA870EE94C12878A5013E5001E91183B69C23E55DED66D949AB6EE0F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR025_125_attal228_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR025.ASC'; Base='1C9CC41C1E2B53E807D1446BAB1ABB6C903641E8FB380A1F247E922D2E5906AD' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL030_125_attal228_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL030.PRN'; Base='7F75FBAC0B2ABA57076B6BD9D9D5D9EB42812E21A05DFDD0B0A7311C83D306F1' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR030_125_attal228_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR030.ASC'; Base='6B791A239EF5FF2D5D0BCEB262ED6327F46C4AE98F51C0A8D4EC8553003977E6' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL035_125_attal228_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL035.PRN'; Base='52B24B210F0B8EDD92DF8961887952283FCF988DCC4FD3B216E6BC2E2F2EC447' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR035_125_attal228_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR035.ASC'; Base='B10393D6573318104CD237261291CD8AA80E7BB2571391B9EAD6F1DB4FB747E4' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\pergamon0228_1.txt'; Dst='C:\My stuff\mapper\digin files\pergamon0228_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_1a.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_1a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_2a.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_2a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_1b.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_1b.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_2b.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_2b.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_2c.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_2c.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_3.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_3.txt'; Base='NEW' }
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
