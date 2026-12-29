# just one small function to take text out of a PDF

from io import BytesIO

from pypdf import PdfReader


def extract_pdf_text(file_bytes):
    reader = PdfReader(BytesIO(file_bytes))
    pages_text = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            pages_text.append(text.strip())
    return "\n\n".join(pages_text)
