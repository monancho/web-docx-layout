import type { DocumentInput } from "./model.js";

export const referenceFixture: DocumentInput = {
  title: "Web and Word Layout Reference",
  style: {
    page: "A4",
    marginMm: 20,
    fontFamily: "Malgun Gothic",
    fontSizePt: 10.5,
    lineHeightRatio: 1.45,
    paragraphSpacingPt: 7,
  },
  blocks: [
    { id: "title", type: "heading", level: 1, text: "Web and Word Layout Reference" },
    {
      id: "lead",
      type: "paragraph",
      text: "One format-neutral document state is resolved into physical values before the Web and DOCX adapters render it.",
    },
    { id: "shared-heading", type: "heading", level: 2, text: "Shared physical layout" },
    {
      id: "bilingual",
      type: "paragraph",
      text: "상대적인 줄 높이는 브라우저와 Word에 따로 해석시키지 않습니다. Relative line height is resolved once to an exact point value.",
    },
    {
      id: "principles",
      type: "bulletList",
      items: [
        "The common model contains millimetres and points, never twips.",
        "The DOCX adapter owns OOXML unit conversion and East Asian font mapping.",
        "PDFs are renderer evidence, not a source document representation.",
      ],
    },
    { id: "mapping-heading", type: "heading", level: 2, text: "Adapter mapping" },
    {
      id: "mapping-table",
      type: "table",
      columns: ["Property", "Resolved value", "Adapters"],
      columnFractions: [0.28, 0.27, 0.45],
      rows: [
        ["Page", "210 × 297 mm", "CSS @page / OOXML section"],
        ["Margins", "20 mm", "CSS padding / OOXML margins"],
        ["Body", "10.5 pt", "CSS points / OOXML half-points"],
        ["Line height", "15.225 pt exact", "CSS line-height / OOXML exact spacing"],
      ],
    },
    { id: "explicit-break", type: "pageBreak" },
    { id: "page-two-heading", type: "heading", level: 2, text: "Second page checkpoint" },
    {
      id: "page-two-body",
      type: "paragraph",
      text: "This page begins after an explicit semantic page-break block. Two rendered pages alone are not treated as proof of that instruction; the OOXML structure is tested separately.",
    },
    { id: "scope-heading", type: "heading", level: 2, text: "Measured, not generalized" },
    {
      id: "scope-body",
      type: "paragraph",
      text: "The comparison records page geometry and configured text-anchor coordinates for this fixture. It does not claim pixel equality or universal Microsoft Word fidelity.",
    },
  ],
};
