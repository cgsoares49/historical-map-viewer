# sheet_write.ps1 -- write bookkeeping cells into the OPEN workbooks, highlighted for review.
#   sheet_write.ps1 -Plan plan.json           check every cell first, then write + highlight; logs old values to plan.json.undo.json
#   sheet_write.ps1 -Plan plan.json -Clear    user approved: restore the original cell fill (values stay)
#   sheet_write.ps1 -Plan plan.json -Undo     put the old values and fill back
# plan.json = [ {book, sheet, a, row, cell, old, new, when} ]
#   a    = column A number of the target row;  row = sheet row, only for a row whose column A is still empty (then 'when' = {col,value} must match)
#   when = one or more {col,value} that also narrow the match (old column A numbers repeat across tiles)
#   cell = column letter;  old = expected current value ("" = empty);  new = value to write
param([Parameter(Mandatory)][string]$Plan, [switch]$Clear, [switch]$Undo)
$ErrorActionPreference = 'Stop'
$xl = [Runtime.InteropServices.Marshal]::GetActiveObject("Excel.Application")
$log = "$Plan.undo.json"
function Get-Sheet($e) { $xl.Workbooks.Item($e.book).Worksheets.Item($e.sheet) }
if ($Clear -or $Undo) {
  foreach ($d in (Get-Content -LiteralPath $log -Raw | ConvertFrom-Json)) {
    $c = (Get-Sheet $d).Range($d.address)
    if ($d.fillIndex -eq -4142) { $c.Interior.ColorIndex = -4142 } else { $c.Interior.Color = $d.fillColor }
    if ($Undo) { if ("$($d.old)" -eq '') { [void]$c.ClearContents() } else { $c.Value2 = $d.old } }
  }
  if ($Undo) { "old values restored" } else { "highlights cleared" }
  return
}
$items = Get-Content -LiteralPath $Plan -Raw | ConvertFrom-Json
$todo = @(); $problems = @()
foreach ($e in $items) {
  $ws = Get-Sheet $e
  if ($e.row) {
    $r = [int]$e.row
    if ("$($ws.Range("$($e.when.col)$r").Value2)" -ne "$($e.when.value)") { $problems += "row for A $($e.a): anchor text not found"; continue }
  } else {
    $last = $ws.UsedRange.Row + $ws.UsedRange.Rows.Count - 1
    $col = $ws.Range("A1:A$last").Value2
    $hit = @(for ($i = 2; $i -le $last; $i++) { if ("$($col[$i,1])" -eq "$($e.a)") { $i } })
    foreach ($w in $e.when) { if ($w) { $hit = @($hit | Where-Object { "$($ws.Range("$($w.col)$_").Value2)" -eq "$($w.value)" }) } }
    if ($hit.Count -ne 1) { $problems += "A $($e.a): found $($hit.Count) rows"; continue }
    $r = $hit[0]
  }
  $c = $ws.Range("$($e.cell)$r")
  $now = "$($c.Value2)"
  if ($now -eq "$($e.new)") { "already set: A $($e.a) col $($e.cell)"; continue }
  if ($now -ne "$($e.old)") { $problems += "A $($e.a) col $($e.cell): expected '$($e.old)', found '$now'"; continue }
  $todo += [pscustomobject]@{ book=$e.book; sheet=$e.sheet; a=$e.a; cell=$e.cell; address="$($e.cell)$r"; old=$c.Value2; new=$e.new; fillIndex=$c.Interior.ColorIndex; fillColor=$c.Interior.Color }
}
if ($problems) { "NOTHING WRITTEN:"; $problems; exit 1 }
if (-not $todo) { "nothing to write"; return }
$prior = @(); if (Test-Path -LiteralPath $log) { $prior = @((Get-Content -LiteralPath $log -Raw | ConvertFrom-Json) | ForEach-Object { $_ }) }
$seen = @($prior | ForEach-Object { "$($_.book)|$($_.sheet)|$($_.address)" })
$keep = @($todo | Where-Object { $seen -notcontains "$($_.book)|$($_.sheet)|$($_.address)" })   # first logged value wins
ConvertTo-Json @($prior + $keep) | Set-Content -LiteralPath $log -Encoding utf8
foreach ($d in $todo) {
  $c = (Get-Sheet $d).Range($d.address)
  if ($d.new -is [string]) { $c.Value2 = [string]$d.new } else { $c.Value2 = [double]$d.new }
  $c.Interior.Color = 65535
  "A $($d.a) col $($d.cell) = $($c.Value2)"
}
