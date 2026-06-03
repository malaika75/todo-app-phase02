"""Validation skill for the Todo AI Chatbot Phase III"""

from typing import Dict, Any, Union
import re
from datetime import datetime


async def validate_task_operation(operation_data: Dict[str, Any], operation_type: str = "create") -> Dict[str, Any]:
    """
    Validate task operation data.

    Args:
        operation_data: Dictionary containing task operation data
        operation_type: Type of operation (create, update, delete, complete)

    Returns:
        Dictionary containing validation results
    """
    validation_result = {
        "is_valid": True,
        "errors": [],
        "warnings": []
    }

    if operation_type == "create":
        validation_result = validate_task_creation(operation_data)
    elif operation_type == "update":
        validation_result = validate_task_update(operation_data)
    elif operation_type == "delete":
        validation_result = validate_task_deletion(operation_data)
    elif operation_type == "complete":
        validation_result = validate_task_completion(operation_data)

    return validation_result


def validate_task_creation(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate task creation data.

    Args:
        data: Dictionary containing task creation data

    Returns:
        Dictionary containing validation results
    """
    result = {
        "is_valid": True,
        "errors": [],
        "warnings": []
    }

    # Check for required fields
    if "title" not in data or not data["title"] or not data["title"].strip():
        result["errors"].append("Task title is required")
        result["is_valid"] = False

    # Validate title length
    title = data.get("title", "")
    if title and (len(title) < 1 or len(title) > 200):
        result["errors"].append("Task title must be between 1 and 200 characters")
        result["is_valid"] = False

    # Validate description length
    description = data.get("description", "")
    if description and len(description) > 1000:
        result["errors"].append("Task description must not exceed 1000 characters")
        result["is_valid"] = False

    # Validate priority
    priority = data.get("priority", "normal")
    valid_priorities = ["low", "normal", "high"]
    if priority not in valid_priorities:
        result["warnings"].append(f"Priority '{priority}' is not standard. Using 'normal'.")

    return result


def validate_task_update(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate task update data.

    Args:
        data: Dictionary containing task update data

    Returns:
        Dictionary containing validation results
    """
    result = {
        "is_valid": True,
        "errors": [],
        "warnings": []
    }

    # At least one field should be provided for update
    update_fields = ["title", "description", "is_completed", "priority"]
    has_updates = any(field in data and data[field] is not None for field in update_fields)

    if not has_updates:
        result["errors"].append("At least one field must be provided for task update")
        result["is_valid"] = False

    # Validate title if provided
    if "title" in data and data["title"] is not None:
        title = data["title"]
        if title and (len(title) < 1 or len(title) > 200):
            result["errors"].append("Task title must be between 1 and 200 characters")
            result["is_valid"] = False

    # Validate description if provided
    if "description" in data and data["description"] is not None:
        description = data["description"]
        if description and len(description) > 1000:
            result["errors"].append("Task description must not exceed 1000 characters")
            result["is_valid"] = False

    # Validate priority if provided
    if "priority" in data and data["priority"] is not None:
        priority = data["priority"]
        valid_priorities = ["low", "normal", "high"]
        if priority not in valid_priorities:
            result["warnings"].append(f"Priority '{priority}' is not standard. Using 'normal'.")

    return result


def validate_task_deletion(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate task deletion data.

    Args:
        data: Dictionary containing task deletion data

    Returns:
        Dictionary containing validation results
    """
    result = {
        "is_valid": True,
        "errors": [],
        "warnings": []
    }

    # Task ID is required for deletion
    if "task_id" not in data or not data["task_id"]:
        result["errors"].append("Task ID is required for deletion")
        result["is_valid"] = False

    return result


def validate_task_completion(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate task completion data.

    Args:
        data: Dictionary containing task completion data

    Returns:
        Dictionary containing validation results
    """
    result = {
        "is_valid": True,
        "errors": [],
        "warnings": []
    }

    # Task ID is required for completion
    if "task_id" not in data or not data["task_id"]:
        result["errors"].append("Task ID is required for completion")
        result["is_valid"] = False

    return result


def validate_user_access(user_id: str, resource_owner_id: str, operation: str = "read") -> Dict[str, Any]:
    """
    Validate that a user has access to a resource.

    Args:
        user_id: ID of the requesting user
        resource_owner_id: ID of the resource owner
        operation: Type of operation (read, write, update, delete)

    Returns:
        Dictionary containing access validation results
    """
    result = {
        "has_access": True,
        "errors": []
    }

    if user_id != resource_owner_id:
        result["has_access"] = False
        result["errors"].append(f"Access denied: User {user_id} does not own this resource")

    return result


def validate_date_format(date_string: str) -> bool:
    """
    Validate that a date string is in a recognized format.

    Args:
        date_string: Date string to validate

    Returns:
        Boolean indicating if the date format is valid
    """
    if not date_string:
        return True  # Allow empty dates

    # Try to parse the date in various common formats
    formats = [
        "%Y-%m-%d",      # 2023-12-25
        "%m/%d/%Y",      # 12/25/2023
        "%d/%m/%Y",      # 25/12/2023
        "%m-%d-%Y",      # 12-25-2023
        "%d-%m-%Y",      # 25-12-2023
        "%B %d, %Y",     # December 25, 2023
        "%b %d, %Y",     # Dec 25, 2023
        "%B %d %Y",      # December 25 2023
        "%b %d %Y",      # Dec 25 2023
        "%Y-%m-%dT%H:%M:%S",  # ISO format: 2023-12-25T10:30:00
        "%Y-%m-%dT%H:%M:%SZ",  # ISO format with Z: 2023-12-25T10:30:00Z
    ]

    for fmt in formats:
        try:
            datetime.strptime(date_string, fmt)
            return True
        except ValueError:
            continue

    return False


def validate_json(json_data: Union[str, Dict]) -> bool:
    """
    Validate that data is valid JSON.

    Args:
        json_data: Data to validate (string or dict)

    Returns:
        Boolean indicating if the data is valid JSON
    """
    import json

    if isinstance(json_data, dict):
        # If it's already a dict, it's valid
        return True
    elif isinstance(json_data, str):
        try:
            parsed = json.loads(json_data)
            return True
        except json.JSONDecodeError:
            return False
    else:
        return False


def validate_uuid(uuid_string: str) -> bool:
    """
    Validate that a string is a valid UUID.

    Args:
        uuid_string: String to validate

    Returns:
        Boolean indicating if the string is a valid UUID
    """
    import uuid

    try:
        uuid.UUID(uuid_string)
        return True
    except ValueError:
        return False


def sanitize_input(input_string: str) -> str:
    """
    Sanitize input string to prevent injection attacks.

    Args:
        input_string: String to sanitize

    Returns:
        Sanitized string
    """
    if not input_string:
        return input_string

    # Remove potentially dangerous characters
    sanitized = input_string.replace('<', '&lt;').replace('>', '&gt;')

    # Remove SQL injection patterns
    sql_patterns = [
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION|SCRIPT)\b)",
        r"(--|#|/\*|\*/)"
    ]

    for pattern in sql_patterns:
        sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)

    return sanitized.strip()


