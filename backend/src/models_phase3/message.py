from datetime import datetime
from typing import Optional, Any
from sqlmodel import Field, SQLModel
from sqlalchemy import Column, JSON
import uuid


class MessageBase(SQLModel):
    conversation_id: str = Field(foreign_key="conversations.id", nullable=False)
    role: str = Field(nullable=False)
    content: str = Field(nullable=False)


class Message(MessageBase, table=True):
    __tablename__ = "messages"
    __table_args__ = {"extend_existing": True}  # <-- add this

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True
    )

    tool_calls: Optional[Any] = Field(default=None, sa_column=Column(JSON))
    tool_results: Optional[Any] = Field(default=None, sa_column=Column(JSON))

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)



class MessageCreate(MessageBase):
    tool_calls: Optional[Any] = None
    tool_results: Optional[Any] = None


class MessageRead(MessageBase):
    id: str
    tool_calls: Optional[Any]
    tool_results: Optional[Any]
    created_at: datetime

