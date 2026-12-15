
import platform
import re
import shutil
import subprocess
from pathlib import Path


VENDORS = {
    "10de": "NVIDIA",
    "1002": "AMD",
    "8086": "Intel"
}


def get_nvidia_details():
    # NVIDIA detection is optional.
    # Resolve the executable safely and use its absolute path.
    nvidia_smi_path = shutil.which("nvidia-smi")

    if not nvidia_smi_path:
        return []

    command = [
        nvidia_smi_path,
        "--query-gpu=name,memory.total,driver_version",
        "--format=csv,noheader,nounits"
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
            shell=False
        )

        gpus = []

        for line in result.stdout.strip().splitlines():
            parts = [part.strip() for part in line.split(",")]

            if len(parts) == 3:
                gpus.append({
                    "model": parts[0],
                    "memory_mb": parts[1],
                    "driver_version": parts[2]
                })

        return gpus

    except (OSError, subprocess.SubprocessError):
        return []


def get_gpu_info():
    command = ["/usr/bin/lspci", "-Dnn"]

    is_wsl = "microsoft" in platform.release().lower()

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
            shell=False
        )

        gpu_devices = []

        for line in result.stdout.splitlines():

            if not re.search(
                r"\b(VGA compatible controller|3D controller|Display controller)\b",
                line,
                re.IGNORECASE
            ):
                continue

            match = re.search(
                r"\[([0-9a-fA-F]{4}):([0-9a-fA-F]{4})\]",
                line
            )

            vendor_id = match.group(1).lower() if match else None
            device_id = match.group(2).lower() if match else None

            model = line.split("]:", 1)[-1].strip()

            vendor = VENDORS.get(vendor_id, "Unknown")

            gpu_devices.append({
                "model": model,
                "vendor": vendor,
                "vendor_id": vendor_id,
                "device_id": device_id,
                "detection_method": "lspci",
                "physical_gpu_confirmed": (
                    vendor_id in VENDORS and not is_wsl
                )
            })

        nvidia_details = get_nvidia_details()

        for index, device in enumerate(gpu_devices):
            if (
                device["vendor"] == "NVIDIA"
                and index < len(nvidia_details)
            ):
                device["model"] = nvidia_details[index]["model"]
                device["memory_mb"] = nvidia_details[index]["memory_mb"]
                device["driver_version"] = (
                    nvidia_details[index]["driver_version"]
                )

        physical_gpu_identified = any(
            device["physical_gpu_confirmed"]
            for device in gpu_devices
        )

        return {
            "status": "success",
            "environment": "WSL2" if is_wsl else "Linux",
            "gpu_count": len(gpu_devices),
            "gpus": gpu_devices,
            "physical_gpu_identified": physical_gpu_identified,
            "nvidia_smi_available": bool(nvidia_details),
            "gpu_device_interface": Path("/dev/dxg").exists()
        }

    except FileNotFoundError:
        return {
            "status": "error",
            "message": "lspci utility is not installed."
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "GPU detection timed out."
        }

    except subprocess.CalledProcessError:
        return {
            "status": "error",
            "message": "GPU detection command failed."
        }

    except OSError:
        return {
            "status": "error",
            "message": "GPU detection utility is unavailable."
        }
