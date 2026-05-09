import pymupdf


class PDFParseError(ValueError):
    """Raised when a PDF file cannot be parsed successfully."""



def parse_pdf(file_bytes: bytes, filename: str) -> dict:
    if not file_bytes:
        raise PDFParseError("Uploaded file is empty")

    try:
        document = pymupdf.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise PDFParseError("Failed to parse PDF file") from exc

    try:
        page_count = document.page_count
        if page_count == 0:
            raise PDFParseError("PDF file has no pages")

        page_texts: list[str] = []
        for page in document:
            page_texts.append(page.get_text("text") or "")

        raw_text = "\n".join(page_texts)
        return {
            "raw_text": raw_text,
            "page_count": page_count,
            "text_length": len(raw_text),
            "parser": "pymupdf",
        }
    except PDFParseError:
        raise
    except Exception as exc:
        raise PDFParseError(f"Failed to extract text from PDF: {filename}") from exc
    finally:
        document.close()
