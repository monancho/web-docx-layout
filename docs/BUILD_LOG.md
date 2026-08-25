# Build and session record

Date: 2026-08-25 (Asia/Seoul)

This file records durable decisions, commands, and evidence from the project kickoff. It summarizes the working session; it does not reproduce credentials, hidden system instructions, or private internal reasoning.

## User-directed outcome

- Create the public `monancho/web-docx-layout` repository.
- Keep `monancho/document-composer` unchanged and use it only as implementation evidence.
- Preserve only meaningful layout/DOCX/Word/comparison knowledge.
- Use MIT with `Copyright (c) 2026 monancho`.
- Commit and push the complete implementation, verification evidence, and project record.

## Recovery and baseline inspection

- Working directory: `C:\Users\admin\orca\projects\document-composer`
- Source remote: `https://github.com/monancho/document-composer.git`
- Source baseline HEAD: `a475cb2ff006ddf0b218864a4b1c3334b5e6a292`
- Source worktree at kickoff: clean
- Existing target directory at kickoff: absent
- Existing GitHub target repository at kickoff: absent

Inspected implementation evidence included `src/domain/document.ts`, `src/domain/style-resolver.ts`, `src/adapters/docx-adapter.ts`, the Web preview/CSS, fixture, tests, Word export, PDF rendering, comparison script, ADR, and prior verification goal.

## ADH actual-state check

The current `monancho/adaptive-dev-harness` remote reported:

- default branch: `main`
- visibility: private
- GitHub releases: none
- README state: v1 Global Development Toolkit Baseline complete; v1.1 planned; ADH is not a runtime
- prompt-listed `docs/usage/AI_SETUP.md`, `QUICKSTART.md`, `GOALS.md`, `CONCEPTS.md`, and remote `toolkit/skills/adh-project-workflow/SKILL.md`: not present at the queried paths

The installed canonical `adh-project-workflow` skill was therefore used with the actual remote README: existing state first, native capabilities when sufficient, smallest composition, progressive disclosure, and evidence kept as evidence. No ADH runtime or project contract was added.

## Session progress narrative

1. Announced the canonical ADH workflow and a read-only boundary around the source repository.
2. Established source HEAD/status and checked that the target local/remote names were free.
3. Read actual source code rather than relying on prior goal claims.
4. Selected only the physical resolver, DOCX unit mapping, Word automation, and PDF anchor-comparison knowledge.
5. Chose a dependency-light Node/TypeScript + PowerShell + Python reference rather than a web framework or product UI.
6. Added structural tests and a native Word/rendered-page QA path before publication.

## Reproducible commands

```powershell
npm install
npm run typecheck
npm test
npm run verify
git status --short
```

Publication commands and final measured results are appended after successful verification.

## Implementation corrections discovered by evidence

The work did not accept the first green-looking artifact:

1. TypeScript exposed that `docx` heading defaults belong under `styles.default`; the adapter was corrected before verification.
2. Initial OOXML assertions assumed rounded A4 conversions one twip above the library's actual conversion. The generated section XML was inspected and the exact emitted values (`11905 × 16837`, margins `1133`) became the audited contract.
3. The first native automation attempt exposed three PowerShell boundary bugs: a scalar Edge path was indexed as a character, hidden Word did not expose a usable `Hwnd`, and child-process failures were not fail-fast. The scripts now force an array selection, identify the new WINWORD PID by process-set difference, and check every external exit code.
4. The first completed comparison reported a maximum vertical delta of `87.91 pt`. PDF spans showed Edge using default 12/18/24 pt HTML sizes while Word used the requested 10.56/13.56/17.04 pt. The cause was an unescaped double quote inside the HTML `style` attribute's font family. The Web adapter now emits a safe CSS string and the regression test rejects the broken form.

Failed/intermediate output was overwritten and is not presented as final evidence. The failure facts remain here because they explain the implementation's defensive checks.

## Final local verification

- `npm run typecheck`: PASS
- `npm test`: PASS, 4/4
- Microsoft Edge headless print: 151.0.4129.107
- Microsoft Word `ExportAsFixedFormat`: 16.0
- Word automation process identified: true
- WINWORD processes left after automation: none
- Web / Word pages: 2 / 2
- maximum page width / height delta: 0.24 pt / 0.12 pt
- maximum configured-anchor x / y delta: 0.48 pt / 0.92 pt
- reference renderer: NOT RUN
- pixel-perfect equality: NOT CLAIMED

Visual inspection covered all four 144-DPI PNGs. No clipping, overlap, missing glyphs, broken borders, broken table wrapping, or unexpected page was observed. Page 1 content and table geometry, page 2 explicit-break placement, English text, and Korean text were all visible in both render paths.

## Publication

Initial implementation/evidence commit: `46dd2fb`

```powershell
gh repo create monancho/web-docx-layout --public --source . --remote origin `
  --description "Compare Web and Microsoft Word layouts generated from the same document model." --push
gh repo edit monancho/web-docx-layout `
  --add-topic docx --add-topic microsoft-word --add-topic document-layout `
  --add-topic document-rendering --add-topic ooxml --add-topic web --add-topic typescript
```

Observed GitHub state after creation:

- URL: `https://github.com/monancho/web-docx-layout`
- visibility: PUBLIC
- default branch: `main`
- license detected by GitHub: MIT
- description: requested text exactly
- topics: `document-layout`, `document-rendering`, `docx`, `microsoft-word`, `ooxml`, `typescript`, `web`

The final publication-record commit was pushed after this section was added.
