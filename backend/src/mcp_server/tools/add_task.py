"""add_task MCP tool for the Todo AI Chatbot Phase III"""

import asyncio
from typing import Dict, Any
from sqlmodel import Session
from src.services.task_service import task_service
from src.models.task import TaskCreate
import uuid


async def add_task(session: Session, user_id: str, title: str, description: str = None) -> Dict[str, Any]:
    """
    MCP tool to add a new task for a user.

    Args:
        session: Database session
        user_id: ID of the user for whom to create the task
        title: Title of the task
        description: Optional description of the task

    Returns:
        Dictionary containing the created task information
    """
    try:
        # Create task data
        task_data = TaskCreate(
            title=title,
            description=description or "",
            is_completed=False
        )

        # Convert user_id string to UUID
        user_uuid = uuid.UUID(user_id)

        # Use the existing task service to create the task
        created_task = task_service.create_task(session, task_data, user_uuid)

        return {
            "success": True,
            "task_id": str(created_task.id),
            "message": f"Task '{title}' created successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to create task"
        }


# Register this tool with the MCP server
from ..server import mcp_server
mcp_server.register_tool("add_task", add_task)