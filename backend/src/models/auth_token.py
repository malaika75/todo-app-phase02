from sqlmodel import SQLModel, Field
from datetime import datetime
import uuid
from typing import Optional


class AuthTokenBase(SQLModel):
    token: str = Field(primary_key=True)  # JWT token
    user_id: uuid.UUID = Field(foreign_key="user.id")
    expires_at: datetime = Field(nullable=False)


class AuthToken(AuthTokenBase, table=True):
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4)
    created_at: datetime = Field(default=datetime.utcnow())


class AuthTokenCreate(AuthTokenBase):
    pass


class AuthTokenRead(AuthTokenBase):
    id: uuid.UUID
    created_at: datetime