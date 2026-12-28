# copy_rome229b.ps1 -- generated 2026-12-28 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_rome229b.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_rome229b_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL015_125_rome229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL015.PRN'; Base='BCACFE43212F8DC609AEF286D24212FBF6B98EDE7D10EA97DF5DEAE02B7C28AA' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rome0229_1a.txt'; Dst='C:\My stuff\mapper\digin files\rome0229_1a.txt'; Base='7930685C3CA4B89788F096E237B058AE75708C3E7191290DA4DE5F65BB1CF4A2' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rome0229_1c.txt'; Dst='C:\My stuff\mapper\digin files\rome0229_1c.txt'; Base='349409C97F273275EFED8287EE7B409AAD8F74E2D37FB6A4A7090083C1C1C53C' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL020_125_rome229b_draft.PRN'; Dst='C:\My stuff\mapper\pols\125\POL020.PRN'; Base='22F98D19BCC6937B969D956E3016D3D38806FEFEE652C24EFB1A5E3CE6D524B3' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\rome0229_1b.txt'; Dst='C:\My stuff\mapper\digin files\rome0229_1b.txt'; Base='6255CC3DE36A5249EE3CE4FE564DD400676A05A9CEF53387F021A9127C89678F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR012_130_rome229b_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR012.ASC'; Base='9B58CE2323D8966E35D75DCD332551CD6732DE237CBCA71941E3E2A78D9B2477' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR015_125_rome229b_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR015.ASC'; Base='2B55290B8A4EF0217AE87B5EF2B7AF46EB01E068C0C65C2972E5FD610FBE3261' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR020_125_rome229b_draft.ASC'; Dst='C:\My stuff\mapper\polareas\125\PAR020.ASC'; Base='674D09454F0266AA47C6D5A203EF4C53639D7F025E628FC447F16E512E271DEC' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR018_130_rome229b_draft.ASC'; Dst='C:\My stuff\mapper\polareas\130\PAR018.ASC'; Base='83D2A47AF747F9925C87C76A6B76E9B5A358D353ACEA9CDD2522355D771C698A' }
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
