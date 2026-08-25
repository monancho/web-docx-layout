import { Document, ExternalHyperlink, Packer, Paragraph, TextRun } from "docx";
import JSZip from "jszip";

const canonicalDate = new Date("2000-01-01T00:00:00.000Z");

function escapePattern(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export async function generateHyperlinkFixture(): Promise<Buffer> {
  const document = new Document({
    creator: "Web DOCX Layout",
    sections: [{ children: [new Paragraph({ children: [new ExternalHyperlink({ link: "https://example.com/layout", children: [new TextRun("layout reference")] })] })] }]
  });
  return Packer.toBuffer(document);
}

export async function canonicalizeDocxPackaging(input: Buffer): Promise<Buffer> {
  const zip = await JSZip.loadAsync(input);
  const core = zip.file("docProps/core.xml");
  if (core) {
    const xml = (await core.async("string"))
      .replace(/(<dcterms:created\b[^>]*>)[^<]*(<\/dcterms:created>)/g, "$12000-01-01T00:00:00Z$2")
      .replace(/(<dcterms:modified\b[^>]*>)[^<]*(<\/dcterms:modified>)/g, "$12000-01-01T00:00:00Z$2");
    zip.file("docProps/core.xml", xml, { date: canonicalDate });
  }

  const relationshipPart = zip.file("word/_rels/document.xml.rels");
  const documentPart = zip.file("word/document.xml");
  if (relationshipPart && documentPart) {
    let relationships = await relationshipPart.async("string");
    let document = await documentPart.async("string");
    const links = [...relationships.matchAll(/<Relationship\b[^>]*\/>/g)]
      .map((match) => match[0])
      .filter((tag) => /TargetMode="External"/.test(tag) && /\/hyperlink"/.test(tag))
      .map((tag) => ({ id: /\bId="([^"]+)"/.exec(tag)?.[1], target: /\bTarget="([^"]+)"/.exec(tag)?.[1] }))
      .filter((link): link is { id: string; target: string } => Boolean(link.id && link.target))
      .sort((a, b) => a.target.localeCompare(b.target) || a.id.localeCompare(b.id));
    links.forEach((link, index) => {
      const stableId = `rIdCanonicalExternal${index + 1}`;
      relationships = relationships.replace(new RegExp(`(\\bId=")${escapePattern(link.id)}(")`, "g"), `$1${stableId}$2`);
      document = document.replace(new RegExp(`(\\br:id=")${escapePattern(link.id)}(")`, "g"), `$1${stableId}$2`);
    });
    zip.file("word/_rels/document.xml.rels", relationships, { date: canonicalDate });
    zip.file("word/document.xml", document, { date: canonicalDate });
  }

  for (const entry of Object.values(zip.files)) entry.date = canonicalDate;
  return zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE", compressionOptions: { level: 9 }, platform: "DOS" });
}
