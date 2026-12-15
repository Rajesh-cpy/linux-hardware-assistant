
import json
import subprocess
from unittest.mock import patch

import pytest

from tools.motherboard import (
    POWERSHELL_QUERIES,
    run_powershell_json,
)


class TestPowerShellAllowlist:

    def test_only_expected_queries_are_registered(self):
        assert set(POWERSHELL_QUERIES.keys()) == {
            "baseboard",
            "bios",
            "memory_array",
            "memory_modules",
        }

    @pytest.mark.parametrize(
        "invalid_query",
        [
            "unknown",
            "Get-Process",
            "",
            None,
            123,
            ["baseboard"],
            {"query": "bios"},
        ],
    )
    def test_invalid_query_is_rejected(self, invalid_query):
        with patch(
            "tools.motherboard.subprocess.run"
        ) as mock_run:

            result = run_powershell_json(invalid_query)

            assert result is None
            mock_run.assert_not_called()

    @pytest.mark.parametrize(
        "query_name",
        [
            "baseboard",
            "bios",
            "memory_array",
            "memory_modules",
        ],
    )
    def test_allowed_query_executes_fixed_command(self, query_name):
        expected_data = {"Manufacturer": "Test Manufacturer"}

        mock_result = type(
            "MockResult",
            (),
            {"stdout": json.dumps(expected_data)}
        )()

        with patch(
            "tools.motherboard.subprocess.run",
            return_value=mock_result
        ) as mock_run:

            result = run_powershell_json(query_name)

            assert result == expected_data

            mock_run.assert_called_once_with(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    POWERSHELL_QUERIES[query_name],
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
                check=True,
                shell=False,
            )

    def test_timeout_is_handled(self):
        with patch(
            "tools.motherboard.subprocess.run",
            side_effect=subprocess.TimeoutExpired(
                "powershell.exe",
                10
            )
        ) as mock_run:

            result = run_powershell_json("baseboard")

            assert result is None
            mock_run.assert_called_once()

    def test_os_error_is_handled(self):
        with patch(
            "tools.motherboard.subprocess.run",
            side_effect=OSError("Sensitive system details")
        ):

            result = run_powershell_json("bios")

            assert result is None

    def test_invalid_json_is_handled(self):
        mock_result = type(
            "MockResult",
            (),
            {"stdout": "not valid json"}
        )()

        with patch(
            "tools.motherboard.subprocess.run",
            return_value=mock_result
        ):

            result = run_powershell_json("memory_array")

            assert result is None

    def test_empty_output_returns_none(self):
        mock_result = type(
            "MockResult",
            (),
            {"stdout": "   "}
        )()

        with patch(
            "tools.motherboard.subprocess.run",
            return_value=mock_result
        ):

            result = run_powershell_json("memory_modules")

            assert result is None

    def test_command_failure_is_handled(self):
        with patch(
            "tools.motherboard.subprocess.run",
            side_effect=subprocess.CalledProcessError(
                1,
                "powershell.exe"
            )
        ):

            result = run_powershell_json("baseboard")

            assert result is None
