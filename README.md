# CertStudyBuddy 🎓

**A reusable template for building AI-coached, personalized study programs for any certification exam.**

Clone this repo, drop in your practice questions, answer a few setup questions, and get a tailored multi-day study program with:

- 📚 ELI15 concept briefs generated for each day's topics
- 🧩 Daily cheatsheets (1-page decision trees)
- 📝 Practice worksheets with answer keys
- 🎯 Interactive coaching via any AI tool (Clawpilot, GitHub Copilot, ChatGPT, Claude, Gemini)
- 🧠 SQLite-backed attempt tracking so weak topics resurface
- 📱 Everything offline-readable — study on any device
- 🔒 Copyrighted practice material stays local (gitignored by default)

Originally built for Microsoft AZ-305; designed to generalize to any certification.

---

## 🚀 Quick start

### 1. Clone & install prerequisites
```powershell
git clone https://github.com/TysonP/CertStudyBuddy.git MyStudyKit
cd MyStudyKit
pip install -r requirements.txt
```

Required: Git, Python 3.9+, any AI chat tool (Clawpilot / Copilot / ChatGPT / Claude / Gemini).

### 2. Drop your practice materials into `materials/`
```
materials/
├── my_practice_questions.pdf    ← your practice bank
├── prior_score_report.jpg       ← optional: previous failure screenshot
└── exam_outline.pdf             ← optional: official vendor outline
```
These files are **gitignored by default**. They stay on your machine.

### 3. Copy a starter config and edit
```powershell
copy config\examples\az-305.yml config\cert.yml
```
Edit `config/cert.yml` to match your exam (code, passing score, domains, weights).

Starter configs provided: `az-305`, `az-104`, `aws-saa`, `security-plus`, `pmp` (more welcome via PR).

### 4. Open your AI tool in this workspace and say:
> *"Let's set up my study plan."*

The AI will run the intake flow from [`docs/intake-flow.md`](docs/intake-flow.md):
1. Confirm which cert (reads `config/cert.yml`)
2. Ask your target exam date and daily hours
3. Ask your baseline experience
4. Ask if you have a prior attempt (score report → tailored weighting)
5. Ingest your materials into `program/db/study.db`
6. Generate `program/plan.md` tailored to you

### 5. Study daily
Each day, say:
> *"Let's do Day N of my study plan."*

The AI generates the day's briefs/cheatsheet/practice worksheet, walks you through the offline read, then runs interactive quiz practice.

---

## 📚 Documentation

| Doc | Purpose |
|---|---|
| [`docs/01-overview.md`](docs/01-overview.md) | What this is, who it's for, design principles |
| [`docs/02-architecture.md`](docs/02-architecture.md) | File layout, data flow, extension points |
| [`docs/03-getting-started.md`](docs/03-getting-started.md) | Full setup walkthrough for your first cert |
| [`docs/04-intake-flow.md`](docs/04-intake-flow.md) | The conversational setup script the AI runs |
| [`docs/05-daily-workflow.md`](docs/05-daily-workflow.md) | The 3-phase daily study rhythm |
| [`docs/06-fallback-options.md`](docs/06-fallback-options.md) | Using any AI tool (not just Clawpilot) |
| [`docs/07-db-schema.md`](docs/07-db-schema.md) | SQLite schema + query recipes |
| [`docs/08-parsers.md`](docs/08-parsers.md) | How to add a parser for a new source format |
| [`docs/09-adding-certs.md`](docs/09-adding-certs.md) | How to contribute a new starter cert config |
| [`docs/10-prompts-library.md`](docs/10-prompts-library.md) | Copy-paste prompts for any AI tool |
| [`docs/11-privacy-and-copyright.md`](docs/11-privacy-and-copyright.md) | What's yours vs. the template's; copyright guidance |

## 🧩 Supported source formats

Pluggable parsers live in `program/analysis/parsers/`:

| Format | Parser | Status |
|---|---|---|
| Examice-style practice PDFs | `examice_pdf.py` | ✅ |
| Generic PDFs (LLM-assisted extraction) | `generic_pdf.py` | ✅ |
| Microsoft Word (.docx) | `docx_parser.py` | ✅ |
| Vendor outline PDFs (topic weighting only) | `outline_pdf.py` | ✅ |
| MeasureUp / Whizlabs / etc. | — | Contributions welcome |

See [`docs/08-parsers.md`](docs/08-parsers.md) to add one.

## 🔒 Privacy & copyright

- **Practice materials are yours.** They go in `materials/` which is gitignored.
- **Your progress is yours.** `study.db` and `progress/` are gitignored by default — enable syncing only in a **private** repo.
- **This template is MIT-licensed.** Your practice materials are not. Do not redistribute copyrighted questions.
- See [`docs/11-privacy-and-copyright.md`](docs/11-privacy-and-copyright.md) for the full guidance.

## 🙌 Contributing

- New parser for a practice-source format
- Starter `cert.yml` for a new certification
- Improvements to the intake flow or prompts library

Open a PR. Keep PRs free of copyrighted practice questions.

## 📜 License

[MIT](LICENSE) for the template code and docs. Your materials keep their original license.
