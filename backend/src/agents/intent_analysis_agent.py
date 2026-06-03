"""IntentAnalysisAgent for the Todo AI Chatbot Phase III"""

from typing import Dict, Any, Optional
from enum import Enum


class Intent(Enum):
    CREATE_TASK = "create_task"
    LIST_TASKS = "list_tasks"
    UPDATE_TASK = "update_task"
    COMPLETE_TASK = "complete_task"
    DELETE_TASK = "delete_task"
    UNKNOWN = "unknown"


class IntentAnalysisAgent:
    """
    Agent responsible for detecting user intent from natural language input.
    """

    def __init__(self):
        # Define keyword patterns for different intents
        self.intent_keywords = {
            Intent.CREATE_TASK: [
                "add", "create", "make", "new", "task", "todo", "remember", "remind me",
                "don't forget", "put down", "write", "save"
            ],
            Intent.LIST_TASKS: [
                "show", "list", "display", "view", "see", "all", "my", "tasks",
                "todos", "pending", "open", "incomplete", "active"
            ],
            Intent.UPDATE_TASK: [
                "update", "change", "modify", "edit", "alter", "revise", "adjust",
                "rename", "fix", "correct"
            ],
            Intent.COMPLETE_TASK: [
                "complete", "finish", "done", "accomplish", "achieve", "tick off",
                "mark", "as done", "closed", "finished", "cross off", "strike off"
            ],
            Intent.DELETE_TASK: [
                "delete", "remove", "erase", "eliminate", "cancel", "get rid of",
                "throw away", "dispose", "trash", "destroy"
            ]
        }

    def analyze_intent(self, user_input: str) -> Dict[str, Any]:
        """
        Analyze the user's input and determine the intent.

        Args:
            user_input: The natural language input from the user

        Returns:
            Dictionary containing the detected intent and extracted entities
        """
        user_input_lower = user_input.lower().strip()

        # Detect intent based on keywords
        detected_intent = self._detect_intent(user_input_lower)

        # Extract relevant entities from the input
        entities = self._extract_entities(user_input_lower, detected_intent)

        return {
            "intent": detected_intent.value,
            "confidence": 0.9 if detected_intent != Intent.UNKNOWN else 0.3,
            "entities": entities,
            "raw_input": user_input
        }

    def _detect_intent(self, user_input: str) -> Intent:
        """
        Internal method to detect intent based on keyword matching.

        Args:
            user_input: Lowercase user input

        Returns:
            Detected intent
        """
        # Get the first few words to prioritize action verbs at the start
        first_words = user_input.split()[:3]
        first_words_str = " ".join(first_words)

        # Check for explicit intent keywords at the beginning (higher priority)
        for intent, keywords in self.intent_keywords.items():
            for keyword in keywords:
                # Check if the keyword appears at the start of the input
                if user_input.startswith(keyword) or first_words_str.startswith(keyword):
                    # Give strong preference to intents that start the sentence
                    if intent == Intent.DELETE_TASK and any(word in first_words for word in ["delete", "remove", "erase"]):
                        return Intent.DELETE_TASK
                    elif intent == Intent.COMPLETE_TASK and any(word in first_words for word in ["complete", "finish", "done", "mark"]):
                        return Intent.COMPLETE_TASK
                    elif intent == Intent.UPDATE_TASK and any(word in first_words for word in ["update", "change", "modify", "edit"]):
                        return Intent.UPDATE_TASK
                    elif intent == Intent.LIST_TASKS and any(word in first_words for word in ["show", "list", "display", "view"]):
                        return Intent.LIST_TASKS

        # Count keywords for each intent (fallback method)
        intent_scores = {}
        for intent, keywords in self.intent_keywords.items():
            score = sum(1 for keyword in keywords if keyword in user_input)
            intent_scores[intent] = score

        # Return the intent with the highest score, or UNKNOWN if no clear match
        max_intent = max(intent_scores, key=intent_scores.get)
        max_score = intent_scores[max_intent]

        # If no keywords matched or score is low, return unknown
        if max_score == 0:
            return Intent.UNKNOWN

        return max_intent

    def _extract_entities(self, user_input: str, intent: Intent) -> Dict[str, Any]:
        """
        Extract relevant entities from the user input based on the detected intent.

        Args:
            user_input: Lowercase user input
            intent: Detected intent

        Returns:
            Dictionary containing extracted entities
        """
        entities = {}

        if intent == Intent.CREATE_TASK:
            # Extract task title and description
            entities.update(self._extract_task_details(user_input))
        elif intent in [Intent.UPDATE_TASK, Intent.COMPLETE_TASK, Intent.DELETE_TASK]:
            # Extract task identifiers (number, title, etc.)
            entities.update(self._extract_task_identifier(user_input))

            # For updates, also extract new values
            if intent == Intent.UPDATE_TASK:
                entities.update(self._extract_update_details(user_input))

        return entities

    def _extract_update_details(self, user_input: str) -> Dict[str, str]:
        """
        Extract new task details from update commands.
        Handles patterns like "update X to Y" or "change X to Y"

        Args:
            user_input: Lowercase user input

        Returns:
            Dictionary containing new task title
        """
        import re

        # Pattern to match "update/change X to Y"
        to_pattern = r"(?:update|change|modify|edit|rename)\s+(.+?)\s+to\s+(.+)"
        match = re.search(to_pattern, user_input)

        if match:
            old_task = match.group(1).strip()
            new_task = match.group(2).strip()

            # Remove common words from new task title
            common_words = ["a", "the", "task", "todo"]
            new_words = [word for word in new_task.split() if word not in common_words]
            new_title = " ".join(new_words).strip().capitalize()

            return {"title": new_title}

        # Fallback: extract task details normally
        return self._extract_task_details(user_input)

    def _extract_task_details(self, user_input: str) -> Dict[str, str]:
        """
        Extract task title and description from user input.

        Args:
            user_input: Lowercase user input

        Returns:
            Dictionary containing task title and description
        """
        # Remove common task creation words to isolate the actual task
        common_words = [
            "add", "create", "make", "new", "task", "todo", "remember", "remind me",
            "don't forget", "put down", "write", "save", "to", "a", "the", "that",
            "i", "want", "need", "to", "for", "and", "or", "but", "so", "yet", "as",
            "if", "than", "such", "will", "would", "should", "could", "might", "must"
        ]

        # Remove common words to focus on the actual task content
        words = user_input.split()
        task_words = [word for word in words if word not in common_words]

        # Join the remaining words to form the task title
        task_title = " ".join(task_words).strip()

        # If the title is empty or too short, return empty
        if len(task_title) < 2:
            return {"title": "", "description": ""}

        return {"title": task_title.capitalize(), "description": ""}

    def _extract_task_identifier(self, user_input: str) -> Dict[str, str]:
        """
        Extract task identifier (number, title, etc.) from user input.

        Args:
            user_input: Lowercase user input

        Returns:
            Dictionary containing task identifier
        """
        # Look for numbered tasks (e.g., "task #1", "task 1", "#1")
        import re

        # Pattern to match task numbers
        number_pattern = r"(?:task\s*)?(?:#)?(\d+)"
        number_match = re.search(number_pattern, user_input)

        if number_match:
            return {"task_number": int(number_match.group(1))}

        # Check for "update X to Y" pattern and extract X
        to_pattern = r"(?:update|change|modify|edit|rename)\s+(.+?)\s+to\s+"
        to_match = re.search(to_pattern, user_input)

        if to_match:
            old_task = to_match.group(1).strip()
            # Remove common words from old task identifier
            common_words = ["a", "the", "task", "todo", "my"]
            old_words = [word for word in old_task.split() if word not in common_words]
            task_identifier = " ".join(old_words).strip()

            if task_identifier:
                return {"task_title": task_identifier}

        # If no number or "to" pattern found, try to extract by title
        # Remove common action words to isolate the task name
        common_words = [
            "complete", "finish", "done", "accomplish", "achieve", "tick", "off",
            "mark", "as", "closed", "finished", "cross", "strike", "delete",
            "remove", "erase", "eliminate", "cancel", "get", "rid", "of", "the",
            "a", "to", "i", "want", "need", "that", "is", "it", "this", "for", "and",
            "my", "task", "todo", "item", "called", "named"
        ]

        words = user_input.split()
        task_words = [word for word in words if word not in common_words]
        task_identifier = " ".join(task_words).strip()

        if task_identifier:
            return {"task_title": task_identifier}

        return {}


# Global instance
intent_analysis_agent = IntentAnalysisAgent()