from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import fitz


def digest(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def normalized(value: str) -> str:
    return re.sub(r"\s+", "", value)


def find_anchor(page: fitz.Page, text: str) -> dict[str, float | str]:
    needle = normalized(text)
    for block in page.get_text("blocks"):
        if needle in normalized(block[4]):
            return {
                "xPt": round(block[0], 2),
                "yPt": round(block[1], 2),
                "text": block[4].replace("\n", " | ").strip(),
            }
    raise ValueError(f"Anchor not found on page {page.number + 1}: {text}")


def page_sizes(document: fitz.Document) -> list[dict[str, float]]:
    return [{"widthPt": round(page.rect.width, 2), "heightPt": round(page.rect.height, 2)} for page in document]


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare configured text anchors in Web and Word PDFs.")
    parser.add_argument("--config", required=True)
    parser.add_argument("--docx", required=True)
    parser.add_argument("--web-pdf", required=True)
    parser.add_argument("--word-pdf", required=True)
    parser.add_argument("--word-metadata", required=True)
    parser.add_argument("--web-metadata", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    docx_path, web_path, word_path = map(lambda value: Path(value).resolve(), (args.docx, args.web_pdf, args.word_pdf))
    word_metadata = json.loads(Path(args.word_metadata).read_text(encoding="utf-8-sig"))
    web_metadata = json.loads(Path(args.web_metadata).read_text(encoding="utf-8-sig"))
    web, word = fitz.open(web_path), fitz.open(word_path)

    comparisons = []
    for definition in config["anchors"]:
        page_index = int(definition["page"]) - 1
        if page_index >= len(web) or page_index >= len(word):
            raise ValueError(f"Configured page does not exist for anchor: {definition['name']}")
        web_anchor = find_anchor(web[page_index], definition["text"])
        word_anchor = find_anchor(word[page_index], definition["text"])
        comparisons.append({
            "name": definition["name"],
            "page": definition["page"],
            "query": definition["text"],
            "web": web_anchor,
            "word": word_anchor,
            "deltaPt": {
                "x": round(float(word_anchor["xPt"]) - float(web_anchor["xPt"]), 2),
                "y": round(float(word_anchor["yPt"]) - float(web_anchor["yPt"]), 2),
            },
        })

    web_sizes, word_sizes = page_sizes(web), page_sizes(word)
    paired_sizes = list(zip(web_sizes, word_sizes))
    web_text, word_text = "".join(page.get_text() for page in web), "".join(page.get_text() for page in word)
    evidence = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "fixture": config["fixture"],
        "scope": config["scope"],
        "states": {
            "docxGenerated": "PASS",
            "microsoftWordRendered": "PASS",
            "referenceRendererPassed": "NOT_RUN",
            "pixelPerfectEquality": "NOT_CLAIMED",
            "explicitPageBreak": "STRUCTURALLY_TESTED_SEPARATELY",
        },
        "renderers": {"web": web_metadata, "nativeDocument": word_metadata},
        "files": {
            "docx": {"path": docx_path.name, "sha256": digest(docx_path)},
            "webPdf": {"path": web_path.name, "sha256": digest(web_path)},
            "wordPdf": {"path": word_path.name, "sha256": digest(word_path)},
        },
        "pageCount": {"web": len(web), "word": len(word), "match": len(web) == len(word)},
        "pageGeometry": {
            "web": web_sizes,
            "word": word_sizes,
            "maxWidthDeltaPt": round(max(abs(left["widthPt"] - right["widthPt"]) for left, right in paired_sizes), 2),
            "maxHeightDeltaPt": round(max(abs(left["heightPt"] - right["heightPt"]) for left, right in paired_sizes), 2),
        },
        "anchorComparison": {
            "items": comparisons,
            "maxAbsoluteDeltaPt": {
                "x": round(max(abs(item["deltaPt"]["x"]) for item in comparisons), 2),
                "y": round(max(abs(item["deltaPt"]["y"]) for item in comparisons), 2),
            },
        },
        "contentChecks": {
            item: {"web": normalized(item) in normalized(web_text), "word": normalized(item) in normalized(word_text)}
            for item in config.get("requiredText", [])
        },
        "limitations": [
            "Measurements cover only the committed fixture and configured text anchors.",
            "Matching page count does not prove that a semantic page-break instruction was preserved.",
            "Browser and Word PDF outputs are evidence; neither PDF is the source representation.",
            "No pixel-perfect or cross-version Word fidelity claim is made.",
        ],
    }
    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
