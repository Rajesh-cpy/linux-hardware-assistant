
import pytest

import tools.motherboard as motherboard
import agent.assistant as assistant


@pytest.fixture(autouse=True)
def reset_motherboard_cache():
    """Start every test with an empty shared cache."""

    motherboard.clear_motherboard_cache()

    yield

    motherboard.clear_motherboard_cache()


def fake_motherboard_result():
    return {
        "status": "success",
        "environment": "Linux",
        "motherboard": {
            "manufacturer": "Test Manufacturer",
            "model": "Test Board",
            "memory_topology": {
                "installed_modules": [
                    {"capacity_bytes": 8 * 1024 ** 3}
                ]
            }
        }
    }


def test_motherboard_data_is_cached(monkeypatch):
    """Repeated calls within TTL should collect data only once."""

    calls = {"count": 0}

    def fake_detection():
        calls["count"] += 1
        return fake_motherboard_result()

    monkeypatch.setattr(motherboard, "is_wsl", lambda: False)
    monkeypatch.setattr(
        motherboard,
        "get_linux_motherboard_info",
        fake_detection
    )

    first = motherboard.get_motherboard_info()
    second = motherboard.get_motherboard_info()

    assert first["status"] == "success"
    assert second["status"] == "success"
    assert calls["count"] == 1


def test_motherboard_cache_returns_deep_copy(monkeypatch):
    """Changing returned data must not modify cached data."""

    monkeypatch.setattr(motherboard, "is_wsl", lambda: False)
    monkeypatch.setattr(
        motherboard,
        "get_linux_motherboard_info",
        fake_motherboard_result
    )

    first = motherboard.get_motherboard_info()

    first["motherboard"]["manufacturer"] = "Modified Manufacturer"

    second = motherboard.get_motherboard_info()

    assert (
        second["motherboard"]["manufacturer"]
        == "Test Manufacturer"
    )


def test_expired_motherboard_cache_collects_fresh_data(monkeypatch):
    """Expired cache entries should trigger fresh detection."""

    current_time = {"value": 100.0}
    calls = {"count": 0}

    def fake_time():
        return current_time["value"]

    def fake_detection():
        calls["count"] += 1
        return fake_motherboard_result()

    monkeypatch.setattr(motherboard.time, "monotonic", fake_time)
    monkeypatch.setattr(motherboard, "is_wsl", lambda: False)
    monkeypatch.setattr(
        motherboard,
        "get_linux_motherboard_info",
        fake_detection
    )

    motherboard.get_motherboard_info()

    assert calls["count"] == 1

    # Move beyond the 30-second cache lifetime.
    current_time["value"] = 131.0

    motherboard.get_motherboard_info()

    assert calls["count"] == 2


def test_failed_result_is_not_cached(monkeypatch):
    """Failed hardware detection must be retried."""

    calls = {"count": 0}

    def fake_detection():
        calls["count"] += 1

        return {
            "status": "error",
            "motherboard": {}
        }

    monkeypatch.setattr(motherboard, "is_wsl", lambda: False)
    monkeypatch.setattr(
        motherboard,
        "get_linux_motherboard_info",
        fake_detection
    )

    first = motherboard.get_motherboard_info()
    second = motherboard.get_motherboard_info()

    assert first["status"] == "error"
    assert second["status"] == "error"
    assert calls["count"] == 2


def test_clear_motherboard_cache_forces_fresh_detection(monkeypatch):
    """Clearing the cache should force another hardware collection."""

    calls = {"count": 0}

    def fake_detection():
        calls["count"] += 1
        return fake_motherboard_result()

    monkeypatch.setattr(motherboard, "is_wsl", lambda: False)
    monkeypatch.setattr(
        motherboard,
        "get_linux_motherboard_info",
        fake_detection
    )

    motherboard.get_motherboard_info()

    motherboard.clear_motherboard_cache()

    motherboard.get_motherboard_info()

    assert calls["count"] == 2


def test_assistant_refresh_clears_both_cache_layers(monkeypatch):
    """Assistant refresh should clear tool and shared caches."""

    shared_cache_cleared = {"value": False}

    def fake_clear_shared_cache():
        shared_cache_cleared["value"] = True

    monkeypatch.setattr(
        assistant,
        "clear_motherboard_cache",
        fake_clear_shared_cache
    )

    # Populate every assistant-level tool cache.
    for cache in assistant.HARDWARE_CACHES.values():
        cache.set({"status": "success"})

    assistant.clear_hardware_cache()

    # Verify all individual caches were cleared.
    for cache in assistant.HARDWARE_CACHES.values():
        assert cache.get() is None

    # Verify the shared cache clearing function was called.
    assert shared_cache_cleared["value"] is True
