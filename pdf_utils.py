"""Small helper to read text out of a PDF file."""

from io import BytesIO

from pypdf import PdfReader


def extract_pdf_text(file_bytes):
    """Return all the text from a PDF, page by page."""
    reader = PdfReader(BytesIO(file_bytes))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            pages.append(text.strip())
    return "\n\n".join(pages)
