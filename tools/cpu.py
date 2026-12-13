
import platform
import psutil


def get_cpu_info():
    """
    Collect CPU information from the Linux system.
    Returns normalized CPU information as a dictionary.
    """

    cpu_name = "Unknown"
    virtualization = "Unknown"

    try:
        with open("/proc/cpuinfo", "r") as file:
            for line in file:
                if line.startswith("model name"):
                    cpu_name = line.split(":", 1)[1].strip()
                    break

        with open("/proc/cpuinfo", "r") as file:
            cpuinfo = file.read().lower()

            if "svm" in cpuinfo:
                virtualization = "AMD-V"
            elif "vmx" in cpuinfo:
                virtualization = "Intel VT-x"

    except OSError:
        pass

    frequency = psutil.cpu_freq()

    return {
        "processor": cpu_name,
        "architecture": platform.machine(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "frequency_mhz": (
            round(frequency.current, 2)
            if frequency else None
        ),
        "virtualization": virtualization
    }
