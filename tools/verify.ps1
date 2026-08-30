$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$artifacts = Join-Path $root "evidence\artifacts"
$webPages = Join-Path $root "evidence\web-pages"
$wordPages = Join-Path $root "evidence\word-pages"
$flowWebPages = Join-Path $root "evidence\page-flow-web-pages"
$flowWordPages = Join-Path $root "evidence\page-flow-word-pages"
$imageWebPages = Join-Path $root "evidence\image-line-spacing-web-pages"
$imageExactPages = Join-Path $root "evidence\image-line-spacing-exact-pages"
$imageAutoPages = Join-Path $root "evidence\image-line-spacing-auto-pages"
$listWebPages = Join-Path $root "evidence\list-numbering-web-pages"
$listWordPages = Join-Path $root "evidence\list-numbering-word-pages"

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
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-web.ps1 `
    -InputHtml "$artifacts\image-line-spacing.html" `
    -OutputPdf "$artifacts\image-line-spacing-web.pdf" `
    -MetadataJson "$artifacts\image-line-spacing-web-renderer.json"
  Assert-ExternalSuccess "Image line-spacing Web rendering"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-word.ps1 `
    -InputDocx "$artifacts\image-line-spacing-inherited-exact.docx" `
    -OutputPdf "$artifacts\image-line-spacing-inherited-exact.pdf" `
    -MetadataJson "$artifacts\image-line-spacing-inherited-exact-renderer.json"
  Assert-ExternalSuccess "Inherited exact Word rendering"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-word.ps1 `
    -InputDocx "$artifacts\image-line-spacing-explicit-auto.docx" `
    -OutputPdf "$artifacts\image-line-spacing-explicit-auto.pdf" `
    -MetadataJson "$artifacts\image-line-spacing-explicit-auto-renderer.json"
  Assert-ExternalSuccess "Explicit auto Word rendering"
  python tools/render-pdf-pages.py "$artifacts\image-line-spacing-web.pdf" $imageWebPages
  Assert-ExternalSuccess "Image Web PDF page rendering"
  python tools/render-pdf-pages.py "$artifacts\image-line-spacing-inherited-exact.pdf" $imageExactPages
  Assert-ExternalSuccess "Image inherited-exact PDF page rendering"
  python tools/render-pdf-pages.py "$artifacts\image-line-spacing-explicit-auto.pdf" $imageAutoPages
  Assert-ExternalSuccess "Image explicit-auto PDF page rendering"
  python tools/verify-image-line-spacing.py `
    --web-pdf "$artifacts\image-line-spacing-web.pdf" `
    --exact-pdf "$artifacts\image-line-spacing-inherited-exact.pdf" `
    --auto-pdf "$artifacts\image-line-spacing-explicit-auto.pdf" `
    --web-metadata "$artifacts\image-line-spacing-web-renderer.json" `
    --exact-metadata "$artifacts\image-line-spacing-inherited-exact-renderer.json" `
    --auto-metadata "$artifacts\image-line-spacing-explicit-auto-renderer.json" `
    --output evidence/image-line-spacing.json
  Assert-ExternalSuccess "Image line-spacing evidence"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-web.ps1 `
    -InputHtml "$artifacts\list-numbering.html" `
    -OutputPdf "$artifacts\list-numbering-web.pdf" `
    -MetadataJson "$artifacts\list-numbering-web-renderer.json"
  Assert-ExternalSuccess "List numbering Web rendering"
  powershell -NoProfile -ExecutionPolicy Bypass -File tools/render-word.ps1 `
    -InputDocx "$artifacts\list-numbering.docx" `
    -OutputPdf "$artifacts\list-numbering-word.pdf" `
    -MetadataJson "$artifacts\list-numbering-word-renderer.json"
  Assert-ExternalSuccess "List numbering Microsoft Word rendering"
  python tools/render-pdf-pages.py "$artifacts\list-numbering-web.pdf" $listWebPages
  Assert-ExternalSuccess "List numbering Web PDF page rendering"
  python tools/render-pdf-pages.py "$artifacts\list-numbering-word.pdf" $listWordPages
  Assert-ExternalSuccess "List numbering Word PDF page rendering"
  python tools/verify-list-numbering.py `
    --web-pdf "$artifacts\list-numbering-web.pdf" `
    --word-pdf "$artifacts\list-numbering-word.pdf" `
    --web-metadata "$artifacts\list-numbering-web-renderer.json" `
    --word-metadata "$artifacts\list-numbering-word-renderer.json" `
    --output evidence/list-numbering.json
  Assert-ExternalSuccess "List numbering evidence"
}
finally {
  Pop-Location
}
