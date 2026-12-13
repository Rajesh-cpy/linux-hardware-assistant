
from agent.llm import select_tools_with_llm
from agent.router import route_question
from agent.response import generate_hardware_response
from agent.memory import HardwareCache, ConversationMemory

from tools.registry import (
    execute_registered_tool,
    list_available_tools
)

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
    """Clear all cached hardware information."""

    for cache in HARDWARE_CACHES.values():
        cache.clear()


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
    """
    Select hardware tools.

    Certain questions must use motherboard detection because
    physical RAM capacity, RAM slots and BIOS information
    are collected through that tool.
    """

    normalized_question = question.lower()

    motherboard_keywords = [
        "motherboard",
        "mainboard",
        "bios",
        "ram slots",
        "memory slots",
        "maximum supported ram",
        "max supported ram",
        "maximum ram capacity",
        "max ram capacity",
        "maximum supported memory",
        "maximum memory capacity",
        "maximum supported capacity",
        "maximum ram",
        "installed ram modules",
        "ram module manufacturer",
        "physical ram modules",
        "ram module speed"
    ]

    if any(
        keyword in normalized_question
        for keyword in motherboard_keywords
    ):
        return ["get_motherboard_info"]

    return routing_result.get("tools", [])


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

    # Retrieve previous conversation context.
    conversation_history = CONVERSATION_MEMORY.get_history()

    # --------------------------------------------------
    # Step 1: LLM Tool Selection
    # --------------------------------------------------

    routing_result = select_tools_with_llm(
        question,
        conversation_history
    )

    routing_method = "ollama"

    # Use keyword routing if Ollama fails.
    if routing_result["status"] != "success":

        routing_result = route_question(question)
        routing_method = "keyword_fallback"

    if routing_result["status"] != "success":
        return {
            "status": routing_result["status"],
            "message": routing_result.get(
                "message",
                "Unable to identify the hardware category."
            )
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

    if not all(tool in allowed_tools for tool in selected_tools):
        return {
            "status": "error",
            "message": "An unauthorized hardware tool was selected."
        }

    if not selected_tools:
        return {
            "status": "not_found",
            "message": (
                "I can answer questions about your CPU, RAM, "
                "storage, GPU and motherboard."
            ),
            "routing_method": routing_method
        }

    # --------------------------------------------------
    # Step 3: Retrieve Hardware Information
    # --------------------------------------------------

    hardware_results = {}

    cache_hits = []
    cache_misses = []

    for tool_name in selected_tools:

        cached_data = HARDWARE_CACHES[tool_name].get()

        if cached_data is not None:

            hardware_results[tool_name] = cached_data
            cache_hits.append(tool_name)

        else:

            tool_result = execute_registered_tool(tool_name)

            hardware_results[tool_name] = tool_result

            cache_misses.append(tool_name)

            HARDWARE_CACHES[tool_name].set(tool_result)

    # --------------------------------------------------
    # Step 4: Validate Hardware Snapshot
    # --------------------------------------------------

    try:
        validated_data = validate_hardware_snapshot(
            hardware_results
        )

    except Exception as error:
        return {
            "status": "error",
            "message": "Hardware data validation failed.",
            "details": str(error)
        }

    # --------------------------------------------------
    # Step 5: Generate AI Response
    # --------------------------------------------------

    ai_response = generate_hardware_response(
        question,
        validated_data,
        conversation_history
    )

    if ai_response["status"] != "success":
        return {
            "status": "partial",
            "message": (
                "Hardware information was collected, "
                "but AI response generation failed."
            ),
            "details": ai_response.get("message"),
            "hardware_data": validated_data
        }

    answer = ai_response["answer"]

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
