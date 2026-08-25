param(
  [Parameter(Mandatory = $true)][string]$InputHtml,
  [Parameter(Mandatory = $true)][string]$OutputPdf,
  [Parameter(Mandatory = $true)][string]$MetadataJson
)

$ErrorActionPreference = "Stop"
$htmlPath = (Resolve-Path -LiteralPath $InputHtml).Path
$pdfPath = [IO.Path]::GetFullPath($OutputPdf)
$metadataPath = [IO.Path]::GetFullPath($MetadataJson)
[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($pdfPath)) | Out-Null
[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($metadataPath)) | Out-Null

$edgeCandidates = @(
  (Get-Command msedge.exe -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -First 1),
  "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
  "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { $_ -and (Test-Path -LiteralPath $_) }
if (-not $edgeCandidates) { throw "Microsoft Edge was not found." }
$edgePath = @($edgeCandidates)[0]
$profilePath = Join-Path $env:TEMP ("web-docx-layout-edge-" + [guid]::NewGuid().ToString("N"))
[IO.Directory]::CreateDirectory($profilePath) | Out-Null

try {
  $arguments = @(
    "--headless=new",
    "--disable-gpu",
    "--no-pdf-header-footer",
    "--print-to-pdf=$pdfPath",
    "--user-data-dir=$profilePath",
    ([uri]$htmlPath).AbsoluteUri
  )
  $process = Start-Process -FilePath $edgePath -ArgumentList $arguments -Wait -PassThru -WindowStyle Hidden
  if ($process.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $pdfPath)) {
    throw "Microsoft Edge failed to print the Web output (exit $($process.ExitCode))."
  }
  $version = (Get-Item -LiteralPath $edgePath).VersionInfo.ProductVersion
  $metadata = [ordered]@{
    renderer = "Microsoft Edge headless print"
    version = $version
    output = [IO.Path]::GetFileName($pdfPath)
  }
  $metadata | ConvertTo-Json | Set-Content -LiteralPath $metadataPath -Encoding utf8
  $metadata | ConvertTo-Json
}
finally {
  $resolvedProfile = [IO.Path]::GetFullPath($profilePath)
  $resolvedTemp = [IO.Path]::GetFullPath($env:TEMP).TrimEnd('\') + '\'
  if ($resolvedProfile.StartsWith($resolvedTemp, [StringComparison]::OrdinalIgnoreCase) -and (Test-Path -LiteralPath $resolvedProfile)) {
    Remove-Item -LiteralPath $resolvedProfile -Recurse -Force -ErrorAction SilentlyContinue
  }
}
