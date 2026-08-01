from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models import Conversation, Message


class ConversationRepository:
    async def create(
        self, session: AsyncSession, title: str | None = None, agent: str = "mission_controller"
    ) -> Conversation:
        conv_id = uuid4()
        await session.execute(
            text("INSERT INTO conversations (id, title, agent) VALUES (:id, :title, :agent)"),
            {"id": str(conv_id), "title": title, "agent": agent},
        )
        await session.commit()
        row = await session.execute(
            text("SELECT id, title, agent, created_at, updated_at FROM conversations WHERE id = :id"),
            {"id": str(conv_id)},
        )
        r = row.fetchone()
        return Conversation(id=r.id, title=r.title, agent=r.agent, created_at=r.created_at, updated_at=r.updated_at)

    async def get(self, session: AsyncSession, conv_id: UUID) -> Conversation | None:
        row = await session.execute(
            text("SELECT id, title, agent, created_at, updated_at FROM conversations WHERE id = :id"),
            {"id": str(conv_id)},
        )
        r = row.fetchone()
        if not r:
            return None
        return Conversation(id=r.id, title=r.title, agent=r.agent, created_at=r.created_at, updated_at=r.updated_at)

    async def get_all(self, session: AsyncSession, limit: int = 50) -> list[Conversation]:
        rows = await session.execute(
            text(
                "SELECT id, title, agent, created_at, updated_at "
                "FROM conversations ORDER BY updated_at DESC LIMIT :limit"
            ),
            {"limit": limit},
        )
        return [
            Conversation(id=r.id, title=r.title, agent=r.agent, created_at=r.created_at, updated_at=r.updated_at)
            for r in rows
        ]

    async def add_message(
        self, session: AsyncSession, conv_id: UUID, role: str, content: str
    ) -> Message:
        msg_id = uuid4()
        await session.execute(
            text(
                "INSERT INTO conversation_messages (id, conversation_id, role, content) "
                "VALUES (:id, :conv_id, :role, :content)"
            ),
            {"id": str(msg_id), "conv_id": str(conv_id), "role": role, "content": content},
        )
        await session.execute(
            text("UPDATE conversations SET updated_at = NOW() WHERE id = :id"),
            {"id": str(conv_id)},
        )
        await session.commit()
        row = await session.execute(
            text(
                "SELECT id, conversation_id, role, content, metadata, created_at "
                "FROM conversation_messages WHERE id = :id"
            ),
            {"id": str(msg_id)},
        )
        r = row.fetchone()
        return Message(
            id=r.id,
            conversation_id=r.conversation_id,
            role=r.role,
            content=r.content,
            metadata=r.metadata or {},
            created_at=r.created_at,
        )

    async def get_messages(self, session: AsyncSession, conv_id: UUID) -> list[Message]:
        rows = await session.execute(
            text(
                "SELECT id, conversation_id, role, content, metadata, created_at "
                "FROM conversation_messages WHERE conversation_id = :id ORDER BY created_at ASC"
            ),
            {"id": str(conv_id)},
        )
        return [
            Message(
                id=r.id,
                conversation_id=r.conversation_id,
                role=r.role,
                content=r.content,
                metadata=r.metadata or {},
                created_at=r.created_at,
            )
            for r in rows
        ]

    async def delete(self, session: AsyncSession, conv_id: UUID) -> None:
        await session.execute(
            text("DELETE FROM conversations WHERE id = :id"), {"id": str(conv_id)}
        )
        await session.commit()
