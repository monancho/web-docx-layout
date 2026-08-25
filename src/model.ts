export type Millimetres = Readonly<{ value: number; unit: "mm" }>;
export type Points = Readonly<{ value: number; unit: "pt" }>;

export type Block =
  | Readonly<{ id: string; type: "heading"; level: 1 | 2; text: string }>
  | Readonly<{ id: string; type: "paragraph"; text: string }>
  | Readonly<{ id: string; type: "bulletList"; items: readonly string[] }>
  | Readonly<{
      id: string;
      type: "table";
      columns: readonly string[];
      rows: readonly (readonly string[])[];
      columnFractions: readonly number[];
    }>
  | Readonly<{ id: string; type: "pageBreak" }>;

export type DocumentInput = Readonly<{
  title: string;
  style: Readonly<{
    page: "A4";
    marginMm: number;
    fontFamily: string;
    fontSizePt: number;
    lineHeightRatio: number;
    paragraphSpacingPt: number;
  }>;
  blocks: readonly Block[];
}>;

export type TextStyle = Readonly<{
  fontFamily: string;
  fontSize: Points;
  lineHeight: Points;
  spacingBefore: Points;
  spacingAfter: Points;
  color: string;
  bold: boolean;
}>;

export type ResolvedDocument = Readonly<{
  title: string;
  page: Readonly<{
    width: Millimetres;
    height: Millimetres;
    margins: Readonly<{
      top: Millimetres;
      right: Millimetres;
      bottom: Millimetres;
      left: Millimetres;
    }>;
  }>;
  styles: Readonly<{
    body: TextStyle;
    heading1: TextStyle;
    heading2: TextStyle;
    tableHeaderFill: string;
  }>;
  blocks: readonly Block[];
}>;
