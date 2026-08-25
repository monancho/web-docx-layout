from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("compare-layout.py")
REPOSITORY_ROOT = MODULE_PATH.parent.parent
SPEC = importlib.util.spec_from_file_location("compare_layout", MODULE_PATH)
assert SPEC and SPEC.loader
compare_layout = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(compare_layout)


class EvidenceValidationTests(unittest.TestCase):
    def test_nonempty_file_is_required(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.pdf"
            with self.assertRaisesRegex(ValueError, "does not exist"):
                compare_layout.require_nonempty_file(missing, "PDF")
            empty = Path(directory) / "empty.pdf"
            empty.touch()
            with self.assertRaisesRegex(ValueError, "is empty"):
                compare_layout.require_nonempty_file(empty, "PDF")

    def test_docx_requires_core_ooxml_parts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            invalid = Path(directory) / "invalid.docx"
            invalid.write_bytes(b"not a package")
            with self.assertRaisesRegex(ValueError, "not a ZIP/OOXML package"):
                compare_layout.validate_docx(invalid)

            valid = Path(directory) / "valid.docx"
            with zipfile.ZipFile(valid, "w") as package:
                package.writestr("[Content_Types].xml", "<Types/>")
                package.writestr("word/document.xml", "<w:document/>")
            self.assertEqual(compare_layout.validate_docx(valid), valid.resolve())

    def test_word_pass_requires_matching_native_metadata(self) -> None:
        pdf = Path("word.pdf")
        metadata = {
            "renderer": "Microsoft Word",
            "version": "16.0",
            "automationProcessIdentified": True,
            "pageCount": 2,
            "pageWidthPt": 595.2,
            "pageHeightPt": 841.8,
            "marginTopPt": 56.65,
            "marginRightPt": 56.65,
            "marginBottomPt": 56.65,
            "marginLeftPt": 56.65,
            "output": "word.pdf",
        }
        compare_layout.validate_word_metadata(metadata, pdf, 2)
        with self.assertRaisesRegex(ValueError, "does not identify Microsoft Word"):
            compare_layout.validate_word_metadata({**metadata, "renderer": "LibreOffice"}, pdf, 2)
        with self.assertRaisesRegex(ValueError, "page count"):
            compare_layout.validate_word_metadata({**metadata, "pageCount": 1}, pdf, 2)

    def test_anchor_configuration_requires_unique_valid_entries(self) -> None:
        compare_layout.validate_anchor_config({
            "anchors": [{"name": "title", "text": "Title", "page": 1}],
            "evidenceStates": {"explicitPageBreak": "NOT_PRESENT"},
            "limitations": ["Fixture-scoped evidence."],
        })
        with self.assertRaisesRegex(ValueError, "unique"):
            compare_layout.validate_anchor_config({"anchors": [
                {"name": "title", "text": "One", "page": 1},
                {"name": "title", "text": "Two", "page": 1},
            ]})
        with self.assertRaisesRegex(ValueError, "evidenceStates"):
            compare_layout.validate_anchor_config({
                "anchors": [{"name": "title", "text": "Title", "page": 1}],
                "evidenceStates": {"invalid": True},
            })

    def test_bilingual_readme_numbers_match_committed_evidence(self) -> None:
        evidence = json.loads((REPOSITORY_ROOT / "evidence" / "comparison.json").read_text(encoding="utf-8"))
        expected_claims = (
            f'{evidence["pageCount"]["web"]} / {evidence["pageCount"]["word"]}',
            f'{evidence["pageGeometry"]["maxWidthDeltaPt"]:.2f} pt',
            f'{evidence["pageGeometry"]["maxHeightDeltaPt"]:.2f} pt',
            f'{evidence["anchorComparison"]["maxAbsoluteDeltaPt"]["x"]:.2f} pt',
            f'{evidence["anchorComparison"]["maxAbsoluteDeltaPt"]["y"]:.2f} pt',
        )
        self.assertEqual(evidence["states"]["docxGenerated"], "PASS")
        self.assertEqual(evidence["states"]["microsoftWordRendered"], "PASS")
        for readme_name in ("README.md", "README.en.md"):
            readme = (REPOSITORY_ROOT / readme_name).read_text(encoding="utf-8")
            for claim in expected_claims:
                self.assertIn(claim, readme, f"{readme_name} is missing evidence value: {claim}")

    def test_bilingual_readme_records_renderer_led_page_flow(self) -> None:
        evidence = json.loads((REPOSITORY_ROOT / "evidence" / "page-flow-comparison.json").read_text(encoding="utf-8"))
        expected_page_count = f'{evidence["pageCount"]["web"]} / {evidence["pageCount"]["word"]}'
        self.assertEqual(evidence["states"]["explicitPageBreak"], "NOT_PRESENT")
        self.assertEqual(evidence["states"]["microsoftWordRendered"], "PASS")
        self.assertFalse(evidence["pageCount"]["match"])
        for readme_name in ("README.md", "README.en.md"):
            readme = (REPOSITORY_ROOT / readme_name).read_text(encoding="utf-8")
            self.assertIn(expected_page_count, readme)
            self.assertIn("page-flow-comparison.json", readme)


if __name__ == "__main__":
    unittest.main()
