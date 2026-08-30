import {
  AlignmentType,
  BorderStyle,
  convertMillimetersToTwip,
  Document,
  LineRuleType,
  Packer,
  Paragraph,
  Table,
  TableCell,
  TableLayoutType,
  TableRow,
  TextRun,
  WidthType,
} from "docx";

export type TableCellSpacingVariant = "inherited-block-spacing" | "cell-zero-spacing";

const labels = [["Priority", "Status"], ["Product quality", "Reviewed"], ["Delivery plan", "In progress"]];
const columnWidthTwips = convertMillimetersToTwip(79);
const border = { style: BorderStyle.SINGLE, size: 4, color: "A9BEC0" };

export async function renderTableCellSpacingDocx(variant: TableCellSpacingVariant): Promise<Buffer> {
  const spacing = variant === "cell-zero-spacing"
    ? { line: 257, lineRule: LineRuleType.EXACT, before: 0, after: 0 }
    : { line: 257, lineRule: LineRuleType.EXACT, before: 140, after: 200 };
  const rows = labels.map((values, rowIndex) => new TableRow({ children: values.map((value) => new TableCell({
    width: { size: columnWidthTwips, type: WidthType.DXA },
    margins: { top: 100, right: 100, bottom: 100, left: 100 },
    borders: { top: border, right: border, bottom: border, left: border },
    children: [new Paragraph({ spacing, alignment: AlignmentType.LEFT, children: [new TextRun({ text: value, font: "Arial", size: 19, bold: rowIndex === 0 })] })],
  })) }));
  const document = new Document({
    creator: "web-docx-layout",
    title: `Table cell paragraph spacing - ${variant}`,
    description: "Independent Word table cell paragraph-spacing fixture",
    sections: [{
      properties: { page: { size: { width: convertMillimetersToTwip(210), height: convertMillimetersToTwip(297) }, margin: { top: convertMillimetersToTwip(24), right: convertMillimetersToTwip(24), bottom: convertMillimetersToTwip(24), left: convertMillimetersToTwip(24) } } },
      children: [new Table({ rows, width: { size: columnWidthTwips * 2, type: WidthType.DXA }, columnWidths: [columnWidthTwips, columnWidthTwips], layout: TableLayoutType.FIXED })],
    }],
  });
  return Packer.toBuffer(document);
}

export function renderTableCellSpacingWeb(): string {
  const rows = labels.map((values, rowIndex) => `<tr>${values.map((value) => `<${rowIndex === 0 ? "th" : "td"}>${value}</${rowIndex === 0 ? "th" : "td"}>`).join("")}</tr>`).join("");
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Table cell paragraph spacing</title><style>
@page{size:A4 portrait;margin:24mm}html,body{margin:0;padding:0}body{font:9.5pt/12.825pt Arial,sans-serif}table{width:158mm;table-layout:fixed;border-collapse:collapse}th,td{width:50%;border:.5pt solid #A9BEC0;padding:5pt;text-align:left;vertical-align:top}th{font-weight:bold}
</style></head><body><table>${rows}</table></body></html>`;
}
