$outputFile = "Approval waiting.csv"
$months = @(
    @{ Name="JANUARY"; File="Customer_Complaints___Payment_Status_2026freshJanuary.csv" },
    @{ Name="FEBRUARY"; File="Customer Complaints & Payment Status 2026 feb.csv" },
    @{ Name="MARCH"; File="Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv" },
    @{ Name="APRIL"; File="Customer Complaints & Payment Status 2026 ainy_updatedApril.csv" }
)

$allData = @()
$tempFile = "temp.csv"

foreach ($m in $months) {
    if (Test-Path $m.File) {
        $lines = Get-Content -Path $m.File -Encoding UTF8
        $headerIndex = -1
        for ($i = 0; $i -lt $lines.Count; $i++) {
            if ($lines[$i] -match "(?i)COMPLETION CERTIFICATION") {
                $headerIndex = $i
                break
            }
        }
        
        if ($headerIndex -ge 0) {
            $lines[$headerIndex..($lines.Count - 1)] | Set-Content $tempFile -Encoding UTF8
            $data = Import-Csv $tempFile
            
            if ($data.Count -gt 0) {
                $cols = $data[0].psobject.properties.name
                
                $monthRow = New-Object PSObject
                foreach ($c in $cols) {
                    $monthRow | Add-Member -MemberType NoteProperty -Name $c -Value ""
                }
                $monthRow.($cols[0]) = $m.Name
                
                $headerRow = New-Object PSObject
                foreach ($c in $cols) {
                    $headerRow | Add-Member -MemberType NoteProperty -Name $c -Value $c
                }
                
                $filtered = @()
                $filtered += $monthRow
                $filtered += $headerRow
                
                foreach ($row in $data) {
                    $compCert = ""
                    $poNum = ""
                    $appStatus = ""
                    
                    foreach ($c in $cols) {
                        if ($c -match "(?i)COMPLETION CERTIFICATION") { $compCert = $row.$c }
                        if ($c -match "(?i)P\.O NUMBER") { $poNum = $row.$c }
                        if ($c -match "(?i)APPROVAL STATUS") { $appStatus = $row.$c }
                    }
                    
                    if ($compCert -match '(?i)received') {
                        if ([string]::IsNullOrWhiteSpace($poNum) -or $poNum -match '(?i)n/a|pending|\?\?' -or $appStatus -match '(?i)pending') {
                            $filtered += $row
                        }
                    }
                }
                if ($filtered.Count -gt 2) {
                    $allData += $filtered
                }
            }
        }
    }
}

if (Test-Path $tempFile) { Remove-Item $tempFile }

$allData | Export-Csv $outputFile -NoTypeInformation -Encoding UTF8
