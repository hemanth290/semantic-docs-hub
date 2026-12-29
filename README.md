# Semantic Docs Hub

A small web app to ask questions from your own documents. Upload a PDF (or paste text), and the app finds the most relevant parts of the document and answers from them, showing the source chunks with scores.

Built by **Bhukya Hemanth**, B.Tech Mechanical Engineering, IIT (ISM) Dhanbad.

## What it does

- Upload a **PDF or .txt file** (max 10 MB), or paste text directly
- Splits the document into **chunks of 180 words with 40 words overlap**
- Searches chunks using **TF-IDF + cosine similarity** (scikit-learn) and returns the **top 5 matching chunks** with scores
- Builds the answer from the best sentences in those chunks (extractive answer, fully offline)
- Optional: if you add your own `GEMINI_API_KEY` in `.env`, Gemini writes the answer from the retrieved chunks instead, with automatic fallback to the local answer if the call fails
- Comes with a sample notes document (`sample_data/demo.txt`) loaded at startup, so search works immediately

## How it works

```
PDF / text upload
      |
      v
Text extraction (pypdf)
      |
      v
Chunking (180 words, 40 overlap)
      |
      v
Question -> TF-IDF vectors -> cosine similarity -> top 5 chunks
      |
      v
Answer from best sentences (+ sources shown)
```

TF-IDF gives higher weight to words that are important in a chunk but rare in other chunks. Cosine similarity then measures how close the question vector is to each chunk vector. This is a simple, honest form of semantic search that runs on a laptop without any API key or GPU.

## Run it

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

Try asking: *"What is photosynthesis?"* or *"What is Newton's second law?"*

## API

| Method | Route | What it does |
|---|---|---|
| GET | `/api/health` | App status, document and chunk counts |
| GET | `/api/documents` | List uploaded documents |
| POST | `/api/upload` | Upload a `.pdf`/`.txt` file, or send form fields `text` and `name` |
| POST | `/api/ask` | JSON body `{"question": "..."}` — returns answer, engine (`local` or `gemini`) and top source chunks |

## Project structure

```
semantic-docs-hub/
├── app.py                  # Flask routes and document storage
├── search.py               # chunking, TF-IDF search, extractive answer
├── pdf_utils.py            # PDF text extraction with pypdf
├── templates/index.html    # single page UI
├── static/                 # style.css and app.js
├── sample_data/demo.txt    # sample notes loaded on startup
├── tests/test_app.py       # pytest tests
├── docs/INTERVIEW_GUIDE.md # how to explain this project
└── sql/pgvector_schema.sql # optional future database schema (not used by default)
```

## Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

Tests cover chunking, search ranking, the health endpoint, asking from the demo document, uploading pasted text, uploading a generated PDF, and empty-question handling.

## Honest limitations

- Documents are stored **in memory**, so uploads are cleared when the app restarts (the demo document reloads automatically).
- Default search is **TF-IDF keyword-based matching**, not deep-learning embeddings. It works well when the question uses words similar to the document, but it can miss pure synonyms.
- The default answer is **extractive** (best sentences copied from the document), not generated text. Gemini answering is optional and needs your own API key.
- Scanned/image-only PDFs will not work because there is no OCR.
- PostgreSQL/pgvector is **not used by default**. `sql/pgvector_schema.sql` only documents a possible future upgrade for storing chunks and embeddings in a database.

## Future improvements

- Store documents and chunks in PostgreSQL with pgvector for persistence and larger collections
- Use sentence-transformer embeddings for better meaning-based search
- Add user login so each user sees only their own documents
- Highlight the exact answer sentence inside the source chunk
