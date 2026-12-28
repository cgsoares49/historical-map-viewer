$ErrorActionPreference='Stop'
$x=[Runtime.InteropServices.Marshal]::GetActiveObject('Excel.Application'); $b=$x.Workbooks.Item('ancient secondaries.xlsx')
$a=$b.Worksheets.Item('admins'); $s=$b.Worksheets.Item('islands')
if([string]$a.Range('B42').Value2 -ne 'Achaean League - Naval expedition' -or ([string]$a.Range('B43').Value2).Trim() -ne 'Achaean League -'){ throw 'admins rows not as expected' }
if([string]$s.Range('A1').Value2 -notlike 'Achaean League - *'){ throw "islands A1 is $($s.Range('A1').Value2)" }
& "C:\My stuff\ClaudeTest\mapper\tools\content_tools\sheet_write.ps1" -Plan "C:\My stuff\ClaudeTest\mapper\exports\sheets_achaea229.json" | Select-Object -Last 3
[void]$a.Rows('43:45').Insert()
$new=@(@('Achaean League - Argos',24,-229.5),@('Achaean League - Phlius',25,-229.5),@('Achaean League - Aegina (see islands)',26,-228.7))
for($i=0;$i -lt 3;$i++){ $r=43+$i; $a.Range("A$r").Value2='Achaea'; $a.Range("B$r").Value2=[string]$new[$i][0]; $a.Range("C$r").Value2=[double]$new[$i][1]; $a.Range("E$r").Value2=[double]$new[$i][2]; $a.Range("A$($r):E$r").Interior.Color=65535 }
[void]$s.Rows('1:1').Insert()
$s.Range('A1').Value2='Achaean League - Aegina'; $s.Range('B1').Value2=[double]26; $s.Range('C1').Value2=[double]-228.7; $s.Range('A1:C1').Interior.Color=65535
foreach($r in 42..46){ "admins $r : " + ((1..5 | ForEach-Object { "$($a.Cells.Item($r,$_).Value2)" }) -join ' | ') }
foreach($r in 1..2){ "islands $r : " + ((1..3 | ForEach-Object { "$($s.Cells.Item($r,$_).Value2)" }) -join ' | ') }
