# 01 — Overview

## What CertStudyBuddy is
A **template for building AI-coached, personalized study programs** for any certification exam. Clone it, add your practice materials, answer a few intake questions with any AI chat tool, and receive a multi-day study plan with concept briefs, cheatsheets, practice worksheets, and interactive coaching.

## Who it's for
- Candidates preparing for any vendor certification (Azure, AWS, GCP, CompTIA, Cisco, PMI, etc.)
- Anyone with a practice-question bank (PDF, DOCX) and limited time
- People who want structure + spaced practice + adaptive coaching without paying for a bootcamp

## Core design principles
1. **Tool-agnostic artifacts.** All outputs are plain markdown or SQLite. Any AI tool can pick up where another left off.
2. **Config-driven.** Per-cert behavior (domains, weights, topic tags, parser selection) lives in `config/cert.yml`. No code changes to support a new cert.
3. **Privacy-first defaults.** Practice materials, score reports, and attempt history are gitignored unless the user explicitly commits them in a private repo.
4. **Adaptive, not prescriptive.** The AI tailors the plan to the user's baseline, target date, and prior attempt weaknesses — not a one-size-fits-all curriculum.
5. **Works offline.** Every generated artifact is a file readable on any device; the AI is required only for generation and interactive practice.

## What's in scope
- Ingesting practice questions from PDFs and DOCX files
- Generating daily study content (briefs, cheatsheets, practice worksheets)
- Coaching interactive practice sessions via any AI
- Tracking attempts, scoring, weak topics
- Timed mock exams

## What's not in scope
- Hands-on cloud labs or sandbox provisioning
- Payment processing or cert scheduling
- Video content generation
- Providing the practice questions themselves (users bring their own, respecting copyright)
