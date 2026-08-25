import type { DocumentInput, Points, ResolvedDocument, TextStyle } from "./model.js";

const mm = (value: number) => ({ value, unit: "mm" as const });
const pt = (value: number): Points => ({ value, unit: "pt" });

export function resolveLayout(input: DocumentInput): ResolvedDocument {
  const lineHeightPt = input.style.fontSizePt * input.style.lineHeightRatio;
  const textStyle = (
    fontSizePt: number,
    bold: boolean,
    color: string,
    spacingBeforePt: number,
    spacingAfterPt: number,
  ): TextStyle => ({
    fontFamily: input.style.fontFamily,
    fontSize: pt(fontSizePt),
    // The ratio is resolved once. Web and Word receive this same physical value.
    lineHeight: pt(fontSizePt * input.style.lineHeightRatio),
    spacingBefore: pt(spacingBeforePt),
    spacingAfter: pt(spacingAfterPt),
    color,
    bold,
  });

  return {
    title: input.title,
    page: {
      width: mm(210),
      height: mm(297),
      margins: {
        top: mm(input.style.marginMm),
        right: mm(input.style.marginMm),
        bottom: mm(input.style.marginMm),
        left: mm(input.style.marginMm),
      },
    },
    styles: {
      body: {
        ...textStyle(
          input.style.fontSizePt,
          false,
          "20262D",
          0,
          input.style.paragraphSpacingPt,
        ),
        lineHeight: pt(lineHeightPt),
      },
      heading1: textStyle(input.style.fontSizePt * 1.62, true, "245EA8", 0, 9),
      heading2: textStyle(input.style.fontSizePt * 1.28, true, "245EA8", 14, 7),
      tableHeaderFill: "E8EEF5",
    },
    blocks: input.blocks,
  };
}
