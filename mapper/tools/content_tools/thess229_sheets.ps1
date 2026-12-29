# -229 split of the omnibus K13226 cell into dated items (run once; new/changed K cells highlighted yellow)
$ErrorActionPreference='Stop'
$E='C:\My stuff\ClaudeTest\mapper\exports'
$x=[Runtime.InteropServices.Marshal]::GetActiveObject('Excel.Application')
$d=$x.Workbooks.Item('animation actions.xlsx').Worksheets.Item('data')
$old=[string]$d.Range('K13226').Value2
$dem=[string]$d.Range('K13225').Value2
$ath=[string]$d.Range('K13235').Value2
if($old -notlike '(-229) Thessaly revolts*' -or $dem -notlike '*Demetrius II*' -or $ath -notlike '(-228) Athenians are free*'){ throw 'K cells not as expected' }
Set-Content -LiteralPath "$E\kcell_thess229_old.txt" -Value $dem,$old,$ath -Encoding utf8

$t=@(
 '(-229) Dardanians, after their severe defeat of Demetrius II, occupy Paeonia and invade Macedonia (spr) (CAH VII.23 p 748) (NCAH VII.1 p 453).',
 '(-229) Thessaly revolts from Macedonia, probably stirred up by the Aetolians, who overrun it with Perrhaebia and Achaea Phthiotis, including Phthiotic Thebes (CAH VII.23 p 748) (NCAH VII.1 p 453).',
 '(-229) Antigonus III Doson drives back the Dardanians and recovers the Axius valley as far N as the Demir Kapu pass, leaving N Paeonia in Dardanian hands (CAH VII.23 p 751) (NCAH VII.1 p 454).',
 '(-229) Boeotia asserts its independence of Macedonia and aligns with Achaea and Aetolia; Phocis, free of Aetolia, makes alliance with the Achaean League (NCAH VII.1 p 455).',
 '(-229) Sparta acquires Tegea, Mantinea, Orchomenus and Caphyae with Aetolian consent; Cleomenes III occupies the Athenaeum (a fortress in Belbinatis controlling the route into the Eurotas valley); Aratus (9th generalship, May) retaliates with an unsuccessful night attack on Tegea and Orchomenus (CAH VII.23 p 753) (NCAH VII.1 p 456).',
 '(-229) Athens declares independence of Macedonia and calls on Aratus, who helps negotiate the purchase of the Macedonian garrisons of Piraeus, Munychia, Salamis and Sunium; free by summer 228, it stays neutral and enjoys the favor of Ptolemy III (CAH VII.23 pp 748-9) (NCAH VII.1 pp 454-5).')
$rec='(-228) Antigonus III wins a considerable victory over the Aetolians and recovers most of Thessaly, but to secure their neutrality leaves them Achaea Phthiotis and part of Thessaliotis and Hestiaeotis (CAH VII.23 pp 751-2) (NCAH VII.1 pp 453-4).'

function Set-KCell($addr,$text){
  $c=$d.Range($addr); $c.Value2=[string]$text; $c.Font.Bold=$false; $c.Font.Color=0; $c.Characters(1,6).Font.Bold=$true
  foreach($m in [regex]::Matches($text,'\((N?CAH) VII[^)]*\)')){ $c.Characters($m.Index+1,$m.Length).Font.Color=5287936 }
  $c.Interior.Color=65535
}

# Athens sentence moves out of the -228 cell (do it before any rows shift)
$newAth=$ath.Replace('Athenians are free by summer, but stay neutral and enjoy the favor of Ptolomy III. ','')
if($newAth -eq $ath){ throw 'Athens sentence not found' }
$d.Range('K13235').Value2=$newAth; $d.Range('K13235').Characters(1,6).Font.Bold=$true; $d.Range('K13235').Interior.Color=65535
$c=$d.Range('K13225'); $p=$dem.IndexOf('Dosun'); if($p -ge 0){ $c.Characters($p+1,5).Text='Doson'; $c.Interior.Color=65535 }

[void]$d.Range('K13227:K13231').Insert(-4121)
for($i=0;$i -lt 6;$i++){ Set-KCell "K$(13226+$i)" $t[$i] }
# recovery of Thessaly is -228: first cell after the blank that separates the years
if([string]$d.Range('K13236').Value2 -ne '' -or [string]$d.Range('K13237').Value2 -notlike '(-228 to*'){ throw 'year break not where expected' }
[void]$d.Range('K13237').Insert(-4121)
Set-KCell 'K13237' $rec

foreach($r in 13225..13245){ $v=[string]$d.Range("K$r").Value2; "$r $(if($d.Range("K$r").Interior.Color -eq 65535){'*'}else{' '}) $($v.Substring(0,[Math]::Min(80,$v.Length)))" }
