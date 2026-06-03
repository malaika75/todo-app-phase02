"""update_task MCP tool for the Todo AI Chatbot Phase III"""

import asyncio
from typing import Dict, Any
from sqlmodel import Session
from src.services.task_service import task_service
from src.models.task import TaskUpdate
import uuid


async def update_task(session: Session, user_id: str, task_id: str, title: str = None, description: str = None, is_completed: bool = None) -> Dict[str, Any]:
    """
    MCP tool to update a task for a user.

    Args:
        session: Database session
        user_id: ID of the user who owns the task
        task_id: ID of the task to update
        title: New title for the task (optional)
        description: New description for the task (optional)
        is_completed: New completion status for the task (optional)

    Returns:
        Dictionary containing the updated task information
    """
    try:
        # Prepare update data
        update_data = {}
        if title is not None:
            update_data['title'] = title
        if description is not None:
            update_data['description'] = description
        if is_completed is not None:
            update_data['is_completed'] = is_completed

        if not update_data:
            return {
                "success": False,
                "message": "No fields to update"
            }

        task_update = TaskUpdate(**update_data)

        # Convert string IDs to UUIDs
        user_uuid = uuid.UUID(user_id)
        task_uuid = uuid.UUID(task_id)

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
            "message": f"Task updated successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to update task"
        }


# Register this tool with the MCP server
from ..server import mcp_server
mcp_server.register_tool("update_task", update_task)