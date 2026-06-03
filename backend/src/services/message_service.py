"""Message service for the Todo AI Chatbot Phase III"""

from typing import List, Optional
from sqlmodel import Session, select
import sys
import os

# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models_phase3.message import Message, MessageCreate


class MessageService:
    def create_message(self, session: Session, message_data: MessageCreate) -> Message:
        """Create a new message"""
        message = Message(**message_data.dict())
        session.add(message)
        session.commit()
        session.refresh(message)
        return message

    def get_message_by_id(self, session: Session, message_id: str) -> Optional[Message]:
        """Retrieve a message by its ID"""
        statement = select(Message).where(Message.id == message_id)
        return session.exec(statement).first()

    def get_messages_by_conversation(self, session: Session, conversation_id: str) -> List[Message]:
        """Retrieve all messages for a specific conversation"""
        statement = select(Message).where(Message.conversation_id == conversation_id)
        return session.exec(statement).all()

    def update_message(self, session: Session, message_id: str, message_data: MessageCreate) -> Optional[Message]:
        """Update a message"""
        message = self.get_message_by_id(session, message_id)
        if not message:
            return None

        for key, value in message_data.dict().items():
            setattr(message, key, value)

        session.add(message)
        session.commit()
        session.refresh(message)
        return message

    def delete_message(self, session: Session, message_id: str) -> bool:
        """Delete a message"""
        message = self.get_message_by_id(session, message_id)
        if not message:
            return False

        session.delete(message)
        session.commit()
        return True


# Global instance
message_service = MessageService()
