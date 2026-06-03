"""Tool execution skill for the Todo AI Chatbot Phase III"""

from typing import Dict, Any, Optional
from sqlmodel import Session
import logging


async def execute_mcp_tool(session: Session, tool_name: str, **params) -> Dict[str, Any]:
    """
    Execute an MCP tool safely with error handling.

    Args:
        session: Database session
        tool_name: Name of the tool to execute
        **params: Parameters to pass to the tool

    Returns:
        Dictionary containing the tool execution result
    """
    try:
        # Import the appropriate tool based on the tool name
        if tool_name == "add_task":
            from ..mcp_server.tools.add_task import add_task
            result = await add_task(session, **params)
        elif tool_name == "list_tasks":
            from ..mcp_server.tools.list_tasks import list_tasks
            result = await list_tasks(session, **params)
        elif tool_name == "update_task":
            from ..mcp_server.tools.update_task import update_task
            result = await update_task(session, **params)
        elif tool_name == "complete_task":
            from ..mcp_server.tools.complete_task import complete_task
            result = await complete_task(session, **params)
        elif tool_name == "delete_task":
            from ..mcp_server.tools.delete_task import delete_task
            result = await delete_task(session, **params)
        else:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}",
                "message": f"Tool '{tool_name}' not found"
            }

        return result

    except ImportError as e:
        logging.error(f"Failed to import tool {tool_name}: {str(e)}")
        return {
            "success": False,
            "error": f"Failed to import tool {tool_name}",
            "message": f"Could not access the {tool_name} tool"
        }
    except Exception as e:
        logging.error(f"Error executing tool {tool_name}: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": f"An error occurred while executing the {tool_name} tool"
        }


