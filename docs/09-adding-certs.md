# 09 — Adding a new certification

To add a starter config for a new cert:

## Step 1 — Look up the official exam outline
Every vendor publishes a "Skills measured" or "Exam outline" PDF. Find:
- Exam code and full name
- Passing score and total points
- Duration (minutes) and question count
- **Domain list with official weights**

## Step 2 — Create `config/examples/<slug>.yml`

Use one of the existing files as a template. Example skeleton:
```yaml
cert:
  code: XYZ-000
  name: "Certification Name"
  vendor: "Vendor Inc."
  passing_score: 700
  total_points: 1000
  exam_duration_minutes: 120
  question_count_range: [50, 65]
  url: "https://vendor.com/cert/exam"

domains:
  - id: domain1
    name: "Domain 1 Name"
    exam_weight: 0.30
  - id: domain2
    name: "Domain 2 Name"
    exam_weight: 0.25
  # ...

source_materials:
  - type: practice_pdf
    parser: examice_pdf            # or generic_pdf, docx_parser
    path: materials/questions.pdf

tags_file: config/examples/tags-<vendor>.yml   # optional
```

## Step 3 — (Optional) Create a tag file
`config/examples/tags-<vendor>.yml`:
```yaml
tag_groups:
  group-id:
    domain: matching-domain-id   # must match one of your domains[].id
    keywords:
      - "Keyword 1"
      - "Keyword 2"
```

Tag groups don't need to cover every concept — just the high-frequency ones. Unmatched questions fall into `unclassified` and can be reclassified manually later.

## Step 4 — Validate
```powershell
copy config\examples\<slug>.yml config\cert.yml
python program\analysis\ingest.py
python program\analysis\analyze_topics.py
```

Check `topic_report.md` — if too many questions are `unclassified`, expand the tag file.

## Step 5 — Submit a PR

If you want to contribute your new config back:
- PR must add **only** `config/examples/<slug>.yml` and an optional tag file
- PR must **not** contain any practice questions, score reports, or copyrighted material
- Mention any caveats (e.g., "Examice parser works for this cert's practice PDFs")

## Certs on the roadmap

Contributions welcome for:
- AZ-500, AZ-900, AZ-204
- AWS CLF-C02, SOA-C02, DOP-C02, SAP-C02
- GCP Associate Cloud Engineer, Professional Cloud Architect
- CompTIA Network+, CySA+, PenTest+
- Cisco CCNA, CCNP ENCOR
- PMI PMP, ACP
- Terraform Associate
