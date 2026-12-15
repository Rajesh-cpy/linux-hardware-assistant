
import json
import platform
import subprocess


def get_storage_info():
    command = [
        "/usr/bin/lsblk",
        "-J",
        "-b",
        "-o",
        "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL,ROTA,TRAN"
    ]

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

        data = json.loads(result.stdout)
        devices = []

        def process_device(device):
            size_bytes = device.get("size") or 0
            rota = device.get("rota")

            if device.get("type") == "disk":

                if is_wsl:
                    device_type = "Virtual/Unknown"
                elif rota is True:
                    device_type = "HDD"
                elif rota is False:
                    device_type = "Non-rotational (SSD or other)"
                else:
                    device_type = "Unknown"

                devices.append({
                    "name": device.get("name"),
                    "model": (
                        (device.get("model") or "").strip()
                        or "Unknown"
                    ),
                    "size_bytes": size_bytes,
                    "size_gb": round(
                        size_bytes / (1024 ** 3),
                        2
                    ),
                    "device_type": device_type,
                    "filesystem": device.get("fstype"),
                    "mount_points": device.get("mountpoints") or [],
                    "transport": device.get("tran") or "Unknown"
                })

            for child in device.get("children", []):
                process_device(child)

        for device in data.get("blockdevices", []):
            process_device(device)

        return {
            "status": "success",
            "environment": "WSL2" if is_wsl else "Linux",
            "total_devices": len(devices),
            "devices": devices
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Storage detection timed out."
        }

    except subprocess.CalledProcessError:
        return {
            "status": "error",
            "message": "Storage detection command failed."
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "Storage detection returned invalid data."
        }

    except OSError:
        return {
            "status": "error",
            "message": "Storage detection utility is unavailable."
        }
