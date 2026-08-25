param(
  [Parameter(Mandatory = $true)][string]$InputDocx,
  [Parameter(Mandatory = $true)][string]$OutputPdf,
  [Parameter(Mandatory = $true)][string]$MetadataJson
)

$ErrorActionPreference = "Stop"
$docxPath = (Resolve-Path -LiteralPath $InputDocx).Path
$pdfPath = [IO.Path]::GetFullPath($OutputPdf)
$metadataPath = [IO.Path]::GetFullPath($MetadataJson)
[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($pdfPath)) | Out-Null
[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($metadataPath)) | Out-Null

$word = $null
$document = $null
$ownedProcessId = 0
$doNotSaveChanges = 0
$existingProcessIds = @((Get-Process WINWORD -ErrorAction SilentlyContinue).Id)
try {
  $word = New-Object -ComObject Word.Application
  $word.Visible = $false
  $word.DisplayAlerts = 0
  $newProcessIds = @((Get-Process WINWORD -ErrorAction SilentlyContinue).Id | Where-Object { $_ -notin $existingProcessIds })
  if ($newProcessIds.Count -eq 1) { $ownedProcessId = [int]$newProcessIds[0] }

  $document = $word.Documents.Open($docxPath, $false, $true)
  $document.ExportAsFixedFormat($pdfPath, 17)
  $metadata = [ordered]@{
    renderer = "Microsoft Word"
    version = [string]$word.Version
    automationProcessIdentified = $ownedProcessId -gt 0
    pageCount = [int]$document.ComputeStatistics(2)
    pageWidthPt = [math]::Round($document.PageSetup.PageWidth, 2)
    pageHeightPt = [math]::Round($document.PageSetup.PageHeight, 2)
    marginTopPt = [math]::Round($document.PageSetup.TopMargin, 2)
    marginRightPt = [math]::Round($document.PageSetup.RightMargin, 2)
    marginBottomPt = [math]::Round($document.PageSetup.BottomMargin, 2)
    marginLeftPt = [math]::Round($document.PageSetup.LeftMargin, 2)
    output = [IO.Path]::GetFileName($pdfPath)
  }
  $metadata | ConvertTo-Json | Set-Content -LiteralPath $metadataPath -Encoding utf8
  $metadata | ConvertTo-Json
}
finally {
  if ($document -ne $null) {
    $document.Close([ref]$doNotSaveChanges)
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)
  }
  if ($word -ne $null) {
    $word.Quit([ref]$doNotSaveChanges)
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
  }
  $document = $null
  $word = $null
  [GC]::Collect()
  [GC]::WaitForPendingFinalizers()
  [GC]::Collect()
  [GC]::WaitForPendingFinalizers()

  if ($ownedProcessId -gt 0) {
    $ownedProcess = Get-Process -Id $ownedProcessId -ErrorAction SilentlyContinue
    if ($ownedProcess) {
      if (-not $ownedProcess.WaitForExit(5000)) {
        Stop-Process -Id $ownedProcessId -Force
      }
    }
  }

  $unexpectedProcessIds = @((Get-Process WINWORD -ErrorAction SilentlyContinue).Id | Where-Object { $_ -notin $existingProcessIds })
  if ($unexpectedProcessIds.Count -gt 0) {
    throw "Word automation left unexpected WINWORD process IDs: $($unexpectedProcessIds -join ', ')"
  }
}
