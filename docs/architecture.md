# EvidenceBid Architecture

EvidenceBid is a local-first, source-aware RFP intake and response workspace built with FastAPI, Jinja2, Docling, pypdf, and openpyxl.

## Data Flow

```mermaid
flowchart LR
    U[Upload PDF / DOCX / XLSX] --> P[app/parser.py]
    D[Open Demo Project] --> DM[app/demo.py]
    P --> S[(app/store.py\nJSON + Uploads)]
    DM --> S
    S --> A[app/analyzer.py\nCompliance Checklist]
    S --> R[app/responses.py\nEvidence-Linked Drafts]
    A --> PF[app/preflight.py\nExport Preflight]
    R --> PF
    PF --> CSV[UTF-8 CSV Export]
```

## Module Overview

- `app/main.py`: FastAPI routes, file uploads, HTML template rendering, and CSV streaming export.
- `app/models.py`: Dataclasses and enums for `Project`, `ProjectFile`, `ExtractedBlock`, `ChecklistItem`, and `ResponseEntry`.
- `app/parser.py`: Local text extraction for text PDFs (`pypdf`), DOCX (`docling`), and XLSX (`openpyxl`). Rejects scanned or password-protected PDFs.
- `app/analyzer.py`: Extracts source-linked submission, deadline, attachment, and mandatory-requirement checklist items.
- `app/responses.py`: Matches RFP questions with company material blocks to produce editable, evidence-backed response drafts.
- `app/preflight.py`: Validates drafts before export and blocks unsupported or incomplete responses.
- `app/store.py`: File-backed persistence under `DATA_DIR` (`data/`).
- `app/demo.py`: Seeds an inspectable demonstration project (`ensure_demo_project`).
