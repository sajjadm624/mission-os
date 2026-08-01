-- Mission OS Database Schema
-- Phase 0: Foundation

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ──────────────────────────────────────────
-- Conversations
-- ──────────────────────────────────────────

CREATE TABLE conversations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title       TEXT,
    agent       TEXT NOT NULL DEFAULT 'mission_controller',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE conversation_messages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system', 'tool')),
    content         TEXT NOT NULL,
    metadata        JSONB NOT NULL DEFAULT '{}',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation_id ON conversation_messages(conversation_id);
CREATE INDEX idx_messages_created_at ON conversation_messages(created_at);

-- ──────────────────────────────────────────
-- Knowledge Base
-- ──────────────────────────────────────────

CREATE TABLE knowledge_files (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    file_path       TEXT NOT NULL UNIQUE,  -- relative to knowledge base root
    file_hash       TEXT NOT NULL,
    last_indexed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE knowledge_chunks (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    knowledge_file_id   UUID NOT NULL REFERENCES knowledge_files(id) ON DELETE CASCADE,
    content             TEXT NOT NULL,
    -- nomic-embed-text produces 768-dim embeddings
    embedding           vector(768),
    chunk_index         INTEGER NOT NULL,
    metadata            JSONB NOT NULL DEFAULT '{}'
);

CREATE INDEX idx_chunks_file_id ON knowledge_chunks(knowledge_file_id);
-- IVFFlat index for approximate nearest-neighbour search (created after first indexing run)

-- ──────────────────────────────────────────
-- Mission Events (execution memory)
-- ──────────────────────────────────────────

CREATE TABLE mission_events (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type  TEXT NOT NULL,
    description TEXT,
    metadata    JSONB NOT NULL DEFAULT '{}',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_mission_events_type ON mission_events(event_type);
CREATE INDEX idx_mission_events_created_at ON mission_events(created_at);

-- ──────────────────────────────────────────
-- File Edit Approvals
-- ──────────────────────────────────────────

CREATE TABLE file_edit_approvals (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    file_path        TEXT NOT NULL,
    original_content TEXT,
    proposed_content TEXT NOT NULL,
    diff_text        TEXT,
    status           TEXT NOT NULL DEFAULT 'pending'
                         CHECK (status IN ('pending', 'approved', 'rejected')),
    requested_by     TEXT NOT NULL DEFAULT 'agent',
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at      TIMESTAMPTZ
);

CREATE INDEX idx_approvals_status ON file_edit_approvals(status);
