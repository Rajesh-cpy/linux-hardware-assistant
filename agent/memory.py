
import copy
import time


class HardwareCache:
    """Temporarily cache hardware information."""

    def __init__(self, ttl_seconds=30):
        self.ttl_seconds = ttl_seconds
        self._data = None
        self._cached_at = None

    def set(self, data):
        """Store a copy of hardware data."""
        self._data = copy.deepcopy(data)
        self._cached_at = time.monotonic()

    def get(self):
        """Return cached data if it has not expired."""

        if self._data is None or self._cached_at is None:
            return None

        elapsed = time.monotonic() - self._cached_at

        if elapsed > self.ttl_seconds:
            self.clear()
            return None

        return copy.deepcopy(self._data)

    def clear(self):
        """Remove cached hardware information."""
        self._data = None
        self._cached_at = None

    def is_valid(self):
        """Check whether cached data is still available."""
        return self.get() is not None


class ConversationMemory:
    """Store recent user questions and assistant answers."""

    def __init__(self, max_turns=6):
        self.max_turns = max_turns
        self._history = []

    def add_turn(self, question, answer):
        """Store one completed conversation exchange."""

        if not isinstance(question, str) or not question.strip():
            return

        if not isinstance(answer, str) or not answer.strip():
            return

        self._history.append({
            "user": question.strip(),
            "assistant": answer.strip()
        })

        # Keep only the latest conversations.
        self._history = self._history[-self.max_turns:]

    def get_history(self):
        """Return conversation history in LLM message format."""

        messages = []

        for turn in self._history:
            messages.append({
                "role": "user",
                "content": turn["user"]
            })

            messages.append({
                "role": "assistant",
                "content": turn["assistant"]
            })

        return copy.deepcopy(messages)

    def clear(self):
        """Clear conversation history."""
        self._history.clear()

    def get_turn_count(self):
        """Return the number of stored exchanges."""
        return len(self._history)
