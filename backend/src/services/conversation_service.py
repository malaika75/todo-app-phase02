# src/services/conversation_service.py

from typing import List, Optional
from sqlmodel import Session
import uuid
from src.models_phase3.conversation import Conversation, ConversationCreate

class ConversationService:

    def create_conversation(self, session: Session, conversation_data: ConversationCreate) -> Conversation:
        conversation = Conversation(
            id=str(uuid.uuid4()),
            user_id=conversation_data.user_id,
            title=conversation_data.title,
        )
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        return conversation

    def get_conversation_by_id(self, session: Session, conversation_id: str) -> Optional[Conversation]:
        return session.query(Conversation).filter(Conversation.id == conversation_id).first()

    def get_conversations_by_user(self, session: Session, user_id: str):
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return []
        return session.query(Conversation).filter(Conversation.user_id == user_uuid).all()

    def update_conversation(self, session: Session, conversation_id: str, conversation_data: ConversationCreate) -> Optional[Conversation]:
        conversation = self.get_conversation_by_id(session, conversation_id)
        if conversation:
            for key, value in conversation_data.dict().items():
                setattr(conversation, key, value)
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
        return conversation

    def delete_conversation(self, session: Session, conversation_id: str) -> bool:
        conversation = self.get_conversation_by_id(session, conversation_id)
        if conversation:
            session.delete(conversation)
            session.commit()
            return True
        return False

# ✅ Global instance
conversation_service = ConversationService()
