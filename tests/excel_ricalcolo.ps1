# Apre il piano in Excel, applica ogni scenario, ricalcola e salva le copie. Uso interno di test_motore.py --excel
param($src, $out)
$x = New-Object -ComObject Excel.Application; $x.DisplayAlerts = $false
try {
  $wb = $x.Workbooks.Open($src)
  foreach ($s in 1..3) {
    $wb.Worksheets.Item("Ipotesi").Range("C5").Value2 = $s
    $x.CalculateFull()
    $wb.SaveCopyAs("$out\excel_$s.xlsx")
  }
  $wb.Close($false)
} finally { $x.Quit() }
