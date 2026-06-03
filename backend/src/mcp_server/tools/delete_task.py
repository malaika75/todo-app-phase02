"""delete_task MCP tool for the Todo AI Chatbot Phase III"""

import asyncio
from typing import Dict, Any
from sqlmodel import Session
from src.services.task_service import task_service
import uuid


async def delete_task(session: Session, user_id: str, task_id: str) -> Dict[str, Any]:
    """
    MCP tool to delete a task.

    Args:
        session: Database session
        user_id: ID of the user who owns the task
        task_id: ID of the task to delete

    Returns:
        Dictionary containing the deletion result
    """
    try:
        # Convert string IDs to UUIDs
        user_uuid = uuid.UUID(user_id)
        task_uuid = uuid.UUID(task_id)

        # Delete the task
        success = task_service.delete_task(session, task_uuid, user_uuid)

        if success:
            return {
                "success": True,
                "message": "Task deleted successfully"
            }
        else:
            return {
                "success": False,
                "message": "Task not found or not owned by user"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to delete task"
        }


# Register this tool with the MCP server
from ..server import mcp_server
mcp_server.register_tool("delete_task", delete_task)