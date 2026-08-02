import hashlib
from pathlib import Path

import structlog

import app.core.database as db_module
from app.config import settings
from app.repositories.knowledge_repo import KnowledgeRepository
from app.services.embedding_service import EmbeddingService

log = structlog.get_logger()


def _chunk_markdown(content: str, max_chars: int = 1500) -> list[dict]:
    """Split markdown into semantically coherent chunks, keeping heading context."""
    raw_chunks: list[dict] = []
    current_heading = ""
    current_lines: list[str] = []

    def flush() -> None:
        text = "\n".join(current_lines).strip()
        if text:
            body = f"{current_heading}\n\n{text}".strip() if current_heading else text
            raw_chunks.append({"content": body, "heading": current_heading})

    for line in content.split("\n"):
        if line.startswith("#"):
            flush()
            current_heading = line.strip()
            current_lines = []
        else:
            current_lines.append(line)
    flush()

    # Split chunks that exceed max_chars by paragraph boundary
    final: list[dict] = []
    for chunk in raw_chunks:
        if len(chunk["content"]) <= max_chars:
            final.append(chunk)
            continue
        paragraphs = [p for p in chunk["content"].split("\n\n") if p.strip()]
        current_paras: list[str] = []
        current_len = 0
        for para in paragraphs:
            if current_len + len(para) > max_chars and current_paras:
                final.append({"content": "\n\n".join(current_paras), "heading": chunk["heading"]})
                current_paras = [para]
                current_len = len(para)
            else:
                current_paras.append(para)
                current_len += len(para) + 2
        if current_paras:
            final.append({"content": "\n\n".join(current_paras), "heading": chunk["heading"]})

    return final


class KnowledgeService:
    def __init__(self) -> None:
        self._repo = KnowledgeRepository()
        self._embedding = EmbeddingService()

    async def index_all(self, force: bool = False) -> dict:
        base = Path(settings.knowledge_base_path)
        if not base.exists():
            log.warning("knowledge.base_not_found", path=str(base))
            return {"indexed": 0, "skipped": 0, "errors": 0}

        md_files = sorted(base.rglob("*.md"))
        log.info("knowledge.index.start", total=len(md_files), force=force)

        indexed = skipped = errors = 0

        async with db_module.AsyncSessionFactory() as session:
            for path in md_files:
                rel = str(path.relative_to(base))
                try:
                    content = path.read_text(encoding="utf-8", errors="ignore")
                    file_hash = hashlib.sha256(content.encode()).hexdigest()

                    if not force and await self._repo.is_current(session, rel, file_hash):
                        skipped += 1
                        continue

                    chunks = _chunk_markdown(content)
                    embeddings = [await self._embedding.embed(c["content"]) for c in chunks]

                    await self._repo.upsert_file(session, rel, file_hash, chunks, embeddings)
                    log.info("knowledge.indexed", file=rel, chunks=len(chunks))
                    indexed += 1
                except Exception as e:
                    log.error("knowledge.index.error", file=rel, error=str(e))
                    await session.rollback()  # reset aborted transaction so next file can proceed
                    errors += 1

        log.info("knowledge.index.done", indexed=indexed, skipped=skipped, errors=errors)
        return {"indexed": indexed, "skipped": skipped, "errors": errors}

    async def search(self, query: str, limit: int = 5) -> list[dict]:
        embedding = await self._embedding.embed(query)
        if not embedding:
            return []
        async with db_module.AsyncSessionFactory() as session:
            return await self._repo.search(session, embedding, limit)
