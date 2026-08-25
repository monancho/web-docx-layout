# Technical decisions

## 1. Extract knowledge, not the application

The source experiment was inspected at commit `a475cb2ff006ddf0b218864a4b1c3334b5e6a292`. Its Next.js UI, URL persistence, API routes, inspector, and product-specific repository were routine application concerns and were not copied.

Preserved knowledge:

- common millimetre/point values with adapter-owned OOXML conversion;
- one-time resolution of relative line height into exact points;
- A4 page/margin mapping, exact paragraph spacing, fixed table sizing, real numbering, explicit page breaks, and East Asian font attributes;
- Microsoft Word COM `ExportAsFixedFormat` with deterministic cleanup;
- PDF page/text-block measurement and evidence-state distinctions.

Refactored knowledge:

- the shared model was reduced to only the blocks needed by the fixture;
- anchor strings moved out of the Python engine into `config/anchors.json`;
- Word automation identifies and cleans up only the WINWORD process it created;
- comparison no longer claims that two pages prove a forced page break.

## 2. One physical resolver

Relative style input is allowed at the boundary. The resolver turns it into format-neutral physical values before adapters run. For the fixture, `10.5 pt × 1.45` becomes `15.225 pt`. CSS receives `15.225pt`; DOCX receives the adapter conversion to exact twentieths of a point.

## 3. Renderer terminology

- A ZIP/OOXML file emitted by the adapter means **DOCX generated**.
- Word COM successfully exporting the file means **Microsoft Word rendered** for the recorded Word version.
- A different declared renderer would be **reference renderer passed**, but none is run here.

No one state implies another. PDF is derivative evidence, not source truth.

## 4. Named document-style override

The document verification workflow's `standard_business_brief` discipline is used for explicit style encoding and structural audit. This technical fixture has a named override: A4 portrait, 20 mm margins, Malgun Gothic 10.5 pt, 1.45 resolved exact line height, compact headings, 720/360 twip list indentation inside the DOCX adapter, and a full usable-width fixed table. These values are fixture requirements, not a reusable brand system.

## 5. What measurement means

The comparator locates configured text in PDF text blocks and reports the block's top-left point coordinate. This is useful regression evidence for page geometry and major layout drift, not a pixel-diff or typographic equivalence proof. The semantic break is verified independently in OOXML tests.
