# copy_attal228c.ps1 -- generated 2027-01-02 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_attal228c.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_attal228c_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL025_125_attal228c_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL025.PRN'; Base='283BDA2CBA4BB7E8A88FD548DF5F68B6BC01B5788F0D2AB3C1BCC1D5F51BBB8E' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL030_125_attal228c_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL030.PRN'; Base='730FA0BFEB8BD09B3014749A169C65AD22522D270D4E11C0F1E3A291FB7051BF' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL035_125_attal228c_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL035.PRN'; Base='4C32789F737D440E1FA7712F94ECEA9EDE78164BC27A38A7F2EA02CFE7593A65' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_2a.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_2a.txt'; Base='7F7703F4A42CD397EA1EBDF07EF52B998B80A599BA5832E686BB2B2AC469907F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_2b.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_2b.txt'; Base='7D461510E45A085B255B5ACD3B4F3603883B0B0A0BF6A335EDF99119078BFE8E' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_2c.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_2c.txt'; Base='58E120DA4E23AE4E3AD94CFDEBA791C38BFC59BC6B04056B006B714DFC499E62' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\hierax0228_3.txt'; Dst='C:\My stuff\mapper\digin files\hierax0228_3.txt'; Base='1B8E68AB6F7624C7B31B972D2A460D7ACA3E8CC8CA2E9EFC5B6E0117798C9584' }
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
