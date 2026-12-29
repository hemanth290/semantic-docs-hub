"""Semantic Docs Hub - ask questions from your own documents.

Upload a PDF (or paste text), the app splits it into chunks and then
answers questions by finding the most relevant chunks with TF-IDF search.

Run:  python app.py   then open http://127.0.0.1:5000
"""

import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from pdf_utils import extract_pdf_text
from search import chunk_text, make_extractive_answer, search_chunks

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload limit

# Documents are kept in memory for simplicity. Restarting the app
# clears uploads, but the demo document is loaded again on startup.
documents = []   # list of {id, name, chunk_count}
all_chunks = []  # list of {text, document, chunk_number}
next_doc_id = 1


def add_document(name, text):
    """Chunk a document and store its chunks for searching."""
    global next_doc_id
    pieces = chunk_text(text)
    if not pieces:
        return None

    doc = {"id": next_doc_id, "name": name, "chunk_count": len(pieces)}
    next_doc_id += 1
    documents.append(doc)

    for i, piece in enumerate(pieces, start=1):
        all_chunks.append({
            "text": piece,
            "document": name,
            "chunk_number": i,
        })
    return doc


def load_demo_document():
    """Load the sample notes so search works without uploading anything."""
    demo_path = os.path.join(os.path.dirname(__file__), "sample_data", "demo.txt")
    if os.path.exists(demo_path):
        with open(demo_path, encoding="utf-8") as f:
            add_document("demo.txt (sample notes)", f.read())


load_demo_document()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "documents": len(documents),
        "chunks": len(all_chunks),
    })


@app.route("/api/documents")
def list_documents():
    return jsonify({"documents": documents})


@app.route("/api/upload", methods=["POST"])
def upload():
    """Accept a PDF/text file upload, or pasted text from the form."""
    # pasted text option
    pasted = (request.form.get("text") or "").strip()
    if pasted:
        name = (request.form.get("name") or "pasted-text").strip()
        doc = add_document(name, pasted)
        if doc is None:
            return jsonify({"error": "The text was empty."}), 400
        return jsonify({"message": "Document added.", "document": doc})

    # file upload option
    file = request.files.get("file")
    if file is None or file.filename == "":
        return jsonify({"error": "Please choose a PDF or text file, or paste some text."}), 400

    filename = file.filename
    data = file.read()

    try:
        if filename.lower().endswith(".pdf"):
            text = extract_pdf_text(data)
        elif filename.lower().endswith(".txt"):
            text = data.decode("utf-8", errors="ignore")
        else:
            return jsonify({"error": "Only .pdf and .txt files are supported."}), 400
    except Exception:
        return jsonify({"error": "Could not read this file. Is it a valid PDF?"}), 400

    if not text.strip():
        return jsonify({"error": "No text found in this file. Scanned image PDFs will not work."}), 400

    doc = add_document(filename, text)
    return jsonify({"message": "Document added.", "document": doc})


def ask_gemini(question, results):
    """Optional: use Gemini to write the answer from retrieved chunks.

    Only used when GEMINI_API_KEY is set in .env. Returns None on any
    problem so the app can fall back to the local extractive answer.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    context = "\n\n".join(r["text"] for r in results)
    prompt = (
        "Answer the question using only the document text below. "
        "If the answer is not in the text, say so clearly.\n\n"
        f"Document text:\n{context}\n\nQuestion: {question}"
    )
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    try:
        response = requests.post(
            url,
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return None


@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Please type a question."}), 400

    results = search_chunks(all_chunks, question, top_k=5)

    gemini_answer = ask_gemini(question, results) if results else None
    if gemini_answer:
        answer = gemini_answer
        engine = "gemini"
    else:
        answer = make_extractive_answer(question, results)
        engine = "local"

    return jsonify({
        "question": question,
        "answer": answer,
        "engine": engine,
        "sources": results,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
