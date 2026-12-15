
from agent.llm import select_tools_with_llm
from agent.router import route_question
from agent.context import infer_contextual_tools
from agent.response import generate_hardware_response
from agent.memory import HardwareCache, ConversationMemory

from tools.registry import (
    execute_registered_tool,
    list_available_tools
)

from tools.motherboard import clear_motherboard_cache

from core.schemas import validate_hardware_snapshot


# --------------------------------------------------
# Configuration
# --------------------------------------------------

CACHE_TTL = 30

HARDWARE_CACHES = {
    tool["name"]: HardwareCache(ttl_seconds=CACHE_TTL)
    for tool in list_available_tools()
}

CONVERSATION_MEMORY = ConversationMemory(max_turns=6)


# --------------------------------------------------
# Cache and Conversation Management
# --------------------------------------------------

def clear_hardware_cache():
    """Clear all assistant-level and shared hardware caches."""

    for cache in HARDWARE_CACHES.values():
        cache.clear()

    clear_motherboard_cache()


def clear_conversation_history():
    """Clear conversation history."""

    CONVERSATION_MEMORY.clear()


def get_hardware_cache_status():
    """Return the cache status of every registered tool."""

    return {
        tool_name: cache.is_valid()
        for tool_name, cache in HARDWARE_CACHES.items()
    }


# --------------------------------------------------
# Hardware Tool Selection
# --------------------------------------------------

def select_required_tools(question, routing_result):
    """Select approved hardware tools required for a question."""

    if (
        not isinstance(question, str)
        or not isinstance(routing_result, dict)
    ):
        return []

    selected_tools = routing_result.get("tools")

    if not isinstance(selected_tools, list):
        return []

    selected_tools = list(selected_tools)

    normalized_question = question.lower()

    motherboard_keywords = [
        "motherboard",
        "mainboard",
        "bios",
        "ram slots",
        "memory slots",
        "occupied slots",
        "slots are occupied",
        "maximum supported ram",
        "max supported ram",
        "maximum ram capacity",
        "max ram capacity",
        "maximum supported memory",
        "maximum memory capacity",
        "maximum supported capacity",
        "maximum ram",
        "installed ram modules",
        "ram modules",
        "memory modules",
        "ram module manufacturer",
        "physical ram modules",
        "ram module speed",
        "ram speed",
        "memory speed",
        "module speed"
    ]

    # RAM upgrade questions need both installed RAM data
    # and motherboard capacity / slot information.
    upgrade_terms = [
        "upgrade",
        "expand",
        "increase",
        "replace",
        "add more"
    ]

    asks_ram_upgrade = (
        any(term in normalized_question for term in upgrade_terms)
        and any(
            term in normalized_question
            for term in ["ram", "memory"]
        )
    )

    asks_motherboard_information = any(
        keyword in normalized_question
        for keyword in motherboard_keywords
    )

    if asks_ram_upgrade or asks_motherboard_information:
        if "get_motherboard_info" not in selected_tools:
            selected_tools.append("get_motherboard_info")

    return selected_tools


# --------------------------------------------------
# Routing Validation
# --------------------------------------------------

def validate_routing_result(routing_result):
    """Check whether a router returned a valid response."""

    if not isinstance(routing_result, dict):
        return False

    if routing_result.get("status") != "success":
        return False

    tools = routing_result.get("tools")

    return (
        isinstance(tools, list)
        and bool(tools)
        and all(
            isinstance(tool, str) and tool.strip()
            for tool in tools
        )
    )


# --------------------------------------------------
# Cached Tool Result Validation
# --------------------------------------------------

def is_valid_cached_result(result, tool_name):
    """Accept only successful, correctly structured cache entries."""

    return (
        isinstance(result, dict)
        and result.get("status") == "success"
        and result.get("tool") == tool_name
        and isinstance(result.get("data"), dict)
    )


# --------------------------------------------------
# Main Assistant Workflow
# --------------------------------------------------

