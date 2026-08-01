import json
from typing import AsyncGenerator

import httpx
import structlog

from app.config import settings

log = structlog.get_logger()


class LLMService:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=settings.ollama_base_url,
            # Long timeout: 14B models can take time on first token
            timeout=httpx.Timeout(300.0, connect=10.0),
        )

    async def stream_chat(
        self,
        messages: list[dict],
        model: str | None = None,
    ) -> AsyncGenerator[str, None]:
        """Yield text tokens from Ollama as they arrive."""
        payload = {
            "model": model or settings.llm_model,
            "messages": messages,
            "stream": True,
        }
        log.info("llm.stream_chat.start", model=payload["model"], n_messages=len(messages))
        try:
            async with self._client.stream("POST", "/api/chat", json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    data = json.loads(line)
                    if data.get("done"):
                        log.info("llm.stream_chat.done")
                        return
                    token = data.get("message", {}).get("content", "")
                    if token:
                        yield token
        except httpx.ConnectError:
            log.error("llm.connect_error", url=settings.ollama_base_url)
            yield "\n\n⚠️ **Cannot reach Ollama.** Make sure it is running and `OLLAMA_BASE_URL` is correct."
        except httpx.HTTPStatusError as e:
            log.error("llm.http_error", status=e.response.status_code)
            if e.response.status_code == 404:
                yield f"\n\n⚠️ **Model `{payload['model']}` not found.** Run: `ollama pull {payload['model']}`"
            else:
                yield f"\n\n⚠️ **Ollama error {e.response.status_code}.**"
        except Exception as e:
            log.error("llm.unexpected_error", error=str(e))
            yield f"\n\n⚠️ **Unexpected error:** {e}"

    async def close(self) -> None:
        await self._client.aclose()
