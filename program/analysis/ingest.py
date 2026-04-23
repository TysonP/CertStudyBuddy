"""Config-driven ingestion for CertStudyBuddy.

Reads config/cert.yml (or a path provided on CLI), iterates each
source_materials entry, runs the matching parser, and writes:
  - program/db/study.db  (SQLite: questions, options, images, attempts)
  - program/images/*     (extracted diagrams)

Usage:
    python program/analysis/ingest.py                  # uses config/cert.yml
    python program/analysis/ingest.py --config x.yml   # custom config
    python program/analysis/ingest.py --keep-attempts  # preserve attempt history (default)
    python program/analysis/ingest.py --reset-all      # wipe attempts too (DESTRUCTIVE)
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sqlite3
import sys
from typing import Dict, List

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "program" / "analysis"))

from parsers.base import get_parser, ParseResult  # noqa: E402

DEFAULT_CONFIG = ROOT / "config" / "cert.yml"
DEFAULT_DB = ROOT / "program" / "db" / "study.db"
DEFAULT_IMG = ROOT / "program" / "images"

SCHEMA = """
CREATE TABLE IF NOT EXISTS cert_meta (
    key TEXT PRIMARY KEY,
    value TEXT
);
CREATE TABLE IF NOT EXISTS domains (
    id TEXT PRIMARY KEY,
    name TEXT,
    exam_weight REAL
);
CREATE TABLE IF NOT EXISTS questions (
    qnum INTEGER PRIMARY KEY,
    source_file TEXT,
    parser TEXT,
    raw_text TEXT NOT NULL,
    scenario TEXT,
    stem TEXT,
    question_type TEXT,
    correct_answer TEXT,
    explanation TEXT,
    domain TEXT,
    topics TEXT,
    has_image INTEGER DEFAULT 0,
    source_pages TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS options (
    qnum INTEGER,
    letter TEXT,
    text TEXT,
    is_correct INTEGER DEFAULT 0,
    PRIMARY KEY (qnum, letter),
    FOREIGN KEY (qnum) REFERENCES questions(qnum)
);
CREATE TABLE IF NOT EXISTS images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    qnum INTEGER,
    page INTEGER,
    filename TEXT,
    width INTEGER,
    height INTEGER,
    FOREIGN KEY (qnum) REFERENCES questions(qnum)
);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    qnum INTEGER,
    your_answer TEXT,
    correct INTEGER,
    day INTEGER,
    session_label TEXT,
    attempted_at TEXT DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (qnum) REFERENCES questions(qnum)
);
CREATE INDEX IF NOT EXISTS idx_questions_domain ON questions(domain);
CREATE INDEX IF NOT EXISTS idx_attempts_qnum ON attempts(qnum);
"""


def load_yaml(path: pathlib.Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def classify(raw_text: str, tag_groups: Dict[str, dict]):
    low = raw_text.lower()
    hits = {}
    for group_id, group_def in tag_groups.items():
        count = 0
        for kw in group_def.get("keywords", []):
            if kw.lower() in low:
                count += 1
        if count:
            hits[group_id] = count
    if not hits:
        return "unclassified", []
    primary = max(hits, key=hits.get)
    domain = tag_groups[primary].get("domain", "unclassified")
    return domain, sorted(hits, key=hits.get, reverse=True)


def apply_bcdr_override(raw: str, domain: str, tag_cfg: dict) -> str:
    strong = tag_cfg.get("bcdr_strong_signals") or []
    threshold = tag_cfg.get("bcdr_strong_signal_threshold", 2)
    if not strong:
        return domain
    low = raw.lower()
    score = sum(1 for k in strong if k in low)
    if score >= threshold and domain != "bcdr":
        return "bcdr"
    return domain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--images", default=str(DEFAULT_IMG))
    ap.add_argument("--reset-all", action="store_true",
                    help="Wipe attempts table too. DESTRUCTIVE.")
    args = ap.parse_args()

    cfg_path = pathlib.Path(args.config)
    if not cfg_path.exists():
        print(f"ERROR: config not found: {cfg_path}")
        print(f"Copy a starter from config/examples/ to {cfg_path}")
        sys.exit(1)

    cfg = load_yaml(cfg_path)
    cert = cfg.get("cert", {})
    domains = cfg.get("domains", [])
    sources = cfg.get("source_materials", [])

    tag_cfg = {}
    tag_groups = {}
    tag_file = cfg.get("tags_file")
    if tag_file:
        tag_path = ROOT / tag_file
        if tag_path.exists():
            tag_cfg = load_yaml(tag_path) or {}
            tag_groups = tag_cfg.get("tag_groups", {}) or {}
        else:
            print(f"WARNING: tags_file {tag_path} not found; running without classification")

    img_dir = pathlib.Path(args.images)
    img_dir.mkdir(parents=True, exist_ok=True)
    db_path = pathlib.Path(args.db)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    cur = conn.cursor()

    # Refresh cert_meta & domains
    cur.execute("DELETE FROM cert_meta")
    for k, v in cert.items():
        cur.execute("INSERT INTO cert_meta(key,value) VALUES(?,?)", (k, json.dumps(v)))
    cur.execute("DELETE FROM domains")
    for d in domains:
        cur.execute(
            "INSERT INTO domains(id,name,exam_weight) VALUES(?,?,?)",
            (d["id"], d["name"], d["exam_weight"]),
        )

    # Wipe question-related tables (always). Preserve attempts unless --reset-all.
    cur.execute("DELETE FROM options")
    cur.execute("DELETE FROM images")
    cur.execute("DELETE FROM questions")
    if args.reset_all:
        cur.execute("DELETE FROM attempts")

    # Run parsers
    qnum_offset = 0
    all_results: List[ParseResult] = []
    for src in sources:
        parser_name = src.get("parser")
        path = ROOT / src["path"]
        if not path.exists():
            print(f"SKIP (not found): {path}")
            continue
        print(f"Parsing {path.name} with parser={parser_name}")
        parser = get_parser(parser_name)
        result = parser.parse(path)
        # Shift qnums to avoid collisions across multiple source files
        for q in result.questions:
            q.qnum = q.qnum + qnum_offset
        for im in result.images:
            im.qnum = (im.qnum + qnum_offset) if im.qnum else 0
        if result.questions:
            qnum_offset = max(q.qnum for q in result.questions) + 1
        for w in result.warnings:
            print(f"  warn: {w}")
        all_results.append(result)

    # Insert
    total_q = total_img = 0
    for result in all_results:
        for q in result.questions:
            domain, topics = classify(q.raw_text, tag_groups)
            domain = apply_bcdr_override(q.raw_text, domain, tag_cfg)
            has_image = 0
            cur.execute(
                """INSERT INTO questions (qnum, source_file, parser, raw_text, scenario,
                        stem, question_type, correct_answer, explanation, domain, topics,
                        has_image, source_pages)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (q.qnum, result.source_path, result.parser_name, q.raw_text, q.scenario,
                 q.stem, q.question_type, q.correct_answer, q.explanation, domain,
                 json.dumps(topics), has_image, q.source_pages),
            )
            for opt in q.options:
                cur.execute(
                    "INSERT INTO options(qnum, letter, text, is_correct) VALUES(?,?,?,?)",
                    (q.qnum, opt["letter"], opt["text"], opt["is_correct"]),
                )
            total_q += 1
        # Images
        for im in result.images:
            fname = im.suggested_filename or f"img_{im.page}.png"
            (img_dir / fname).write_bytes(im.data)
            cur.execute(
                "INSERT INTO images(qnum,page,filename,width,height) VALUES(?,?,?,?,?)",
                (im.qnum, im.page, fname, im.width, im.height),
            )
            if im.qnum:
                cur.execute("UPDATE questions SET has_image=1 WHERE qnum=?", (im.qnum,))
            total_img += 1

    conn.commit()

    print(f"\nIngested {total_q} questions, {total_img} images from {len(all_results)} source(s)")
    print("Domain distribution:")
    for row in cur.execute(
        "SELECT domain, COUNT(*) FROM questions GROUP BY domain ORDER BY 2 DESC"
    ):
        print(f"  {row[0]:20s} {row[1]:>4}")
    conn.close()


if __name__ == "__main__":
    main()
