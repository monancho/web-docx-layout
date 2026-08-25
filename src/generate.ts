import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { referenceFixture } from "./fixture.js";
import { pageFlowFixture } from "./page-flow-fixture.js";
import { renderDocx } from "./render-docx.js";
import { renderWeb, renderWebFlow } from "./render-web.js";
import { resolveLayout } from "./resolve.js";
import { canonicalizeDocxPackaging } from "./docx-package-reproducibility.js";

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
]);
console.log(JSON.stringify({ outputDirectory, files: ["reference.html", "reference.docx", "resolved-layout.json", "page-flow.html", "page-flow.docx", "page-flow-resolved-layout.json"] }, null, 2));
