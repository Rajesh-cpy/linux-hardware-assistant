
from types import SimpleNamespace

from tools import memory


def fake_memory():
    return SimpleNamespace(
        total=8 * 1024 ** 3,
        used=3 * 1024 ** 3,
        available=5 * 1024 ** 3,
        free=4 * 1024 ** 3,
        percent=37.5
    )


def fake_swap():
    return SimpleNamespace(
        total=2 * 1024 ** 3,
        used=512 * 1024 ** 2,
        free=1536 * 1024 ** 2,
        percent=25.0
    )


def test_wsl_reports_linux_visible_and_host_ram(monkeypatch):
    monkeypatch.setattr(
        memory.psutil, "virtual_memory", fake_memory
    )
    monkeypatch.setattr(
        memory.psutil, "swap_memory", fake_swap
    )
    monkeypatch.setattr(memory, "is_wsl", lambda: True)

    monkeypatch.setattr(
        memory,
        "get_motherboard_info",
        lambda: {
            "status": "success",
            "motherboard": {
                "memory_topology": {
                    "installed_modules": [
                        {"capacity_bytes": 8 * 1024 ** 3},
                        {"capacity_bytes": 8 * 1024 ** 3}
                    ]
                }
            }
        }
    )

    result = memory.get_memory_info()

    assert result["environment"] == "WSL2"
    assert result["total_ram_gb"] == 8.0
    assert result["host_physical_ram"]["status"] == "success"
    assert result["host_physical_ram"]["total_gb"] == 16.0
    assert result["host_physical_ram"]["module_count"] == 2


def test_wsl_handles_unavailable_host_ram(monkeypatch):
    monkeypatch.setattr(
        memory.psutil, "virtual_memory", fake_memory
    )
    monkeypatch.setattr(
        memory.psutil, "swap_memory", fake_swap
    )
    monkeypatch.setattr(memory, "is_wsl", lambda: True)
    monkeypatch.setattr(
        memory,
        "get_motherboard_info",
        lambda: {"status": "error"}
    )

    result = memory.get_memory_info()

    assert result["environment"] == "WSL2"
    assert result["total_ram_gb"] == 8.0
    assert result["host_physical_ram"]["status"] == "unavailable"
    assert result["host_physical_ram"]["total_gb"] is None


def test_native_linux_does_not_claim_host_ram(monkeypatch):
    monkeypatch.setattr(
        memory.psutil, "virtual_memory", fake_memory
    )
    monkeypatch.setattr(
        memory.psutil, "swap_memory", fake_swap
    )
    monkeypatch.setattr(memory, "is_wsl", lambda: False)

    result = memory.get_memory_info()

    assert result["environment"] == "Linux"
    assert result["total_ram_gb"] == 8.0
    assert result["host_physical_ram"]["status"] == "not_applicable"
    assert result["host_physical_ram"]["total_gb"] is None


def test_existing_memory_fields_are_preserved(monkeypatch):
    monkeypatch.setattr(
        memory.psutil, "virtual_memory", fake_memory
    )
    monkeypatch.setattr(
        memory.psutil, "swap_memory", fake_swap
    )
    monkeypatch.setattr(memory, "is_wsl", lambda: False)

    result = memory.get_memory_info()

    expected_fields = [
        "total_ram_bytes",
        "used_ram_bytes",
        "available_ram_bytes",
        "free_ram_bytes",
        "ram_usage_percent",
        "total_ram_gb",
        "used_ram_gb",
        "available_ram_gb",
        "swap",
        "memory_slots",
        "maximum_supported_capacity"
    ]

    for field in expected_fields:
        assert field in result
