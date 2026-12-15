
import json
import unittest
from unittest.mock import patch, Mock

from tools.registry import execute_registered_tool, TOOL_REGISTRY
from core.executor import run_system_command
from agent.llm import select_tools_with_llm


class TestToolRegistrySecurity(unittest.TestCase):

    def test_unknown_tool_is_rejected(self):
        result = execute_registered_tool("delete_everything")

        self.assertEqual(result["status"], "error")
        self.assertIn("not allowed", result["message"])

    def test_python_injection_is_rejected(self):
        malicious_tool = "__import__('os').system('whoami')"

        result = execute_registered_tool(malicious_tool)

        self.assertEqual(result["status"], "error")

    def test_only_expected_tools_are_registered(self):
        expected = {
            "get_cpu_info",
            "get_memory_info",
            "get_storage_info",
            "get_gpu_info",
            "get_motherboard_info"
        }

        self.assertEqual(set(TOOL_REGISTRY.keys()), expected)


class TestCommandExecutorSecurity(unittest.TestCase):

    def test_unknown_command_is_rejected(self):
        result = run_system_command("whoami")

        self.assertEqual(result["status"], "error")

    def test_shell_injection_is_rejected(self):
        result = run_system_command("cpu; rm -rf /")

        self.assertEqual(result["status"], "error")

    def test_non_string_command_is_rejected(self):
        result = run_system_command(["cpu"])

        self.assertEqual(result["status"], "error")

    def test_excessive_timeout_is_rejected(self):
        result = run_system_command("cpu", timeout=100)

        self.assertEqual(result["status"], "error")
        self.assertIn("Timeout", result["message"])

    def test_boolean_timeout_is_rejected(self):
        result = run_system_command("cpu", timeout=True)

        self.assertEqual(result["status"], "error")

    def test_string_timeout_is_rejected(self):
        result = run_system_command("cpu", timeout="5")

        self.assertEqual(result["status"], "error")

    @patch("core.executor.subprocess.run")
    def test_allowed_command_uses_shell_false(self, mock_run):

        mock_run.return_value = Mock(
            stdout="CPU information",
            stderr=""
        )

        result = run_system_command("cpu")

        self.assertEqual(result["status"], "success")

        kwargs = mock_run.call_args.kwargs

        self.assertFalse(kwargs["shell"])
        self.assertEqual(
            mock_run.call_args.args[0],
            ["/usr/bin/lscpu"]
        )

    @patch("core.executor.subprocess.run")
    def test_command_timeout_is_handled(self, mock_run):
        import subprocess

        mock_run.side_effect = subprocess.TimeoutExpired(
            cmd=["/usr/bin/lscpu"],
            timeout=5
        )

        result = run_system_command("cpu")

        self.assertEqual(result["status"], "error")
        self.assertIn("timed out", result["message"])

    @patch("core.executor.subprocess.run")
    def test_os_error_does_not_expose_system_details(self, mock_run):
        mock_run.side_effect = OSError(
            "Sensitive internal system path"
        )

        result = run_system_command("cpu")

        self.assertEqual(result["status"], "error")
        self.assertNotIn(
            "Sensitive internal system path",
            result["message"]
        )


class TestLLMSecurity(unittest.TestCase):

    @patch("agent.llm.requests.post")
    def test_unauthorized_tool_is_rejected(self, mock_post):

        mock_response = Mock()

        mock_response.json.return_value = {
            "message": {
                "content": json.dumps({
                    "tools": ["delete_everything"]
                })
            }
        }

        mock_post.return_value = mock_response

        result = select_tools_with_llm(
            "Show my CPU information"
        )

        self.assertEqual(result["status"], "error")


if __name__ == "__main__":
    unittest.main(verbosity=2)
