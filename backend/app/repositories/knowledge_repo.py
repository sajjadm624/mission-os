import uuid
import json

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class KnowledgeRepository:
    async def is_current(self, session: AsyncSession, file_path: str, file_hash: str) -> bool:
        row = await session.execute(
            text("SELECT file_hash FROM knowledge_files WHERE file_path = :p"),
            {"p": file_path},
        )
        r = row.fetchone()
        return r is not None and r.file_hash == file_hash

    async def upsert_file(
        self,
        session: AsyncSession,
        file_path: str,
        file_hash: str,
        chunks: list[dict],
        embeddings: list[list[float] | None],
    ) -> None:
        row = await session.execute(
            text("SELECT id FROM knowledge_files WHERE file_path = :p"),
            {"p": file_path},
        )
        r = row.fetchone()

        if r:
            file_id = str(r.id)
            await session.execute(
                text("DELETE FROM knowledge_chunks WHERE knowledge_file_id = :fid"),
                {"fid": file_id},
            )
            await session.execute(
                text("UPDATE knowledge_files SET file_hash = :h, last_indexed_at = NOW() WHERE id = :id"),
                {"h": file_hash, "id": file_id},
            )
        else:
            file_id = str(uuid.uuid4())
            await session.execute(
                text("INSERT INTO knowledge_files (id, file_path, file_hash) VALUES (:id, :p, :h)"),
                {"id": file_id, "p": file_path, "h": file_hash},
            )

        for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            # Format embedding as PostgreSQL vector literal; NULL when embedding failed
            emb_str = "[" + ",".join(str(x) for x in emb) + "]" if emb else None
            await session.execute(
                text(
                    "INSERT INTO knowledge_chunks "
                    "(id, knowledge_file_id, content, embedding, chunk_index, metadata) "
                    "VALUES (:id, :fid, :content, CAST(:emb AS vector), :idx, CAST(:meta AS jsonb))"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "fid": file_id,
                    "content": chunk["content"],
                    "emb": emb_str,
                    "idx": i,
                    "meta": json.dumps({"heading": chunk.get("heading", ""), "file_path": file_path}),
                },
            )

        await session.commit()

    async def search(
        self,
        session: AsyncSession,
        query_embedding: list[float],
        limit: int = 5,
    ) -> list[dict]:
        emb_str = "[" + ",".join(str(x) for x in query_embedding) + "]"
        rows = await session.execute(
            text("""
                SELECT
                    kc.content,
                    kc.metadata,
                    kf.file_path,
                    1 - (kc.embedding <=> CAST(:emb AS vector)) AS similarity
                FROM knowledge_chunks kc
                JOIN knowledge_files kf ON kc.knowledge_file_id = kf.id
                WHERE kc.embedding IS NOT NULL
                ORDER BY kc.embedding <=> CAST(:emb AS vector)
                LIMIT :limit
            """),
            {"emb": emb_str, "limit": limit},
        )
        return [
            {
                "content": r.content,
                "file_path": r.file_path,
                "heading": (r.metadata or {}).get("heading", ""),
                "similarity": round(float(r.similarity), 4),
            }
            for r in rows
        ]

    async def status(self, session: AsyncSession) -> dict:
        files_row = await session.execute(text("SELECT COUNT(*) AS n FROM knowledge_files"))
        chunks_row = await session.execute(
            text("SELECT COUNT(*) AS n FROM knowledge_chunks WHERE embedding IS NOT NULL")
        )
        last_row = await session.execute(
            text("SELECT MAX(last_indexed_at) AS t FROM knowledge_files")
        )
        return {
            "indexed_files": files_row.fetchone().n,
            "indexed_chunks": chunks_row.fetchone().n,
            "last_indexed_at": last_row.fetchone().t,
        }
