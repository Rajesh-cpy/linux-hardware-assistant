
import json
import requests

from tools.registry import list_available_tools


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL_NAME = "qwen2.5:3b"

AVAILABLE_TOOLS = list_available_tools()

ALLOWED_TOOLS = {
    tool["name"]: tool["description"]
    for tool in AVAILABLE_TOOLS
}


def select_tools_with_llm(
    question: str,
    conversation_history=None
) -> dict:
    """Select approved hardware tools using the question and conversation history."""

    if not isinstance(question, str) or not question.strip():
        return {
            "status": "error",
            "message": "Please enter a valid question."
        }

    tool_descriptions = "\n".join(
        f"- {name}: {description}"
        for name, description in ALLOWED_TOOLS.items()
    )

    system_prompt = f"""
You are a strict computer hardware question classifier.

Your only task is to identify which approved hardware tools
are required to answer the user's latest question.

AVAILABLE TOOLS:
{tool_descriptions}

CLASSIFICATION RULES:

1. Select only tools from the available tool list.
2. Select multiple tools when necessary.
3. Use conversation history to understand follow-up questions.
4. Resolve pronouns such as "it", "its", "that" and "those"
   using relevant previous messages.
5. A follow-up about previously discussed hardware is valid.
6. Select tools only for genuine computer hardware questions.
7. For unrelated questions, greetings, random characters,
   meaningless text or unclear questions, return an empty list.
8. Do not guess the user's intention.
9. Do not select a tool merely because previous messages
   discussed that hardware.
10. Never generate shell commands.
11. Never invent tool names.

EXAMPLES:

Question: "What is my processor?"
Output: {{"tools": ["get_cpu_info"]}}

Question: "How much RAM does my laptop have?"
Output: {{"tools": ["get_memory_info"]}}

Question: "Show my CPU and GPU information."
Output: {{"tools": ["get_cpu_info", "get_gpu_info"]}}

Question: "How much storage do I have?"
Output: {{"tools": ["get_storage_info"]}}

Question: "Tell me a joke."
Output: {{"tools": []}}

Question: "sldgnkdsngkndsljgnskjbg"
Output: {{"tools": []}}

Question: "What is the capital of France?"
Output: {{"tools": []}}

FOLLOW-UP EXAMPLE:

Previous user question: "Tell me about my CPU."
Previous assistant answer: "Your processor is an AMD Ryzen CPU."
Latest user question: "How many cores does it have?"
Output: {{"tools": ["get_cpu_info"]}}

OUTPUT REQUIREMENTS:

- Return exactly one JSON object.
- Include a "tools" array.
- Use only approved tool names.
- Return an empty array for unrelated or unclear questions.
- Do not include explanations or Markdown.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    # Include recent conversation history.
    if isinstance(conversation_history, list):
        for item in conversation_history[-12:]:
            if not isinstance(item, dict):
                continue

            role = item.get("role")
            content = item.get("content")

            if (
                role in ("user", "assistant")
                and isinstance(content, str)
                and content.strip()
            ):
                messages.append({
                    "role": role,
                    "content": content
                })

    messages.append({
        "role": "user",
        "content": question.strip()
    })

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "format": "json",
                "stream": False,
                "options": {
                    "temperature": 0
                }
            },
            timeout=(5, 90)
        )

        response.raise_for_status()

        # Validate the outer Ollama response.
        result = response.json()

        if not isinstance(result, dict):
            raise ValueError("Invalid response structure")

        message = result.get("message")

        if not isinstance(message, dict):
            raise ValueError("Missing message")

        content = message.get("content")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Missing model output")

        # Parse and validate the model's JSON output.
        model_output = json.loads(content)

        if not isinstance(model_output, dict):
            return {
                "status": "not_found",
                "message": (
                    "I couldn't identify a hardware-related question. "
                    "Please ask about your CPU, RAM, storage, GPU "
                    "or motherboard."
                ),
                "tools": []
            }

        selected_tools = model_output.get("tools")

        if not isinstance(selected_tools, list):
            return {
                "status": "not_found",
                "message": (
                    "I couldn't identify a hardware-related question. "
                    "Please ask about your CPU, RAM, storage, GPU "
                    "or motherboard."
                ),
                "tools": []
            }

        # Reject unauthorized or malformed tool names.
        if not all(
            isinstance(tool, str) and tool in ALLOWED_TOOLS
            for tool in selected_tools
        ):
            return {
                "status": "error",
                "message": "The model selected an unapproved hardware tool."
            }

        # Empty list means unrelated or unclear question.
        if not selected_tools:
            return {
                "status": "not_found",
                "message": (
                    "I couldn't identify a hardware-related question. "
                    "Please ask about your CPU, RAM, storage, GPU "
                    "or motherboard."
                ),
                "tools": []
            }

        return {
            "status": "success",
            "tools": list(dict.fromkeys(selected_tools))
        }

    except requests.RequestException:
        return {
            "status": "error",
            "message": "Could not connect to the local AI service."
        }

    except (ValueError, KeyError, TypeError, AttributeError):
        return {
            "status": "error",
            "message": "The local AI service returned an invalid response."
        }