async def execute_tool_with_validation(session: Session, tool_name: str, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
    """
    Execute an MCP tool with user access validation.

    Args:
        session: Database session
        tool_name: Name of the tool to execute
        params: Parameters to pass to the tool
        user_id: ID of the user requesting the operation

    Returns:
        Dictionary containing the tool execution result
    """
    from .validation import validate_user_access

    # Add user_id to params if not already present
    if "user_id" not in params:
        params["user_id"] = user_id

    # Validate that the user has access to perform this operation
    # This is a simplified check - in a real implementation, you'd validate
    # specific resource access based on the tool and parameters
    access_check = validate_user_access(user_id, user_id)  # Self-access check
    if not access_check["has_access"]:
        return {
            "success": False,
            "error": "Access denied",
            "message": "You don't have permission to perform this action"
        }

    # Execute the tool
    result = await execute_mcp_tool(session, tool_name, **params)

    # Log the tool execution for audit purposes
    await log_tool_execution(session, user_id, tool_name, params, result)

    return result


async def log_tool_execution(session: Session, user_id: str, tool_name: str, params: Dict[str, Any], result: Dict[str, Any]):
    """
    Log tool execution for audit purposes.

    Args:
        session: Database session
        user_id: ID of the user who executed the tool
        tool_name: Name of the tool executed
        params: Parameters passed to the tool
        result: Result of the tool execution
    """
    try:
        # Import the AgentExecutionLog model and service
        from ..models_phase3.agent_log import AgentExecutionLogCreate
        from ..services.agent_log_service import agent_log_service

        # Create log entry
        log_entry = AgentExecutionLogCreate(
            conversation_id=params.get("conversation_id", ""),  # May not always be available
            message_id=params.get("message_id", ""),  # May not always be available
            agent_type="TaskExecutionAgent",  # Fixed agent type for this operation
            input_data={
                "tool_name": tool_name,
                "params": params
            },
            output_data=result,
            status="success" if result.get("success", False) else "failure"
        )

        # Save the log entry
        agent_log_service.create_agent_log(session, log_entry)

    except Exception as e:
        # If logging fails, at least log to standard logging
        logging.error(f"Failed to log tool execution: {str(e)}")


async def execute_multiple_tools_sequentially(session: Session, tool_operations: list, user_id: str) -> Dict[str, Any]:
    """
    Execute multiple tools sequentially, stopping if any fail.

    Args:
        session: Database session
        tool_operations: List of tool operations to execute (each with tool_name and params)
        user_id: ID of the user requesting the operations

    Returns:
        Dictionary containing results of all operations
    """
    results = []
    errors = []

    for i, operation in enumerate(tool_operations):
        tool_name = operation.get("tool_name")
        params = operation.get("params", {})

        # Execute the tool
        result = await execute_tool_with_validation(session, tool_name, params, user_id)

        # Add to results
        results.append({
            "index": i,
            "tool_name": tool_name,
            "result": result
        })

        # Stop if the operation failed
        if not result.get("success", False):
            errors.append(result)
            break  # Stop execution on first error

    return {
        "results": results,
        "errors": errors,
        "all_successful": len(errors) == 0
    }


async def execute_multiple_tools_parallel(session: Session, tool_operations: list, user_id: str) -> Dict[str, Any]:
    """
    Execute multiple tools in parallel (if possible).

    Args:
        session: Database session
        tool_operations: List of tool operations to execute (each with tool_name and params)
        user_id: ID of the user requesting the operations

    Returns:
        Dictionary containing results of all operations
    """
    import asyncio

    async def execute_single_operation(operation, idx):
        tool_name = operation.get("tool_name")
        params = operation.get("params", {})
        return idx, await execute_tool_with_validation(session, tool_name, params, user_id)

    # Create tasks for parallel execution
    tasks = [
        execute_single_operation(op, i) for i, op in enumerate(tool_operations)
    ]

    # Execute all tasks in parallel
    results = await asyncio.gather(*tasks)

    # Sort results by index to maintain order
    sorted_results = sorted(results, key=lambda x: x[0])

    # Format results
    formatted_results = []
    errors = []

    for idx, result in sorted_results:
        formatted_results.append({
            "index": idx,
            "tool_name": tool_operations[idx]["tool_name"],
            "result": result
        })

        if not result.get("success", False):
            errors.append(result)

    return {
        "results": formatted_results,
        "errors": errors,
        "all_successful": len(errors) == 0
    }


def prepare_tool_params(intent_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
    """
    Prepare parameters for MCP tool execution based on intent data.

    Args:
        intent_data: Dictionary containing intent and entities
        user_id: ID of the user

    Returns:
        Dictionary containing prepared parameters
    """
    params = {
        "user_id": user_id
    }

    intent = intent_data.get("intent", "")
    entities = intent_data.get("entities", {})

    # Map entities to tool parameters based on intent
    if intent == "create_task":
        params["title"] = entities.get("title", "")
        params["description"] = entities.get("description", "")
    elif intent in ["update_task", "complete_task", "delete_task"]:
        # For these operations, we need to identify the specific task
        if "task_number" in entities:
            params["task_id"] = str(entities["task_number"])
        elif "task_title" in entities:
            # In a real implementation, we'd look up the task by title
            params["task_id"] = entities["task_title"]
        # Add other update-specific params if needed
        if "title" in entities:
            params["title"] = entities["title"]
        if "description" in entities:
            params["description"] = entities["description"]
        if "is_completed" in entities:
            params["is_completed"] = entities["is_completed"]

    return params


def handle_tool_execution_error(error: Exception, tool_name: str) -> Dict[str, Any]:
    """
    Handle errors during tool execution.

    Args:
        error: Exception that occurred
        tool_name: Name of the tool that failed

    Returns:
        Dictionary containing error handling result
    """
    logging.error(f"Tool execution error in {tool_name}: {str(error)}")

    return {
        "success": False,
        "error": str(error),
        "message": f"The {tool_name} operation failed due to an internal error. Please try again."
    }


# Module-level convenience function
async def safe_execute_tool(session: Session, tool_name: str, user_id: str, **params) -> Dict[str, Any]:
    """
    Safely execute an MCP tool with comprehensive error handling.

    Args:
        session: Database session
        tool_name: Name of the tool to execute
        user_id: ID of the user requesting the operation
        **params: Parameters to pass to the tool

    Returns:
        Dictionary containing the tool execution result
    """
    try:
        # Execute the tool with validation
        result = await execute_tool_with_validation(session, tool_name, params, user_id)

        # Ensure result has required structure
        if "success" not in result:
            result["success"] = False

        return result

    except Exception as e:
        return handle_tool_execution_error(e, tool_name)