
from tools.cpu import get_cpu_info
from tools.memory import get_memory_info
from tools.storage import get_storage_info
from tools.gpu import get_gpu_info
from tools.motherboard import get_motherboard_info


# Only predefined hardware functions can be executed.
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
    """Execute and safely validate a registered hardware tool."""

    if (
        not isinstance(tool_name, str)
        or tool_name not in TOOL_REGISTRY
    ):
        return {
            "status": "error",
            "message": "The requested hardware tool is not allowed."
        }

    try:
        result = TOOL_REGISTRY[tool_name]()

        if not isinstance(result, dict):
            return {
                "status": "error",
                "tool": tool_name,
                "message": "The hardware tool returned invalid data."
            }

        # Some hardware tools return their own execution status.
        # Do not wrap an unsuccessful result as successful.
        if result.get("status") == "error":
            return {
                "status": "error",
                "tool": tool_name,
                "message": "The hardware information could not be collected."
            }

        # CPU and memory tools return normalized dictionaries
        # without a top-level execution status. Those are valid.
        return {
            "status": "success",
            "tool": tool_name,
            "data": result
        }

    except Exception:
        # Never expose internal exception details.
        return {
            "status": "error",
            "tool": tool_name,
            "message": "The hardware information could not be collected."
        }


def get_all_hardware_info():
    """Collect information from all registered hardware tools."""

    hardware_info = {}

    for tool_name in TOOL_REGISTRY:
        hardware_info[tool_name] = execute_registered_tool(tool_name)

    return hardware_info
