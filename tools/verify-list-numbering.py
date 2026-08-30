from __future__ import annotations

import argparse
import json
from pathlib import Path

import pypdf

def text(path: Path) -> str:
    return "\n".join((page.extract_text() or "") for page in pypdf.PdfReader(path).pages)

parser = argparse.ArgumentParser()
parser.add_argument("--web-pdf", type=Path, required=True)
parser.add_argument("--word-pdf", type=Path, required=True)
parser.add_argument("--web-metadata", type=Path, required=True)
parser.add_argument("--word-metadata", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
web_text = text(args.web_pdf)
word_text = text(args.word_pdf)
web_metadata = json.loads(args.web_metadata.read_text(encoding="utf-8-sig"))
word_metadata = json.loads(args.word_metadata.read_text(encoding="utf-8-sig"))
required = ["Independent list numbering", "Top item four", "Nested item three", "Nested item four", "Top item five"]
checks = {
    "webRendererIsEdge": web_metadata.get("renderer") == "Microsoft Edge headless print",
    "wordRendererIsWord": word_metadata.get("renderer") == "Microsoft Word",
    "requiredTextInWeb": all(value in web_text for value in required),
    "requiredTextInWord": all(value in word_text for value in required),
    "visibleTopStartInWeb": "4. Top item four" in web_text,
    "visibleTopStartInWord": "4. Top item four" in word_text,
    "visibleNestedStartInWeb": "3. Nested item three" in web_text,
    "visibleNestedStartInWord": "3. Nested item three" in word_text,
}
report = {"schemaVersion": "list-numbering-evidence/v1", "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks, "renderers": {"web": web_metadata, "word": word_metadata}, "claimsNotMade": ["arbitrary-list fidelity", "cross-renderer-version fidelity"]}
args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"List numbering evidence: {report['status']}")
raise SystemExit(0 if report["status"] == "PASS" else 1)
