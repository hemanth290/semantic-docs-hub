-- This is only my future plan, NOT used in the app right now.
-- Currently chunks are stored in memory and searched with TF-IDF.
--
-- Later if project becomes big, I want to move chunks to
-- PostgreSQL + pgvector. Writing schema here so I don't forget.
-- Embedding size (384) will change based on which model I use then.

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
--     embedding vector(384)
-- );

-- similarity search example:
-- SELECT text, 1 - (embedding <=> $1) AS score
-- FROM chunks
-- ORDER BY embedding <=> $1
-- LIMIT 5;
