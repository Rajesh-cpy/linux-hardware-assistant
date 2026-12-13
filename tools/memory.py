
import psutil


def get_memory_info():
    """
    Collect RAM and swap memory information.
    Returns normalized memory information as a dictionary.
    """

    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()

    return {
        "total_ram_bytes": memory.total,
        "used_ram_bytes": memory.used,
        "available_ram_bytes": memory.available,
        "free_ram_bytes": memory.free,
        "ram_usage_percent": memory.percent,

        "total_ram_gb": round(
            memory.total / (1024 ** 3), 2
        ),

        "used_ram_gb": round(
            memory.used / (1024 ** 3), 2
        ),

        "available_ram_gb": round(
            memory.available / (1024 ** 3), 2
        ),

        "swap": {
            "total_bytes": swap.total,
            "used_bytes": swap.used,
            "free_bytes": swap.free,
            "usage_percent": swap.percent
        },

        "memory_slots": {
            "total_slots": None,
            "used_slots": None,
            "free_slots": None,
            "status": "Not yet detected"
        },

        "maximum_supported_capacity": {
            "value": None,
            "status": "Not yet detected"
        }
    }
