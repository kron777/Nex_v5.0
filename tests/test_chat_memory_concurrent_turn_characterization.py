"""Phase 0 helper-level characterization of concurrent chat-history ordering.

When a later user row is inserted before an earlier request builds its history,
_recent_dialogue() only removes the current prompt if it is still the final row.
No production code is changed.
"""
from __future__ import annotations

import time

from tests.test_chat_memory import _ChatMemBase


class TestConcurrentChatHistory(_ChatMemBase):
    def test_later_user_row_prevents_earlier_current_turn_from_being_dropped(self):
        self._build(lambda url, payload: {
            "choices": [{"message": {"content": "unused reply"}}]
        })
        self._seed("S-CONCURRENT", [("user", "request A")])
        self.writers["conversations"].write(
            "INSERT INTO messages (session_id, role, content, register, timestamp) "
            "VALUES (?, 'user', ?, 'Philosophical', ?)",
            ("S-CONCURRENT", "request B", time.time()),
        )

        from gui.server import _recent_dialogue

        history_for_a = _recent_dialogue(
            self.readers, "S-CONCURRENT", "request A"
        )
        history_for_b = _recent_dialogue(
            self.readers, "S-CONCURRENT", "request B"
        )

        # A is still the current request, but B has become the final DB row.
        # The helper therefore fails to drop A and treats later B as prior history.
        self.assertIn("Jon: request A", history_for_a)
        self.assertIn("Jon: request B", history_for_a)

        # Sequential control: when B is the final row, B is correctly removed.
        self.assertIn("Jon: request A", history_for_b)
        self.assertNotIn("Jon: request B", history_for_b)


if __name__ == "__main__":
    import unittest
    unittest.main()
