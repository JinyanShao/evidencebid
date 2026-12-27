# EvidenceBid

[![CI](https://img.shields.io/github/actions/workflow/status/JinyanShao/evidencebid/ci.yml?branch=main&label=CI)](https://github.com/JinyanShao/evidencebid/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/JinyanShao/evidencebid?label=release)](https://github.com/JinyanShao/evidencebid/releases)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![License: MIT](https://img.shields.io/github/license/JinyanShao/evidencebid)](LICENSE)

EvidenceBid is a source-aware RFP workspace. It turns uploaded bid documents and company material into a traceable compliance checklist, evidence-backed response workspace, and exportable response sheet.

![EvidenceBid Response Workspace](docs/images/workspace.png)

## Quick Start

```bash
UV_CACHE_DIR=./work/uv-cache uv sync --python 3.11
UV_CACHE_DIR=./work/uv-cache uv run uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Usage

1. Start the application and open `http://127.0.0.1:8000`.
2. Select **Open demo project** from the home page (or create a new project and upload your own RFP and company documents).
3. Review the RFP and company-source files.
4. Select **Build checklist** to create source-linked submission, deadline, attachment, and mandatory-requirement items.
5. Select **Prepare response drafts** to create editable drafts from matching company-source material.
6. Resolve any export preflight issues, then export the evidence-linked response CSV.

## Scope

- Create a bid project
- Upload and categorize RFP files, RFP attachments, and company material
- Extract text PDFs with `pypdf` (no OCR), DOCX files with Docling, and XLSX files with `openpyxl`
- Browse extracted text by page, section, table, or worksheet
- Preserve original uploads and show clear processing failures
- Open an in-product demonstration workspace with inspectable source material
- Build a source-linked RFP compliance checklist
- Prepare editable response drafts with linked company evidence
- Block unsupported drafts during export preflight
- Export completed response drafts and their source trail as UTF-8 CSV

It does **not** use an LLM to generate prose, perform OCR, preserve the customer's original document formatting, or support scanned PDFs.

## Test

```bash
UV_CACHE_DIR=./work/uv-cache uv run pytest
```

## Supported files

Text-based PDF, DOCX, and XLSX are supported in this first version. Scanned or password-protected PDFs are rejected with an actionable message. XLSX extraction reads sheet names and cell values; it does not preserve formulas, formatting, or merged-cell layout.

## Architecture

See [docs/architecture.md](docs/architecture.md) for the data-flow diagram and module overview.
