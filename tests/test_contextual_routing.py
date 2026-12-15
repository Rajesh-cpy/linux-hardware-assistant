
from agent.context import infer_contextual_tools


def test_ram_upgrade_followup():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        },
        {
            "role": "assistant",
            "content": "Your laptop has 16 GB RAM."
        }
    ]

    result = infer_contextual_tools(
        "Can I upgrade it?",
        history
    )

    assert result == [
        "get_memory_info",
        "get_motherboard_info"
    ]


def test_ram_slots_followup():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        }
    ]

    result = infer_contextual_tools(
        "How many slots are occupied?",
        history
    )

    assert result == ["get_motherboard_info"]


def test_ram_speed_followup():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        }
    ]

    result = infer_contextual_tools(
        "What speed are they?",
        history
    )

    assert result == ["get_motherboard_info"]


def test_generic_ram_followup():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        }
    ]

    result = infer_contextual_tools(
        "What about it?",
        history
    )

    assert result == ["get_memory_info"]


def test_cpu_followup():
    history = [
        {
            "role": "user",
            "content": "What processor does my laptop have?"
        }
    ]

    result = infer_contextual_tools(
        "What about it?",
        history
    )

    assert result == ["get_cpu_info"]


def test_empty_history_returns_no_context():
    result = infer_contextual_tools(
        "Can I upgrade it?",
        []
    )

    assert result == []


def test_unrelated_question_returns_no_context():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        }
    ]

    result = infer_contextual_tools(
        "Tell me a joke",
        history
    )

    assert result == []


def test_explicit_new_hardware_question_returns_no_context():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        }
    ]

    result = infer_contextual_tools(
        "What graphics card do I have?",
        history
    )

    assert result == []


def test_latest_hardware_topic_takes_priority():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        },
        {
            "role": "assistant",
            "content": "Your laptop has 16 GB RAM."
        },
        {
            "role": "user",
            "content": "What processor does my laptop have?"
        },
        {
            "role": "assistant",
            "content": "Your processor is Ryzen 5 5600H."
        }
    ]

    result = infer_contextual_tools(
        "What about it?",
        history
    )

    assert result == ["get_cpu_info"]


def test_unrelated_latest_topic_does_not_use_old_context():
    history = [
        {
            "role": "user",
            "content": "How much RAM does my laptop have?"
        },
        {
            "role": "assistant",
            "content": "Your laptop has 16 GB RAM."
        },
        {
            "role": "user",
            "content": "Tell me a joke."
        },
        {
            "role": "assistant",
            "content": "Here is a joke."
        }
    ]

    result = infer_contextual_tools(
        "What about it?",
        history
    )

    assert result == []


def test_multi_category_previous_question_is_ambiguous():
    history = [
        {
            "role": "user",
            "content": "Compare my CPU and RAM."
        },
        {
            "role": "assistant",
            "content": "Here is your hardware comparison."
        }
    ]

    result = infer_contextual_tools(
        "What about it?",
        history
    )

    assert result == []
