"""AgentExecutionLog model for the Todo AI Chatbot Phase III"""

from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
from sqlalchemy import JSON


class AgentExecutionLogBase(SQLModel):
    """Base class for AgentExecutionLog model"""
    conversation_id: str = Field(foreign_key="conversations.id", nullable=False)
    message_id: str = Field(foreign_key="messages.id", nullable=False)
    agent_type: str = Field(max_length=100, nullable=False)
    input_data: Optional[str] = Field(default=None, sa_column=JSON)
    output_data: Optional[str] = Field(default=None, sa_column=JSON)
    status: str = Field(nullable=False)


class AgentExecutionLog(AgentExecutionLogBase, table=True):
    """AgentExecutionLog model recording subagent activities"""
    __tablename__ = "agent_execution_logs"

    id: str = Field(primary_key=True)
    execution_time: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class AgentExecutionLogCreate(AgentExecutionLogBase):
    """Model for creating a new agent execution log"""
    pass


class AgentExecutionLogRead(AgentExecutionLogBase):
    """Model for reading agent execution log data"""
    id: str
    execution_time: datetime
