
import subprocess


# Fixed, predefined commands only.
ALLOWED_COMMANDS = {
    "cpu": ["/usr/bin/lscpu"],
    "storage": [
        "/usr/bin/lsblk",
        "-J",
        "-b",
        "-o",
        "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL,ROTA,TRAN"
    ],
    "memory": ["/usr/bin/free", "-b"],
    "pci": ["/usr/bin/lspci", "-Dnn"]
}


def run_system_command(
    command_name: str,
    timeout: int = 5
) -> dict:
    """Execute a predefined system command safely."""

    if (
        not isinstance(command_name, str)
        or command_name not in ALLOWED_COMMANDS
    ):
        return {
            "status": "error",
            "message": "Command is not allowed."
        }

    # bool is a subclass of int in Python, so use exact type checking.
    if type(timeout) is not int or not 1 <= timeout <= 10:
        return {
            "status": "error",
            "message": "Timeout must be between 1 and 10 seconds."
        }

    command = list(ALLOWED_COMMANDS[command_name])

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
            shell=False
        )

        return {
            "status": "success",
            "command": command_name,
            "output": result.stdout.strip()
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": f"{command_name} command timed out."
        }

    except subprocess.CalledProcessError:
        return {
            "status": "error",
            "message": f"{command_name} command execution failed."
        }

    except OSError:
        return {
            "status": "error",
            "message": "System command could not be executed."
        }
