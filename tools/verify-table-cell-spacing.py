from __future__ import annotations

import argparse
import json
from pathlib import Path

import pdfplumber


def merge_nearby(values: list[float], threshold: float = 1.1) -> list[float]:
    groups: list[list[float]] = []
    for value in sorted(values):
        if not groups or value - groups[-1][-1] > threshold:
            groups.append([value])
        else:
            groups[-1].append(value)
    return [round(sum(group) / len(group), 3) for group in groups]


def measure(path: Path) -> dict:
    with pdfplumber.open(path) as document:
        page = document.pages[0]
        anchor_names = {"Priority", "Status", "Product", "Reviewed", "Delivery", "In"}
        anchors = [word for word in page.extract_words() if word["text"] in anchor_names]
        if len(anchors) != 6:
            raise ValueError(f"Expected six table anchors in {path}, got {len(anchors)}")
        region_top = min(float(word["top"]) for word in anchors) - 25
        region_bottom = max(float(word["bottom"]) for word in anchors) + 25
        vertical = [rect for rect in page.rects if float(rect["width"]) <= 2 and float(rect["height"]) >= 10 and float(rect["bottom"]) >= region_top and float(rect["top"]) <= region_bottom]
        horizontal = [rect for rect in page.rects if float(rect["height"]) <= 1.1 and float(rect["width"]) >= 100 and float(rect["bottom"]) >= region_top and float(rect["top"]) <= region_bottom]
        x = merge_nearby([float(rect[key]) for rect in vertical for key in ("x0", "x1")])
        y = merge_nearby([float(rect[key]) for rect in horizontal for key in ("top", "bottom")])
        if len(x) != 3 or len(y) != 4:
            raise ValueError(f"Unexpected table grid in {path}: x={x}, y={y}")
        heights = [round(y[index + 1] - y[index], 3) for index in range(3)]
        widths = [round(x[index + 1] - x[index], 3) for index in range(2)]
        return {"pageCount": len(document.pages), "outerWidthPt": round(x[-1] - x[0], 3), "columnWidthsPt": widths, "rowHeightsPt": heights, "meanRowHeightPt": round(sum(heights) / 3, 3), "gridXPt": x, "gridYPt": y}


def metadata(path: Path, renderer: str) -> dict:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if value.get("renderer") != renderer or not value.get("version"):
        raise ValueError(f"Unexpected renderer metadata: {path}")
    if renderer == "Microsoft Word" and not value.get("automationProcessIdentified"):
        raise ValueError(f"Word process ownership missing: {path}")
    return value


def main() -> int:
    parser = argparse.ArgumentParser()
    for name in ("web-pdf", "inherited-pdf", "corrected-pdf", "web-metadata", "inherited-metadata", "corrected-metadata", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    web = measure(args.web_pdf)
    inherited = measure(args.inherited_pdf)
    corrected = measure(args.corrected_pdf)
    versions = {
        "web": metadata(args.web_metadata, "Microsoft Edge headless print"),
        "inherited": metadata(args.inherited_metadata, "Microsoft Word"),
        "corrected": metadata(args.corrected_metadata, "Microsoft Word"),
    }
    inherited_delta = [round(abs(left - right), 3) for left, right in zip(web["rowHeightsPt"], inherited["rowHeightsPt"])]
    corrected_delta = [round(abs(left - right), 3) for left, right in zip(web["rowHeightsPt"], corrected["rowHeightsPt"])]
    checks = {
        "inheritedBlockSpacingInflatesRows": min(inherited_delta) >= 15,
        "zeroCellBlockSpacingMatchesRows": max(corrected_delta) <= 2,
        "correctedOuterWidth": abs(web["outerWidthPt"] - corrected["outerWidthPt"]) <= 1.5,
        "correctedColumns": max(abs(left - right) for left, right in zip(web["columnWidthsPt"], corrected["columnWidthsPt"])) <= 1.5,
    }
    report = {
        "schemaVersion": "table-cell-spacing-evidence/v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "renderers": versions,
        "measurements": {"web": web, "inheritedBlockSpacing": inherited, "zeroCellBlockSpacing": corrected},
        "rowHeightDeltasPt": {"inheritedVsWeb": inherited_delta, "correctedVsWeb": corrected_delta},
        "checks": checks,
        "claim": "For this fixture and renderer versions, applying outer block before/after spacing inside each Word table-cell paragraph inflates every row; preserving the same exact line height and cell margins while setting cell-paragraph before/after to zero aligns row geometry within the frozen tolerance.",
        "claimsNotMade": ["arbitrary table fidelity", "automatic column sizing", "all Word versions", "pixel-perfect Web/Word equivalence"],
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Table cell spacing evidence: {report['status']}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
