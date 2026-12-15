
import pytest

from agent.router import route_question


@pytest.mark.parametrize(
    "question, expected_tools",
    [
        (
            "Why does Windows show 16 GB but Linux shows 7.43 GB?",
            ["get_memory_info"]
        ),
        (
            "Compare Windows and WSL2 memory",
            ["get_memory_info"]
        ),
        (
            "How much RAM does my laptop have?",
            ["get_memory_info"]
        ),
        (
            "How much RAM can Linux see?",
            ["get_memory_info"]
        ),
        (
            "How much memory is currently available?",
            ["get_memory_info"]
        ),
        (
            "How many RAM slots do I have?",
            ["get_memory_info", "get_motherboard_info"]
        ),
        (
            "Tell me about my BIOS",
            ["get_motherboard_info"]
        ),
        (
            "What processor do I have?",
            ["get_cpu_info"]
        ),
        (
            "Tell me about my storage devices",
            ["get_storage_info"]
        ),
        (
            "What graphics card do I have?",
            ["get_gpu_info"]
        )
    ]
)
def test_hardware_question_routing(question, expected_tools):
    result = route_question(question)

    assert result["status"] == "success"
    assert result["tools"] == expected_tools


def test_empty_question_returns_error():
    result = route_question("")

    assert result["status"] == "error"
    assert result["tools"] == []


def test_unknown_question_returns_not_found():
    result = route_question("Tell me a joke")

    assert result["status"] == "not_found"
    assert result["tools"] == []


def test_windows_linux_memory_comparison_variations():
    questions = [
        "Why does Windows show 16 GB but WSL shows 7.43 GB?",
        "Why is Linux memory different from Windows?",
        "Compare Windows RAM and Linux RAM"
    ]

    for question in questions:
        result = route_question(question)

        assert result["status"] == "success"
        assert "get_memory_info" in result["tools"]
