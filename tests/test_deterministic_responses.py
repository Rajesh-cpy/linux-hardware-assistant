
import pytest

from agent.response import get_deterministic_answer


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
        }
    }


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
