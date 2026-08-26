import {
  convertMillimetersToTwip,
  Document,
  ImageRun,
  LineRuleType,
  Packer,
  Paragraph,
  TextRun,
} from "docx";

const imageBase64 = "iVBORw0KGgoAAAANSUhEUgAAAHgAAAA8CAIAAAAiz+n/AAAAjklEQVR42u3YQQ0AIAwEwb6wgSPsEKSipnwxAEmTuayCeV70scq1ZytXgAYNGjRo0KBBgwYNGjRo0KBBgwYNGjRo0KBBgwYNGjRo0KBBv4ROuwYaNGjQoEGDBg0aNGjQoEGDrg7tVPLegQYNGjRo0KBBgwYNGjRo0KBBgwYNGjRo0KBBgwYNGjRo0KB/dQDGVFLSbyGh2gAAAABJRU5ErkJggg==";
const imageBytes = Buffer.from(imageBase64, "base64");
const bodySpacing = { line: 305, lineRule: LineRuleType.EXACT, after: 120 };
const bodyRun = { font: "Arial", size: 21 };

export type ImageLineSpacingVariant = "inherited-exact" | "explicit-auto";

export async function renderImageLineSpacingDocx(variant: ImageLineSpacingVariant): Promise<Buffer> {
  const imageSpacing = variant === "explicit-auto"
    ? { line: 240, lineRule: LineRuleType.AUTO, before: 80, after: 160 }
    : { before: 80, after: 160 };
  const document = new Document({
    creator: "web-docx-layout",
    title: `Inline image line spacing - ${variant}`,
    description: "Independent native Word inline-image line-spacing fixture",
    styles: { default: { document: { run: bodyRun, paragraph: { spacing: bodySpacing } } } },
    sections: [{
      properties: { page: {
        size: { width: convertMillimetersToTwip(210), height: convertMillimetersToTwip(297) },
        margin: { top: convertMillimetersToTwip(23), right: convertMillimetersToTwip(23), bottom: convertMillimetersToTwip(23), left: convertMillimetersToTwip(23) },
      } },
      children: [
        new Paragraph({ spacing: bodySpacing, children: [new TextRun({ text: "Before diagnostic image", ...bodyRun })] }),
        new Paragraph({
          spacing: imageSpacing,
          children: [new ImageRun({
            type: "png",
            data: imageBytes,
            transformation: { width: Math.round(40 / 25.4 * 96), height: Math.round(20 / 25.4 * 96) },
            altText: { name: "Blue and orange diagnostic", description: "Blue and orange diagnostic" },
          })],
        }),
        new Paragraph({ spacing: bodySpacing, children: [new TextRun({ text: "After diagnostic image", ...bodyRun })] }),
      ],
    }],
  });
  return Packer.toBuffer(document);
}

export function renderImageLineSpacingWeb(): string {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Inline image line spacing</title><style>
@page{size:A4 portrait;margin:23mm}html,body{margin:0;padding:0}body{font:10.5pt/15.225pt Arial,sans-serif}p{margin:0 0 6pt}img{display:block;width:40mm;height:20mm;margin:4pt 0 8pt}
</style></head><body><p>Before diagnostic image</p><img src="data:image/png;base64,${imageBase64}" alt="Blue and orange diagnostic"><p>After diagnostic image</p></body></html>`;
}
