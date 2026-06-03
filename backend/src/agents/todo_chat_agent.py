"""TodoChatAgent for the Todo AI Chatbot Phase III"""

from typing import Dict, Any
from sqlmodel import Session
from datetime import datetime
from .intent_analysis_agent import intent_analysis_agent
from .task_execution_agent import task_execution_agent
from .response_formatting_agent import response_formatting_agent


class TodoChatAgent:
    """
    Primary agent that orchestrates the conversation flow.
    """

    def __init__(self):
        self.intent_analysis_agent = intent_analysis_agent
        self.task_execution_agent = task_execution_agent
        self.response_formatting_agent = response_formatting_agent

    async def process_user_message(self,
                                  session: Session,
                                  user_id: str,
                                  message_content: str,
                                  conversation_id: str = None) -> Dict[str, Any]:
        """
        Process a user message and generate an appropriate response.

        Args:
            session: Database session
            user_id: ID of the user sending the message
            message_content: Content of the user's message
            conversation_id: ID of the conversation (optional, will create new if None)

        Returns:
            Dictionary containing the response and metadata
        """
        # Step 1: Analyze the user's intent
        intent_analysis_result = self.intent_analysis_agent.analyze_intent(message_content)

        # Add user_id to entities for downstream processing
        intent_analysis_result["entities"]["user_id"] = user_id

        # Step 2: Execute the appropriate action based on intent
        execution_result = await self.task_execution_agent.execute_intent(
            session=session,
            intent_data=intent_analysis_result
        )

        # Step 3: Format the response for the user
        formatted_response = self.response_formatting_agent.format_response(
            tool_result=execution_result,
            original_input=message_content
        )

        # Step 4: Prepare the final response
        response_data = {
            "conversation_id": conversation_id or self._generate_conversation_id(),
            "response": formatted_response,
            "tool_used": intent_analysis_result["intent"],
            "tool_result": execution_result,
            "timestamp": datetime.utcnow().isoformat(),
            "success": execution_result.get("success", False)
        }

        return response_data

    def _generate_conversation_id(self) -> str:
        """
        Generate a conversation ID if one wasn't provided.

        Returns:
            Generated conversation ID
        """
        import uuid
        return str(uuid.uuid4())

    async def get_conversation_history(self,
                                     session: Session,
                                     user_id: str,
                                     conversation_id: str,
                                     limit: int = 50,
                                     offset: int = 0) -> Dict[str, Any]:
        """
        Retrieve conversation history.

        Args:
            session: Database session
            user_id: ID of the user
            conversation_id: ID of the conversation to retrieve
            limit: Number of messages to retrieve
            offset: Offset for pagination

        Returns:
            Dictionary containing conversation history
        """
        # Import the message service to retrieve messages
        from ..services.message_service import message_service

        try:
            # Get messages for the conversation
            messages = message_service.get_messages_by_conversation(session, conversation_id)

            # Limit and offset results
            limited_messages = messages[offset:offset+limit]

            formatted_messages = []
            for msg in limited_messages:
                formatted_messages.append({
                    "id": msg.id,
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.created_at.isoformat() if msg.created_at else None,
                    "tool_calls": msg.tool_calls,
                    "tool_results": msg.tool_results
                })

            return {
                "conversation_id": conversation_id,
                "messages": formatted_messages,
                "total_count": len(messages),
                "limit": limit,
                "offset": offset
            }
        except Exception as e:
            return {
                "error": str(e),
                "message": "Failed to retrieve conversation history"
            }


# Global instance
todo_chat_agent = TodoChatAgent()