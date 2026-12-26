# copy_deccan230.ps1 -- generated 2026-12-26 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_deccan230.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_deccan230_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL070_105_deccan230_draft.PRN'; Dst='C:\My stuff\mapper\pols\105\POL070.PRN'; Base='6179DF7A1D18E5634316B4328F6F85C0336073D13BD4E87CF26BB91058CCDD39' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL075_105_deccan230_draft.PRN'; Dst='C:\My stuff\mapper\pols\105\POL075.PRN'; Base='65E091D664EE5A6FFEB257F31862B05D25BBC1137A331B38A1520D79C2C35AEA' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL080_105_deccan230_draft.PRN'; Dst='C:\My stuff\mapper\pols\105\POL080.PRN'; Base='16BC4BEB2D0EF09E71AAB8B2CB5B92F6E8EAD5E3A47C2AA04332CCAD42BF63C9' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR070_105_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\105\PAR070.ASC'; Base='7D8CBA641D809B9420E96A2CB044803239D238A6CBD12FBF68A91ACC7138C3E1' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR075_105_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\105\PAR075.ASC'; Base='404EE35CB75ED91FECDC4885082F1231DF42E661911F8009F8396C65D6F6ED56' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR080_105_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\105\PAR080.ASC'; Base='B835DC29E7B94396C298A64362710077A1601176FC252E82CFC701E50661685F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR070_100_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\100\PAR070.ASC'; Base='A36D6BE424542C1640661B26E7FFCFEBA8BAAC7AE772475B6AE0DBBE54DB546F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR075_100_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\100\PAR075.ASC'; Base='57A836330E5D6D68BEE84B663518C22E6A9D2963DEF96811FD6E32A04009E6C5' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR080_100_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\100\PAR080.ASC'; Base='684A3EAF8294AFBE877AA00A38948AF9640717442910570D01648084B5BD6BA3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW070_105_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\niw\105\NIW070.ASC'; Base='6DE08BB4B6FA86BC88CD6B888AA178AB0F24A1B3FA78DC12B19AB06278BB5141' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW075_105_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\niw\105\NIW075.ASC'; Base='9B080093DDB693CB572F90420A1CCCDE61A7FCCCC85F6C0F4F025BD657D590EC' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW080_105_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\niw\105\NIW080.ASC'; Base='528D861834A535F393823488FCF1FFD6105FD0D8FBFCEF5827ABFD9574DC7711' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW070_100_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\niw\100\NIW070.ASC'; Base='AD1C4A5D3CF0B42F2FFF142DD067E80D3AC8ADDD60497F90AABC3B2B68347D32' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW075_100_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\niw\100\NIW075.ASC'; Base='23208255CBC9E62B951871CE58C1AB75E03F1F8AC72F740B1C5A0010127831BF' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW080_100_deccan230_draft.ASC'; Dst='C:\My stuff\mapper\niw\100\NIW080.ASC'; Base='8E216C55447F0508A8CA59031F2D22BD5CE96D32DD32BDC73D0BB47BCDB56697' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\maurya_deccan 70.txt'; Dst='C:\My stuff\mapper\digin files\maurya_deccan 70.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\maurya_deccan 75.txt'; Dst='C:\My stuff\mapper\digin files\maurya_deccan 75.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\maurya_deccan 80.txt'; Dst='C:\My stuff\mapper\digin files\maurya_deccan 80.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rathikas230 70.txt'; Dst='C:\My stuff\mapper\digin files\rathikas230 70.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rathikas230 75.txt'; Dst='C:\My stuff\mapper\digin files\rathikas230 75.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\andhra230 75.txt'; Dst='C:\My stuff\mapper\digin files\andhra230 75.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\sala230 75.txt'; Dst='C:\My stuff\mapper\digin files\sala230 75.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\sala230 80.txt'; Dst='C:\My stuff\mapper\digin files\sala230 80.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\andhra_sala 75.txt'; Dst='C:\My stuff\mapper\digin files\andhra_sala 75.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\andhra_sala 80.txt'; Dst='C:\My stuff\mapper\digin files\andhra_sala 80.txt'; Base='NEW' }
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
