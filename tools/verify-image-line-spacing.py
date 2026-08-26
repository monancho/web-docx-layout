from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import fitz

BLUE = (31, 78, 121)
ORANGE = (217, 119, 6)


def close_to(actual: tuple[int, int, int], expected: tuple[int, int, int], tolerance: int = 35) -> bool:
    return max(abs(actual[index] - expected[index]) for index in range(3)) <= tolerance


def inspect(pdf_path: Path) -> dict:
    document = fitz.open(pdf_path)
    images = []
    for page_number, page in enumerate(document, start=1):
        for info in page.get_image_info():
            box = fitz.Rect(info["bbox"])
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=box, colorspace=fitz.csRGB, alpha=False)
            colored = 0
            total = pixmap.width * pixmap.height
            for y in range(pixmap.height):
                for x in range(pixmap.width):
                    pixel = tuple(pixmap.pixel(x, y)[:3])
                    if close_to(pixel, BLUE) or close_to(pixel, ORANGE):
                        colored += 1
            samples = {}
            for name, x_ratio, y_ratio, expected in (
                ("blue-upper", 0.25, 0.25, BLUE),
                ("blue-lower", 0.25, 0.75, BLUE),
                ("orange-upper", 0.75, 0.25, ORANGE),
                ("orange-lower", 0.75, 0.75, ORANGE),
            ):
                x = round(x_ratio * (pixmap.width - 1))
                y = round(y_ratio * (pixmap.height - 1))
                actual = tuple(pixmap.pixel(x, y)[:3])
                samples[name] = {"expected": list(expected), "actual": list(actual), "matched": close_to(actual, expected)}
            images.append({
                "page": page_number,
                "widthPt": round(box.width, 3),
                "heightPt": round(box.height, 3),
                "coloredCoverage": round(colored / total, 4),
                "samples": samples,
            })
    document.close()
    return {"sha256": hashlib.sha256(pdf_path.read_bytes()).hexdigest(), "images": images}


def load_metadata(path: Path, renderer: str) -> dict:
    metadata = json.loads(path.read_text(encoding="utf-8-sig"))
    if metadata.get("renderer") != renderer or not metadata.get("version"):
        raise ValueError(f"Unexpected renderer metadata: {path}")
    if renderer == "Microsoft Word" and not metadata.get("automationProcessIdentified"):
        raise ValueError(f"Word process ownership missing: {path}")
    return metadata


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--web-pdf", type=Path, required=True)
    parser.add_argument("--exact-pdf", type=Path, required=True)
    parser.add_argument("--auto-pdf", type=Path, required=True)
    parser.add_argument("--web-metadata", type=Path, required=True)
    parser.add_argument("--exact-metadata", type=Path, required=True)
    parser.add_argument("--auto-metadata", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    web = inspect(args.web_pdf)
    exact = inspect(args.exact_pdf)
    auto = inspect(args.auto_pdf)
    web_metadata = load_metadata(args.web_metadata, "Microsoft Edge headless print")
    exact_metadata = load_metadata(args.exact_metadata, "Microsoft Word")
    auto_metadata = load_metadata(args.auto_metadata, "Microsoft Word")
    checks = {
        "oneImageEach": all(len(result["images"]) == 1 for result in (web, exact, auto)),
        "webVisible": len(web["images"]) == 1 and web["images"][0]["coloredCoverage"] >= 0.75,
        "inheritedExactClips": len(exact["images"]) == 1 and exact["images"][0]["coloredCoverage"] <= 0.35,
        "explicitAutoVisible": len(auto["images"]) == 1 and auto["images"][0]["coloredCoverage"] >= 0.75 and all(sample["matched"] for sample in auto["images"][0]["samples"].values()),
        "physicalSize": all(len(result["images"]) == 1 and abs(result["images"][0]["widthPt"] - 113.386) <= 1.5 and abs(result["images"][0]["heightPt"] - 56.693) <= 1.5 for result in (web, exact, auto)),
    }
    report = {
        "schemaVersion": "image-line-spacing-evidence/v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "renderers": {"web": web_metadata, "inheritedExact": exact_metadata, "explicitAuto": auto_metadata},
        "measurements": {"web": web, "inheritedExact": exact, "explicitAuto": auto},
        "checks": checks,
        "claim": "Inherited exact body line spacing clips the tested inline image in Word; an explicit auto line rule preserves it for this fixture and renderer version.",
        "claimsNotMade": ["arbitrary DOCX compatibility", "all image formats", "all Word versions", "pixel-perfect Web/Word equivalence"],
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Inline image line-spacing evidence: {report['status']}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
