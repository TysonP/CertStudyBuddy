"""Outline-only parser: extracts topic/weighting hints from an official vendor
exam-outline PDF. Does NOT produce ParsedQuestions — instead, its output is used
to populate/validate the domains section of cert.yml.

The actual outline parsing is intentionally thin and defers the semantic work
to an AI: we emit the raw text and let the user/AI update cert.yml.
"""
from __future__ import annotations

import pathlib
from typing import List

try:
    import fitz
except ImportError:
    fitz = None

from .base import BaseParser, ParseResult, ParsedQuestion


class OutlinePdfParser(BaseParser):
    name = "outline_pdf"
    supports_extensions = (".pdf",)

    def parse(self, path: pathlib.Path) -> ParseResult:
        if fitz is None:
            raise RuntimeError("pymupdf required. pip install pymupdf")
        doc = fitz.open(str(path))
        full_text = "\n".join(p.get_text() for p in doc)
        # Single "pseudo question" carrying the full outline for AI post-processing.
        pq = ParsedQuestion(
            qnum=1,
            raw_text=full_text,
            stem="[Outline PDF — not a practice question]",
            question_type="outline",
            meta={"is_outline": True},
        )
        warnings = [
            "OutlinePdfParser emitted raw outline text. Use it to validate the "
            "`domains` section of your cert.yml. It does NOT contribute practice "
            "questions to the bank."
        ]
        return ParseResult(
            questions=[pq], images=[], source_path=str(path),
            parser_name=self.name, warnings=warnings,
        )
