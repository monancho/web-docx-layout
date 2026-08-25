# web-docx-layout

Generate a Web page and a DOCX from one resolved physical layout, render the DOCX with actual Microsoft Word, and measure where configured text anchors land.

```text
relative style input
        ↓
deterministic physical resolver (mm / pt)
        ↓
   Web adapter ───────────────→ Edge PDF ─┐
   DOCX adapter → Microsoft Word → PDF ───┴→ anchor-delta JSON
```

The key finding is deliberately small: a relative line height such as `1.45` should not be handed independently to Browser and Word. This reference resolves it once (`10.5 pt × 1.45 = 15.225 pt`) and gives both adapters that physical value. DOCX-only units stay inside the DOCX adapter.

## What was verified

The committed bilingual fixture covers A4 geometry, 20 mm margins, headings, paragraphs, a real bullet numbering definition, a fixed-width table, East Asian font mapping, and an explicit semantic page break.

| Evidence | Result |
|---|---:|
| DOCX generated | PASS |
| Rendered by Microsoft Word | PASS |
| Web / Word page count | 2 / 2 |
| Maximum page-size delta | 0.24 pt width / 0.12 pt height |
| Maximum configured-anchor delta | 0.48 pt horizontal / 0.92 pt vertical |
| Explicit page-break instruction | OOXML structure test, not inferred from page count |
| Pixel-perfect equality | Not claimed |

![Web renderer, page 1](evidence/web-pages/page-1.png)
![Microsoft Word renderer, page 1](evidence/word-pages/page-1.png)

The JSON evidence records renderer versions, PDF page geometry, anchor coordinates and hashes. “DOCX generated”, “Microsoft Word rendered”, and “reference renderer passed” remain separate states.

## Run it

Prerequisites:

- Windows with Microsoft Word and Microsoft Edge installed
- Node.js 20+
- Python 3 with PyMuPDF (`python -m pip install PyMuPDF`)

```powershell
npm install
npm run verify
```

To generate only the Web HTML, DOCX, and resolved layout:

```powershell
npm run generate
```

The comparison engine is fixture-neutral. Text anchors live in [`config/anchors.json`](config/anchors.json), and can be replaced for another fixture.

## Repository map

- `src/model.ts` — minimal format-neutral input and resolved model
- `src/resolve.ts` — relative intent to physical values
- `src/render-web.ts` — standalone printable HTML
- `src/render-docx.ts` — OOXML unit conversion and DOCX construction
- `tools/render-word.ps1` — isolated Word COM export with owned-process cleanup
- `tools/compare-layout.py` — PDF geometry and configured-anchor comparison
- `evidence/` — committed renderer output and structured measurements

## Intentionally out of scope

This is not an editor, Document Composer product, Office replacement, persistent-document service, Markdown pipeline, or general-purpose fidelity benchmark. It does not test LibreOffice, HWPX, arbitrary CSS, every Word version, every installed font, or every document feature. The committed measurements describe one controlled fixture; two output pages alone do not prove a forced page break.

See [`docs/DECISIONS.md`](docs/DECISIONS.md) for preservation choices and [`docs/BUILD_LOG.md`](docs/BUILD_LOG.md) for the reproducible project record.

## License

MIT © 2026 monancho
