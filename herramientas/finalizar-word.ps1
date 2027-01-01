# Abre el DOCX en Microsoft Word, rellena el índice y exporta una copia en PDF para revisarla.
# Uso: powershell -ExecutionPolicy Bypass -File herramientas/finalizar-word.ps1 ENTRADA.docx SALIDA.docx REVISION.pdf
param([string]$Entrada, [string]$Salida, [string]$Pdf)
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($Entrada, $false, $true)
    # Dos pasadas: la primera puede alargar los índices y desplazar las páginas.
    1..2 | ForEach-Object {
        $doc.Repaginate()
        [void]$doc.Fields.Update()
        foreach ($indice in $doc.TablesOfContents) { $indice.Update(); $indice.Range.Font.Bold = 0 }
    }
    $doc.SaveAs([ref]$Salida, [ref]16)
    $doc.ExportAsFixedFormat($Pdf, 17)
    "Páginas en Word: $($doc.ComputeStatistics(2)); índices: $($doc.TablesOfContents.Count)"
    $doc.Close($false)
} finally {
    $word.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}
