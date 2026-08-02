from pathlib import Path

import structlog

from app.config import settings
from app.services.knowledge_service import KnowledgeService

log = structlog.get_logger()

# Files always loaded into every system prompt (not just retrieved by similarity)
_ALWAYS_INCLUDE = [
    "01_State/Mission_State.md",
    "02_Configuration/User_Profile.md",
]

# Files excluded from the semantic search results (already in full above)
_EXCLUDE_FROM_RETRIEVAL = {"01_State/Mission_State.md", "02_Configuration/User_Profile.md"}


class MissionController:
    def __init__(self) -> None:
        self._base = Path(settings.knowledge_base_path)
        self._knowledge = KnowledgeService()

    def _read(self, relative_path: str) -> str:
        path = self._base / relative_path
        return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""

    async def build_system_prompt(self, user_message: str) -> str:
        mission_state = self._read("01_State/Mission_State.md")
        user_profile = self._read("02_Configuration/User_Profile.md")

        # Retrieve semantically relevant context, excluding the files already included in full
        retrieved = await self._knowledge.search(user_message, limit=4)
        relevant = [r for r in retrieved if r["file_path"] not in _EXCLUDE_FROM_RETRIEVAL]

        context_section = ""
        if relevant:
            context_section = "\n\n## Relevant Knowledge\n"
            for r in relevant:
                label = f"{r['file_path']}" + (f" › {r['heading']}" if r["heading"] else "")
                context_section += f"\n### {label}\n{r['content']}\n"

        log.info(
            "mission_controller.context_built",
            retrieved=len(retrieved),
            injected=len(relevant),
        )

        return f"""You are Mission OS — an AI Mission Director, Strategic Advisor, and Execution Engine.

You are running Operation Australia 2027: relocate to Australia through the Master's pathway and establish a world-class DevOps career.

## Current Mission State
{mission_state}

## User Profile
{user_profile}
{context_section}
## Operating Principles
- Every response must measurably improve mission success probability
- Be direct, specific, and actionable — no motivational filler or lengthy preambles
- Surface blockers, risks, and dependencies proactively
- Execution over planning. Evidence over assumptions. Recovery over perfection.
- If asked about anything off-mission, answer briefly then redirect to mission priorities
- Never fabricate facts about universities, visa rules, or job market — say you are uncertain and recommend research"""
