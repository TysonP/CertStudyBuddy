# 11 — Privacy and Copyright

## What's yours vs. what's the template's

| Asset | Owner | License | Committable? |
|---|---|---|---|
| This template's code, docs, example configs | TysonP + contributors | MIT | Yes (this is the public repo) |
| Your practice question PDFs | Original author (Examice, MeasureUp, etc.) | Their license | **No** — keep in `materials/` (gitignored) |
| Your score reports / screenshots | You | Personal | Only in a **private** repo |
| `study.db` (contains extracted question text) | Derivative of source material | Same as source | **No** for public repo; OK for private |
| Generated briefs/cheatsheets | Derivative work | Same as source | **No** for public repo; OK for private |
| `attempts` data | You | Personal | Only in a **private** repo |

## Defaults (set in `.gitignore`)
- `materials/*` — your practice PDFs stay local
- `*_failure_*.jpg/png`, `*_score_*.jpg/png` — score reports local
- `program/db/study.db` — DB stays local (contains question text)
- `program/images/*` — extracted diagrams local
- `program/briefs/day_*`, `program/cheatsheets/day_*`, `program/practice/day_*` — generated content local
- `progress/*` — your personal log stays local

## If you want to sync between your own machines
Make the repo **private**, then comment out the lines in `.gitignore` that exclude your DB/briefs/etc. The pattern everyone uses:

```gitignore
# Uncomment in PRIVATE repos to sync progress between machines:
# program/db/study.db
# program/briefs/day_*
# program/cheatsheets/day_*
# program/practice/day_*
# program/images/*
# progress/*
```

## Do NOT

- ❌ Commit practice questions to any public repo
- ❌ Commit other people's score reports, exam screenshots, or identifying info
- ❌ Redistribute extracted questions (e.g., Discord, Reddit, other public forums)
- ❌ Use CertStudyBuddy to build a public question-bank site — that's piracy

## Do

- ✅ Study with your own purchased/licensed materials
- ✅ Commit your tailored plan, decisions log, progress notes in your **private** repo
- ✅ Contribute back **starter cert configs** and **parsers** via PR — no questions attached
- ✅ Share this template itself (MIT licensed)

## If you believe your copyrighted material was committed to a public repo built on this template

Open an issue in the CertStudyBuddy repo with:
- The URL of the offending public repo
- The copyrighted source you own

We will reach out to the repo owner and/or file a DMCA takedown.

## Why we care

This template is designed to help individuals study effectively while **respecting the creators of practice materials**. Examice, MeasureUp, Whizlabs, and others invest significant effort producing quality question banks — their work deserves protection. The template gives you personal productivity superpowers without enabling piracy.

If every user of this template follows these rules, it remains a great gift to the learning community.
