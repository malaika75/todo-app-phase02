"""Intent parsing skill for the Todo AI Chatbot Phase III"""

from typing import Dict, Any
from .metadata_extraction import extract_task_metadata
from src.agents.intent_analysis_agent import intent_analysis_agent


async def parse_user_intent(user_input: str) -> Dict[str, Any]:
    """
    Parse the user's intent from natural language input.

    Args:
        user_input: The natural language input from the user

    Returns:
        Dictionary containing the detected intent and extracted entities
    """
    # Use the IntentAnalysisAgent to analyze the intent
    intent_result = intent_analysis_agent.analyze_intent(user_input)

    # Return the analysis result
    return intent_result


def validate_intent_data(intent_data: Dict[str, Any]) -> bool:
    """
    Validate the intent data structure.

    Args:
        intent_data: Dictionary containing intent and entities

    Returns:
        Boolean indicating if the intent data is valid
    """
    required_keys = ["intent", "confidence", "entities", "raw_input"]
    return all(key in intent_data for key in required_keys)


def get_confidence_level(confidence: float) -> str:
    """
    Get the confidence level string based on the confidence score.

    Args:
        confidence: Confidence score (0.0 to 1.0)

    Returns:
        Confidence level as a string
    """
    if confidence >= 0.8:
        return "high"
    elif confidence >= 0.6:
        return "medium"
    elif confidence >= 0.4:
        return "low"
    else:
        return "very_low"


def is_high_confidence_intent(intent_data: Dict[str, Any]) -> bool:
    """
    Check if the detected intent has high confidence.

    Args:
        intent_data: Dictionary containing intent and confidence

    Returns:
        Boolean indicating if the intent has high confidence
    """
    confidence = intent_data.get("confidence", 0)
    return confidence >= 0.8


def suggest_alternative_intents(user_input: str) -> list:
    """
    Suggest alternative interpretations of the user input.

    Args:
        user_input: The original user input

    Returns:
        List of possible alternative intents
    """
    # For now, return a simple list of possible intents
    # In a more advanced implementation, this could use more sophisticated NLP
    possible_intents = []

    # Simple keyword-based suggestions
    if any(word in user_input.lower() for word in ["add", "create", "new"]):
        possible_intents.append("create_task")

    if any(word in user_input.lower() for word in ["show", "list", "see"]):
        possible_intents.append("list_tasks")

    if any(word in user_input.lower() for word in ["complete", "done", "finish"]):
        possible_intents.append("complete_task")

    if any(word in user_input.lower() for word in ["update", "change", "edit"]):
        possible_intents.append("update_task")

    if any(word in user_input.lower() for word in ["delete", "remove"]):
        possible_intents.append("delete_task")

    return possible_intents


# Module-level convenience function
async def parse_and_validate_intent(user_input: str) -> Dict[str, Any]:
    """
    Parse user intent and validate the result.

    Args:
        user_input: The natural language input from the user

    Returns:
        Dictionary containing validated intent data
    """
    intent_data = await parse_user_intent(user_input)

    if not validate_intent_data(intent_data):
        return {
            "intent": "unknown",
            "confidence": 0.0,
            "entities": {},
            "raw_input": user_input,
            "error": "Invalid intent data structure"
        }

    return intent_data