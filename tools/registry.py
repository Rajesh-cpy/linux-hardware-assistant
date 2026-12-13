
from tools.cpu import get_cpu_info
from tools.memory import get_memory_info
from tools.storage import get_storage_info
from tools.gpu import get_gpu_info
from tools.motherboard import get_motherboard_info


# Only these predefined tools can be called by the assistant.
TOOL_REGISTRY = {
    "get_cpu_info": get_cpu_info,
    "get_memory_info": get_memory_info,
    "get_storage_info": get_storage_info,
    "get_gpu_info": get_gpu_info,
    "get_motherboard_info": get_motherboard_info,
}


TOOL_DESCRIPTIONS = {
    "get_cpu_info": "Retrieve processor name, architecture, cores and frequency.",
    "get_memory_info": "Retrieve RAM and swap memory information.",
    "get_storage_info": "Retrieve storage devices and their details.",
    "get_gpu_info": "Retrieve graphics processor information.",
    "get_motherboard_info": "Retrieve motherboard, BIOS and memory slot information.",
}


def list_available_tools():
    """Return the predefined tools available to the assistant."""
    return [
        {
            "name": name,
            "description": TOOL_DESCRIPTIONS[name]
        }
        for name in TOOL_REGISTRY
    ]


def execute_registered_tool(tool_name):
    """Execute a tool only if it exists in the allow-list."""

    if tool_name not in TOOL_REGISTRY:
        return {
            "status": "error",
            "message": f"Tool '{tool_name}' is not allowed."
        }

    try:
        result = TOOL_REGISTRY[tool_name]()

        return {
            "status": "success",
            "tool": tool_name,
            "data": result
        }

    except Exception as error:
        return {
            "status": "error",
            "tool": tool_name,
            "message": str(error)
        }


def get_all_hardware_info():
    """Collect information from all registered hardware tools."""

    hardware_info = {}

    for tool_name in TOOL_REGISTRY:
        hardware_info[tool_name] = execute_registered_tool(tool_name)

    return hardware_info
