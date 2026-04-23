# 05 — Daily Workflow

Every study day has three phases. Total: ~2-3 hours.

## Phase 1 — Offline Read (~45-75 min)
**Where:** anywhere. No AI needed.

1. Open `program/briefs/day_NN/README.md`.
2. Read the 2-4 concept briefs (ELI15 style).
3. Review `program/cheatsheets/day_NN.md`.

## Phase 2 — Interactive Practice (~60-75 min)
**Where:** at a device with your AI tool open.

Say to the AI:
> *"I've read Day N briefs. Let's start practice."*

The AI will:
1. Walk through 2-3 worked examples (showing how to decode scenarios).
2. Quiz you on 10-15 questions tagged to today's topic.
3. Explain each answer, correct or not.
4. Log attempts into `program/db/study.db::attempts`.

Alternative: open `program/practice/day_NN/worksheet.md`, self-grade from `answer_key.md`.

## Phase 3 — Wrap & Commit (~10-15 min)

> *"Wrap up Day N — commit progress and push."*

The AI appends a session summary to `progress/attempts.md`, commits, and pushes.

## When life gets in the way

| Situation | Action |
|---|---|
| Skipped a day | Nothing — days are numbered, not dated. Just continue. |
| Less time available | Trim Phase 2 (fewer Qs), don't skip Phase 1. |
| More time available | Ask for extra practice on a weak topic. |
| 3+ day gap | Ask for a warm-start review before resuming. |

## Mock exam days
Plan should include 2-3 mock days at moderate intensity (3 hr):
1. Timed, uncoached questions.
2. Post-mock detailed review of every miss.
3. Weak topics auto-queued for the next day.

## Exam-day morning
- Review cheatsheets only (not briefs — too dense).
- 20-min skim of your miss log in `progress/attempts.md`.
- Don't study in the last hour. Eat. Hydrate. Show up rested.
