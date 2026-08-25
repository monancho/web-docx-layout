from __future__ import annotations

import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("compare-layout.py")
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
        compare_layout.validate_anchor_config({"anchors": [{"name": "title", "text": "Title", "page": 1}]})
        with self.assertRaisesRegex(ValueError, "unique"):
            compare_layout.validate_anchor_config({"anchors": [
                {"name": "title", "text": "One", "page": 1},
                {"name": "title", "text": "Two", "page": 1},
            ]})


if __name__ == "__main__":
    unittest.main()
