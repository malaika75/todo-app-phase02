"""complete_task MCP tool for the Todo AI Chatbot Phase III"""

import asyncio
from typing import Dict, Any
from sqlmodel import Session
from src.services.task_service import task_service
from src.models.task import TaskUpdate
import uuid


async def complete_task(session: Session, user_id: str, task_id: str) -> Dict[str, Any]:
    """
    MCP tool to mark a task as completed.

    Args:
        session: Database session
        user_id: ID of the user who owns the task
        task_id: ID of the task to mark as completed

    Returns:
        Dictionary containing the updated task information
    """
    try:
        # Convert string IDs to UUIDs
        user_uuid = uuid.UUID(user_id)
        task_uuid = uuid.UUID(task_id)

        # Prepare update data to mark as completed
        task_update = TaskUpdate(is_completed=True)

        # Update the task
        updated_task = task_service.update_task(session, task_uuid, user_uuid, task_update)

        if updated_task is None:
            return {
                "success": False,
                "message": "Task not found or not owned by user"
            }

        return {
            "success": True,
            "task": {
                "id": str(updated_task.id),
                "title": updated_task.title,
                "description": updated_task.description,
                "is_completed": updated_task.is_completed,
                "created_at": updated_task.created_at.isoformat() if updated_task.created_at else None,
                "updated_at": updated_task.updated_at.isoformat() if updated_task.updated_at else None
            },
            "message": f"Task '{updated_task.title}' marked as completed"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to complete task"
        }


# Register this tool with the MCP server
from ..server import mcp_server
mcp_server.register_tool("complete_task", complete_task)