import type { Block, ResolvedDocument, TextStyle } from "./model.js";

const escapeHtml = (value: string) =>
  value.replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;",
  })[character] ?? character);

const cssString = (value: string) => value.replace(/[\\']/g, (character) => `\\${character}`);
const style = (value: TextStyle) =>
  `font-family:'${cssString(value.fontFamily)}',sans-serif;font-size:${value.fontSize.value}pt;line-height:${value.lineHeight.value}pt;margin:${value.spacingBefore.value}pt 0 ${value.spacingAfter.value}pt;color:#${value.color};font-weight:${value.bold ? 700 : 400}`;

function renderBlock(block: Block, document: ResolvedDocument): string {
  const anchor = `data-anchor="${escapeHtml(block.id)}"`;
  switch (block.type) {
    case "heading": {
      const textStyle = block.level === 1 ? document.styles.heading1 : document.styles.heading2;
      return `<h${block.level} ${anchor} style="${style(textStyle)}">${escapeHtml(block.text)}</h${block.level}>`;
    }
    case "paragraph":
      return `<p ${anchor} style="${style(document.styles.body)}">${escapeHtml(block.text)}</p>`;
    case "bulletList":
      return `<ul ${anchor} style="${style(document.styles.body)}">${block.items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
    case "table":
      return `<table ${anchor} style="${style(document.styles.body)}"><colgroup>${block.columnFractions.map((fraction) => `<col style="width:${fraction * 100}%">`).join("")}</colgroup><thead><tr>${block.columns.map((cell) => `<th>${escapeHtml(cell)}</th>`).join("")}</tr></thead><tbody>${block.rows.map((row) => `<tr>${row.map((cell) => `<td>${escapeHtml(cell)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    case "pageBreak":
      return "";
  }
}

const renderBlocks = (document: ResolvedDocument) =>
  document.blocks.map((block) => renderBlock(block, document)).join("\n");

export function renderWeb(document: ResolvedDocument): string {
  const pages: Block[][] = [[]];
  for (const block of document.blocks) {
    if (block.type === "pageBreak") pages.push([]);
    else pages.at(-1)?.push(block);
  }
  const margin = document.page.margins;
  const articles = pages.map((blocks, pageIndex) =>
    `<article data-page="${pageIndex + 1}">${blocks.map((block) => renderBlock(block, document)).join("\n")}</article>`,
  ).join("\n");

  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>${escapeHtml(document.title)}</title>
<style>
*{box-sizing:border-box}html,body{margin:0;padding:0;background:#eef1f4;color:#20262d}
body{display:grid;justify-content:center;gap:12mm;padding:12mm}
article{width:${document.page.width.value}mm;height:${document.page.height.value}mm;padding:${margin.top.value}mm ${margin.right.value}mm ${margin.bottom.value}mm ${margin.left.value}mm;background:white;overflow:hidden}
h1:first-child,h2:first-child{margin-top:0!important}h1,h2{break-after:avoid}
ul{padding-left:6.35mm}li{padding-left:1.5mm;margin-bottom:${document.styles.body.spacingAfter.value}pt}
table{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:0!important}
th,td{padding:1.1mm 2.1mm;border:.3mm solid #b8c2cc;text-align:left;vertical-align:middle}
th{background:#${document.styles.tableHeaderFill};font-weight:700}
@page{size:A4 portrait;margin:0}
@media print{html,body{display:block;background:white;padding:0}article{break-after:page}article:last-child{break-after:auto}}
</style></head><body>${articles}</body></html>`;
}

export function renderWebFlow(document: ResolvedDocument): string {
  if (document.blocks.some((block) => block.type === "pageBreak")) {
    throw new Error("renderWebFlow accepts only renderer-led documents without explicit page breaks");
  }
  const margin = document.page.margins;
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>${escapeHtml(document.title)}</title>
<style>
*{box-sizing:border-box}html,body{margin:0;padding:0;background:white;color:#20262d}
body{font-family:'${cssString(document.styles.body.fontFamily)}',sans-serif;font-size:${document.styles.body.fontSize.value}pt;line-height:${document.styles.body.lineHeight.value}pt}
h1:first-child,h2:first-child{margin-top:0!important}h1,h2{break-after:avoid}
ul{padding-left:6.35mm}li{padding-left:1.5mm;margin-bottom:${document.styles.body.spacingAfter.value}pt}
table{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:0!important}
thead{display:table-header-group}tr{break-inside:avoid}th,td{padding:1.1mm 2.1mm;border:.3mm solid #b8c2cc;text-align:left;vertical-align:middle}
th{background:#${document.styles.tableHeaderFill};font-weight:700}
@page{size:${document.page.width.value}mm ${document.page.height.value}mm;margin:${margin.top.value}mm ${margin.right.value}mm ${margin.bottom.value}mm ${margin.left.value}mm}
</style></head><body>${renderBlocks(document)}</body></html>`;
}
