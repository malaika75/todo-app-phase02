from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
import uuid


class ConversationBase(SQLModel):
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    title: str = Field(max_length=255, nullable=False)


class Conversation(ConversationBase, table=True):
    __tablename__ = "conversations"
    __table_args__ = {"extend_existing": True}  # <-- add this

    id: str = Field(primary_key=True, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)



class ConversationCreate(ConversationBase):
    pass


class ConversationRead(ConversationBase):
    id: str
    created_at: datetime
    updated_at: datetime
