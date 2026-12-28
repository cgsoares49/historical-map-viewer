$ErrorActionPreference='Stop'
& "C:\My stuff\ClaudeTest\mapper\tools\content_tools\sheet_write.ps1" -Plan "C:\My stuff\ClaudeTest\mapper\exports\sheets_rome229g.json" | Select-Object -Last 2
$x=[Runtime.InteropServices.Marshal]::GetActiveObject('Excel.Application'); $b=$x.Workbooks.Item('ancient secondaries.xlsx')
$a=$b.Worksheets.Item('admins'); $s=$b.Worksheets.Item('islands')
if([string]$a.Range('B2942').Value2 -ne 'Greek City State - Corcyra' -or [string]$s.Range('A480').Value2 -ne 'Greek City State - Issa'){ throw 'admins/islands rows not as expected' }
$new=@(@('Greek City State - Pharos',4),@('Greek City State - Corcyra Nigra',5))
[void]$a.Rows('2943:2944').Insert(); [void]$s.Rows('481:482').Insert()
for($i=0;$i -lt 2;$i++){
  $r=2943+$i; $a.Range("A$r").Value2='Greeks'; $a.Range("B$r").Value2="$($new[$i][0]) (see islands)"; $a.Range("C$r").Value2=$new[$i][1]; $a.Range("E$r").Value2=-229.1; $a.Range("A$($r):E$r").Interior.Color=65535
  $q=481+$i; $s.Range("A$q").Value2=$new[$i][0]; $s.Range("B$q").Value2=$new[$i][1]; $s.Range("C$q").Value2=-229.1; $s.Range("A$($q):C$q").Interior.Color=65535
}
2942..2944 | ForEach-Object { $r=$_; "admins $r : " + ((1..5 | ForEach-Object { "$($a.Cells.Item($r,$_).Value2)" }) -join ' | ') }
480..482 | ForEach-Object { $r=$_; "islands $r : " + ((1..3 | ForEach-Object { "$($s.Cells.Item($r,$_).Value2)" }) -join ' | ') }
