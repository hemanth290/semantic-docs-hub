# Chunking + search part. I kept this separate from app.py so that
# app.py only handles routes. Search is TF-IDF from sklearn, so it
# runs offline and I don't need any API key for the basic version.

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def chunk_text(text, chunk_size=180, overlap=40):
    # split into pieces of 180 words. 40 words overlap because sometimes
    # the important line comes exactly at the border of two chunks.
    words = text.split()
    if not words:
        return []

    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        piece = " ".join(words[start:start + chunk_size])
        if piece.strip():
            chunks.append(piece)
        if start + chunk_size >= len(words):
            break
    return chunks


def search_chunks(chunks, question, top_k=5):
    # returns best matching chunks with score (0 to 1)
    if not chunks or not question.strip():
        return []

    texts = [c["text"] for c in chunks]
    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        chunk_vectors = vectorizer.fit_transform(texts)
    except ValueError:
        return []  # no useful words in the documents

    q_vector = vectorizer.transform([question])
    scores = cosine_similarity(q_vector, chunk_vectors)[0]

    ranked = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)

    results = []
    for i in ranked[:top_k]:
        if scores[i] <= 0:
            continue
        result = dict(chunks[i])
        result["score"] = round(float(scores[i]), 4)
        results.append(result)
    return results


def make_extractive_answer(question, results, max_sentences=3):
    # Pick best sentences from the chunks and join them as answer.
    # Not as smart as an LLM, but answer always comes from document only.
    if not results:
        return "I could not find anything related to this question in the uploaded documents."

    # remove common question words, they don't help in matching
    stop_words = {"what", "is", "the", "a", "an", "of", "in", "on", "how", "why", "does", "do"}
    q_words = set(re.findall(r"[a-z0-9]+", question.lower())) - stop_words

    scored = []
    for result in results:
        sentences = re.split(r"(?<=[.!?])\s+", result["text"])
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
            words = set(re.findall(r"[a-z0-9]+", sentence.lower()))
            overlap = len(q_words & words)
            if overlap == 0:
                continue
            # chunk score also added, so top chunk sentences come first
            scored.append((overlap + result["score"], sentence))

    if not scored:
        return results[0]["text"][:500]

    scored.sort(key=lambda item: item[0], reverse=True)

    picked = []
    for _, sentence in scored:
        if sentence not in picked:
            picked.append(sentence)
        if len(picked) == max_sentences:
            break
    return " ".join(picked)
