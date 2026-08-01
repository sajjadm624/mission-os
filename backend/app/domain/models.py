from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field


class Message(BaseModel):
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    metadata: dict = Field(default_factory=dict)
    created_at: datetime


class Conversation(BaseModel):
    id: UUID
    title: str | None
    agent: str
    created_at: datetime
    updated_at: datetime
    messages: list[Message] = Field(default_factory=list)


class ChatRequest(BaseModel):
    message: str
    conversation_id: UUID | None = None
    agent: str = "mission_controller"
