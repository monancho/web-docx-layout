from __future__ import annotations

import argparse
import json
from pathlib import Path

import fitz


def main() -> None:
    parser = argparse.ArgumentParser(description="Render every PDF page to PNG.")
    parser.add_argument("input_pdf")
    parser.add_argument("output_directory")
    parser.add_argument("--dpi", type=int, default=144)
    args = parser.parse_args()

    input_pdf = Path(args.input_pdf).resolve()
    output_directory = Path(args.output_directory).resolve()
    output_directory.mkdir(parents=True, exist_ok=True)
    for stale in output_directory.glob("page-*.png"):
        stale.unlink()

    document = fitz.open(input_pdf)
    scale = args.dpi / 72
    pages = []
    for index, page in enumerate(document):
        output = output_directory / f"page-{index + 1}.png"
        page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).save(output)
        pages.append({
            "page": index + 1,
            "widthPt": round(page.rect.width, 2),
            "heightPt": round(page.rect.height, 2),
            "png": output.name,
        })
    print(json.dumps({"pageCount": len(pages), "pages": pages}, indent=2))


if __name__ == "__main__":
    main()
