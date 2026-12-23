# copy_illy230.ps1 -- generated 2026-12-23 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_illy230.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_illy230_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL018_130_illy230_draft.PRN'; Dst='C:\My stuff\mapper\pols\130\POL018.PRN'; Base='1A8C30FE3BB231F9F30124EC571AF5B98D07FE52AB5D2F7A942FA84A65858F31' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_illy230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='A0C3158034CF79A2423E27F3D7BF526B98C1D67DA3350119D52B751834127230' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL015_125_illy230_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL015.PRN'; Base='E3E09CDAE6861A44FDFA084020136BA0890618D40445F33A7D1CDDCE54594E26' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR015_125_illy230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR015.ASC'; Base='5B9E225F756F8BE54A4BDD512C68D1F3FE0A690907E262FAE88776D0665E76D3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_illy230_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='02D7F42FF755007C607E46DDAEBFADC12562C028C074CCEC8427FC20C01485D6' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_illy230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='7F24DF72A647F1C9B04325B59AEEA3C254C03A58D7A1E39D2ACB9BE6204EE51A' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\epirus0230_1.txt'; Dst='C:\My stuff\mapper\digin files\epirus0230_1.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0230_1a.txt'; Dst='C:\My stuff\mapper\digin files\illyria0230_1a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0230_1b.txt'; Dst='C:\My stuff\mapper\digin files\illyria0230_1b.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0230_2a.txt'; Dst='C:\My stuff\mapper\digin files\illyria0230_2a.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0230_2b.txt'; Dst='C:\My stuff\mapper\digin files\illyria0230_2b.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0230_2c.txt'; Dst='C:\My stuff\mapper\digin files\illyria0230_2c.txt'; Base='NEW' }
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
