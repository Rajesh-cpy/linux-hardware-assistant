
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
You are a computer hardware question classifier.

Available tools:
{tool_descriptions}

Rules:
1. Select only available tools.
2. Select multiple tools when necessary.
3. Use conversation history to understand follow-up questions.
4. Resolve pronouns such as "it", "its" and "that" using previous messages.
5. If a follow-up refers to previously discussed hardware, select its tool.
6. For unrelated questions, return an empty tools list.
7. Never generate shell commands.
8. Never invent tool names.
9. Return JSON with a tools array.

Example:
{{"tools": ["get_cpu_info"]}}
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    # Add only valid previous user and assistant messages.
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
        "content": question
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

        result = response.json()
        content = result["message"]["content"]
        model_output = json.loads(content)

        if not isinstance(model_output, dict):
            raise ValueError("Expected a JSON object.")

        selected_tools = model_output.get("tools")

        if not isinstance(selected_tools, list):
            raise ValueError("Tools must be a list.")

        if not all(
            isinstance(tool, str) and tool in ALLOWED_TOOLS
            for tool in selected_tools
        ):
            raise ValueError("The model selected an unapproved tool.")

        return {
            "status": "success",
            "tools": list(dict.fromkeys(selected_tools))
        }

    except requests.RequestException as error:
        return {
            "status": "error",
            "message": f"Could not connect to Ollama: {error}"
        }

    except (ValueError, KeyError, TypeError) as error:
        return {
            "status": "error",
            "message": f"Invalid response from Ollama: {error}"
        }
