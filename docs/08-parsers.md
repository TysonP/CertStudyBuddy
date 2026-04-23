# 08 — Parsers

CertStudyBuddy uses a pluggable parser system so you can ingest practice materials from any source format.

## Included parsers

| Name | Extensions | When to use |
|---|---|---|
| `examice_pdf` | `.pdf` | Examice-style PDFs (`QUESTION N`, `CORRECT`, `SUGGESTED ANSWER`). |
| `generic_pdf` | `.pdf` | Any PDF that isn't Examice-structured. Emits raw per-page text for AI post-processing. |
| `docx_parser` | `.docx` | Word documents with `Question N`, `A.`/`B.` options, `Answer: X`. |
| `outline_pdf` | `.pdf` | Official vendor exam outlines — extracts text only, for verifying cert.yml domains. |

## Picking a parser

In `config/cert.yml`:
```yaml
source_materials:
  - type: practice_pdf
    parser: examice_pdf         # or generic_pdf, docx_parser
    path: materials/questions.pdf
```

## Adding a new parser

### 1. Create `program/analysis/parsers/<name>.py`
Subclass `BaseParser`, implement `parse(path) -> ParseResult`.

Minimal template:
```python
import pathlib
from .base import BaseParser, ParseResult, ParsedQuestion, ParsedImage

class MyParser(BaseParser):
    name = "my_parser"
    supports_extensions = (".pdf",)

    def parse(self, path: pathlib.Path) -> ParseResult:
        questions = []
        images = []
        # ... your parsing logic ...
        return ParseResult(
            questions=questions,
            images=images,
            source_path=str(path),
            parser_name=self.name,
        )
```

### 2. Register in `parsers/base.py::get_parser`
```python
if name in ("my_parser",):
    from .my_parser import MyParser
    return MyParser()
```

### 3. Reference it in `config/cert.yml`
```yaml
source_materials:
  - parser: my_parser
    path: materials/mysource.pdf
```

### 4. Document it
Add a row to the table at the top of this doc.

## Handling unstructured PDFs with AI

The `generic_pdf` parser is intentionally dumb — it just extracts text and images per page. To structure that into proper questions, use this prompt with any AI (paste into the chat after ingestion):

```
Read program/db/study.db. For each row in `questions` where parser='generic_pdf',
the raw_text field contains one PDF page. Many pages contain 1+ practice
questions with options and an answer, but they aren't structured.

For each page, identify:
 - question stem
 - options (letter + text)
 - correct letter(s)
 - explanation (if present)

Then UPDATE the questions row with the structured fields, and INSERT
corresponding rows into the `options` table. Drop any page that isn't a
question (TOC, cover page, etc.).

Log what you did to program/analysis/generic_pdf_structuring.md.
```

## Parser tips
- **Warnings over crashes.** If something can't be parsed, add a warning string and continue. Ingestion should never abort mid-file.
- **Deduplicate images.** Hash each image's bytes; skip duplicates. The provided parsers do this with MD5.
- **Preserve source location.** Always set `source_pages` so users can find the original page when reviewing.
- **Zero-dependency where possible.** If your parser needs an exotic library, document it clearly.
