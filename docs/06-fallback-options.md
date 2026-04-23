# 06 — Fallback Options (no single AI tool required)

CertStudyBuddy is intentionally AI-tool-agnostic. Everything the AI produces is plain markdown or SQLite — readable forever, by any tool.

## Works with any of these

| AI tool | Where to run it |
|---|---|
| **Clawpilot** | Open in the workspace; it reads the repo directly. |
| **GitHub Copilot Chat** (VS Code) | Open repo in VS Code + SQLite Viewer extension. |
| **ChatGPT / Claude.ai / Gemini** (web) | Upload the current day's `briefs/day_NN/*.md`, `plan.md`, and `progress/attempts.md`. Paste questions inline. |
| **Local LLMs** (Ollama, LM Studio) | Feed context files via shell pipe; same prompts work. |

## Core resilience principles

1. **Markdown beats databases for human-readable content.** Plan, briefs, cheatsheets, practice — all markdown. Your eyes are the ultimate fallback tool.
2. **SQLite beats custom formats for structured data.** 20+ years of tooling, every language has a driver.
3. **No proprietary APIs.** The template doesn't call any AI service directly. AI tools consume the files; files are authoritative.

## If the AI is totally unavailable

- Read the day's briefs yourself.
- Do the practice worksheet.
- Grade from `answer_key.md`.
- Record your attempts manually in `progress/attempts.md`.

You'd lose adaptive coaching but keep the plan structure. Practice drill still works.

## Optional: standalone HTML quiz app

A future addition: `program/quiz-app/index.html` — a single static page that loads `study.db` via sql.js (browser-embedded SQLite) and lets you drill questions with zero backend. Contributions welcome; see issue tracker.

## Portability test

Try this thought experiment: *"If I had only a ZIP of this repo on a USB stick and a plain text editor, could I still study effectively?"*

Answer for this template: **Yes.** That's the design target.
