# Interview Guide — Semantic Docs Hub

Simple English notes to explain this project in an interview.

## 1-minute introduction

"Sir, Semantic Docs Hub is a document question-answering app. The user uploads a PDF or pastes text. My app extracts the text, splits it into small chunks, and when the user asks a question, it finds the top 5 most relevant chunks using TF-IDF search and answers from those chunks. It also shows the source chunks with scores, so the user can verify the answer. I built it with Python, Flask, pypdf and scikit-learn. It runs fully offline, and Gemini answering is optional if an API key is added."

## Flow of the app

1. User uploads a PDF or pastes text on the home page.
2. Backend extracts text from the PDF using pypdf.
3. Text is split into chunks of 180 words, with 40 words overlap between chunks.
4. Chunks are stored in memory with the document name and chunk number.
5. When a question comes, TF-IDF converts the question and all chunks into vectors.
6. Cosine similarity ranks the chunks. Top 5 chunks are returned as sources.
7. The answer is made from the best sentences inside those chunks. If a Gemini key is set, Gemini writes the answer from the same chunks instead.

## Important concepts

**Why chunking?**
A full PDF is too big to search or send as one piece. Small chunks make search accurate because only the relevant part is matched, not the whole document.

**Why overlap?**
If an answer sentence is cut at a chunk border, overlap keeps it complete in at least one chunk.

**What is TF-IDF?**
TF means how often a word appears in a chunk. IDF means how rare the word is across all chunks. Common words like "the" get low weight. Important rare words like "photosynthesis" get high weight.

**What is cosine similarity?**
It measures the angle between two vectors. Score near 1 means very similar, near 0 means not related. I use it to rank chunks for a question.

**Extractive vs generative answer**
Extractive means the answer sentences are copied from the document itself. Generative means an LLM writes a new answer. My default is extractive, so it works offline and cannot invent facts outside the document. Gemini is optional for a smoother generated answer.

## Likely questions and short answers

**Why Flask?**
Flask is light and simple for a small Python web app. Routes and JSON responses are easy to write and explain.

**Why not store in a database?**
For this version I kept documents in memory to keep it simple and runnable anywhere. The next step is PostgreSQL with pgvector, and I documented that schema in the sql folder. I will not claim the database is used now, because it is not.

**What happens with a scanned PDF?**
Text extraction will return empty text, and the app shows an error. OCR would be needed for scanned PDFs; that is a future improvement.

**How is this different from Ctrl+F search?**
Ctrl+F finds exact words. TF-IDF ranks chunks by importance of matching words, so a question sentence can match a chunk even if the exact phrase is not present.

**How would you improve search quality?**
Use sentence-transformer embeddings, which understand meaning and synonyms better than TF-IDF, and store them in pgvector for fast search over many documents.

**What if the answer is not in the document?**
Scores will be low or zero. If no chunk matches, the app clearly says it could not find anything related, instead of guessing.

## Honest limitations to say yourself

- Storage is in memory, so uploads reset on restart.
- TF-IDF can miss synonyms; it is not deep-learning embeddings.
- Default answer is extractive, not LLM-generated.
- No OCR for scanned PDFs, and no user login yet.

Saying limitations honestly gives a good impression. It shows you understand your own project.

## Demo script

1. Open the app. Show the demo document already loaded.
2. Ask: "What is photosynthesis?" Show the answer and source chunks with scores.
3. Upload a small PDF of your own notes.
4. Ask a question from that PDF and show the new source chunk.
5. Ask something unrelated, like "What is the capital of France?" and show the app does not invent an answer.
