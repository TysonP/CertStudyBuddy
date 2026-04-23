# 04 — Intake Flow

This is the conversational script an AI tool runs when a new user sets up CertStudyBuddy. Any AI with file-reading ability can follow it.

## Goal
Produce a tailored `program/plan.md` reflecting the user's certification, timeline, experience, and (if applicable) prior-attempt weaknesses.

## Prerequisites
- User has populated `config/cert.yml`.
- User has placed material(s) in `materials/`.
- `ingest.py` and `analyze_topics.py` have been run (or the AI runs them now).

## Script

### Step 1 — Confirm cert context
Read `config/cert.yml`. Confirm with the user:
> "I see you're studying for **{cert.code} — {cert.name}** ({cert.vendor}), passing score {cert.passing_score}/{cert.total_points}, {cert.exam_duration_minutes} minutes. Correct?"

If not, have the user edit `config/cert.yml` first.

### Step 2 — Check ingestion
Check that `program/db/study.db` exists and has questions:
```sql
SELECT COUNT(*) FROM questions;
SELECT domain, COUNT(*) FROM questions GROUP BY domain ORDER BY 2 DESC;
```
If empty, run `python program/analysis/ingest.py` and `python program/analysis/analyze_topics.py`.

Show the user the domain distribution from `program/analysis/topic_report.md`.

### Step 3 — Ask: target date and daily hours
> "What's your **target exam date**? And how many hours per day realistically can you study?"

Compute:
- Calendar days between now and exam → 1/3 reserved as buffer for "life days"
- Study days = calendar days − buffer
- Total hours = study days × daily hours

Suggest a day count. Example: "You have 22 calendar days. At 2.5 hr/day with 7 buffer days, that's 15 study days × 2.5 hr ≈ 38 hours total."

### Step 4 — Ask: baseline experience
Present 4 levels:
- New to this domain
- Some exposure but no certs
- Related-adjacent associate cert (e.g., AZ-104 for AZ-305)
- Senior / daily practitioner

Use this to skip or keep fundamentals content.

### Step 5 — Ask: prior attempt?
> "Have you taken this exam before? If yes, do you have a screenshot of the score report?"

If yes and score report provided (place in `materials/`):
- Read the image. Identify the weakest domains visually.
- **Over-weight** study time toward the weakest domain(s) vs. official exam weights.
- Record the rationale in `docs/07-decisions-log.md` (or analog in user's repo).

### Step 6 — Ask: focus-area preferences
> "Any specific topics you struggled with, or technologies you've never used hands-on?"

Capture and inject extra brief content for those.

### Step 7 — Propose the day-by-day plan
Show the user a table:
```
| Day | Focus | Hours |
```
Domain weighting =
- If prior-attempt score report exists → weakness-weighted
- Else → exam-outline-weighted

Include mock-exam days:
- Mid-program mini-mock (around day N/2)
- Full mock (day N-2)
- Final shorter mock (day N or N-1)

### Step 8 — Confirm and commit
If user approves:
1. Write `program/plan.md`.
2. Initialize SQL todos or other tracking.
3. Invite the user to start Day 1 when ready.

## Example intake questions (copy-paste friendly)

```
1. Target exam date?
2. Hours per day realistically (2-3 is sustainable; 4+ is burn-out risk)?
3. How many days per week can you study (rest of time = buffer)?
4. Your baseline: new / some exposure / adjacent associate / senior?
5. Prior attempt: yes/no? If yes, score report in materials/?
6. Specific weak topics or services you've never touched?
7. Strong areas where minimal review is fine?
```

## Outputs
- `program/plan.md` (the master schedule)
- A decisions-log entry explaining weight choices
- A todo list (SQL or equivalent) the AI uses to track progress
