# copy_surastra230.ps1 -- generated 2026-12-25 by tools\content_tools\event_package.py
# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_surastra230.ps1 -DryRun   (look), then without -DryRun.
param([switch]$DryRun, [switch]$Force)
$ErrorActionPreference = 'Stop'
$bk = 'C:\My stuff\ClaudeTest\mapper\exports\backup_surastra230_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$items = @(
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL065_110_surastra230_draft.PRN'; Dst='C:\My stuff\mapper\pols\110\POL065.PRN'; Base='DD5313EB40FD3182C2D94ABB93A2AF19BF4B0F3211C5FDC36BB469017D46CDB5' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\POL070_110_surastra230_draft.PRN'; Dst='C:\My stuff\mapper\pols\110\POL070.PRN'; Base='1CA5A6F8FEF90C84623125FB93BAC6AD3FE930FA72CF031028F8022A2C3EF2EB' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR065_110_surastra230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\110\PAR065.ASC'; Base='18A010D257FD954ABEB85608859C98527EFC929B6191BE648529577563F07DED' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\PAR070_110_surastra230_draft.ASC'; Dst='C:\My stuff\mapper\polareas\110\PAR070.ASC'; Base='C0E053CDD3480B8F7D9EDD8591B462D820E6ACB11BF10F7B184AEDF3661E028F' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW065_110_surastra230_draft.ASC'; Dst='C:\My stuff\mapper\niw\110\NIW065.ASC'; Base='CF7BA7412EFF52298A28F3D763FF8BB80356C25196942B724CAABE1EA66CB265' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\NIW070_110_surastra230_draft.ASC'; Dst='C:\My stuff\mapper\niw\110\NIW070.ASC'; Base='CD377887B1DCCE18178288453C31970959E73C61959D65A9F06FBF366FFDA1AB' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\maurya_kaccha 65.txt'; Dst='C:\My stuff\mapper\digin files\maurya_kaccha 65.txt'; Base='NEW' }
  @{ Src='C:\My stuff\ClaudeTest\mapper\exports\maurya_kaccha 70.txt'; Dst='C:\My stuff\mapper\digin files\maurya_kaccha 70.txt'; Base='NEW' }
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
