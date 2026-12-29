# Semantic Docs Hub

Hi, I am Bhukya Hemanth, B.Tech Mechanical student at IIT (ISM) Dhanbad. I am still learning software side, and this is one of my practice projects.

Idea was simple. Many times we have big PDF notes and we only want answer for one small question. Searching full PDF is boring. So I made this app where I upload my PDF (or paste text) and ask question, it will find related parts and give answer from there only.

## What it does

Upload a PDF or .txt file (max 10 MB), or just paste text in the box. It splits document into small chunks of 180 words, with 40 words overlap. When you ask a question, it searches chunks using TF-IDF + cosine similarity and takes top 5 matching chunks. Answer is made from best sentences in those chunks, and sources are also shown with score so we can check from where answer came.

There is a sample notes file (`sample_data/demo.txt`) loaded at starting, so search works even without uploading anything. Try asking "What is photosynthesis?" or "What is Newton's second law?"

One optional thing - if you add your own `GEMINI_API_KEY` in `.env`, then Gemini will write answer from the same chunks. If key is not there or call fails, local answer is used. Basic project does not need any key.

## How it works (in my words)

First PDF text is taken out using pypdf. Then I cut text into chunks, because full document is too big to search as one piece. TF-IDF converts chunks and question into vectors. Simple meaning: important rare words get more weight, common words like "the" get less weight. Then cosine similarity checks which chunk vector is closest to question vector. Top chunks come, and from them I pick sentences which have more question words. That becomes answer.

Flow is like this:

```
upload PDF / paste text -> extract text -> make chunks
question -> TF-IDF -> cosine similarity -> top 5 chunks -> answer + sources
```

## How to run

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000

## API routes

I made 4 routes in Flask:

- `GET /api/health` - just to check app is running, gives document and chunk count
- `GET /api/documents` - list of uploaded documents
- `POST /api/upload` - upload file, or send `text` and `name` form fields
- `POST /api/ask` - send JSON like `{"question": "..."}`, returns answer, engine (`local` or `gemini`) and source chunks

## Files in this project

- `app.py` - Flask routes, main file
- `search.py` - chunking, TF-IDF search, making answer from sentences
- `pdf_utils.py` - small helper to read PDF text
- `templates/index.html` and `static/` - simple frontend, plain HTML/CSS/JS
- `sample_data/demo.txt` - sample notes
- `tests/test_app.py` - my pytest tests
- `docs/INTERVIEW_GUIDE.md` - notes I made to explain this project
- `sql/pgvector_schema.sql` - only future idea, not used now (see below)

## Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

Tests check chunking, search ranking, health route, asking from demo document, uploading pasted text, uploading a PDF, and empty question case.

## Problems I faced / limitations

Honestly this is a learning project, some limitations are there:

Documents are stored in memory only. If I restart app, uploads will clear. Demo document loads again automatically. I kept it like this to avoid database setup in first version.

TF-IDF is keyword based matching, not deep learning embeddings. If question uses totally different words (synonyms) than document, search can miss it. It works good when some words are common.

Default answer is extractive, means sentences are copied from document itself. It is not generated like ChatGPT. Good side is it will not invent things outside document. Gemini option is there if key is added.

Scanned image PDFs will not work, because there is no text inside to extract and I have not added OCR.

PostgreSQL/pgvector is not used in this version. I only wrote a schema file in `sql/` folder as future plan for storing chunks in database. Please don't think database is connected now, it is not.

Also no login system yet. Anybody opening the app sees same documents.

## What I learned

I learned how chunking works and why overlap is needed, basic TF-IDF and cosine similarity, how to read PDF text in Python, and how to connect Flask backend with simple frontend using fetch. Earlier I thought search means only Ctrl+F exact word, now I understand ranking of results also matters.

## Future ideas

If I get time, I want to store documents in PostgreSQL with pgvector so uploads don't disappear, try sentence-transformer embeddings for better meaning based search, add login, and highlight answer sentence inside source chunk. OCR for scanned PDFs also.

Suggestions are welcome. I am still learning, so code is kept simple on purpose.
