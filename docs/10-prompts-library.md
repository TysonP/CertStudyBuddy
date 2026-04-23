# 10 — Prompts Library

Copy-paste prompts for any AI tool to drive CertStudyBuddy.

---

## 🟢 First-time intake

```
I'm setting up CertStudyBuddy for a new exam.
1. Read config/cert.yml to understand the exam I'm studying.
2. Read docs/04-intake-flow.md to understand the intake script.
3. Check program/db/study.db. If empty, prompt me to run ingest.py.
4. Run the intake flow: ask me target exam date, daily hours, baseline,
   prior-attempt status, and focus areas.
5. Produce program/plan.md tailored to my answers.
6. Over-weight weak domains from any prior-attempt score report.
Use ELI15 language where I need concepts explained.
```

## 🟢 Resume daily study

```
Let's resume my study program. Read config/cert.yml, program/plan.md, and
progress/attempts.md (or the attempts table in program/db/study.db). Tell me
what day I'm on and how I performed on the last session. Ask if I'm ready for
today's Phase 1 (offline read) or Phase 2 (interactive practice).
```

## 🟢 Generate Day N materials

```
Generate Day N materials for my cert.
1. Read config/cert.yml for domains and my plan from program/plan.md.
2. Query study.db for questions matching today's topic; exclude those I
   already attempted correctly; prefer those I missed previously.
3. Create program/briefs/day_NN/README.md + 2-4 concept briefs in ELI15
   style tied to the questions.
4. Create program/cheatsheets/day_NN.md (1-page decision tree).
5. Create program/practice/day_NN/worksheet.md + answer_key.md with 10-15
   questions.
For each concept brief include: what it is, why it matters, 3 "use this"
red flags, 3 "don't use this" red flags, one common gotcha.
```

## 🟢 Interactive practice

```
Interactive practice for Day N. Pull ~12 questions from study.db scoped to
today's topic (favor unseen; include 2-3 previous misses). Present one at
a time. Wait for my answer. After each: correct/incorrect, ELI15
explanation, what the question tests, a rule of thumb. Log every attempt
to the attempts table with day=N and session_label='day<N>-practice'.
```

## 🟢 Mock exam

```
Run mock exam for Day N. Pick Q questions mirroring exam domain weights.
Use a 1.5-min-per-question pace. No coaching during. After I finish:
deep-dive every miss, queue weak topics for the next day, log attempts
with session_label='day<N>-mock'.
```

## 🟢 Targeted remediation

```
Query attempts in study.db to find my 3-5 weakest topic areas. Generate
a ~30-min drill: brief refresher + 5-8 extra questions per weak topic,
with explanations that reference my specific past misses.
```

## 🟢 Wrap and sync

```
Wrap up Day N. Append a summary to progress/attempts.md (date, coverage,
score, flagged topics). git add -A, commit with a clear message, and push.
```

## 🟢 Post-gap warm-start

```
I've been away for N days. Summarize what I covered, then generate a
~20-min warm-start review before I resume Day X: top 3 weak concepts,
5 quick-fire review questions, a cheat sheet of hot gotchas.
```

---

## 🔵 For GitHub Copilot Chat (VS Code)

```
I'm using CertStudyBuddy in this workspace to study for a cert exam.
1. Read docs/01-overview.md, docs/04-intake-flow.md, docs/05-daily-workflow.md
2. Read config/cert.yml and program/plan.md
3. Query program/db/study.db for my progress
4. Orient yourself and tell me what I should do next.
```

## 🔵 For ChatGPT / Claude.ai / Gemini (web)

Upload these files into the chat:
- `config/cert.yml`
- `program/plan.md`
- Current day's `program/briefs/day_NN/*.md`
- `progress/attempts.md` or a CSV export of the `attempts` table

Then paste:
```
This repo is my cert study program. I'm studying [cert code] and on Day [N].
I'll paste questions inline for you to coach me through. For each question:
1. Tell me what it's really testing (underlying tradeoff).
2. Eliminate wrong options and explain why.
3. Reveal the right answer + why.
4. Give me a 1-sentence rule of thumb for similar questions.
ELI15 style. My baseline is [baseline].
```

---

## 💡 Prompting tips

- Always ground the AI in the repo files first — reduces hallucination.
- Ask for ELI15 + scenario-decoding framing, not feature lists.
- Always request "red-flag phrases" (use/don't-use triggers).
- After every miss, ask: *"What rule of thumb would have gotten me this right?"* Build your own heuristics library over time.
