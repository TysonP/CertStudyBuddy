"""DOCX parser — reads questions from Microsoft Word documents.

Expected structure (loose):
  - Question headings or numbered paragraphs like "Question 1", "Q1.", "1."
  - Options with leading letter: "A.", "A)", "A:"
  - Answer line: "Answer: B" or "Correct: B"
  - Explanation paragraph immediately following
  - Embedded images are extracted from the .docx package

Missing structures degrade gracefully; unparsed text lands in `raw_text`.
"""
from __future__ import annotations

import pathlib
import re
import zipfile
import hashlib
from typing import List

try:
    from docx import Document  # python-docx
except ImportError:
    Document = None

from .base import BaseParser, ParseResult, ParsedQuestion, ParsedImage

Q_START_RE = re.compile(r"^\s*(?:Question\s+(\d+)|Q(\d+)[\.\)]|(\d+)[\.\)])\b", re.I)
OPT_RE = re.compile(r"^\s*([A-G])[\.\)\:]\s*(.+)", re.I)
ANSWER_RE = re.compile(r"^\s*(?:Answer|Correct(?:\s+answer)?)\s*[:\-]\s*([A-G](?:\s*,\s*[A-G])*)", re.I)


class DocxParser(BaseParser):
    name = "docx_parser"
    supports_extensions = (".docx",)

    def parse(self, path: pathlib.Path) -> ParseResult:
        if Document is None:
            raise RuntimeError("python-docx is required. Install with: pip install python-docx")

        doc = Document(str(path))
        paragraphs = [p.text for p in doc.paragraphs]
        questions: List[ParsedQuestion] = []
        images: List[ParsedImage] = []
        warnings: List[str] = []

        current = None  # accumulating question

        def flush():
            if current:
                questions.append(current)

        for line in paragraphs:
            m = Q_START_RE.match(line)
            if m:
                flush()
                qnum = int(next(g for g in m.groups() if g))
                current = ParsedQuestion(
                    qnum=qnum, raw_text=line, stem=line.strip(),
                    question_type="mcq", options=[], correct_answer="", explanation="",
                )
                continue
            if current is None:
                continue
            current.raw_text += "\n" + line
            om = OPT_RE.match(line)
            if om:
                letter = om.group(1).upper()
                current.options.append({
                    "letter": letter, "text": om.group(2).strip(), "is_correct": 0,
                })
                continue
            am = ANSWER_RE.match(line)
            if am:
                letters = [l.strip().upper() for l in am.group(1).split(",")]
                current.correct_answer = ",".join(letters)
                for o in current.options:
                    o["is_correct"] = 1 if o["letter"] in letters else 0
                continue
            # Anything else becomes stem extension or explanation
            if current.correct_answer:
                current.explanation = (current.explanation + "\n" + line).strip()
            elif not current.options:
                current.stem = (current.stem + "\n" + line).strip()
        flush()

        # Extract images from the docx package directly
        try:
            with zipfile.ZipFile(str(path)) as z:
                seen = {}
                for name in z.namelist():
                    if name.startswith("word/media/"):
                        data = z.read(name)
                        h = hashlib.md5(data).hexdigest()[:10]
                        ext = pathlib.Path(name).suffix or ".png"
                        fname = f"docx_{h}{ext}"
                        if h not in seen:
                            seen[h] = fname
                            images.append(ParsedImage(
                                qnum=0, page=0, data=data,
                                suggested_filename=fname,
                            ))
        except Exception as e:
            warnings.append(f"docx image extract error: {e}")

        return ParseResult(
            questions=questions,
            images=images,
            source_path=str(path),
            parser_name=self.name,
            warnings=warnings,
        )
