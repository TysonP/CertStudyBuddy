"""Topic/pattern analysis for CertStudyBuddy.

Reads program/db/study.db, computes cluster frequencies, and writes
program/analysis/topic_report.md to guide daily study content.

Run after ingest.py.
"""
from __future__ import annotations

import json
import pathlib
import sqlite3
from collections import Counter

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
DB = ROOT / "program" / "db" / "study.db"
CFG = ROOT / "config" / "cert.yml"
OUT = ROOT / "program" / "analysis" / "topic_report.md"


def main():
    if not DB.exists():
        print(f"No DB at {DB}. Run ingest.py first.")
        return

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    rows = cur.execute("SELECT qnum, raw_text, domain, topics FROM questions").fetchall()
    if not rows:
        print("DB has no questions. Nothing to analyze.")
        return

    total = len(rows)
    domain_counts = Counter()
    tag_counts = Counter()
    for _, _, domain, topics_json in rows:
        domain_counts[domain] += 1
        for t in json.loads(topics_json or "[]"):
            tag_counts[t] += 1

    # Load cert.yml to name domains nicely
    domain_names = {}
    if CFG.exists():
        cfg = yaml.safe_load(open(CFG, "r", encoding="utf-8"))
        for d in cfg.get("domains", []):
            domain_names[d["id"]] = d.get("name", d["id"])

    lines = [
        "# Topic Analysis Report",
        "",
        f"Total questions analyzed: **{total}**",
        "",
        "## Domain distribution",
        "| Domain id | Domain name | Count | % |",
        "|---|---|---:|---:|",
    ]
    for d, c in domain_counts.most_common():
        lines.append(f"| `{d}` | {domain_names.get(d, '—')} | {c} | {100*c/total:.1f}% |")

    lines += [
        "",
        "## Tag-group frequency",
        "| Tag group | Questions hit | % of bank |",
        "|---|---:|---:|",
    ]
    for t, c in tag_counts.most_common():
        lines.append(f"| `{t}` | {c} | {100*c/total:.1f}% |")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print("\nDomains:", dict(domain_counts))


if __name__ == "__main__":
    main()
