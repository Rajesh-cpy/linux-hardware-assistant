
import platform
import shutil
from pathlib import Path


REQUIRED_UTILITIES = [
    "lscpu",
    "lsblk",
    "free",
    "lspci",
    "dmidecode"
]


def is_wsl():
    """Check whether Python is running inside WSL."""

    release = platform.release().lower()

    try:
        version = Path("/proc/version").read_text().lower()
    except OSError:
        version = ""

    return "microsoft" in release or "microsoft" in version


def get_system_info():
    """Collect operating system and environment information."""

    wsl_environment = is_wsl()

    try:
        os_release = Path("/etc/os-release").read_text()
        distribution = "Unknown"

        for line in os_release.splitlines():
            if line.startswith("PRETTY_NAME="):
                distribution = line.split("=", 1)[1].strip().strip('"')
                break

    except OSError:
        distribution = "Unknown"

    utilities = {}

    for utility in REQUIRED_UTILITIES:
        utilities[utility] = shutil.which(utility) is not None

    return {
        "operating_system": platform.system(),
        "distribution": distribution,
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "environment": "WSL2" if wsl_environment else "Native Linux",
        "is_wsl": wsl_environment,
        "gpu_interface_available": Path("/dev/dxg").exists(),
        "required_utilities": utilities,
        "all_utilities_available": all(utilities.values())
    }
