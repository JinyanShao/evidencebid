from pathlib import Path

from docx import Document as DocxDocument
from openpyxl import Workbook
from pypdf import PdfWriter
import pytest

from app import parser
from app.parser import DocumentParseError, parse_document


def _write_text_pdf(path: Path, text: str) -> None:
    """Create a minimal single-page PDF containing selectable Helvetica text."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("latin-1")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]
    data = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(data))
        data.extend(obj)
    xref_pos = len(data)
    data.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    data.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    data.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    path.write_bytes(data)


def test_rejects_unsupported_file(tmp_path: Path):
    file_path = tmp_path / "input.txt"
    file_path.write_text("not supported", encoding="utf-8")

    with pytest.raises(DocumentParseError, match="Only text PDFs"):
        parse_document(file_path)


def test_rejects_empty_file(tmp_path: Path):
    file_path = tmp_path / "empty.pdf"
    file_path.touch()

    with pytest.raises(DocumentParseError, match="empty"):
        parse_document(file_path)


def test_parses_text_pdf_with_page_provenance(tmp_path: Path):
    file_path = tmp_path / "sample.pdf"
    _write_text_pdf(file_path, "Mandatory security requirement: ISO 27001.")

    blocks = parse_document(file_path)

    assert len(blocks) == 1
    assert "ISO 27001" in blocks[0].text
    assert blocks[0].source.label == "Page 1"
    assert blocks[0].source.page == 1


def test_rejects_scanned_pdf_without_selectable_text(tmp_path: Path):
    file_path = tmp_path / "scanned.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    with file_path.open("wb") as handle:
        writer.write(handle)

    with pytest.raises(DocumentParseError, match="scanned PDF"):
        parse_document(file_path)


def test_rejects_password_protected_pdf(tmp_path: Path):
    file_path = tmp_path / "encrypted.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.encrypt("secret")
    with file_path.open("wb") as handle:
        writer.write(handle)

    with pytest.raises(DocumentParseError, match="password-protected"):
        parse_document(file_path)


def test_preserves_specific_error_for_corrupt_pdf(tmp_path: Path):
    file_path = tmp_path / "corrupt.pdf"
    file_path.write_bytes(b"not a valid pdf")

    with pytest.raises(DocumentParseError, match="This PDF could not be opened"):
        parse_document(file_path)


def test_parses_xlsx_without_invoking_docling(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    file_path = tmp_path / "requirements.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Requirements"
    sheet.append(["ID", "Requirement"])
    sheet.append(["REQ-1", "Provide Swiss hosting."])
    workbook.save(file_path)

    def fail_if_called():
        raise AssertionError("DocumentConverter must not be invoked for XLSX files")

    monkeypatch.setattr(parser, "DocumentConverter", fail_if_called)

    blocks = parse_document(file_path)

    assert len(blocks) == 2
    assert blocks[0].source.label == "Worksheet Requirements · A1:B1"
    assert blocks[0].source.sheet == "Requirements"
    assert blocks[1].text == "REQ-1 | Provide Swiss hosting."


def test_rejects_empty_xlsx_workbook(tmp_path: Path):
    file_path = tmp_path / "empty.xlsx"
    workbook = Workbook()
    workbook.save(file_path)

    with pytest.raises(DocumentParseError, match="No readable text or cell values"):
        parse_document(file_path)


def test_parses_docx_document(tmp_path: Path):
    file_path = tmp_path / "proposal.docx"
    document = DocxDocument()
    document.add_heading("Executive Summary", level=1)
    document.add_paragraph("We deliver audited cloud infrastructure in Switzerland.")
    document.save(file_path)

    blocks = parse_document(file_path)

    assert blocks
    assert any("audited cloud infrastructure" in block.text for block in blocks)
