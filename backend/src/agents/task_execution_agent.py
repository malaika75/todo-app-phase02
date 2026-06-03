"""TaskExecutionAgent for the Todo AI Chatbot Phase III"""

from typing import Dict, Any
from sqlmodel import Session
import json
from .intent_analysis_agent import Intent, intent_analysis_agent


class TaskExecutionAgent:
    """
    Agent responsible for mapping intents to MCP tools and executing them.
    """

    def __init__(self):
        # We'll use the actual MCP tools created in the tools directory
        self.mcp_tools = {}

    async def execute_intent(self, session: Session, intent_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the appropriate MCP tool based on the analyzed intent.

        Args:
            session: Database session
            intent_data: Dictionary containing intent and entities

        Returns:
            Result from the MCP tool execution
        """
        intent = intent_data.get("intent", "")
        entities = intent_data.get("entities", {})
        raw_input = intent_data.get("raw_input", "")

        # Execute based on intent
        if intent == Intent.CREATE_TASK.value:
            return await self._execute_create_task(session, entities, raw_input)
        elif intent == Intent.LIST_TASKS.value:
            return await self._execute_list_tasks(session, entities)
        elif intent == Intent.UPDATE_TASK.value:
            return await self._execute_update_task(session, entities)
        elif intent == Intent.COMPLETE_TASK.value:
            return await self._execute_complete_task(session, entities)
        elif intent == Intent.DELETE_TASK.value:
            return await self._execute_delete_task(session, entities)
        else:
            return {
                "success": False,
                "message": "Unable to understand your request. Please try rephrasing.",
                "user_input": raw_input
            }

    async def _execute_create_task(self, session: Session, entities: Dict[str, Any], raw_input: str) -> Dict[str, Any]:
        """
        Execute the create task intent.

        Args:
            session: Database session
            entities: Extracted entities from the input
            raw_input: Original user input

        Returns:
            Result of the task creation
        """
        # Import the MCP tool function directly
        from ..mcp_server.tools.add_task import add_task

        # Determine the task title - either from entities or by extracting from raw input
        title = entities.get("title", "").strip()

        if not title:
            # If we couldn't extract the title from entities, try to extract it from raw input
            # Remove common task creation words to isolate the actual task
            common_words = [
                "add", "create", "make", "new", "task", "todo", "remember", "remind me",
                "don't forget", "put down", "write", "save", "to", "a", "the", "that",
                "i", "want", "need", "should", "will", "would"
            ]

            words = raw_input.split()
            task_words = [word for word in words if word.lower() not in common_words]
            title = " ".join(task_words).strip().capitalize()

        if not title:
            return {
                "success": False,
                "message": "I couldn't identify what task you want to create. Please specify the task clearly."
            }

        # Extract description if available
        description = entities.get("description", "")

        # Call the MCP tool to add the task
        result = await add_task(
            session=session,
            user_id=entities.get("user_id", ""),  # This will be provided by the chat endpoint
            title=title,
            description=description
        )

        return result

    async def _execute_list_tasks(self, session: Session, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the list tasks intent.

        Args:
            session: Database session
            entities: Extracted entities from the input

        Returns:
            Result of the task listing
        """
        # Import the MCP tool function directly
        from ..mcp_server.tools.list_tasks import list_tasks

        # Determine if we need to filter by completion status
        completed_filter = None  # By default, list all tasks

        # Call the MCP tool to list tasks
        result = await list_tasks(
            session=session,
            user_id=entities.get("user_id", "")  # This will be provided by the chat endpoint
        )

        # Format the result for the chat response
        if result["success"]:
            tasks = result["tasks"]
            count = result["count"]

            if count == 0:
                result["message"] = "You don't have any tasks right now."
            else:
                # Format tasks into a readable list
                task_list = []
                for i, task in enumerate(tasks, 1):
                    status = "✓" if task["is_completed"] else "○"
                    task_str = f"{i}. [{status}] {task['title']}"
                    if task["description"]:
                        task_str += f" - {task['description']}"
                    task_list.append(task_str)

                result["formatted_tasks"] = task_list
                result["message"] = f"You have {count} task(s):\n" + "\n".join(task_list)

        return result

    async def _execute_update_task(self, session: Session, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the update task intent.

        Args:
            session: Database session
            entities: Extracted entities from the input

        Returns:
            Result of the task update
        """
        # Import the MCP tool function directly
        from ..mcp_server.tools.update_task import update_task
        from ..services.task_service import task_service
        import uuid

        # Extract task identifier (either number or title) and new details
        task_number = entities.get("task_number")
        task_title = entities.get("task_title")
        new_title = entities.get("title", "")
        new_description = entities.get("description", "")
        new_status = entities.get("is_completed")
        user_id = entities.get("user_id", "")

        if not task_number and not task_title:
            return {
                "success": False,
                "message": "I couldn't identify which task you want to update. Please specify the task number or title."
            }

        # If we have a task title, we need to find the task ID first
        if task_title and not task_number:
            try:
                user_uuid = uuid.UUID(user_id)
                tasks = task_service.get_tasks(session, user_uuid)

                # Search for task by title (case-insensitive partial match)
                matching_task = None
                for task in tasks:
                    if task_title.lower() in task.title.lower():
                        matching_task = task
                        break

                if not matching_task:
                    return {
                        "success": False,
                        "message": f"I couldn't find a task matching '{task_title}'. Please check the task name and try again."
                    }

                task_id = str(matching_task.id)
            except Exception as e:
                return {
                    "success": False,
                    "message": f"Error finding task: {str(e)}"
                }
        else:
            # If we have a task number, we need to get the task by index
            try:
                user_uuid = uuid.UUID(user_id)
                tasks = task_service.get_tasks(session, user_uuid)

                if task_number < 1 or task_number > len(tasks):
                    return {
                        "success": False,
                        "message": f"Task number {task_number} not found. You have {len(tasks)} tasks."
                    }

                task_id = str(tasks[task_number - 1].id)
            except Exception as e:
                return {
                    "success": False,
                    "message": f"Error finding task: {str(e)}"
                }

        result = await update_task(
            session=session,
            user_id=user_id,
            task_id=task_id,
            title=new_title if new_title else None,
            description=new_description if new_description else None,
            is_completed=new_status if new_status is not None else None
        )

        return result

    async def _execute_complete_task(self, session: Session, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the complete task intent.

        Args:
            session: Database session
            entities: Extracted entities from the input

        Returns:
            Result of the task completion
        """
        # Import the MCP tool function directly
        from ..mcp_server.tools.complete_task import complete_task
        from ..services.task_service import task_service
        import uuid

        # Extract task identifier (either number or title)
        task_number = entities.get("task_number")
        task_title = entities.get("task_title")
        user_id = entities.get("user_id", "")

        if not task_number and not task_title:
            return {
                "success": False,
                "message": "I couldn't identify which task you want to complete. Please specify the task number or title."
            }

        # If we have a task title, we need to find the task ID first
        if task_title and not task_number:
            try:
                user_uuid = uuid.UUID(user_id)
                tasks = task_service.get_tasks(session, user_uuid)

                # Search for task by title (case-insensitive partial match)
                matching_task = None
                for task in tasks:
                    if task_title.lower() in task.title.lower():
                        matching_task = task
                        break

                if not matching_task:
                    return {
                        "success": False,
                        "message": f"I couldn't find a task matching '{task_title}'. Please check the task name and try again."
                    }

                task_id = str(matching_task.id)
            except Exception as e:
                return {
                    "success": False,
                    "message": f"Error finding task: {str(e)}"
                }
        else:
            # If we have a task number, we need to get the task by index
            try:
                user_uuid = uuid.UUID(user_id)
                tasks = task_service.get_tasks(session, user_uuid)

                if task_number < 1 or task_number > len(tasks):
                    return {
                        "success": False,
                        "message": f"Task number {task_number} not found. You have {len(tasks)} tasks."
                    }

                task_id = str(tasks[task_number - 1].id)
            except Exception as e:
                return {
                    "success": False,
                    "message": f"Error finding task: {str(e)}"
                }

        result = await complete_task(
            session=session,
            user_id=user_id,
            task_id=task_id
        )

        return result

    async def _execute_delete_task(self, session: Session, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the delete task intent.

        Args:
            session: Database session
            entities: Extracted entities from the input

        Returns:
            Result of the task deletion
        """
        # Import the MCP tool function directly
        from ..mcp_server.tools.delete_task import delete_task
        from ..services.task_service import task_service
        import uuid

        # Extract task identifier (either number or title)
        task_number = entities.get("task_number")
        task_title = entities.get("task_title")
        user_id = entities.get("user_id", "")

        if not task_number and not task_title:
            return {
                "success": False,
                "message": "I couldn't identify which task you want to delete. Please specify the task number or title."
            }

        # If we have a task title, we need to find the task ID first
        if task_title and not task_number:
            try:
                user_uuid = uuid.UUID(user_id)
                tasks = task_service.get_tasks(session, user_uuid)

                # Search for task by title (case-insensitive partial match)
                matching_task = None
                for task in tasks:
                    if task_title.lower() in task.title.lower():
                        matching_task = task
                        break

                if not matching_task:
                    return {
                        "success": False,
                        "message": f"I couldn't find a task matching '{task_title}'. Please check the task name and try again."
                    }

                task_id = str(matching_task.id)
            except Exception as e:
                return {
                    "success": False,
                    "message": f"Error finding task: {str(e)}"
                }
        else:
            # If we have a task number, we need to get the task by index
            try:
                user_uuid = uuid.UUID(user_id)
                tasks = task_service.get_tasks(session, user_uuid)

                if task_number < 1 or task_number > len(tasks):
                    return {
                        "success": False,
                        "message": f"Task number {task_number} not found. You have {len(tasks)} tasks."
                    }

                task_id = str(tasks[task_number - 1].id)
            except Exception as e:
                return {
                    "success": False,
                    "message": f"Error finding task: {str(e)}"
                }

        result = await delete_task(
            session=session,
            user_id=user_id,
            task_id=task_id
        )

        return result


# Global instance
task_execution_agent = TaskExecutionAgent()