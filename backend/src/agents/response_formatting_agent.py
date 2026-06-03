"""ResponseFormattingAgent for the Todo AI Chatbot Phase III"""

from typing import Dict, Any


class ResponseFormattingAgent:
    """
    Agent responsible for converting tool output into user-friendly responses.
    """

    def __init__(self):
        pass

    def format_response(self, tool_result: Dict[str, Any], original_input: str = "") -> str:
        """
        Format the result from MCP tools into a user-friendly response.

        Args:
            tool_result: Result from an MCP tool execution
            original_input: Original user input (optional)

        Returns:
            Formatted response string for the user
        """
        if not isinstance(tool_result, dict):
            return "Sorry, I encountered an error processing your request."

        success = tool_result.get("success", False)

        if success:
            return self._format_success_response(tool_result)
        else:
            return self._format_error_response(tool_result, original_input)

    def _format_success_response(self, tool_result: Dict[str, Any]) -> str:
        """
        Format a successful tool execution result.

        Args:
            tool_result: Successful result from an MCP tool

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
            else:
                return message

        # Generic success message if no specific message is provided
        return "Operation completed successfully!"

    def _format_error_response(self, tool_result: Dict[str, Any], original_input: str = "") -> str:
        """
        Format an unsuccessful tool execution result.

        Args:
            tool_result: Unsuccessful result from an MCP tool
            original_input: Original user input

        Returns:
            Formatted error response
        """
        # Check for specific error message
        if "message" in tool_result:
            message = tool_result["message"]

            # If it's a generic "couldn't understand" message, provide more helpful response
            if "understand" in message.lower() or "identify" in message.lower():
                return self._suggest_rephrase(original_input, message)

            return f"I'm sorry, but {message.lower()}"
        elif "error" in tool_result:
            error = tool_result["error"]
            return f"I'm sorry, I encountered an error: {str(error)}"
        else:
            return "I'm sorry, something went wrong while processing your request."

    def _suggest_rephrase(self, original_input: str, error_message: str) -> str:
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

    def format_confirmation(self, operation: str, item: str = "") -> str:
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

    def format_general_response(self, message: str) -> str:
        """
        Format a general response that doesn't fall into specific categories.

        Args:
            message: The message to format

        Returns:
            Formatted response
        """
        return message


# Global instance
response_formatting_agent = ResponseFormattingAgent()