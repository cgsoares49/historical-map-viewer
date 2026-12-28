# copy_paxos229b.ps1 -- generated 2026-12-28 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_paxos229b.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_paxos229b_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\achaea0229_1.txt'; Dst='C:\My stuff\mapper\digin files\achaea0229_1.txt'; Base='098426793E0FF06A5F464A89C248B59C42FD455526447F1A570FD4C1CFC2A5C7' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\acarnania0229_1.txt'; Dst='C:\My stuff\mapper\digin files\acarnania0229_1.txt'; Base='D2E8E6B2C39E807EE598E32BC108CE09AA917AA924520040588B83BAEF0F6B2A' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_3b.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_3b.txt'; Base='FBECB2DE21C603CDE8F975BADF4570E675F48571392D723EF30BF06D147C2AA6' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_paxos229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='B2DD7BC8DCD08C60094ACDCDA316EE60627435B2A3E498CC86FC25F3036305D3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\illyria0229_3a.txt'; Dst='C:\My stuff\mapper\digin files\illyria0229_3a.txt'; Base='7C1EDC455139B9D54BCFF316D6D3D24DBA89EC7F031E6C8E59F651A78B156EAD' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL015_125_paxos229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL015.PRN'; Base='4B4C8611431272EE71FD0DDE51F53648E93797EAA4179D7F798DC3B052BFB1B7' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_paxos229b_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='C3A717A851C32F56DE9CD69FA8DB67EB25639205EC84E04C466DA5564E1DE72C' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\CIT020_paxos229b_draft.TXT'; Dst='C:\My stuff\mapper\cities\125\CIT020.TXT'; Base='DB05EE4E8C305531B9661524DA88AF2230905242CF7F420456FE49F2F6CFB82D' }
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
