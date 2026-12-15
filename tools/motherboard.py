
import copy
import json
import platform
import re
import subprocess
import time

from datetime import datetime, timezone
from pathlib import Path


# --------------------------------------------------
# Shared Cache Configuration
# --------------------------------------------------

MOTHERBOARD_CACHE_TTL = 30

_motherboard_cache = None
_motherboard_cached_at = None


# --------------------------------------------------
# PowerShell Query Allowlist
# --------------------------------------------------

POWERSHELL_QUERIES = {
    "baseboard": (
        "Get-CimInstance Win32_BaseBoard | "
        "Select-Object Manufacturer, Product, Model | "
        "ConvertTo-Json -Compress"
    ),
    "bios": (
        "Get-CimInstance Win32_BIOS | "
        "Select-Object Manufacturer, SMBIOSBIOSVersion, ReleaseDate | "
        "ConvertTo-Json -Compress"
    ),
    "memory_array": (
        "Get-CimInstance Win32_PhysicalMemoryArray | "
        "Select-Object -First 1 MemoryDevices, MaxCapacity | "
        "ConvertTo-Json -Compress"
    ),
    "memory_modules": (
        "ConvertTo-Json -InputObject @("
        "Get-CimInstance Win32_PhysicalMemory | "
        "Select-Object DeviceLocator, Capacity, Manufacturer, Speed"
        ") -Compress"
    )
}


def clear_motherboard_cache():
    """Clear shared motherboard hardware information."""

    global _motherboard_cache, _motherboard_cached_at

    _motherboard_cache = None
    _motherboard_cached_at = None


# --------------------------------------------------
# Environment Detection
# --------------------------------------------------

def is_wsl():
    release = platform.release().lower()

    try:
        version = Path("/proc/version").read_text().lower()
    except OSError:
        version = ""

    return "microsoft" in release or "microsoft" in version


# --------------------------------------------------
# Windows Hardware Detection
# --------------------------------------------------

def run_powershell_json(query_name):
    """
    Execute only a predefined, read-only PowerShell query.

    Arbitrary PowerShell scripts and unknown query names
    are rejected before subprocess execution.
    """

    if (
        not isinstance(query_name, str)
        or query_name not in POWERSHELL_QUERIES
    ):
        return None

    script = POWERSHELL_QUERIES[query_name]

    command = [
        "powershell.exe",
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        script
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=True,
            shell=False
        )

        output = result.stdout.strip()

        if not output:
            return None

        return json.loads(output)

    except (
        subprocess.SubprocessError,
        OSError,
        json.JSONDecodeError
    ):
        return None


def normalize_list(data):
    """Normalize PowerShell JSON output into a Python list."""

    if data is None:
        return []

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        return [data]

    return []


def normalize_wmi_date(value):
    """Convert Windows WMI JSON dates into YYYY-MM-DD."""

    if not isinstance(value, str):
        return value

    match = re.fullmatch(r"/Date\((-?\d+)\)/", value)

    if not match:
        return value

    try:
        timestamp_ms = int(match.group(1))

        return datetime.fromtimestamp(
            timestamp_ms / 1000,
            tz=timezone.utc
        ).strftime("%Y-%m-%d")

    except (ValueError, OSError, OverflowError):
        return None


def get_windows_motherboard_info():
    """Collect host motherboard and RAM information through WMI."""

    baseboard = run_powershell_json("baseboard")
    bios = run_powershell_json("bios")
    memory_array = run_powershell_json("memory_array")

    memory_modules = normalize_list(
        run_powershell_json("memory_modules")
    )

    baseboard = baseboard if isinstance(baseboard, dict) else {}
    bios = bios if isinstance(bios, dict) else {}

    memory_array = (
        memory_array if isinstance(memory_array, dict) else {}
    )

    total_slots = memory_array.get("MemoryDevices")
    maximum_capacity_kb = memory_array.get("MaxCapacity")

    used_slots = len(memory_modules)

    maximum_capacity_gb = None

    try:
        if maximum_capacity_kb is not None:
            maximum_capacity_gb = round(
                int(maximum_capacity_kb) / (1024 ** 2),
                2
            )
    except (ValueError, TypeError):
        pass

    maximum_capacity = (
        f"{maximum_capacity_gb} GB"
        if maximum_capacity_gb is not None
        else None
    )

    installed_modules = []

    for module in memory_modules:

        if not isinstance(module, dict):
            continue

        try:
            capacity_bytes = int(module.get("Capacity") or 0)
        except (ValueError, TypeError):
            capacity_bytes = 0

        installed_modules.append({
            "location": module.get("DeviceLocator"),
            "manufacturer": module.get("Manufacturer"),
            "capacity_bytes": capacity_bytes,
            "capacity_gb": round(
                capacity_bytes / (1024 ** 3),
                2
            ),
            "speed_mhz": module.get("Speed")
        })

    try:
        total_slots = (
            int(total_slots)
            if total_slots is not None
            else None
        )
    except (ValueError, TypeError):
        total_slots = None

    return {
        "status": "success",
        "environment": "Windows host via WSL2",
        "motherboard": {
            "manufacturer": baseboard.get("Manufacturer"),
            "model": (
                baseboard.get("Model")
                or baseboard.get("Product")
            ),
            "product": baseboard.get("Product"),
            "bios_vendor": bios.get("Manufacturer"),
            "bios_version": bios.get("SMBIOSBIOSVersion"),
            "bios_release_date": normalize_wmi_date(
                bios.get("ReleaseDate")
            ),
            "memory_topology": {
                "total_slots": total_slots,
                "used_slots": used_slots,
                "free_slots": (
                    max(0, total_slots - used_slots)
                    if total_slots is not None
                    else None
                ),
                "maximum_supported_capacity": maximum_capacity,
                "installed_modules": installed_modules
            }
        },
        "data_source": "Windows WMI via PowerShell"
    }


