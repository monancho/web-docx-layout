$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$artifacts = Join-Path $root "evidence\artifacts"
$webPages = Join-Path $root "evidence\web-pages"
$wordPages = Join-Path $root "evidence\word-pages"
$flowWebPages = Join-Path $root "evidence\page-flow-web-pages"
$flowWordPages = Join-Path $root "evidence\page-flow-word-pages"

function Assert-ExternalSuccess([string]$Step) {
  if ($LASTEXITCODE -ne 0) { throw "$Step failed with exit code $LASTEXITCODE" }
}

Push-Location $root
try {
  npm run typecheck
  Assert-ExternalSuccess "typecheck"
  npm test
  Assert-ExternalSuccess "tests"
  npm run test:python
  Assert-ExternalSuccess "Python tests"
  npm run generate
  Assert-ExternalSuccess "generation"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-web.ps1 `
    -InputHtml "$artifacts\reference.html" `
    -OutputPdf "$artifacts\web.pdf" `
    -MetadataJson "$artifacts\web-renderer.json"
  Assert-ExternalSuccess "Web rendering"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-word.ps1 `
    -InputDocx "$artifacts\reference.docx" `
    -OutputPdf "$artifacts\word.pdf" `
    -MetadataJson "$artifacts\word-renderer.json"
  Assert-ExternalSuccess "Microsoft Word rendering"
  python tools/render-pdf-pages.py "$artifacts\web.pdf" $webPages
  Assert-ExternalSuccess "Web PDF page rendering"
  python tools/render-pdf-pages.py "$artifacts\word.pdf" $wordPages
  Assert-ExternalSuccess "Word PDF page rendering"
  python tools/compare-layout.py `
    --config config/anchors.json `
    --docx "$artifacts\reference.docx" `
    --web-pdf "$artifacts\web.pdf" `
    --word-pdf "$artifacts\word.pdf" `
    --word-metadata "$artifacts\word-renderer.json" `
    --web-metadata "$artifacts\web-renderer.json" `
    --output evidence/comparison.json
  Assert-ExternalSuccess "layout comparison"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-web.ps1 `
    -InputHtml "$artifacts\page-flow.html" `
    -OutputPdf "$artifacts\page-flow-web.pdf" `
    -MetadataJson "$artifacts\page-flow-web-renderer.json"
  Assert-ExternalSuccess "Page-flow Web rendering"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-word.ps1 `
    -InputDocx "$artifacts\page-flow.docx" `
    -OutputPdf "$artifacts\page-flow-word.pdf" `
    -MetadataJson "$artifacts\page-flow-word-renderer.json"
  Assert-ExternalSuccess "Page-flow Microsoft Word rendering"
  python tools/render-pdf-pages.py "$artifacts\page-flow-web.pdf" $flowWebPages
  Assert-ExternalSuccess "Page-flow Web PDF page rendering"
  python tools/render-pdf-pages.py "$artifacts\page-flow-word.pdf" $flowWordPages
  Assert-ExternalSuccess "Page-flow Word PDF page rendering"
  python tools/compare-layout.py `
    --config config/page-flow-anchors.json `
    --docx "$artifacts\page-flow.docx" `
    --web-pdf "$artifacts\page-flow-web.pdf" `
    --word-pdf "$artifacts\page-flow-word.pdf" `
    --word-metadata "$artifacts\page-flow-word-renderer.json" `
    --web-metadata "$artifacts\page-flow-web-renderer.json" `
    --output evidence/page-flow-comparison.json
  Assert-ExternalSuccess "page-flow comparison"
}
finally {
  Pop-Location
}
