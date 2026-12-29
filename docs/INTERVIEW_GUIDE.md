# My notes to explain Semantic Docs Hub

I wrote this for myself so I can explain project in simple words in interview. Not to mug up, just main points.

## If they ask "tell about your project"

I can say: "Sir, Semantic Docs Hub is a small document question answering app I built for learning. User uploads a PDF or pastes text. My app takes text out, splits it into small chunks, and when user asks a question, it finds top 5 related chunks using TF-IDF search and gives answer from those chunks. Sources are also shown with score, so user can verify. I used Python, Flask, pypdf and scikit-learn. It runs offline. Gemini answering is optional if API key is added, otherwise local answer is used."

## Flow, step by step

User uploads PDF or pastes text on home page. Backend extracts text using pypdf. Text is cut into chunks of 180 words, 40 words overlap. Chunks are kept in memory with document name and chunk number.

When question comes, TF-IDF converts question and all chunks into vectors. Cosine similarity ranks chunks, top 5 are taken as sources. Answer is made from best sentences inside those chunks. If Gemini key is set, Gemini writes answer from same chunks instead.

## Concepts I should know properly

Why chunking? Full PDF is too big to search as one piece. Small chunks make search better because only related part matches, not whole document.

Why overlap? If important sentence is cut at chunk border, overlap keeps it full in atleast one chunk.

What is TF-IDF? TF is how many times word comes in a chunk. IDF is how rare word is in all chunks. Common words like "the" get low weight. Rare important words like "photosynthesis" get high weight.

Cosine similarity means angle between two vectors. Score near 1 means very similar, near 0 means not related. I use this score to rank chunks.

Extractive vs generative: extractive means answer sentences are copied from document itself. Generative means LLM writes new answer. My default is extractive, so it works offline and cannot invent facts. Gemini is optional for smoother answer.

## Questions they may ask

Why Flask? Flask is light and simple for small Python web app. Routes and JSON response are easy to write and explain. I am still learning, so I started with Flask.

Why no database? For this version I kept documents in memory to keep project simple and runnable anywhere. Next step is PostgreSQL with pgvector, I documented schema in sql folder. But I should clearly say database is not used now.

What about scanned PDF? Text extraction will come empty and app shows error. OCR is needed for scanned PDFs, that is future work.

How is this different from Ctrl+F? Ctrl+F finds exact word only. TF-IDF ranks chunks by importance of matching words, so full question sentence can match a chunk even if exact phrase is not there.

How to improve search quality? Use sentence-transformer embeddings, they understand meaning and synonyms better than TF-IDF. Store them in pgvector for fast search when documents are many.

If answer is not in document? Scores will be low or zero. If no chunk matches, app clearly says it could not find anything related. It will not guess.

## Limitations - I should say myself only

Storage is in memory, uploads reset on restart. TF-IDF can miss synonyms, it is not deep learning embeddings. Default answer is extractive, not LLM generated. No OCR for scanned PDFs, and no login yet.

Saying limitations honestly is better. It shows I understand my own project.

## Demo plan

Open app, show demo document already loaded. Ask "What is photosynthesis?" and show answer + source chunks with scores. Then upload one small PDF of my notes and ask question from that. Last, ask unrelated question like "What is capital of France?" and show app does not invent answer.
