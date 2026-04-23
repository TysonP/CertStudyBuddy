"""Generic PDF parser — used when the source PDF does not match a known format.

This parser extracts page text and embedded images, but does NOT attempt to
auto-structure questions. Instead, it emits a single "raw" ParsedQuestion per
page-group so downstream tooling (AI) can post-process.

Typical use: let an AI (Clawpilot / Copilot / ChatGPT) read the extracted text
and structure questions into the DB via a one-time post-processing prompt.
"""
from __future__ import annotations

import hashlib
import pathlib
from typing import List

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

from .base import BaseParser, ParseResult, ParsedQuestion, ParsedImage


class GenericPdfParser(BaseParser):
    name = "generic_pdf"
    supports_extensions = (".pdf",)

    def parse(self, path: pathlib.Path) -> ParseResult:
        if fitz is None:
            raise RuntimeError(
                "pymupdf is required for GenericPdfParser. Install with: pip install pymupdf"
            )

        doc = fitz.open(str(path))
        questions: List[ParsedQuestion] = []
        images: List[ParsedImage] = []
        warnings: List[str] = []
        seen = {}

        # Treat every page as one pseudo-question so AI post-processing can split them.
        for pi, page in enumerate(doc):
            text = page.get_text().strip()
            if text:
                questions.append(ParsedQuestion(
                    qnum=pi + 1,
                    raw_text=text,
                    stem=text[:500],
                    question_type="unclassified",
                    source_pages=f"{pi+1}-{pi+1}",
                    meta={"needs_ai_structuring": True},
                ))

            for idx, img in enumerate(page.get_images(full=True)):
                xref = img[0]
                try:
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n > 4:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    data = pix.tobytes("png")
                    h = hashlib.md5(data).hexdigest()[:10]
                    fname = f"p{pi+1:03d}_{idx}_{h}.png"
                    if h not in seen:
                        seen[h] = fname
                        images.append(ParsedImage(
                            qnum=pi + 1, page=pi + 1, data=data,
                            width=pix.width, height=pix.height,
                            suggested_filename=fname,
                        ))
                    pix = None
                except Exception as e:
                    warnings.append(f"image extract p{pi+1} idx{idx}: {e}")

        warnings.append(
            "GenericPdfParser emitted raw-page questions. Run the AI post-processing prompt "
            "from docs/08-parsers.md to structure them into proper Q/A/options."
        )
        return ParseResult(
            questions=questions,
            images=images,
            source_path=str(path),
            parser_name=self.name,
            warnings=warnings,
        )
