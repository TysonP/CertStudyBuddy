# 07 — Database Schema

SQLite: `program/db/study.db`. Inspect with DB Browser for SQLite, VS Code SQLite Viewer, or the `sqlite3` CLI.

## Tables

### `cert_meta` — cert metadata snapshot
| Column | Type |
|---|---|
| `key` | TEXT PK |
| `value` | TEXT (JSON) |

### `domains` — from `config/cert.yml`
| Column | Type |
|---|---|
| `id` | TEXT PK |
| `name` | TEXT |
| `exam_weight` | REAL |

### `questions` — parsed from practice materials
| Column | Type | Notes |
|---|---|---|
| `qnum` | INTEGER PK | |
| `source_file` | TEXT | Where this question came from |
| `parser` | TEXT | Which parser produced it |
| `raw_text` | TEXT | Full unprocessed block |
| `scenario` | TEXT | Case-study shared scenario, if any |
| `stem` | TEXT | Question text before options |
| `question_type` | TEXT | `mcq`, `hotspot`, `drag_drop`, `hot_area`, `case_study`, `unclassified` |
| `correct_answer` | TEXT | Letter(s) |
| `explanation` | TEXT | |
| `domain` | TEXT | Matches `domains.id` |
| `topics` | TEXT | JSON array of tag-group IDs |
| `has_image` | INTEGER | 0/1 |
| `source_pages` | TEXT | |

### `options` — MCQ options
| Column | Type |
|---|---|
| `qnum` | INTEGER FK |
| `letter` | TEXT |
| `text` | TEXT |
| `is_correct` | INTEGER |

PK: `(qnum, letter)`

### `images`
| Column | Type |
|---|---|
| `id` | INTEGER PK |
| `qnum` | INTEGER FK |
| `page` | INTEGER |
| `filename` | TEXT |
| `width`, `height` | INTEGER |

### `attempts` — your practice history ⭐
| Column | Type |
|---|---|
| `id` | INTEGER PK |
| `qnum` | INTEGER FK |
| `your_answer` | TEXT |
| `correct` | INTEGER |
| `day` | INTEGER |
| `session_label` | TEXT |
| `attempted_at` | TEXT |
| `notes` | TEXT |

## Useful queries

### Progress by day
```sql
SELECT day, COUNT(*) as attempts, SUM(correct) as correct,
       ROUND(100.0 * SUM(correct) / COUNT(*), 1) as pct
FROM attempts
GROUP BY day ORDER BY day;
```

### Weakest domains (for auto-remediation)
```sql
SELECT q.domain, COUNT(*) AS tries,
       SUM(a.correct) AS right,
       ROUND(100.0 * SUM(a.correct) / COUNT(*), 1) AS pct
FROM attempts a JOIN questions q USING(qnum)
GROUP BY q.domain
ORDER BY pct ASC;
```

### Questions never attempted
```sql
SELECT qnum, domain FROM questions
WHERE qnum NOT IN (SELECT DISTINCT qnum FROM attempts);
```

### Recent misses to re-drill
```sql
SELECT q.qnum, q.domain, q.stem
FROM attempts a JOIN questions q USING(qnum)
WHERE a.correct = 0
  AND a.attempted_at >= datetime('now','-7 days')
ORDER BY a.attempted_at DESC;
```

## Re-ingestion behavior

`ingest.py` defaults to **preserving `attempts`** and wiping only `questions`, `options`, `images`. Use `--reset-all` to wipe everything.

`qnum` is assigned by parsers during ingest. When multiple source files are combined, qnums are shifted to avoid collisions. **Attempt rows point at qnums**, so if you re-ingest with different files, historical attempts may point at mismatched questions. Best practice: back up `study.db` before changing source materials.
