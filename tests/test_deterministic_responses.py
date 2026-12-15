
import pytest

from agent.response import get_deterministic_answer
from agent.assistant import select_required_tools


@pytest.fixture
def hardware_data():
    """Representative hardware snapshot from the detected system."""

    return {
        "tools": {
            "get_cpu_info": {
                "status": "success",
                "tool": "get_cpu_info",
                "data": {
                    "processor": "AMD Ryzen 5 5600H with Radeon Graphics",
                    "architecture": "x86_64",
                    "physical_cores": 6,
                    "logical_cores": 12,
                    "frequency_mhz": 3293.72,
                },
            },
            "get_memory_info": {
                "status": "success",
                "tool": "get_memory_info",
                "data": {
                    "environment": "WSL2",
                    "total_ram_gb": 7.43,
                    "available_ram_gb": 6.76,
                    "host_physical_ram": {
                        "status": "success",
                        "total_gb": 16.0,
                    },
                },
            },
            "get_motherboard_info": {
                "status": "success",
                "tool": "get_motherboard_info",
                "data": {
                    "status": "success",
                    "motherboard": {
                        "manufacturer": "HP",
                        "model": "8A3F",
                        "product": "8A3F",
                        "bios_vendor": "AMI",
                        "bios_version": "F.26",
                        "bios_release_date": "2026-03-20",
                        "memory_topology": {
                            "total_slots": 2,
                            "used_slots": 2,
                            "free_slots": 0,
                            "maximum_supported_capacity": "32.0 GB",
                            "installed_modules": [
                                {
                                    "manufacturer": "Micron Technology",
                                    "capacity_gb": 8.0,
                                    "speed_mhz": 3200,
                                },
                                {
                                    "manufacturer": "Micron Technology",
                                    "capacity_gb": 8.0,
                                    "speed_mhz": 3200,
                                },
                            ],
                        },
                    },
                },
            },
            "get_storage_info": {
                "status": "success",
                "tool": "get_storage_info",
                "data": {
                    "status": "success",
                    "environment": "WSL2",
                    "total_devices": 3,
                    "devices": [
                        {
                            "name": "sda",
                            "model": "Virtual Disk",
                            "size_bytes": 407298048,
                            "size_gb": 0.38,
                            "device_type": "Virtual/Unknown",
                            "filesystem": "ext4",
                            "mount_points": [None],
                            "transport": "Unknown",
                        },
                        {
                            "name": "sdb",
                            "model": "Virtual Disk",
                            "size_bytes": 2147487744,
                            "size_gb": 2.0,
                            "device_type": "Virtual/Unknown",
                            "filesystem": "swap",
                            "mount_points": ["[SWAP]"],
                            "transport": "Unknown",
                        },
                        {
                            "name": "sdc",
                            "model": "Virtual Disk",
                            "size_bytes": 1099511627776,
                            "size_gb": 1024.0,
                            "device_type": "Virtual/Unknown",
                            "filesystem": "ext4",
                            "mount_points": ["/mnt/wslg/distro", "/"],
                            "transport": "Unknown",
                        },
                    ],
                },
            },
        }
    }


# --------------------------------------------------
# CPU Tests
# --------------------------------------------------

def test_cpu_model_answer(hardware_data):
    answer = get_deterministic_answer(
        "What processor do I have?",
        hardware_data,
    )

    assert "AMD Ryzen 5 5600H" in answer


def test_cpu_core_answer(hardware_data):
    answer = get_deterministic_answer(
        "How many cores does it have?",
        hardware_data,
    )

    assert "6 physical" in answer
    assert "12 logical" in answer


def test_cpu_frequency_answer(hardware_data):
    answer = get_deterministic_answer(
        "What is my CPU clock speed?",
        hardware_data,
    )

    assert "3.29 GHz" in answer
    assert "3293.72 MHz" in answer


# --------------------------------------------------
# RAM Tests
# --------------------------------------------------

def test_physical_ram_answer(hardware_data):
    answer = get_deterministic_answer(
        "How much RAM does my laptop have?",
        hardware_data,
    )

    assert "16.00 GB" in answer
    assert "7.43 GB" in answer


def test_linux_visible_ram_answer(hardware_data):
    answer = get_deterministic_answer(
        "How much RAM can Linux see?",
        hardware_data,
    )

    assert "7.43 GB" in answer


def test_available_ram_answer(hardware_data):
    answer = get_deterministic_answer(
        "How much RAM is available?",
        hardware_data,
    )

    assert "6.76 GB" in answer


def test_ram_upgrade_answer(hardware_data):
    answer = get_deterministic_answer(
        "Can I upgrade it?",
        hardware_data,
    )

    assert "16.0 GB" in answer
    assert "32.0 GB" in answer
    assert "2 of 2 RAM slots" in answer


def test_ram_slot_answer(hardware_data):
    answer = get_deterministic_answer(
        "How many RAM slots are occupied?",
        hardware_data,
    )

    assert "2 RAM slots" in answer
    assert "2 are occupied" in answer
    assert "0 are free" in answer


def test_ram_module_speed_answer(hardware_data):
    answer = get_deterministic_answer(
        "What speed are my RAM modules?",
        hardware_data,
    )

    assert answer.count("3200 MHz") == 2
    assert answer.count("Micron Technology") == 2


# --------------------------------------------------
# RAM Upgrade Routing Tests
# --------------------------------------------------

