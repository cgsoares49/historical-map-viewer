$ErrorActionPreference='Stop'
& "C:\My stuff\ClaudeTest\mapper\tools\content_tools\sheet_write.ps1" -Plan "C:\My stuff\ClaudeTest\mapper\exports\sheets_rome229e.json" | Select-Object -Last 3
$x=[Runtime.InteropServices.Marshal]::GetActiveObject('Excel.Application'); $d=$x.Workbooks.Item('animation actions.xlsx').Worksheets.Item('data')
$hit=@(13205..13225 | Where-Object { ([string]$d.Range("K$_").Value2) -cmatch 'at Nutria' })
if($hit.Count -ne 1){ throw "Nutria found in $($hit.Count) cells" }
$c=$d.Range("K$($hit[0])"); $t=([string]$c.Value2).Replace('at Nutria','at Noutria'); $c.Value2=$t; $c.Font.Bold=$false; $c.Font.Color=0; $c.Characters(1,6).Font.Bold=$true
foreach($m in [regex]::Matches($t,'\(CAH VII[^)]*\)')){ $c.Characters($m.Index+1,$m.Length).Font.Color=5287936 }
$c.Interior.Color=65535; "K$($hit[0]) : $t"
