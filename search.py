"""Chunking and search logic for Semantic Docs Hub.

I kept this in a separate file so app.py only handles the web routes.
Search uses TF-IDF from scikit-learn, so the project runs fully offline
and does not need any API key.
"""

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def chunk_text(text, chunk_size=180, overlap=40):
    """Split text into small word chunks with some overlap.

    Overlap helps when an answer is sitting near the border of two chunks.
    """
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
    """Return the top matching chunks for a question.

    chunks is a list of dicts with text, document name and chunk number.
    Each result also gets a similarity score between 0 and 1.
    """
    if not chunks or not question.strip():
        return []

    texts = [c["text"] for c in chunks]
    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        chunk_vectors = vectorizer.fit_transform(texts)
    except ValueError:
        # happens when the documents have no useful words at all
        return []

    question_vector = vectorizer.transform([question])
    scores = cosine_similarity(question_vector, chunk_vectors)[0]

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
    """Pick the best sentences from the retrieved chunks as the answer.

    Simple word-overlap scoring. It is not as smart as an LLM, but it
    works offline and the answer always comes from the document itself.
    """
    if not results:
        return "I could not find anything related to this question in the uploaded documents."

    stop_words = {"what", "is", "the", "a", "an", "of", "in", "on", "how", "why", "does", "do"}
    question_words = set(re.findall(r"[a-z0-9]+", question.lower())) - stop_words

    scored_sentences = []
    for result in results:
        sentences = re.split(r"(?<=[.!?])\s+", result["text"])
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
            words = set(re.findall(r"[a-z0-9]+", sentence.lower()))
            overlap = len(question_words & words)
            if overlap == 0:
                continue
            # small bonus for sentences from higher ranked chunks
            scored_sentences.append((overlap + result["score"], sentence))

    if not scored_sentences:
        return results[0]["text"][:500]

    scored_sentences.sort(key=lambda item: item[0], reverse=True)

    picked = []
    for _, sentence in scored_sentences:
        if sentence not in picked:
            picked.append(sentence)
        if len(picked) == max_sentences:
            break
    return " ".join(picked)
