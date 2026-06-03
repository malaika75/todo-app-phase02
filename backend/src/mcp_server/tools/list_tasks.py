"""list_tasks MCP tool for the Todo AI Chatbot Phase III"""

import asyncio
from typing import Dict, Any
from sqlmodel import Session
from src.services.task_service import task_service
import uuid


async def list_tasks(session: Session, user_id: str, completed: bool = None) -> Dict[str, Any]:
    """
    MCP tool to list tasks for a user.

    Args:
        session: Database session
        user_id: ID of the user whose tasks to list
        completed: Optional filter for completed status (None=all, True=completed, False=not completed)

    Returns:
        Dictionary containing the list of tasks
    """
    try:
        # Convert user_id string to UUID
        user_uuid = uuid.UUID(user_id)

        # Get tasks based on completion status
        if completed is None:
            tasks = task_service.get_tasks(session, user_uuid)
        elif completed:
            tasks = task_service.get_tasks_by_status(session, user_uuid, "completed")
        else:
            tasks = task_service.get_tasks_by_status(session, user_uuid, "pending")

        # Format tasks for response
        formatted_tasks = []
        for task in tasks:
            formatted_tasks.append({
                "id": str(task.id),
                "title": task.title,
                "description": task.description,
                "is_completed": task.is_completed,
                "created_at": task.created_at.isoformat() if task.created_at else None,
                "updated_at": task.updated_at.isoformat() if task.updated_at else None
            })

        return {
            "success": True,
            "tasks": formatted_tasks,
            "count": len(formatted_tasks),
            "message": f"Found {len(formatted_tasks)} tasks"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to list tasks"
        }


# Register this tool with the MCP server
from ..server import mcp_server
mcp_server.register_tool("list_tasks", list_tasks)