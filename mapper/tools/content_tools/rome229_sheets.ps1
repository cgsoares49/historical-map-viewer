$ErrorActionPreference='Stop'
$x=[Runtime.InteropServices.Marshal]::GetActiveObject('Excel.Application'); $E='C:\My stuff\ClaudeTest\mapper\exports'
$d=$x.Workbooks.Item('animation actions.xlsx').Worksheets.Item('data'); $a=$x.Workbooks.Item('ancient secondaries.xlsx').Worksheets.Item('admins')
if([string]$d.Range('K13210').Value2 -notlike '(-229) Consuls:*' -or "$($d.Range('K13211').Value2)" -ne ''){ throw 'K cells not as expected' }
$ph=[string]$a.Range('B2942').Value2; if($ph.Trim() -ne 'Greek City State -'){ throw "admins 2942 is '$ph'" }
(Get-Content -LiteralPath "$E\sheets_rome229.json" -Raw).Replace('@PH',$ph) | Set-Content -LiteralPath "$E\sheets_rome229.json" -Encoding utf8
& "C:\My stuff\ClaudeTest\mapper\tools\content_tools\sheet_write.ps1" -Plan "$E\sheets_rome229.json"
if($LASTEXITCODE -eq 1){ throw 'plan not written' }
Set-Content -LiteralPath "$E\kcell_rome229_old.txt" -Value ([string]$d.Range('K13210').Value2) -Encoding utf8
[void]$d.Range('K13212:K13213').Insert(-4121)
$t=@(
 '(-229) Consuls: L. Postumius Albinus II, Cn. Fulvius Centumalus. The Roman senate sends an expedition: the consul Fulvius with 200 ships reaches Corcyra, which Demetrius of Pharos betrays to the Romans (CAH VII.26 p 834).',
 '(-229) The other consul Postumius lands an army at Apollonia, which surrenders (CAH VII.26 p 834).',
 '(-229) The consuls relieve Epidamnus, whose people and the neighboring Parthini and Atintanes submit (CAH VII.26 p 834).',
 '(-229) The Romans go on to Issa, where Teuta raises the siege and flees to Rhizon; the Issaeans surrender and the Romans take Pharos and several coastal towns, with a check at Nutria; in autumn one consul returns to Italy with most of the forces (CAH: probably Postumius) and the other winters in Illyria with 40 ships (CAH VII.26 pp 834-5).')
for($i=0;$i -lt 4;$i++){
  $c=$d.Range("K$(13210+$i)"); $c.Value2=$t[$i]; $c.Font.Bold=$false; $c.Font.Color=0; $c.Characters(1,6).Font.Bold=$true
  foreach($m in [regex]::Matches($t[$i],'\(CAH VII[^)]*\)')){ $c.Characters($m.Index+1,$m.Length).Font.Color=5287936 }
  $c.Interior.Color=65535
}
13209..13215 | ForEach-Object { $s=[string]$d.Range("K$_").Value2; "K$_ : " + $s.Substring(0,[Math]::Min(70,$s.Length)) }
