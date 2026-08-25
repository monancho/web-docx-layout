import type { DocumentInput } from "./model.js";

const rows = Array.from({ length: 63 }, (_, index) => {
  const row = String(index + 1).padStart(2, "0");
  return [row, `Independent renderer-led table flow checkpoint ${row}`] as const;
});

export const pageFlowFixture: DocumentInput = {
  title: "Renderer-led Page Flow Reference",
  style: {
    page: "A4",
    marginMm: 25.4,
    fontFamily: "Arial",
    fontSizePt: 11,
    lineHeightRatio: 1.2,
    paragraphSpacingPt: 8,
  },
  blocks: [
    { id: "flow-title", type: "heading", level: 1, text: "Renderer-led Page Flow Reference" },
    {
      id: "flow-introduction",
      type: "paragraph",
      text: "This fixture has no explicit page break. Microsoft Edge and Microsoft Word paginate the same resolved physical state independently.",
    },
    {
      id: "flow-table",
      type: "table",
      columns: ["Row", "Independent evidence text"],
      columnFractions: [0.18, 0.82],
      rows,
    },
    {
      id: "flow-final-marker",
      type: "paragraph",
      text: "Final independent flow marker remains present after the table.",
    },
  ],
};
