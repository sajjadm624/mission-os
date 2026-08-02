import httpx
import structlog

from app.config import settings

log = structlog.get_logger()


class EmbeddingService:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=settings.ollama_base_url,
            timeout=httpx.Timeout(60.0, connect=10.0),
        )

    async def embed(self, text: str) -> list[float] | None:
        """Return a 768-dim embedding vector, or None if Ollama is unavailable."""
        try:
            res = await self._client.post(
                "/api/embeddings",
                json={"model": settings.embedding_model, "prompt": text},
            )
            res.raise_for_status()
            return res.json()["embedding"]
        except httpx.ConnectError:
            log.error("embedding.connect_error", url=settings.ollama_base_url)
            return None
        except httpx.HTTPStatusError as e:
            log.error("embedding.http_error", status=e.response.status_code)
            return None
        except Exception as e:
            log.error("embedding.unexpected_error", error=str(e))
            return None

    async def close(self) -> None:
        await self._client.aclose()
