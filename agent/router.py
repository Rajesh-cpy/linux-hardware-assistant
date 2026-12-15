
import re


TOOL_KEYWORDS = {
    "get_cpu_info": [
        "cpu", "processor", "cores", "threads",
        "frequency", "clock speed", "architecture"
    ],
    "get_memory_info": [
        "ram", "memory", "swap",
        "available memory", "memory usage",
        "memory usage percentage",
        "physical memory", "physical ram",
        "host ram", "host memory",
        "installed memory", "installed ram",
        "windows ram", "linux ram",
        "windows memory", "linux memory",
        "wsl", "wsl2", "linux-visible",
        "memory allocation"
    ],
    "get_storage_info": [
        "storage", "disk", "drive", "ssd", "hdd",
        "partition", "filesystem"
    ],
    "get_gpu_info": [
        "gpu", "graphics", "graphics card",
        "video card", "nvidia", "amd graphics"
    ],
    "get_motherboard_info": [
        "motherboard", "mainboard", "bios",
        "memory slots", "ram slots"
    ]
}


def normalize_question(question: str) -> str:
    """Normalize user input for keyword matching."""

    return re.sub(r"\s+", " ", question.lower().strip())


def route_question(question: str) -> dict:
    """Identify which approved hardware tools are needed."""

    if not isinstance(question, str) or not question.strip():
        return {
            "status": "error",
            "message": "Please enter a valid question.",
            "tools": []
        }

    normalized = normalize_question(question)

    # Detect comparisons between Windows host and Linux/WSL.
    # Example: Why does Windows show 16 GB but Linux shows 7.43 GB?
    has_windows = "windows" in normalized
    has_linux_environment = (
        "linux" in normalized
        or "wsl" in normalized
    )
    has_memory_measurement = (
        "ram" in normalized
        or "memory" in normalized
        or "gb" in normalized
    )

    if (
        has_windows
        and has_linux_environment
        and has_memory_measurement
    ):
        return {
            "status": "success",
            "tools": ["get_memory_info"]
        }

    # Detect requests for complete hardware information.
    all_hardware_keywords = [
        "all hardware",
        "complete hardware",
        "full system information",
        "system specifications",
        "hardware specifications",
        "computer specifications",
        "my computer specs",
        "system details"
    ]

    if any(keyword in normalized for keyword in all_hardware_keywords):
        return {
            "status": "success",
            "tools": list(TOOL_KEYWORDS.keys())
        }

    selected_tools = []

    for tool_name, keywords in TOOL_KEYWORDS.items():
        if any(keyword in normalized for keyword in keywords):
            selected_tools.append(tool_name)

    if not selected_tools:
        return {
            "status": "not_found",
            "message": (
                "I couldn't identify the hardware category. "
                "Please ask about CPU, RAM, storage, GPU or motherboard."
            ),
            "tools": []
        }

    return {
        "status": "success",
        "tools": selected_tools
    }
