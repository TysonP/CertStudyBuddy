"""Parser for Examice-style practice-question PDFs.

Examice format fingerprints:
  - Each question starts with a line "QUESTION N"
  - Options are single-letter lines (A, B, C, ...) followed by option text
  - The correct option has "CORRECT" in the right-column area
  - After all options: "SUGGESTED ANSWER" line followed by explanation paragraph
  - Pattern "The suggested answer is X." confirms the correct letter
"""
from __future__ import annotations

import re
import hashlib
import pathlib
from typing import List

try:
    import fitz  # PyMuPDF
except ImportError as e:
    fitz = None
    _IMPORT_ERR = e

from .base import BaseParser, ParseResult, ParsedQuestion, ParsedImage


class ExamicePdfParser(BaseParser):
    name = "examice_pdf"
    supports_extensions = (".pdf",)

    def parse(self, path: pathlib.Path) -> ParseResult:
        if fitz is None:
            raise RuntimeError(
                "pymupdf is required for ExamicePdfParser. Install with: pip install pymupdf"
            )

        doc = fitz.open(str(path))
        page_texts = [p.get_text() for p in doc]

        combined = ""
        page_offsets = []
        for i, t in enumerate(page_texts):
            page_offsets.append((i, len(combined)))
            combined += t + "\n"

        q_matches = list(re.finditer(r"(^|\n)QUESTION (\d+)\b", combined))

        def page_at(pos: int) -> int:
            current = 0
            for idx, start in page_offsets:
                if start <= pos:
                    current = idx
                else:
                    break
            return current

        questions: List[ParsedQuestion] = []
        warnings: List[str] = []

        for i, m in enumerate(q_matches):
            qnum = int(m.group(2))
            start = m.end()
            end = q_matches[i + 1].start() if i + 1 < len(q_matches) else len(combined)
            block = combined[start:end].strip()
            first_page = page_at(m.start())
            last_page = page_at(end - 1)

            stem, options, correct, explanation, qtype = self._parse_block(block)
            questions.append(ParsedQuestion(
                qnum=qnum,
                raw_text=block,
                stem=stem,
                question_type=qtype,
                options=options,
                correct_answer=correct,
                explanation=explanation,
                source_pages=f"{first_page+1}-{last_page+1}",
            ))

        # Build page -> qnum map (first question on page wins).
        page_to_qnum = {}
        for q in questions:
            pages = q.source_pages.split("-")
            first, last = int(pages[0]) - 1, int(pages[-1]) - 1
            for p in range(first, last + 1):
                page_to_qnum.setdefault(p, q.qnum)

        images: List[ParsedImage] = []
        seen = {}
        for pi in range(doc.page_count):
            page = doc[pi]
            for idx, img in enumerate(page.get_images(full=True)):
                xref = img[0]
                try:
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n > 4:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    data = pix.tobytes("png")
                    h = hashlib.md5(data).hexdigest()[:10]
                    qnum = page_to_qnum.get(pi, 0)
                    fname = f"q{qnum:03d}_p{pi+1}_{idx}_{h}.png"
                    if h not in seen:
                        seen[h] = fname
                        images.append(ParsedImage(
                            qnum=qnum, page=pi + 1, data=data,
                            width=pix.width, height=pix.height,
                            suggested_filename=fname,
                        ))
                    pix = None
                except Exception as e:
                    warnings.append(f"image extract error p{pi+1} idx{idx}: {e}")

        return ParseResult(
            questions=questions,
            images=images,
            source_path=str(path),
            parser_name=self.name,
            warnings=warnings,
        )

    # --- helpers ---

    @staticmethod
    def _detect_type(raw: str) -> str:
        low = raw.lower()
        if "hotspot" in low:
            return "hotspot"
        if "drag drop" in low or "drag and drop" in low:
            return "drag_drop"
        if "hot area" in low:
            return "hot_area"
        if "case study" in low:
            return "case_study"
        return "mcq"

    @staticmethod
    def _parse_block(block: str):
        opt_pat = re.compile(r"(?:^|\n)([A-G])\n", re.M)
        sugg = re.search(r"SUGGESTED ANSWER", block)
        main = block[: sugg.start()] if sugg else block
        explanation = block[sugg.end():].strip() if sugg else ""

        matches = list(opt_pat.finditer(main))
        options = []
        for i, m in enumerate(matches):
            letter = m.group(1)
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(main)
            text = main[start:end].strip()
            is_correct = 0
            if re.search(r"\bCORRECT\b", text):
                is_correct = 1
                text = re.sub(r"\bCORRECT\b", "", text).strip()
            options.append({"letter": letter, "text": text, "is_correct": is_correct})

        stem = main[: matches[0].start()].strip() if matches else main.strip()

        m2 = re.search(r"suggested answer is ([A-G])", explanation, re.I)
        answer_letter = m2.group(1).upper() if m2 else None
        correct_letters = [o["letter"] for o in options if o["is_correct"]]
        if answer_letter and answer_letter not in correct_letters:
            for o in options:
                o["is_correct"] = 1 if o["letter"] == answer_letter else 0
            correct_letters = [answer_letter]

        qtype = ExamicePdfParser._detect_type(block)
        return stem, options, ",".join(correct_letters), explanation, qtype
