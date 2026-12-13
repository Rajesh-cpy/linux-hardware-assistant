
import unittest
from unittest.mock import patch, Mock

from agent.llm import select_tools_with_llm
from agent.response import generate_hardware_response
from agent.memory import HardwareCache, ConversationMemory
from core.executor import run_system_command


class TestLLMFailures(unittest.TestCase):

    @patch("agent.llm.requests.post")
    def test_ollama_connection_failure(self, mock_post):
        import requests

        mock_post.side_effect = requests.ConnectionError(
            "Ollama unavailable"
        )

        result = select_tools_with_llm(
            "Show my CPU information"
        )

        self.assertEqual(result["status"], "error")

    @patch("agent.llm.requests.post")
    def test_invalid_llm_json(self, mock_post):
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "message": {
                "content": "invalid json"
            }
        }

        mock_post.return_value = mock_response

        result = select_tools_with_llm(
            "Show my CPU information"
        )

        self.assertEqual(result["status"], "error")


class TestResponseFailures(unittest.TestCase):

    @patch("agent.response.requests.post")
    def test_response_connection_failure(self, mock_post):
        import requests

        mock_post.side_effect = requests.ConnectionError(
            "Ollama unavailable"
        )

        result = generate_hardware_response(
            "Show my CPU",
            {"tools": {}}
        )

        self.assertEqual(result["status"], "error")

    @patch("agent.response.requests.post")
    def test_empty_ai_answer(self, mock_post):
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "message": {
                "content": '{"answer": ""}'
            }
        }

        mock_post.return_value = mock_response

        result = generate_hardware_response(
            "Show my CPU",
            {"tools": {}}
        )

        self.assertEqual(result["status"], "error")


class TestMemoryReliability(unittest.TestCase):

    def test_cache_expiration(self):
        cache = HardwareCache(ttl_seconds=0)

        cache.set({"cpu": "AMD"})

        self.assertIsNone(cache.get())

    def test_cache_returns_copy(self):
        cache = HardwareCache()
        original = {"cpu": "AMD"}

        cache.set(original)

        returned = cache.get()
        returned["cpu"] = "Modified"

        self.assertEqual(cache.get()["cpu"], "AMD")

    def test_conversation_history_limit(self):
        memory = ConversationMemory(max_turns=2)

        memory.add_turn("Question 1", "Answer 1")
        memory.add_turn("Question 2", "Answer 2")
        memory.add_turn("Question 3", "Answer 3")

        self.assertEqual(memory.get_turn_count(), 2)

    def test_empty_question_is_ignored(self):
        memory = ConversationMemory()

        memory.add_turn("", "Answer")

        self.assertEqual(memory.get_turn_count(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
