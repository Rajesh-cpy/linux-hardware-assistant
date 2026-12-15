
import psutil

from tools.motherboard import get_motherboard_info, is_wsl


def get_host_physical_ram():
    """
    Retrieve physical RAM installed in the Windows host.

    This is used only under WSL2. Installed RAM is calculated
    from verified Windows WMI memory-module information.
    """

    if not is_wsl():
        return {
            "status": "not_applicable",
            "message": "Host RAM detection is only used under WSL2.",
            "total_bytes": None,
            "total_gb": None,
            "module_count": None
        }

    try:
        motherboard_result = get_motherboard_info()

        if motherboard_result.get("status") != "success":
            raise ValueError("Host hardware information is unavailable.")

        motherboard = motherboard_result.get("motherboard", {})
        topology = motherboard.get("memory_topology", {})
        modules = topology.get("installed_modules", [])

        if not isinstance(modules, list) or not modules:
            return {
                "status": "unavailable",
                "message": "Windows host RAM modules could not be verified.",
                "total_bytes": None,
                "total_gb": None,
                "module_count": 0
            }

        capacities = []

        for module in modules:
            if not isinstance(module, dict):
                continue

            try:
                capacity = int(module.get("capacity_bytes") or 0)
            except (ValueError, TypeError):
                continue

            if capacity > 0:
                capacities.append(capacity)

        if not capacities:
            return {
                "status": "unavailable",
                "message": "Valid physical RAM capacities were not returned.",
                "total_bytes": None,
                "total_gb": None,
                "module_count": len(modules)
            }

        total_bytes = sum(capacities)

        return {
            "status": "success",
            "source": "Windows WMI via PowerShell",
            "total_bytes": total_bytes,
            "total_gb": round(total_bytes / (1024 ** 3), 2),
            "module_count": len(capacities)
        }

    except Exception:
        return {
            "status": "unavailable",
            "message": "Windows host RAM information could not be collected.",
            "total_bytes": None,
            "total_gb": None,
            "module_count": None
        }


def get_memory_info():
    """
    Collect Linux-visible RAM, swap and physical host RAM information.

    Under WSL2, psutil reports memory available to the Linux
    environment, while Windows WMI provides installed host RAM.
    """

    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()

    running_in_wsl = is_wsl()

    host_ram = get_host_physical_ram() if running_in_wsl else {
        "status": "not_applicable",
        "message": "Host RAM detection is only used under WSL2.",
        "total_bytes": None,
        "total_gb": None,
        "module_count": None
    }

    return {
        "environment": "WSL2" if running_in_wsl else "Linux",
        "memory_scope": (
            "Linux environment-visible memory"
            if running_in_wsl
            else "Current Linux environment-visible memory"
        ),

        # Existing fields: these describe memory visible to Linux.
        "total_ram_bytes": memory.total,
        "used_ram_bytes": memory.used,
        "available_ram_bytes": memory.available,
        "free_ram_bytes": memory.free,
        "ram_usage_percent": memory.percent,

        "total_ram_gb": round(memory.total / (1024 ** 3), 2),
        "used_ram_gb": round(memory.used / (1024 ** 3), 2),
        "available_ram_gb": round(
            memory.available / (1024 ** 3), 2
        ),

        # Separately verified physical RAM installed in the host.
        "host_physical_ram": host_ram,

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
            "status": "See motherboard memory topology"
        },

        "maximum_supported_capacity": {
            "value": None,
            "status": "See motherboard memory topology"
        }
    }
