"""Metadata extraction skill for the Todo AI Chatbot Phase III"""

from typing import Dict, Any, List, Optional
import re


async def extract_task_metadata(text: str) -> Dict[str, Any]:
    """
    Extract task-related metadata from text input.

    Args:
        text: Input text to extract metadata from

    Returns:
        Dictionary containing extracted metadata
    """
    # Initialize result dictionary
    metadata = {
        "title": "",
        "description": "",
        "due_date": None,
        "priority": "normal",
        "tags": [],
        "assigned_to": None,
        "estimated_duration": None
    }

    # Extract title (main task description)
    title = extract_title(text)
    metadata["title"] = title

    # Extract description (additional details)
    description = extract_description(text)
    metadata["description"] = description

    # Extract due date if mentioned
    due_date = extract_due_date(text)
    metadata["due_date"] = due_date

    # Extract priority if mentioned
    priority = extract_priority(text)
    metadata["priority"] = priority

    # Extract tags if mentioned
    tags = extract_tags(text)
    metadata["tags"] = tags

    return metadata


def extract_title(text: str) -> str:
    """
    Extract the main title/task from the text.

    Args:
        text: Input text

    Returns:
        Extracted title
    """
    # Remove common task creation phrases to isolate the actual task
    common_phrases = [
        r"add\s+(a\s+)?", r"create\s+(a\s+)?", r"make\s+(a\s+)?", r"new\s+",
        r"task\s+(to\s+)?", r"to\s+", r"don't\s+forget\s+to\s+",
        r"remember\s+to\s+", r"i\s+need\s+to\s+", r"i\s+want\s+to\s+"
    ]

    cleaned_text = text.strip()
    for phrase in common_phrases:
        cleaned_text = re.sub(phrase, "", cleaned_text, flags=re.IGNORECASE)

    # Capitalize the first letter and return
    if cleaned_text:
        return cleaned_text[0].upper() + cleaned_text[1:] if len(cleaned_text) > 1 else cleaned_text.upper()

    return ""


def extract_description(text: str) -> str:
    """
    Extract additional details that might serve as a description.

    Args:
        text: Input text

    Returns:
        Extracted description
    """
    # Look for additional context after the main task
    # This is a simplified version - in a real implementation,
    # you might want more sophisticated NLP processing

    # Common separators for additional details
    separators = [r"so\s+that", r"in\s+order\s+to", r"because", r"since", r"for"]

    for sep in separators:
        parts = re.split(sep, text, maxsplit=1, flags=re.IGNORECASE)
        if len(parts) > 1:
            # Return the reason/justification part as description
            desc = parts[1].strip()
            # Capitalize first letter
            if desc:
                return desc[0].upper() + desc[1:] if len(desc) > 1 else desc.upper()

    return ""


def extract_due_date(text: str) -> Optional[str]:
    """
    Extract due date from the text.

    Args:
        text: Input text

    Returns:
        Extracted due date as string (ISO format) or None
    """
    # Patterns for common date expressions
    patterns = [
        r"by\s+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",  # by 12/25/2023
        r"by\s+(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s*(\d{4}))?",  # by December 25
        r"on\s+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",  # on 12/25/2023
        r"on\s+(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s*(\d{4}))?",  # on December 25
        r"tomorrow",
        r"today",
        r"next\s+(week|month|year)",
        r"in\s+(\d+)\s+(day|days|week|weeks|month|months)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            # This is a simplified return - in practice, you'd convert to proper date format
            return match.group(0)  # Return the matched text for now

    return None


def extract_priority(text: str) -> str:
    """
    Extract priority level from the text.

    Args:
        text: Input text

    Returns:
        Priority level ('high', 'normal', 'low')
    """
    high_priority_indicators = [
        "urgent", "asap", "immediately", "right now", "today", "important",
        "critical", "emergency", "high priority", "hurry", "rush", "expedite"
    ]

    low_priority_indicators = [
        "whenever", "whenever possible", "whenever convenient", "eventually",
        "someday", "maybe", "if you have time", "low priority", "not urgent"
    ]

    text_lower = text.lower()

    for indicator in high_priority_indicators:
        if indicator in text_lower:
            return "high"

    for indicator in low_priority_indicators:
        if indicator in text_lower:
            return "low"

    return "normal"


def extract_tags(text: str) -> List[str]:
    """
    Extract tags from the text (words that might categorize the task).

    Args:
        text: Input text

    Returns:
        List of extracted tags
    """
    # Look for hashtags or words that might indicate categories
    hashtag_pattern = r"#(\w+)"
    matches = re.findall(hashtag_pattern, text)

    # Also look for common category indicators
    category_indicators = [
        "work", "personal", "shopping", "health", "fitness",
        "finance", "study", "home", "errands", "appointments"
    ]

    text_lower = text.lower()
    for category in category_indicators:
        if category in text_lower:
            if category not in [tag.lower() for tag in matches]:
                matches.append(category)

    return [tag.lower() for tag in matches]


def extract_task_identifiers(text: str) -> Dict[str, Any]:
    """
    Extract identifiers for existing tasks (for update/delete operations).

    Args:
        text: Input text

    Returns:
        Dictionary containing task identifiers
    """
    identifiers = {
        "numbers": [],  # Task numbers (e.g., task #1, task 1)
        "titles": [],   # Partial titles
        "positions": [] # Positional references (first, last, etc.)
    }

    # Extract numbered references
    number_pattern = r"(?:task\s*)?(?:#)?(\d+)"
    numbers = re.findall(number_pattern, text)
    identifiers["numbers"] = [int(num) for num in numbers]

    # Extract positional references
    position_patterns = [
        r"first",
        r"last",
        r"most recent",
        r"previous",
        r"next"
    ]

    text_lower = text.lower()
    for pattern in position_patterns:
        if pattern in text_lower:
            identifiers["positions"].append(pattern)

    # Extract potential title fragments
    # This is a simple approach - look for quoted text or text after certain keywords
    quote_pattern = r'["\']([^"\']+)["\']'
    quoted_parts = re.findall(quote_pattern, text)
    identifiers["titles"].extend(quoted_parts)

    return identifiers


def validate_metadata(metadata: Dict[str, Any]) -> bool:
    """
    Validate the extracted metadata.

    Args:
        metadata: Dictionary containing extracted metadata

    Returns:
        Boolean indicating if the metadata is valid
    """
    required_keys = ["title", "description", "due_date", "priority", "tags"]
    return all(key in metadata for key in required_keys)


# Module-level convenience function
async def extract_and_validate_metadata(text: str) -> Dict[str, Any]:
    """
    Extract and validate task metadata from text.

    Args:
        text: Input text to extract metadata from

    Returns:
        Dictionary containing validated metadata
    """
    metadata = await extract_task_metadata(text)

    if not validate_metadata(metadata):
        # Return default metadata if validation fails
        return {
            "title": text[:50] + "..." if len(text) > 50 else text,
            "description": "",
            "due_date": None,
            "priority": "normal",
            "tags": [],
            "assigned_to": None,
            "estimated_duration": None,
            "error": "Metadata validation failed"
        }

    return metadata