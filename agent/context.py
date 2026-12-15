
import re

from agent.router import route_question


def infer_contextual_tools(question, conversation_history=None):
    """
    Infer approved hardware tools for genuine follow-up questions.

    Context is inherited only from the immediately preceding
    user question. Older hardware topics are never reused.
    """

    if not isinstance(question, str) or not question.strip():
        return []

    if not isinstance(conversation_history, list):
        return []

    normalized = re.sub(
        r"\s+",
        " ",
        question.lower().strip()
    )

    follow_up_patterns = [
        r"\bwhat about\b",
        r"\bhow about\b",
        r"\bcan i upgrade\b",
        r"\bcould i upgrade\b",
        r"\bshould i upgrade\b",
        r"\bcan i replace\b",
        r"\bhow many\b",
        r"\bwhat speed\b",
        r"\bwhich speed\b",
        r"\bit\b",
        r"\bits\b",
        r"\bthey\b",
        r"\btheir\b",
        r"\bthem\b",
        r"\bthose\b",
        r"\bthat\b"
    ]

    is_follow_up = any(
        re.search(pattern, normalized)
        for pattern in follow_up_patterns
    )

    if not is_follow_up:
        return []

    # Find the immediately preceding user message.
    previous_question = None

    for message in reversed(conversation_history):

        if not isinstance(message, dict):
            continue

        if message.get("role") == "user":
            content = message.get("content")

            if isinstance(content, str) and content.strip():
                previous_question = content.strip()
                break

    if previous_question is None:
        return []

    # Do not search older messages if the latest topic
    # cannot be classified as a single hardware category.
    previous_routing = route_question(previous_question)

    if previous_routing.get("status") != "success":
        return []

    previous_tools = previous_routing.get("tools", [])

    if len(previous_tools) != 1:
        return []

    previous_tool = previous_tools[0]

    # RAM-related follow-ups.
    if previous_tool == "get_memory_info":

        asks_upgrade = any(term in normalized for term in [
            "upgrade",
            "replace",
            "expand",
            "increase capacity"
        ])

        asks_topology = any(term in normalized for term in [
            "slot",
            "slots",
            "module",
            "modules",
            "speed",
            "manufacturer",
            "occupied"
        ])

        if asks_upgrade:
            return [
                "get_memory_info",
                "get_motherboard_info"
            ]

        if asks_topology:
            return ["get_motherboard_info"]

        return ["get_memory_info"]

    allowed_contextual_tools = {
        "get_cpu_info",
        "get_storage_info",
        "get_gpu_info",
        "get_motherboard_info"
    }

    if previous_tool in allowed_contextual_tools:
        return [previous_tool]

    return []
