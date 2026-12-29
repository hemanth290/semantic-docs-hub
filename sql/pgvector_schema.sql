-- OPTIONAL future upgrade, not used by the default app.
--
-- The default project stores chunks in memory and searches them with
-- TF-IDF (scikit-learn), so it runs offline with no database setup.
--
-- If this project grows, chunks and their embeddings can be moved to
-- PostgreSQL with the pgvector extension. This schema is only a
-- starting point for that upgrade; the embedding dimension must match
-- whichever embedding model is chosen at that time.

-- CREATE EXTENSION IF NOT EXISTS vector;

-- CREATE TABLE documents (
--     id SERIAL PRIMARY KEY,
--     name TEXT NOT NULL,
--     created_at TIMESTAMPTZ DEFAULT now()
-- );

-- CREATE TABLE chunks (
--     id SERIAL PRIMARY KEY,
--     document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
--     chunk_number INTEGER NOT NULL,
--     text TEXT NOT NULL,
--     embedding vector(384)  -- change size to match the embedding model
-- );

-- Example similarity search (cosine distance):
-- SELECT text, 1 - (embedding <=> $1) AS score
-- FROM chunks
-- ORDER BY embedding <=> $1
-- LIMIT 5;