def validate_conversation_access(user_id: str, conversation_id: str) -> Dict[str, Any]:
    """
    Validate that a user has access to a conversation.

    Args:
        user_id: ID of the requesting user
        conversation_id: ID of the conversation

    Returns:
        Dictionary containing access validation results
    """
    result = {
        "has_access": True,
        "errors": []
    }

    # Validate UUID format first
    if not validate_uuid(conversation_id):
        result["has_access"] = False
        result["errors"].append("Invalid conversation ID format")
        return result

    # In a real implementation, we would check the database to ensure
    # the conversation belongs to the user
    # For now, we'll just validate the format
    return result


# Module-level convenience function
async def validate_and_clean_data(data: Dict[str, Any], operation_type: str) -> Dict[str, Any]:
    """
    Validate and sanitize data for a task operation.

    Args:
        data: Dictionary containing operation data
        operation_type: Type of operation (create, update, delete, complete)

    Returns:
        Dictionary containing validation results and cleaned data
    """
    # Sanitize sensitive fields
    if "title" in data and isinstance(data["title"], str):
        data["title"] = sanitize_input(data["title"])

    if "description" in data and isinstance(data["description"], str):
        data["description"] = sanitize_input(data["description"])

    # Perform validation
    validation_result = await validate_task_operation(data, operation_type)

    return {
        "validation_result": validation_result,
        "cleaned_data": data if validation_result["is_valid"] else {}
    }