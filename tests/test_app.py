"""Simple tests for chunking, search and the upload + ask flow.

Run from the project folder:  python -m pytest tests/ -v
"""

import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import app
from search import chunk_text, search_chunks


def test_chunking_splits_long_text():
    text = " ".join(["word"] * 500)
    chunks = chunk_text(text, chunk_size=180, overlap=40)
    assert len(chunks) > 1
    assert all(len(c.split()) <= 180 for c in chunks)


def test_chunking_empty_text():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_search_ranks_relevant_chunk_first():
    chunks = [
        {"text": "Photosynthesis uses sunlight and chlorophyll in leaves.",
         "document": "bio.txt", "chunk_number": 1},
        {"text": "The stock market fell sharply after the budget speech.",
         "document": "news.txt", "chunk_number": 1},
        {"text": "Newton said force equals mass multiplied by acceleration.",
         "document": "physics.txt", "chunk_number": 1},
    ]
    results = search_chunks(chunks, "How do plants use sunlight?", top_k=5)
    assert results
    assert results[0]["document"] == "bio.txt"
    assert results[0]["score"] > 0


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_demo_document_question():
    client = app.test_client()
    response = client.post("/api/ask", json={"question": "What is photosynthesis?"})
    data = response.get_json()
    assert response.status_code == 200
    assert data["sources"]
    assert "photosynthesis" in data["answer"].lower()


def test_upload_text_and_ask():
    client = app.test_client()
    upload = client.post("/api/upload", data={
        "name": "cricket-notes",
        "text": ("Cricket is played between two teams of eleven players. "
                "A century means a batsman scores one hundred runs in an innings. "
                "The bowler delivers the ball towards the stumps."),
    })
    assert upload.status_code == 200

    response = client.post("/api/ask", json={"question": "What is a century in cricket?"})
    data = response.get_json()
    assert data["sources"]
    assert data["sources"][0]["document"] == "cricket-notes"


def test_upload_pdf_and_ask():
    # build a tiny PDF in memory so the test needs no sample file
    from pypdf import PdfWriter

    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    # pypdf cannot easily write text, so use a simple content stream
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    stream = DecodedStreamObject()
    stream.set_data(
        b"BT /F1 14 Tf 72 720 Td "
        b"(Gravity pulls objects towards the Earth. The Moon stays in orbit because of gravity.) Tj ET"
    )
    page[NameObject("/Contents")] = stream
    font = DictionaryObject()
    font.update({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    resources = DictionaryObject()
    fonts = DictionaryObject()
    fonts[NameObject("/F1")] = font
    resources[NameObject("/Font")] = fonts
    page[NameObject("/Resources")] = resources

    buffer = io.BytesIO()
    writer.write(buffer)
    buffer.seek(0)

    client = app.test_client()
    upload = client.post(
        "/api/upload",
        data={"file": (buffer, "gravity.pdf")},
        content_type="multipart/form-data",
    )
    assert upload.status_code == 200
    assert upload.get_json()["document"]["name"] == "gravity.pdf"

    response = client.post("/api/ask", json={"question": "Why does the Moon stay in orbit?"})
    data = response.get_json()
    assert data["sources"]
    assert "gravity" in data["answer"].lower()


def test_ask_empty_question():
    client = app.test_client()
    response = client.post("/api/ask", json={"question": ""})
    assert response.status_code == 400
