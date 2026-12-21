r"""Event package: one manifest + one copy script per content event.

  package(event, files, manual, notes)
    files  = [(draft_path_in_exports, canonical_target_path, description)]
    manual = [(what, where, source_file_in_exports)]      # workbook pastes etc. (cannot be scripted)
Writes exports\<event>_manifest.txt and exports\copy_<event>.ps1.  Never writes canonical itself: the USER runs the .ps1.

copy_<event>.ps1 guards (per file):
  * source missing                         -> ERROR
  * target already == draft                -> ALREADY APPLIED (skipped)
  * target changed since the draft was made (sha256 != base recorded when the package was built) -> SKIPPED, ask Claude to rebuild (override: -Force)
  * new file expected but target exists    -> SKIPPED (override: -Force)
  * otherwise backs the old target up to exports\backup_<event>_<time>\ (NEVER inside the mapper tree: PARnnnold files get counted by build_geodata),
    copies, then verifies sha256(target) == sha256(draft).
  -DryRun  = report only, copies nothing.
"""
import os, hashlib, datetime
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest().upper()
def package(event, files, manual=(), notes=()):
    items = []
    for draft, target, desc in files:
        dp = draft if os.path.isabs(draft) else os.path.join(EXP, draft)
        assert os.path.exists(dp), dp
        base = sha(target) if os.path.exists(target) else "NEW"
        items.append((dp, target, base, desc))
    ps = ["# copy_%s.ps1 -- generated %s by tools\\content_tools\\event_package.py" % (event, datetime.date.today()),
          "# Copies this event's draft files into the canonical data.  Run:  powershell -File copy_%s.ps1 -DryRun   (look), then without -DryRun." % event,
          "param([switch]$DryRun, [switch]$Force)", "$ErrorActionPreference = 'Stop'",
          "$bk = 'C:\\My stuff\\ClaudeTest\\mapper\\exports\\backup_%s_' + (Get-Date -Format 'yyyyMMdd_HHmmss')" % event,
          "$items = @(" ]
    for dp, target, base, desc in items:
        ps.append("  @{ Src='%s'; Dst='%s'; Base='%s' }" % (dp.replace("'", "''"), target.replace("'", "''"), base))
    ps += [")", "$ok = 0; $skip = 0; $bad = 0",
           "foreach ($i in $items) {",
           "  $name = Split-Path $i.Dst -Leaf",
           "  if (-not (Test-Path -LiteralPath $i.Src)) { Write-Host \"ERROR   $name : draft missing: $($i.Src)\" -ForegroundColor Red; $bad++; continue }",
           "  $srcH = (Get-FileHash -LiteralPath $i.Src -Algorithm SHA256).Hash",
           "  $exists = Test-Path -LiteralPath $i.Dst",
           "  if ($exists) {",
           "    $dstH = (Get-FileHash -LiteralPath $i.Dst -Algorithm SHA256).Hash",
           "    if ($dstH -eq $srcH) { Write-Host \"ALREADY APPLIED  $($i.Dst)\" -ForegroundColor DarkGray; $skip++; continue }",
           "    if ($i.Base -eq 'NEW' -and -not $Force) { Write-Host \"SKIPPED  $name : expected a NEW file but the target exists and differs (-Force to overwrite): $($i.Dst)\" -ForegroundColor Yellow; $skip++; continue }",
           "    if ($i.Base -ne 'NEW' -and $dstH -ne $i.Base -and -not $Force) { Write-Host \"SKIPPED  $name : canonical changed since this draft was built (tell Claude to rebuild; -Force to overwrite): $($i.Dst)\" -ForegroundColor Yellow; $skip++; continue }",
           "  } elseif ($i.Base -ne 'NEW') { Write-Host \"ERROR   $name : target missing: $($i.Dst)\" -ForegroundColor Red; $bad++; continue }",
           "  if ($DryRun) { Write-Host \"WOULD COPY  $($i.Src)  ->  $($i.Dst)\" -ForegroundColor Cyan; $ok++; continue }",
           "  if ($exists) { New-Item -ItemType Directory -Force -Path $bk | Out-Null; $tag = ($i.Dst -replace '[:\\\\ ]','_'); Copy-Item -LiteralPath $i.Dst -Destination (Join-Path $bk $tag) -Force }",
           "  New-Item -ItemType Directory -Force -Path (Split-Path $i.Dst -Parent) | Out-Null",
           "  Copy-Item -LiteralPath $i.Src -Destination $i.Dst -Force",
           "  $chk = (Get-FileHash -LiteralPath $i.Dst -Algorithm SHA256).Hash",
           "  if ($chk -eq $srcH) { Write-Host \"COPIED  $($i.Dst)\" -ForegroundColor Green; $ok++ } else { Write-Host \"VERIFY FAILED  $($i.Dst)\" -ForegroundColor Red; $bad++ }",
           "}",
           "Write-Host ''; Write-Host \"done: $ok copied/would-copy, $skip skipped, $bad errors\"; if (-not $DryRun -and (Test-Path $bk)) { Write-Host \"old versions saved in $bk\" }"]
    open(os.path.join(EXP, "copy_%s.ps1" % event), "w", newline="", encoding="utf-8").write("\r\n".join(ps) + "\r\n")
    mf = ["EVENT PACKAGE: %s   (built %s)" % (event, datetime.date.today()), "", "1) RUN (copies the draft files into canonical, with backups + verification):",
          "     powershell -File \"%s\\copy_%s.ps1\" -DryRun      (look first)" % (EXP, event), "     powershell -File \"%s\\copy_%s.ps1\"" % (EXP, event), "", "FILES THE SCRIPT COPIES:"]
    for dp, target, base, desc in items: mf.append("  %-44s -> %s\n      %s%s" % (os.path.basename(dp), target, desc, "   [new file]" if base == "NEW" else ""))
    mf += ["", "2) PASTE BY HAND (workbooks cannot be scripted):"]
    for what, where, src in manual: mf.append("  %s\n      where: %s\n      from : exports\\%s" % (what, where, src))
    if notes: mf += ["", "NOTES:"] + ["  - " + n for n in notes]
    mf += ["", "3) Then tell Claude 'saved, check files' (I verify files byte-for-byte and the workbook rows)."]
    open(os.path.join(EXP, "%s_manifest.txt" % event), "w", newline="", encoding="utf-8").write("\r\n".join(mf) + "\r\n")
    return items
