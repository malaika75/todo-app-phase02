"""Response formatting skill for the Todo AI Chatbot Phase III"""

from typing import Dict, Any, List
import json


async def format_user_response(tool_result: Dict[str, Any], original_input: str = "", context: Dict[str, Any] = {}) -> str:
    """
    Format tool results into a user-friendly response.

    Args:
        tool_result: Result from an MCP tool execution
        original_input: Original user input
        context: Additional context for formatting

    Returns:
        Formatted response string for the user
    """
    if not isinstance(tool_result, dict):
        return "Sorry, I encountered an error processing your request."

    success = tool_result.get("success", False)

    if success:
        return await format_success_response(tool_result, context)
    else:
        return await format_error_response(tool_result, original_input, context)


async def format_success_response(tool_result: Dict[str, Any], context: Dict[str, Any] = {}) -> str:
    """
    Format a successful tool execution result.

    Args:
        tool_result: Successful result from an MCP tool
        context: Additional context for formatting

    Returns:
        Formatted success response
    """
    # Check for specific message in the result
    if "message" in tool_result:
        message = tool_result["message"]

        # Special handling for different types of results
        if "formatted_tasks" in tool_result:
            # This is a task list result
            return message
        elif "task" in tool_result:
            # This is a single task operation result
            task = tool_result["task"]
            status = "completed" if task.get("is_completed", False) else "pending"
            return f"{message}\n\nTask: {task.get('title', 'Unknown')} ({status})"
        elif "count" in tool_result and "tasks" in tool_result:
            # This is a task list result with count
            count = tool_result["count"]
            if count == 0:
                return "You don't have any tasks right now."
            else:
                return message
        else:
            return message

    # Generic success message if no specific message is provided
    return "Operation completed successfully!"


async def format_error_response(tool_result: Dict[str, Any], original_input: str = "", context: Dict[str, Any] = {}) -> str:
    """
    Format an unsuccessful tool execution result.

    Args:
        tool_result: Unsuccessful result from an MCP tool
        original_input: Original user input
        context: Additional context for formatting

    Returns:
        Formatted error response
    """
    # Check for specific error message
    if "message" in tool_result:
        message = tool_result["message"]

        # If it's a generic "couldn't understand" message, provide more helpful response
        if "understand" in message.lower() or "identify" in message.lower():
            return await suggest_rephrase(original_input, message)

        return f"I'm sorry, but {message.lower()}"
    elif "error" in tool_result:
        error = tool_result["error"]
        return f"I'm sorry, I encountered an error: {str(error)}"
    else:
        return "I'm sorry, something went wrong while processing your request."


async def suggest_rephrase(original_input: str, error_message: str) -> str:
    """
    Provide helpful suggestions when the input couldn't be understood.

    Args:
        original_input: The original user input
        error_message: The error message

    Returns:
        Helpful response suggesting how to rephrase
    """
    if not original_input:
        return error_message

    # Provide specific suggestions based on common phrasings
    lower_input = original_input.lower()

    if any(word in lower_input for word in ["add", "create", "make", "new"]):
        return (
            "I couldn't identify what task you want to create. "
            "Try something like: 'Add a task to buy groceries' or 'Create a task to call mom'."
        )
    elif any(word in lower_input for word in ["show", "list", "see", "view"]):
        return (
            "I couldn't understand your request to view tasks. "
            "Try: 'Show my tasks' or 'List all my tasks'."
        )
    elif any(word in lower_input for word in ["complete", "finish", "done"]):
        return (
            "I couldn't identify which task to complete. "
            "Try: 'Complete task 1' or 'Mark the grocery task as done'."
        )
    elif any(word in lower_input for word in ["update", "change", "edit"]):
        return (
            "I couldn't identify which task to update. "
            "Try: 'Update task 1 to call dad instead' or 'Change the grocery task to buy milk'."
        )
    else:
        return (
            f"{error_message} Could you please rephrase your request? "
            "For example, you can say 'Add a task to...', 'Show my tasks', "
            "'Complete task #1', or 'Delete task #2'."
        )


def format_task_list(tasks: List[Dict[str, Any]], title: str = "Your Tasks:") -> str:
    """
    Format a list of tasks into a readable string.

    Args:
        tasks: List of task dictionaries
        title: Title for the task list

    Returns:
        Formatted task list string
    """
    if not tasks:
        return "No tasks found."

    lines = [title]
    for i, task in enumerate(tasks, 1):
        status = "✓" if task.get("is_completed", False) else "○"
        task_line = f"{i}. [{status}] {task.get('title', 'Untitled Task')}"

        description = task.get("description", "")
        if description:
            task_line += f" - {description}"

        lines.append(task_line)

    return "\n".join(lines)


def format_confirmation(operation: str, item: str = "") -> str:
    """
    Format a confirmation response for successful operations.

    Args:
        operation: The operation that was performed
        item: The item that was operated on (optional)

    Returns:
        Confirmation response
    """
    if item:
        return f"OK, I've {operation} '{item}' for you."
    else:
        return f"OK, I've {operation} for you."


