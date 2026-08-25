from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import fitz


def require_nonempty_file(path: Path, label: str) -> Path:
    resolved = path.resolve()
    if not resolved.is_file():
        raise ValueError(f"{label} does not exist or is not a file: {resolved}")
    if resolved.stat().st_size == 0:
        raise ValueError(f"{label} is empty: {resolved}")
    return resolved


def validate_docx(path: Path) -> Path:
    resolved = require_nonempty_file(path, "DOCX input")
    if not zipfile.is_zipfile(resolved):
        raise ValueError(f"DOCX input is not a ZIP/OOXML package: {resolved}")
    with zipfile.ZipFile(resolved) as package:
        required_parts = {"[Content_Types].xml", "word/document.xml"}
        missing = required_parts.difference(package.namelist())
        if missing:
            raise ValueError(f"DOCX input is missing required OOXML parts: {', '.join(sorted(missing))}")
    return resolved


def load_metadata(path: Path, label: str) -> dict:
    resolved = require_nonempty_file(path, label)
    try:
        value = json.loads(resolved.read_text(encoding="utf-8-sig"))
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{label} is not valid JSON: {resolved}") from error
    if not isinstance(value, dict):
        raise ValueError(f"{label} must contain a JSON object: {resolved}")
    return value


def validate_web_metadata(metadata: dict, pdf_path: Path) -> None:
    if metadata.get("renderer") != "Microsoft Edge headless print":
        raise ValueError("Web renderer metadata does not identify Microsoft Edge headless print")
    if not isinstance(metadata.get("version"), str) or not metadata["version"].strip():
        raise ValueError("Web renderer metadata is missing a renderer version")
    if metadata.get("output") != pdf_path.name:
        raise ValueError("Web renderer metadata output does not match the Web PDF")


def validate_word_metadata(metadata: dict, pdf_path: Path, page_count: int) -> None:
    if metadata.get("renderer") != "Microsoft Word":
        raise ValueError("Word renderer metadata does not identify Microsoft Word")
    if not isinstance(metadata.get("version"), str) or not metadata["version"].strip():
        raise ValueError("Word renderer metadata is missing a renderer version")
    if metadata.get("automationProcessIdentified") is not True:
        raise ValueError("Word renderer metadata does not confirm automation process identification")
    if metadata.get("output") != pdf_path.name:
        raise ValueError("Word renderer metadata output does not match the Word PDF")
    if metadata.get("pageCount") != page_count or page_count < 1:
        raise ValueError("Word renderer metadata page count does not match the Word PDF")
    for field in ("pageWidthPt", "pageHeightPt", "marginTopPt", "marginRightPt", "marginBottomPt", "marginLeftPt"):
        if not isinstance(metadata.get(field), (int, float)) or metadata[field] <= 0:
            raise ValueError(f"Word renderer metadata has an invalid {field}")


def validate_anchor_config(config: dict) -> None:
    anchors = config.get("anchors")
    if not isinstance(anchors, list) or not anchors:
        raise ValueError("Anchor configuration must contain at least one anchor")
    names: set[str] = set()
    for anchor in anchors:
        if not isinstance(anchor, dict):
            raise ValueError("Every anchor definition must be an object")
        name, text, page = anchor.get("name"), anchor.get("text"), anchor.get("page")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Anchor names must be non-empty and unique")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Anchor text must be non-empty: {name}")
        if not isinstance(page, int) or page < 1:
            raise ValueError(f"Anchor page must be a positive integer: {name}")
        names.add(name)
    evidence_states = config.get("evidenceStates", {})
    if not isinstance(evidence_states, dict) or any(not isinstance(key, str) or not isinstance(value, str) for key, value in evidence_states.items()):
        raise ValueError("evidenceStates must be an object of string values")
    limitations = config.get("limitations")
    if limitations is not None and (not isinstance(limitations, list) or any(not isinstance(item, str) or not item.strip() for item in limitations)):
        raise ValueError("limitations must be a list of non-empty strings")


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

    config_path = require_nonempty_file(Path(args.config), "Anchor configuration")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("Anchor configuration must contain a JSON object")
    validate_anchor_config(config)
    docx_path = validate_docx(Path(args.docx))
    web_path = require_nonempty_file(Path(args.web_pdf), "Web PDF")
    word_path = require_nonempty_file(Path(args.word_pdf), "Word PDF")
    word_metadata = load_metadata(Path(args.word_metadata), "Word renderer metadata")
    web_metadata = load_metadata(Path(args.web_metadata), "Web renderer metadata")
    try:
        web, word = fitz.open(web_path), fitz.open(word_path)
    except (fitz.FileDataError, RuntimeError) as error:
        raise ValueError("A renderer output is not a valid PDF") from error
    if len(web) < 1 or len(word) < 1:
        raise ValueError("Renderer PDFs must contain at least one page")
    validate_web_metadata(web_metadata, web_path)
    validate_word_metadata(word_metadata, word_path, len(word))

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
    content_checks = {
        item: {"web": normalized(item) in normalized(web_text), "word": normalized(item) in normalized(word_text)}
        for item in config.get("requiredText", [])
    }
    missing_text = [
        f"{text} ({renderer})"
        for text, states in content_checks.items()
        for renderer, present in states.items()
        if not present
    ]
    if missing_text:
        raise ValueError(f"Required text is missing from renderer output: {', '.join(missing_text)}")

    states = {
        "docxGenerated": "PASS",
        "microsoftWordRendered": "PASS",
        "referenceRendererPassed": "NOT_RUN",
        "pixelPerfectEquality": "NOT_CLAIMED",
        "explicitPageBreak": "STRUCTURALLY_TESTED_SEPARATELY",
    }
    states.update(config.get("evidenceStates", {}))
    limitations = config.get("limitations", [
        "Measurements cover only the committed fixture and configured text anchors.",
        "Matching page count does not prove that a semantic page-break instruction was preserved.",
        "Browser and Word PDF outputs are evidence; neither PDF is the source representation.",
        "No pixel-perfect or cross-version Word fidelity claim is made.",
    ])
    evidence = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "fixture": config["fixture"],
        "scope": config["scope"],
        "states": states,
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
        "contentChecks": content_checks,
        "limitations": limitations,
    }
    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