def process_question(question: str) -> dict:
    """Process a natural-language hardware question."""

    if not isinstance(question, str) or not question.strip():
        return {
            "status": "error",
            "message": "Please enter a valid question."
        }

    question = question.strip()

    conversation_history = CONVERSATION_MEMORY.get_history()

    # --------------------------------------------------
    # Step 1: Deterministic and Contextual Routing
    # --------------------------------------------------

    try:
        routing_result = route_question(question)

        if not isinstance(routing_result, dict):
            routing_result = {
                "status": "error",
                "message": "Invalid routing response."
            }

        if routing_result.get("status") == "success":
            routing_method = "keyword"

        else:
            contextual_tools = infer_contextual_tools(
                question,
                conversation_history
            )

            if contextual_tools:
                routing_result = {
                    "status": "success",
                    "tools": contextual_tools
                }

                routing_method = "context"

            else:
                routing_result = select_tools_with_llm(
                    question,
                    conversation_history
                )

                routing_method = "ollama"

    except Exception:
        return {
            "status": "error",
            "message": "Unable to determine the required hardware tools."
        }

    if not isinstance(routing_result, dict):
        return {
            "status": "error",
            "message": "Invalid hardware routing response."
        }

    if routing_result.get("status") != "success":
        message = routing_result.get("message")

        return {
            "status": routing_result.get("status", "error"),
            "message": (
                message[:300]
                if isinstance(message, str) and message.strip()
                else "Unable to identify the hardware category."
            )
        }

    if not validate_routing_result(routing_result):
        return {
            "status": "error",
            "message": "Invalid hardware routing response."
        }

    # --------------------------------------------------
    # Step 2: Validate and Select Approved Tools
    # --------------------------------------------------

    selected_tools = select_required_tools(
        question,
        routing_result
    )

    allowed_tools = {
        tool["name"]
        for tool in list_available_tools()
    }

    if (
        not selected_tools
        or not all(
            isinstance(tool, str) and tool in allowed_tools
            for tool in selected_tools
        )
    ):
        return {
            "status": "error",
            "message": (
                "An unauthorized or invalid hardware tool was selected."
            )
        }

    # Remove duplicates while preserving order.
    selected_tools = list(dict.fromkeys(selected_tools))

    # --------------------------------------------------
    # Step 3: Retrieve Hardware Information
    # --------------------------------------------------

    hardware_results = {}

    cache_hits = []
    cache_misses = []

    for tool_name in selected_tools:

        cache = HARDWARE_CACHES[tool_name]

        cached_data = cache.get()

        if is_valid_cached_result(cached_data, tool_name):
            hardware_results[tool_name] = cached_data
            cache_hits.append(tool_name)
            continue

        # Remove invalid or unsuccessful cached entries.
        if cached_data is not None:
            cache.clear()

        cache_misses.append(tool_name)

        tool_result = execute_registered_tool(tool_name)

        if not isinstance(tool_result, dict):
            tool_result = {
                "status": "error",
                "tool": tool_name,
                "message": "The hardware tool returned invalid data."
            }

        hardware_results[tool_name] = tool_result

        # Cache only correctly structured successful results.
        if is_valid_cached_result(tool_result, tool_name):
            cache.set(tool_result)

    # --------------------------------------------------
    # Step 4: Validate Hardware Snapshot
    # --------------------------------------------------

    try:
        validated_data = validate_hardware_snapshot(
            hardware_results
        )

    except Exception:
        return {
            "status": "error",
            "message": "Hardware data validation failed."
        }

    # --------------------------------------------------
    # Step 5: Generate AI Response
    # --------------------------------------------------

    try:
        ai_response = generate_hardware_response(
            question,
            validated_data,
            conversation_history
        )

    except Exception:
        return {
            "status": "partial",
            "message": (
                "Hardware information was collected, "
                "but response generation failed."
            ),
            "hardware_data": validated_data
        }

    if (
        not isinstance(ai_response, dict)
        or ai_response.get("status") != "success"
        or not isinstance(ai_response.get("answer"), str)
        or not ai_response["answer"].strip()
    ):
        return {
            "status": "partial",
            "message": (
                "Hardware information was collected, "
                "but AI response generation failed."
            ),
            "details": (
                ai_response.get("message")
                if isinstance(ai_response, dict)
                and isinstance(ai_response.get("message"), str)
                else "The response could not be generated."
            ),
            "hardware_data": validated_data
        }

    answer = ai_response["answer"].strip()

    # --------------------------------------------------
    # Step 6: Update Conversation Memory
    # --------------------------------------------------

    CONVERSATION_MEMORY.add_turn(
        question,
        answer
    )

    # --------------------------------------------------
    # Step 7: Return Final Result
    # --------------------------------------------------

    return {
        "status": "success",
        "question": question,
        "routing_method": routing_method,
        "selected_tools": selected_tools,
        "cache": {
            "hits": cache_hits,
            "misses": cache_misses,
            "ttl_seconds": CACHE_TTL
        },
        "answer": answer,
        "hardware_data": validated_data
    }