def format_list_item(item: str, index: int = None) -> str:
    """
    Format a single item for inclusion in a list.

    Args:
        item: The item to format
        index: Index number (optional)

    Returns:
        Formatted list item
    """
    if index is not None:
        return f"{index}. {item}"
    else:
        return f"- {item}"


def format_bullet_points(items: List[str]) -> str:
    """
    Format a list of items as bullet points.

    Args:
        items: List of items to format

    Returns:
        Formatted bullet point list
    """
    return "\n".join([f"• {item}" for item in items])


def format_numbered_list(items: List[str]) -> str:
    """
    Format a list of items as a numbered list.

    Args:
        items: List of items to format

    Returns:
        Formatted numbered list
    """
    return "\n".join([f"{i+1}. {item}" for i, item in enumerate(items)])


def format_table(headers: List[str], rows: List[List[str]]) -> str:
    """
    Format data as a simple text table.

    Args:
        headers: List of column headers
        rows: List of rows (each row is a list of cell values)

    Returns:
        Formatted table string
    """
    if not headers or not rows:
        return ""

    # Calculate column widths
    col_widths = []
    for i in range(len(headers)):
        width = len(headers[i])
        for row in rows:
            if i < len(row):
                width = max(width, len(str(row[i])))
        col_widths.append(width)

    # Format header
    header_row = " | ".join(headers[i].ljust(col_widths[i]) for i in range(len(headers)))
    separator = "-+-".join("-" * width for width in col_widths)

    # Format data rows
    data_rows = []
    for row in rows:
        formatted_row = " | ".join(str(row[i]).ljust(col_widths[i]) if i < len(row) else "".ljust(col_widths[i]) for i in range(len(headers)))
        data_rows.append(formatted_row)

    # Combine everything
    table_lines = [header_row, separator] + data_rows
    return "\n".join(table_lines)


def format_json_for_display(data: Dict[str, Any]) -> str:
    """
    Format JSON data for user-friendly display.

    Args:
        data: Dictionary to format

    Returns:
        Formatted string representation of the data
    """
    try:
        return json.dumps(data, indent=2, default=str)
    except Exception:
        return str(data)


def add_context_to_response(response: str, context: Dict[str, Any]) -> str:
    """
    Add contextual information to a response.

    Args:
        response: Original response
        context: Contextual information to add

    Returns:
        Response with added context
    """
    if not context:
        return response

    additional_info = []
    if "time" in context:
        additional_info.append(f"Current time: {context['time']}")
    if "date" in context:
        additional_info.append(f"Current date: {context['date']}")
    if "weather" in context:
        additional_info.append(f"Weather: {context['weather']}")

    if additional_info:
        return f"{response}\n\nAdditional info: {'; '.join(additional_info)}"

    return response


def personalize_response(response: str, user_name: str = None) -> str:
    """
    Personalize a response with user-specific information.

    Args:
        response: Original response
        user_name: Name of the user (optional)

    Returns:
        Personalized response
    """
    if user_name:
        # Add user's name to the response
        return f"Hi {user_name}, {response.lower() if response else ''}".capitalize()
    else:
        return response


def format_for_accessibility(text: str) -> str:
    """
    Format text to be more accessible.

    Args:
        text: Original text

    Returns:
        Accessible-formatted text
    """
    # Ensure proper punctuation for screen readers
    if text and not text.endswith(('.', '!', '?')):
        text += '.'

    # Add extra line breaks for better readability
    return text.replace('. ', '.\n\n')


def format_long_response(response: str, max_length: int = 1000) -> List[str]:
    """
    Split a long response into smaller chunks.

    Args:
        response: Long response string
        max_length: Maximum length of each chunk

    Returns:
        List of response chunks
    """
    if len(response) <= max_length:
        return [response]

    chunks = []
    words = response.split()
    current_chunk = []

    for word in words:
        if len(' '.join(current_chunk + [word])) <= max_length:
            current_chunk.append(word)
        else:
            if current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
            else:
                # If a single word is too long, split it
                while len(word) > max_length:
                    chunks.append(word[:max_length])
                    word = word[max_length:]
                if word:
                    current_chunk = [word]

    if current_chunk:
        chunks.append(' '.join(current_chunk))

    return chunks


# Module-level convenience function
async def format_response_with_context(tool_result: Dict[str, Any], original_input: str = "", user_context: Dict[str, Any] = {}) -> str:
    """
    Format a response with full context and personalization.

    Args:
        tool_result: Result from an MCP tool execution
        original_input: Original user input
        user_context: User-specific context information

    Returns:
        Fully formatted response string
    """
    # Format the basic response
    formatted_response = await format_user_response(tool_result, original_input, user_context)

    # Add personalization
    user_name = user_context.get("user_name")
    personalized_response = personalize_response(formatted_response, user_name)

    # Add additional context
    response_with_context = add_context_to_response(personalized_response, user_context)

    # Format for accessibility
    accessible_response = format_for_accessibility(response_with_context)

    return accessible_response