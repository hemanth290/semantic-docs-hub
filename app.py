# Semantic Docs Hub
# My small project to upload a PDF (or paste notes) and ask questions from it.
# Run: python app.py  ->  http://127.0.0.1:5000

import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from pdf_utils import extract_pdf_text
from search import chunk_text, make_extractive_answer, search_chunks

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB max, enough for notes

# I am storing everything in memory for now. Simple, no database setup.
# Problem is uploads will go away when I restart the app. Demo file
# loads again on startup so atleast search works immediately.
my_docs = []      # {id, name, chunk_count}
all_chunks = []   # {text, document, chunk_number}
doc_counter = 1


def add_document(name, text):
    global doc_counter
    pieces = chunk_text(text)
    if not pieces:
        return None

    doc = {"id": doc_counter, "name": name, "chunk_count": len(pieces)}
    doc_counter += 1
    my_docs.append(doc)

    for i, piece in enumerate(pieces, start=1):
        all_chunks.append({"text": piece, "document": name, "chunk_number": i})
    return doc


# load sample notes first, so I can test search without uploading anything
demo_file = os.path.join(os.path.dirname(__file__), "sample_data", "demo.txt")
if os.path.exists(demo_file):
    with open(demo_file, encoding="utf-8") as f:
        add_document("demo.txt (sample notes)", f.read())


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "documents": len(my_docs), "chunks": len(all_chunks)})


@app.route("/api/documents")
def list_documents():
    return jsonify({"documents": my_docs})


@app.route("/api/upload", methods=["POST"])
def upload():
    # first check pasted text, file upload is below
    pasted = (request.form.get("text") or "").strip()
    if pasted:
        name = (request.form.get("name") or "pasted-text").strip()
        doc = add_document(name, pasted)
        if doc is None:
            return jsonify({"error": "The text was empty."}), 400
        return jsonify({"message": "Document added.", "document": doc})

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
        # this happens with scanned PDFs, there is no real text inside
        return jsonify({"error": "No text found in this file. Scanned image PDFs will not work."}), 400

    doc = add_document(filename, text)
    return jsonify({"message": "Document added.", "document": doc})


def ask_gemini(question, results):
    # Optional part. Only runs if I put GEMINI_API_KEY in .env file.
    # If anything goes wrong, return None and local answer will be used.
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
        res = requests.post(
            url,
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        res.raise_for_status()
        data = res.json()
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

    # try gemini first (if key is there), else make answer from sentences
    gemini_answer = ask_gemini(question, results) if results else None
    if gemini_answer:
        answer, engine = gemini_answer, "gemini"
    else:
        answer, engine = make_extractive_answer(question, results), "local"

    return jsonify({
        "question": question,
        "answer": answer,
        "engine": engine,
        "sources": results,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
