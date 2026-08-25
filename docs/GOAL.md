# Goal — focused Web/DOCX layout reference

Status: COMPLETE

## Objective

Publish `monancho/web-docx-layout` as a deliberately small, standalone technical reference that:

1. resolves one format-neutral document/style input into physical layout values;
2. uses that resolved state for Web and DOCX output;
3. renders the DOCX through actual Microsoft Word on Windows;
4. compares Web and Word PDFs through fixture-configured anchors; and
5. records precise evidence without extending it into a general fidelity claim.

## Acceptance evidence

- Type checks and automated tests pass.
- Tests inspect OOXML for A4/margins, exact line spacing, East Asian font mapping, real numbering, fixed table geometry, and explicit page break.
- Microsoft Word exports the generated DOCX to PDF and exits without leaving its owned process.
- Every rendered Web and Word PDF page is inspected as PNG.
- Structured comparison evidence contains renderer identities, hashes, page geometry, anchor positions, deltas, and limitations.
- The original `monancho/document-composer` repository remains at its baseline HEAD with a clean worktree.
- GitHub repository is public, has the requested description/license, and only implementation-supported topics.

## Completion

Published at <https://github.com/monancho/web-docx-layout> on the `main` branch. GitHub reports PUBLIC visibility and detects the MIT License. Final measured evidence is committed under `evidence/`.
