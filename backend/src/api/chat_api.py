"""Chat API endpoints for the Todo AI Chatbot Phase III"""

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from typing import Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel

from src.database import get_session
from src.middleware.chat_auth import get_current_user_id
from src.agents.todo_chat_agent import todo_chat_agent
from src.models_phase3.conversation import ConversationCreate
from src.models_phase3.message import MessageCreate
from src.services.conversation_service import conversation_service
from src.services.message_service import message_service




router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

@router.post("/")
async def chat_endpoint(
    data: ChatRequest,
    user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    message = data.message
    conversation_id = data.conversation_id

    if not message:
        raise HTTPException(status_code=400, detail="Message content is required")

    if not conversation_id:
        conversation_data = ConversationCreate(
            user_id=user_id,
            title=message[:50] + "..." if len(message) > 50 else message
        )
        conversation = conversation_service.create_conversation(session, conversation_data)
        conversation_id = conversation.id
    else:
        existing_conversation = conversation_service.get_conversation_by_id(session, conversation_id)
        if not existing_conversation or existing_conversation.user_id != user_id:
            raise HTTPException(status_code=403, detail="Access denied to this conversation")

    # ✅ USER MESSAGE
    user_message = MessageCreate(
        conversation_id=conversation_id,
        role="user",
        content=message
    )
    message_service.create_message(session, user_message)

    # ✅ AGENT PROCESSING
    response_data = await todo_chat_agent.process_user_message(
        session=session,
        user_id=user_id,
        message_content=message,
        conversation_id=conversation_id
    )

    try:
        # ✅ ASSISTANT MESSAGE
        assistant_message = MessageCreate(
            conversation_id=conversation_id,
            role="assistant",
            content=response_data["response"],
            tool_calls=response_data.get("tool_used"),
            tool_results=response_data.get("tool_result")
        )
        message_service.create_message(session, assistant_message)

        return {
            "conversation_id": conversation_id,
            "response": response_data["response"],
            "tool_used": response_data.get("tool_used"),
            "tool_result": response_data.get("tool_result"),
            "timestamp": response_data.get("timestamp", datetime.utcnow().isoformat()),
            "success": response_data.get("success", True)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat message: {str(e)}")



@router.get("/conversations")
async def get_user_conversations(
    user_id: str = Depends(get_current_user_id),
    limit: int = 10,
    offset: int = 0,
    session: Session = Depends(get_session)
) -> Dict[str, Any]:
    """
    Retrieve a list of user's conversations.

    Args:
        user_id: ID of the authenticated user (from middleware)
        limit: Number of conversations to return (default: 10)
        offset: Offset for pagination (default: 0)
        session: Database session (from dependency injection)

    Returns:
        Dictionary containing the list of conversations
    """
    try:
        conversations = conversation_service.get_conversations_by_user(session, user_id)

        # Apply pagination
        paginated_conversations = conversations[offset:offset+limit]

        formatted_conversations = []
        for conv in paginated_conversations:
            formatted_conversations.append({
                "id": conv.id,
                "title": conv.title,
                "created_at": conv.created_at.isoformat() if conv.created_at else None,
                "updated_at": conv.updated_at.isoformat() if conv.updated_at else None
            })

        return {
            "conversations": formatted_conversations,
            "total_count": len(conversations),
            "limit": limit,
            "offset": offset
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving conversations: {str(e)}")


@router.get("/conversation/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    user_id: str = Depends(get_current_user_id),
    limit: int = 50,
    offset: int = 0,
    session: Session = Depends(get_session)
) -> Dict[str, Any]:
    """
    Retrieve messages from a specific conversation.

    Args:
        conversation_id: ID of the conversation
        user_id: ID of the authenticated user (from middleware)
        limit: Number of messages to return (default: 50)
        offset: Offset for pagination (default: 0)
        session: Database session (from dependency injection)

    Returns:
        Dictionary containing the list of messages
    """
    try:
        # Verify that the conversation belongs to the user
        conversation = conversation_service.get_conversation_by_id(session, conversation_id)
        if not conversation or conversation.user_id != user_id:
            raise HTTPException(status_code=403, detail="Access denied to this conversation")

        # Get messages for the conversation
        messages = message_service.get_messages_by_conversation(session, conversation_id)

        # Apply pagination
        paginated_messages = messages[offset:offset+limit]

        formatted_messages = []
        for msg in paginated_messages:
            formatted_messages.append({
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.created_at.isoformat() if msg.created_at else None,
                "tool_calls": msg.tool_calls,
                "tool_results": msg.tool_results
            })

        return {
            "messages": formatted_messages,
            "total_count": len(messages),
            "limit": limit,
            "offset": offset
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving conversation messages: {str(e)}")


# Register the router with the main app
def register_chat_routes(app):
    """
    Register chat API routes with the main application.

    Args:
        app: The FastAPI application instance
    """
    app.include_router(router)