def test_ram_upgrade_selects_motherboard_tool():
    routing_result = {
        "status": "success",
        "tools": ["get_memory_info"],
    }

    selected = select_required_tools(
        "Can I upgrade my RAM?",
        routing_result,
    )

    assert "get_memory_info" in selected
    assert "get_motherboard_info" in selected


def test_memory_upgrade_selects_motherboard_tool():
    routing_result = {
        "status": "success",
        "tools": ["get_memory_info"],
    }

    selected = select_required_tools(
        "Can I increase my memory capacity?",
        routing_result,
    )

    assert "get_motherboard_info" in selected


def test_unrelated_upgrade_does_not_select_motherboard():
    routing_result = {
        "status": "success",
        "tools": ["get_storage_info"],
    }

    selected = select_required_tools(
        "Can I upgrade my storage?",
        routing_result,
    )

    assert "get_motherboard_info" not in selected


# --------------------------------------------------
# Storage Tests
# --------------------------------------------------

def test_storage_devices_answer(hardware_data):
    answer = get_deterministic_answer(
        "What storage devices do I have?",
        hardware_data,
    )

    assert "3 storage devices" in answer
    assert "**sda**" in answer
    assert "**sdb**" in answer
    assert "**sdc**" in answer
    assert "1024.00 GB" in answer


def test_storage_answer_identifies_wsl2_virtual_devices(hardware_data):
    answer = get_deterministic_answer(
        "Tell me about my storage.",
        hardware_data,
    )

    assert "WSL2 note" in answer
    assert "Virtual/Unknown" in answer
    assert "not confirmed separate physical laptop drives" in answer


def test_storage_answer_does_not_invent_drive_type(hardware_data):
    answer = get_deterministic_answer(
        "What disks do I have?",
        hardware_data,
    )

    assert "HDD" not in answer
    assert "SSD" not in answer


def test_storage_answer_does_not_mention_ram_slots(hardware_data):
    answer = get_deterministic_answer(
        "What storage devices do I have?",
        hardware_data,
    )

    assert "RAM slot" not in answer
    assert "occupied" not in answer


def test_missing_storage_information_is_reported():
    data = {
        "tools": {
            "get_storage_info": {
                "status": "error",
                "tool": "get_storage_info",
                "message": "Unavailable",
            }
        }
    }

    answer = get_deterministic_answer(
        "What storage devices do I have?",
        data,
    )

    assert answer == "Storage device information is unavailable."


def test_empty_storage_list_is_reported():
    data = {
        "tools": {
            "get_storage_info": {
                "status": "success",
                "tool": "get_storage_info",
                "data": {
                    "status": "success",
                    "environment": "WSL2",
                    "total_devices": 0,
                    "devices": [],
                },
            }
        }
    }

    answer = get_deterministic_answer(
        "What storage devices do I have?",
        data,
    )

    assert answer == "No storage devices were detected."


# --------------------------------------------------
# Motherboard and BIOS Tests
# --------------------------------------------------

def test_motherboard_answer(hardware_data):
    answer = get_deterministic_answer(
        "Tell me about my motherboard.",
        hardware_data,
    )

    assert "HP" in answer
    assert "8A3F" in answer


def test_bios_answer(hardware_data):
    answer = get_deterministic_answer(
        "Tell me about my BIOS.",
        hardware_data,
    )

    assert "AMI" in answer
    assert "F.26" in answer
    assert "2026-03-20" in answer


def test_missing_bios_information_is_reported():
    data = {
        "tools": {
            "get_motherboard_info": {
                "status": "error",
                "tool": "get_motherboard_info",
                "message": "Unavailable",
            }
        }
    }

    answer = get_deterministic_answer(
        "Tell me about my BIOS.",
        data,
    )

    assert answer == "BIOS information is unavailable."


# --------------------------------------------------
# Missing Hardware Data Tests
# --------------------------------------------------

def test_missing_cpu_model_is_reported():
    data = {
        "tools": {
            "get_cpu_info": {
                "status": "success",
                "tool": "get_cpu_info",
                "data": {},
            }
        }
    }

    answer = get_deterministic_answer(
        "What processor do I have?",
        data,
    )

    assert answer == "CPU model information is unavailable."


def test_missing_ram_speed_is_reported():
    data = {
        "tools": {
            "get_motherboard_info": {
                "status": "success",
                "tool": "get_motherboard_info",
                "data": {
                    "status": "success",
                    "motherboard": {
                        "memory_topology": {
                            "installed_modules": [],
                        },
                    },
                },
            }
        }
    }

    answer = get_deterministic_answer(
        "What speed are my RAM modules?",
        data,
    )

    assert answer == "Installed RAM module details are unavailable."


def test_unrelated_question_has_no_deterministic_answer(hardware_data):
    answer = get_deterministic_answer(
        "Tell me a joke.",
        hardware_data,
    )

    assert answer is None



def test_graphics_driver_question_does_not_trigger_storage(hardware_data):
    answer = get_deterministic_answer(
        "What graphics driver do I have?",
        hardware_data,
    )

    assert answer is None


def test_storage_drive_question_still_triggers_storage(hardware_data):
    answer = get_deterministic_answer(
        "What drives do I have?",
        hardware_data,
    )

    assert answer is not None
    assert "3 storage devices" in answer


def test_ssd_question_does_not_trigger_storage_handler(hardware_data):
    answer = get_deterministic_answer(
        "Do I have an SSD?",
        hardware_data,
    )

    assert answer is None
