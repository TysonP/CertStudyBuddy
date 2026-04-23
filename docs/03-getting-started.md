# 03 — Getting Started

Complete walkthrough for setting up your first cert study program.

## Step 1 — Clone and install

```powershell
git clone https://github.com/TysonP/CertStudyBuddy.git MyStudyKit
cd MyStudyKit
pip install -r requirements.txt
```

## Step 2 — Place your practice materials

Drop your files into `materials/`. Supported formats:
- Examice-style practice PDFs → use `examice_pdf` parser
- Generic practice PDFs → `generic_pdf` (AI-assisted)
- Microsoft Word (.docx) → `docx_parser`
- Vendor exam-outline PDFs → `outline_pdf` (topic weighting only)

Everything in `materials/` is **gitignored**.

## Step 3 — Create your `config/cert.yml`

Starter configs are in `config/examples/`:

```powershell
copy config\examples\az-305.yml config\cert.yml
```

Edit the file:
- Set `cert.code`, `cert.name`, `cert.passing_score`, `cert.total_points`.
- Review `domains[]`. Weights should sum to ~1.0. Pull these from the vendor's official exam outline.
- In `source_materials[]`, point `path:` at your file(s) in `materials/` and pick the right `parser`.
- If using Azure or AWS, point `tags_file:` at the provided example; otherwise omit it and let the AI generate a tag map during intake.

## Step 4 — Ingest your materials

```powershell
python program\analysis\ingest.py
python program\analysis\analyze_topics.py
```

You should see output like:
```
Ingested 245 questions, 256 images from 1 source(s)
Domain distribution:
  data                   73
  identity               77
  infra                  59
  bcdr                   30
  unclassified            6
```

If too many land in `unclassified`, extend your tag file (`config/examples/tags-*.yml`) with more keywords, then re-run ingest.

## Step 5 — Intake conversation with your AI

Open your AI chat tool (Clawpilot, GitHub Copilot Chat, ChatGPT, Claude, Gemini) in this workspace and paste the **Intake flow** prompt from [`docs/10-prompts-library.md`](10-prompts-library.md).

The AI will ask:
1. Your target exam date
2. Your daily study-hours budget
3. Your baseline experience
4. Whether you've attempted this exam before (score report → weakness-weighted plan)

Then it writes `program/plan.md` tailored to you.

## Step 6 — Study daily

Each day, say:
> *"Let's do Day N of my study plan."*

See [`docs/05-daily-workflow.md`](05-daily-workflow.md) for the full rhythm.

## Common issues

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: fitz` | `pip install pymupdf` |
| All Qs land in `unclassified` | Add more keywords to `tags-*.yml`, re-run ingest |
| Parser misreads option letters | Use `generic_pdf` parser and run AI post-processing |
| DB got corrupted | Delete `program/db/study.db`, re-run ingest (attempts will be lost unless you backup first) |
