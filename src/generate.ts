import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { referenceFixture } from "./fixture.js";
import { pageFlowFixture } from "./page-flow-fixture.js";
import { renderDocx } from "./render-docx.js";
import { renderWeb, renderWebFlow } from "./render-web.js";
import { resolveLayout } from "./resolve.js";
import { canonicalizeDocxPackaging } from "./docx-package-reproducibility.js";
import { renderImageLineSpacingDocx, renderImageLineSpacingWeb } from "./image-line-spacing-fixture.js";
import { renderListNumberingDocx, renderListNumberingWeb } from "./list-numbering-fixture.js";
import { renderTableCellSpacingDocx, renderTableCellSpacingWeb } from "./table-cell-spacing-fixture.js";

const outputDirectory = path.resolve(process.argv[2] ?? "evidence/artifacts");
const resolved = resolveLayout(referenceFixture);
const flowResolved = resolveLayout(pageFlowFixture);
await mkdir(outputDirectory, { recursive: true });
await Promise.all([
  writeFile(path.join(outputDirectory, "reference.html"), renderWeb(resolved), "utf8"),
  writeFile(path.join(outputDirectory, "reference.docx"), await renderDocx(resolved)),
  writeFile(path.join(outputDirectory, "resolved-layout.json"), `${JSON.stringify(resolved, null, 2)}\n`, "utf8"),
  writeFile(path.join(outputDirectory, "page-flow.html"), renderWebFlow(flowResolved), "utf8"),
  writeFile(path.join(outputDirectory, "page-flow.docx"), await canonicalizeDocxPackaging(await renderDocx(flowResolved))),
  writeFile(path.join(outputDirectory, "page-flow-resolved-layout.json"), `${JSON.stringify(flowResolved, null, 2)}\n`, "utf8"),
  writeFile(path.join(outputDirectory, "image-line-spacing.html"), renderImageLineSpacingWeb(), "utf8"),
  writeFile(path.join(outputDirectory, "image-line-spacing-inherited-exact.docx"), await renderImageLineSpacingDocx("inherited-exact")),
  writeFile(path.join(outputDirectory, "image-line-spacing-explicit-auto.docx"), await renderImageLineSpacingDocx("explicit-auto")),
  writeFile(path.join(outputDirectory, "list-numbering.html"), renderListNumberingWeb(), "utf8"),
  writeFile(path.join(outputDirectory, "list-numbering.docx"), await renderListNumberingDocx()),
  writeFile(path.join(outputDirectory, "table-cell-spacing.html"), renderTableCellSpacingWeb(), "utf8"),
  writeFile(path.join(outputDirectory, "table-cell-spacing-inherited.docx"), await renderTableCellSpacingDocx("inherited-block-spacing")),
  writeFile(path.join(outputDirectory, "table-cell-spacing-corrected.docx"), await renderTableCellSpacingDocx("cell-zero-spacing")),
]);
console.log(JSON.stringify({ outputDirectory, files: ["reference.html", "reference.docx", "resolved-layout.json", "page-flow.html", "page-flow.docx", "page-flow-resolved-layout.json", "image-line-spacing.html", "image-line-spacing-inherited-exact.docx", "image-line-spacing-explicit-auto.docx", "list-numbering.html", "list-numbering.docx", "table-cell-spacing.html", "table-cell-spacing-inherited.docx", "table-cell-spacing-corrected.docx"] }, null, 2));
