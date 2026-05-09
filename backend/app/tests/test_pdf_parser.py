import pymupdf
import pytest

from app.services.pdf_parser import PDFParseError
from app.services.pdf_parser import parse_pdf
from app.utils.file_utils import calculate_sha256


def create_test_pdf_bytes(pages: list[str]) -> bytes:
    document = pymupdf.open()
    for text in pages:
        page = document.new_page()
        page.insert_text((72, 72), text)

    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


def test_calculate_sha256_returns_stable_hash() -> None:
    file_bytes = b"sample resume bytes"
    first_hash = calculate_sha256(file_bytes)
    second_hash = calculate_sha256(file_bytes)

    assert first_hash == second_hash
    assert len(first_hash) == 64


def test_parse_pdf_returns_raw_text_and_page_count() -> None:
    pdf_bytes = create_test_pdf_bytes(["Hello Resume", "Second Page Content"])

    result = parse_pdf(pdf_bytes, "test_resume.pdf")

    assert result["page_count"] == 2
    assert result["parser"] == "pymupdf"
    assert "Hello Resume" in result["raw_text"]
    assert "Second Page Content" in result["raw_text"]
    assert result["text_length"] == len(result["raw_text"])


def test_parse_pdf_returns_empty_raw_text_for_textless_pdf() -> None:
    document = pymupdf.open()
    document.new_page()
    pdf_bytes = document.tobytes()
    document.close()

    result = parse_pdf(pdf_bytes, "blank.pdf")

    assert result["page_count"] == 1
    assert result["raw_text"] == ""
    assert result["text_length"] == 0


def test_parse_pdf_raises_error_for_invalid_pdf_bytes() -> None:
    with pytest.raises(PDFParseError, match="Failed to parse PDF file"):
        parse_pdf(b"not-a-valid-pdf", "broken.pdf")
