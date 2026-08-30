import { AlignmentType, Document, LevelFormat, Packer, Paragraph, TextRun } from "docx";

type ListNode = Readonly<{
  id: string;
  ordered: boolean;
  start: number;
  items: readonly Readonly<{ text: string; children?: readonly ListNode[] }>[];
}>;

export const listNumberingFixture: ListNode = {
  id: "outer-ordered",
  ordered: true,
  start: 4,
  items: [
    { text: "Top item four", children: [{ id: "nested-ordered", ordered: true, start: 3, items: [{ text: "Nested item three" }, { text: "Nested item four" }] }] },
    { text: "Top item five" }
  ]
};

export function renderListNumberingWeb(): string {
  const render = (list: ListNode): string => {
    const tag = list.ordered ? "ol" : "ul";
    return `<${tag} data-list-id="${list.id}"${list.ordered ? ` start="${list.start}"` : ""}>${list.items.map((item) => `<li>${item.text}${(item.children ?? []).map(render).join("")}</li>`).join("")}</${tag}>`;
  };
  return `<!doctype html><html><head><meta charset="utf-8"><style>@page{size:A4;margin:20mm}body{font:11pt Arial,sans-serif}</style></head><body><h1>Independent list numbering</h1>${render(listNumberingFixture)}</body></html>`;
}

export async function renderListNumberingDocx(): Promise<Buffer> {
  const numbering: Array<{ reference: string; levels: Array<Record<string, unknown>> }> = [];
  const paragraphs: Paragraph[] = [new Paragraph({ children: [new TextRun({ text: "Independent list numbering", bold: true, size: 32 })] })];
  const visit = (list: ListNode, parentDepth: number): void => {
    const level = parentDepth + 1;
    numbering.push({ reference: list.id, levels: Array.from({ length: 9 }, (_, current) => ({
      level: current,
      format: list.ordered ? LevelFormat.DECIMAL : LevelFormat.BULLET,
      text: list.ordered ? `%${current + 1}.` : "•",
      start: list.start,
      alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360 * (current + 1), hanging: 180 } } }
    })) });
    for (const item of list.items) {
      paragraphs.push(new Paragraph({ numbering: { reference: list.id, level }, children: [new TextRun(item.text)] }));
      for (const child of item.children ?? []) visit(child, level);
    }
  };
  visit(listNumberingFixture, -1);
  const document = new Document({ numbering: { config: numbering as never }, sections: [{ children: paragraphs }] });
  return Packer.toBuffer(document);
}