# --------------------------------------------------
# Native Linux DMI Detection
# --------------------------------------------------

def read_dmi_file(filename):
    path = Path("/sys/class/dmi/id") / filename

    try:
        value = path.read_text().strip()
        return value if value else None

    except OSError:
        return None


def get_dmidecode_output():
    commands = [
        ["/usr/sbin/dmidecode", "--type", "baseboard"],
        ["/usr/sbin/dmidecode", "--type", "bios"],
        ["/usr/sbin/dmidecode", "--type", "memory"]
    ]

    outputs = []

    for command in commands:
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
                shell=False
            )

            outputs.append(result.stdout)

        except (OSError, subprocess.SubprocessError):
            outputs.append("")

    return "\n".join(outputs)


def get_memory_topology(output):
    maximum_capacity = None
    total_slots = 0
    used_slots = 0

    capacity_match = re.search(
        r"Maximum Capacity:\s*(.+)",
        output,
        re.IGNORECASE
    )

    if capacity_match:
        maximum_capacity = capacity_match.group(1).strip()

    devices = re.findall(
        r"(?ms)^Memory Device\s*\n(.*?)(?=^\S|\Z)",
        output
    )

    for device in devices:
        total_slots += 1

        size_match = re.search(
            r"^\s*Size:\s*(.+)$",
            device,
            re.MULTILINE
        )

        if size_match:
            size = size_match.group(1).strip()

            if size.lower() != "no module installed":
                used_slots += 1

    return {
        "total_slots": total_slots if devices else None,
        "used_slots": used_slots if devices else None,
        "free_slots": (
            total_slots - used_slots
            if devices
            else None
        ),
        "maximum_supported_capacity": maximum_capacity,
        "installed_modules": []
    }


def get_linux_motherboard_info():
    dmi_output = get_dmidecode_output()

    motherboard = {
        "manufacturer": read_dmi_file("board_vendor"),
        "model": read_dmi_file("board_name"),
        "product": read_dmi_file("board_name"),
        "bios_vendor": read_dmi_file("bios_vendor"),
        "bios_version": read_dmi_file("bios_version"),
        "bios_release_date": read_dmi_file("bios_date"),
        "memory_topology": get_memory_topology(dmi_output)
    }

    return {
        "status": "success",
        "environment": "Linux",
        "motherboard": motherboard,
        "data_source": "Linux DMI and dmidecode"
    }


# --------------------------------------------------
# Main Public Function with Shared Cache
# --------------------------------------------------

def get_motherboard_info():
    """
    Return motherboard information using a shared TTL cache.

    Both memory and motherboard tools use this function.
    This prevents repeated WMI/DMI collection within the TTL.
    """

    global _motherboard_cache, _motherboard_cached_at

    # Return cached data if it is still valid.
    if (
        _motherboard_cache is not None
        and _motherboard_cached_at is not None
    ):
        elapsed = time.monotonic() - _motherboard_cached_at

        if elapsed <= MOTHERBOARD_CACHE_TTL:
            return copy.deepcopy(_motherboard_cache)

        clear_motherboard_cache()

    # Collect fresh hardware information.
    if is_wsl():
        windows_result = get_windows_motherboard_info()

        motherboard = windows_result.get("motherboard", {})

        if any([
            motherboard.get("manufacturer"),
            motherboard.get("model"),
            motherboard.get("bios_vendor"),
            motherboard.get("bios_version")
        ]):
            result = windows_result
        else:
            result = get_linux_motherboard_info()
    else:
        result = get_linux_motherboard_info()

    # Cache only successful, structurally valid results.
    if (
        isinstance(result, dict)
        and result.get("status") == "success"
        and isinstance(result.get("motherboard"), dict)
    ):
        _motherboard_cache = copy.deepcopy(result)
        _motherboard_cached_at = time.monotonic()

    return copy.deepcopy(result)
