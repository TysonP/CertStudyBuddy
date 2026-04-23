"""Parser base classes and factory.

A parser takes a source file and returns structured questions +
extracted images. All parsers implement `parse(path) -> ParseResult`.

To add a new parser:
  1. Create program/analysis/parsers/<name>.py that subclasses BaseParser
  2. Register it in PARSER_REGISTRY below
  3. Document it in docs/08-parsers.md
  4. Reference it by name in your cert.yml source_materials[].parser
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import abc
import pathlib


@dataclass
class ParsedQuestion:
    qnum: int
    raw_text: str
    stem: str = ""
    scenario: Optional[str] = None
    question_type: str = "mcq"  # mcq | hotspot | drag_drop | hot_area | case_study | scenario
    options: List[Dict[str, Any]] = field(default_factory=list)  # [{letter,text,is_correct}]
    correct_answer: str = ""     # e.g. "A" or "A,C"
    explanation: str = ""
    source_pages: str = ""       # e.g. "12-13"
    meta: Dict[str, Any] = field(default_factory=dict)  # parser-specific extras


@dataclass
class ParsedImage:
    qnum: int           # 0 if not yet linked to a question
    page: int           # 1-based
    data: bytes
    width: int = 0
    height: int = 0
    suggested_filename: Optional[str] = None


@dataclass
class ParseResult:
    questions: List[ParsedQuestion]
    images: List[ParsedImage]
    source_path: str
    parser_name: str
    warnings: List[str] = field(default_factory=list)


class BaseParser(abc.ABC):
    """All parsers must implement parse()."""

    name: str = "base"
    supports_extensions: tuple = ()

    @abc.abstractmethod
    def parse(self, path: pathlib.Path) -> ParseResult:
        ...


# ---- Registry ----
# Lazy imports so missing optional deps (e.g. python-docx) don't break everything.

def get_parser(name: str) -> BaseParser:
    name = (name or "").lower()
    if name in ("examice", "examice_pdf"):
        from .examice_pdf import ExamicePdfParser
        return ExamicePdfParser()
    if name in ("generic", "generic_pdf"):
        from .generic_pdf import GenericPdfParser
        return GenericPdfParser()
    if name in ("docx", "docx_parser"):
        from .docx_parser import DocxParser
        return DocxParser()
    if name in ("outline", "outline_pdf"):
        from .outline_pdf import OutlinePdfParser
        return OutlinePdfParser()
    raise ValueError(
        f"Unknown parser '{name}'. Known: examice_pdf, generic_pdf, docx_parser, outline_pdf.\n"
        f"Add a new parser in program/analysis/parsers/ and register in base.py."
    )
