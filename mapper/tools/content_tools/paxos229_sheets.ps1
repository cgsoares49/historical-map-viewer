# inserts the two new rows, fills the admins placeholder text, writes the plan, splits the K cell.  Run once.
$ErrorActionPreference='Stop'
$x=[Runtime.InteropServices.Marshal]::GetActiveObject('Excel.Application')
$E='C:\My stuff\ClaudeTest\mapper\exports'
$adm=$x.Workbooks.Item('ancient secondaries.xlsx').Worksheets.Item('admins')
$cards=$x.Workbooks.Item('cities.xlsx').Worksheets.Item('cards')
$data=$x.Workbooks.Item('animation actions.xlsx').Worksheets.Item('data')
if([string]$adm.Range('B2').Value2 -eq 'Acarnania - Naval expedition'){ throw 'already run' }
if([string]$cards.Range('A550').Value2 -ne '125/025'){ throw 'cards row 550 not as expected' }
if([string]$data.Range('K13200').Value2 -notlike '(-229) Teuta, still besieging*' -or "$($data.Range('K13201').Value2)$($data.Range('K13202').Value2)$($data.Range('K13203').Value2)" -ne ''){ throw 'K cells not as expected' }
$ph=[string]$adm.Range('B41').Value2
if($ph.Trim() -ne 'Achaean League -'){ throw "admins row 41 is '$ph'" }
$plan=Get-Content -LiteralPath "$E\sheets_paxos229.json" -Raw | ConvertFrom-Json | ForEach-Object {$_}
foreach($p in $plan){ if($p.old -eq 'Achaea - placeholder'){ $p.old=$ph } }
[void]$adm.Rows.Item(2).Insert()     # Acarnania sorts before Achaea; everything below moves down one
[void]$cards.Rows.Item(550).Insert()
ConvertTo-Json @($plan) | Set-Content -LiteralPath "$E\sheets_paxos229.json" -Encoding utf8
& "C:\My stuff\ClaudeTest\mapper\tools\content_tools\sheet_write.ps1" -Plan "$E\sheets_paxos229.json"
# K cell -> five pieces (column K only)
$old=[string]$data.Range('K13200').Value2
Set-Content -LiteralPath "$E\kcell_paxos229_old.txt" -Value $old -Encoding utf8
[void]$data.Range('K13204').Insert(-4121)
$t=@(
 '(-229) (spr) Teuta, still besieging Issa, sends a larger flotilla south; it fails in a treacherous attempt on Epidamnus (CAH VII.26 p 833).',
 '(-229) The Illyrians besiege Corcyra, which appeals to the Achaeans and Aetolians (CAH VII.26 p 833).',
 '(-229) Battle off Paxos: ten Achaean ships carrying Achaeans and Aetolians are defeated by the Illyrians, reinforced by seven Acarnanian decked ships; four Achaean ships are taken and one sunk, with Margos of Keryneia (CAH VII.26 p 833) (Wiki "Battle of Paxos" 12/28/26).',
 '(-229) Corcyra capitulates and takes an Illyrian garrison under Demetrius of Pharos (CAH VII.26 p 834).',
 '(-229) (summer) The Illyrians then besiege Epidamnus (CAH VII.26 p 834) (NCAH VII_1.12 p 453).')
for($i=0;$i -lt 5;$i++){
  $c=$data.Range("K$(13200+$i)"); $c.Value2=$t[$i]
  $c.Font.Bold=$false; $c.Font.Color=0; $c.Characters(1,6).Font.Bold=$true
  foreach($m in [regex]::Matches($t[$i],'\((CAH|NCAH|Wiki)[^)]*\)')){ $c.Characters($m.Index+1,$m.Length).Font.Color=5287936 }
  $c.Interior.Color=65535
}
13199..13205 | ForEach-Object { "K$_ : " + [string]$data.Range("K$_").Value2 }
