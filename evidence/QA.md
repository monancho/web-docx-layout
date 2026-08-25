# Render QA

Reviewed: 2026-08-26

| Output | Page | Result |
|---|---:|---|
| Microsoft Edge Web PDF | 1 | PASS — A4 margins, bilingual text, bullets, table and wrapping visible; no clipping/overlap |
| Microsoft Edge Web PDF | 2 | PASS — semantic-break page starts at top margin; no clipping/overlap |
| Microsoft Word PDF | 1 | PASS — A4 margins, bilingual text, bullets, fixed table and wrapping visible; no clipping/overlap |
| Microsoft Word PDF | 2 | PASS — explicit-break output starts at top margin; no clipping/overlap |
| Microsoft Edge page-flow PDF | 1–3 | PASS — 63 table rows and final marker visible across automatic flow |
| Microsoft Word page-flow PDF | 1–2 | PASS — 63 table rows and final marker visible across automatic flow |

Measured comparisons: [`comparison.json`](comparison.json) and [`page-flow-comparison.json`](page-flow-comparison.json).

This visual review is for the committed fixtures only. The page-flow result records divergence; it does not establish a shared pagination algorithm or convert renderer evidence into a general Microsoft Word fidelity claim.
