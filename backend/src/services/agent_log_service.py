"""AgentExecutionLog service for the Todo AI Chatbot Phase III"""

from typing import List, Optional
from sqlmodel import Session, select
from src.models_phase3.agent_log import (
    AgentExecutionLog,
    AgentExecutionLogCreate,
)


class AgentLogService:
    def create_agent_log(
        self, session: Session, log_data: AgentExecutionLogCreate
    ) -> AgentExecutionLog:
        """Create a new agent execution log"""
        log = AgentExecutionLog(**log_data.dict())
        session.add(log)
        session.commit()
        session.refresh(log)
        return log

    def get_agent_log_by_id(
        self, session: Session, log_id: str
    ) -> Optional[AgentExecutionLog]:
        """Retrieve an agent log by its ID"""
        statement = select(AgentExecutionLog).where(AgentExecutionLog.id == log_id)
        return session.exec(statement).first()

    def get_logs_by_conversation(
        self, session: Session, conversation_id: str
    ) -> List[AgentExecutionLog]:
        """Retrieve all agent logs for a specific conversation"""
        statement = select(AgentExecutionLog).where(
            AgentExecutionLog.conversation_id == conversation_id
        )
        return session.exec(statement).all()

    def get_logs_by_message(
        self, session: Session, message_id: str
    ) -> List[AgentExecutionLog]:
        """Retrieve all agent logs for a specific message"""
        statement = select(AgentExecutionLog).where(
            AgentExecutionLog.message_id == message_id
        )
        return session.exec(statement).all()

    def update_agent_log(
        self,
        session: Session,
        log_id: str,
        log_data: AgentExecutionLogCreate,
    ) -> Optional[AgentExecutionLog]:
        """Update an agent log"""
        log = self.get_agent_log_by_id(session, log_id)
        if log:
            for key, value in log_data.dict().items():
                setattr(log, key, value)
            session.add(log)
            session.commit()
            session.refresh(log)
        return log

    def delete_agent_log(self, session: Session, log_id: str) -> bool:
        """Delete an agent log"""
        log = self.get_agent_log_by_id(session, log_id)
        if log:
            session.delete(log)
            session.commit()
            return True
        return False


# Global instance
agent_log_service = AgentLogService()
