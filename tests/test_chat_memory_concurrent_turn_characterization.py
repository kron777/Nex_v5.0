"""Phase 0 helper-level characterization of concurrent chat-history ordering.

When a later user row is inserted before an earlier request builds its history,
_recent_dialogue() only removes the current prompt if it is still the final row.
No production code is changed.
"""
from __future__ import annotations

import os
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


    def test_interleaved_http_turns_include_later_request_in_earlier_prompt(self):
        import threading
        from unittest.mock import patch

        import gui.server as server_module

        captured = []
        capture_lock = threading.Lock()

        def model_reply(_url, payload):
            with capture_lock:
                captured.append(payload)
            return {"choices": [{"message": {"content": "fresh controlled reply"}}]}

        self._build(model_reply)
        os.environ["NEX5_CHAT_MEMORY"] = "1"
        self._seed("S-HTTP-CONCURRENT", [])

        client_a = self.app.test_client()
        client_b = self.app.test_client()
        for client in (client_a, client_b):
            with client.session_transaction() as session:
                session["admin"] = True
                session["chat_session_id"] = "S-HTTP-CONCURRENT"

        a_waiting_for_history = threading.Event()
        b_history_has_been_read = threading.Event()
        original_history = server_module._recent_dialogue

        def order_history_reads(readers, session_id, current_prompt="", limit=3):
            if current_prompt == "request A":
                a_waiting_for_history.set()
                if not b_history_has_been_read.wait(timeout=10):
                    raise AssertionError("request B did not finish its history read")
                return original_history(readers, session_id, current_prompt, limit)

            result = original_history(readers, session_id, current_prompt, limit)
            if current_prompt == "request B":
                # B has read history while its own user row is the tail, so B
                # correctly drops its current prompt before A resumes.
                b_history_has_been_read.set()
            return result

        responses = {}
        errors = []

        def post_turn(key, client, prompt):
            try:
                responses[key] = client.post("/api/chat", json={"prompt": prompt})
            except BaseException as exc:
                errors.append(exc)

        thread_a = threading.Thread(
            target=post_turn, args=("A", client_a, "request A"), daemon=True,
        )
        thread_b = threading.Thread(
            target=post_turn, args=("B", client_b, "request B"), daemon=True,
        )

        with patch.object(server_module, "_recent_dialogue", side_effect=order_history_reads):
            thread_a.start()
            self.assertTrue(
                a_waiting_for_history.wait(timeout=10),
                "request A did not reach conversation-history assembly",
            )
            thread_b.start()
            thread_a.join(timeout=20)
            thread_b.join(timeout=20)

        self.assertFalse(thread_a.is_alive(), "request A did not finish")
        self.assertFalse(thread_b.is_alive(), "request B did not finish")
        self.assertEqual(errors, [])
        self.assertEqual(responses["A"].status_code, 200, responses["A"].get_data(as_text=True))
        self.assertEqual(responses["B"].status_code, 200, responses["B"].get_data(as_text=True))

        def user_prompt_for(prompt):
            # Match the current utterance, not an earlier utterance repeated in
            # a later request's conversation-history block.
            current_marker = f'Someone has just said to you: "{prompt}"'
            matches = [
                message["content"]
                for payload in captured
                for message in payload.get("messages", [])
                if message.get("role") == "user"
                and (
                    current_marker in message.get("content", "")
                    or message.get("content", "").rstrip().endswith(prompt)
                )
            ]
            self.assertEqual(len(matches), 1, (prompt, len(matches)))
            return matches[0]

        a_prompt = user_prompt_for("request A")
        b_prompt = user_prompt_for("request B")

        # A is still the current request but is no longer the final database row.
        # The current helper therefore places A and later request B into A's history.
        self.assertIn("Jon: request A", a_prompt)
        self.assertIn("Jon: request B", a_prompt)

        # B assembled its own history before A resumed and correctly excluded B.
        self.assertIn("Jon: request A", b_prompt)
        self.assertNotIn("Jon: request B", b_prompt)


    def test_message_id_cutoff_snapshots_history_at_persisted_insert_order(self):
        self._build(lambda url, payload: {
            "choices": [{"message": {"content": "unused reply"}}]
        })
        session_id = "S-ID-CUTOFF"
        self._seed(session_id, [
            ("user", "prior request"),
            ("nex", "prior answer"),
        ])

        writer = self.writers["conversations"]
        current_a_id = writer.write(
            "INSERT INTO messages (session_id, role, content, register, timestamp) "
            "VALUES (?, 'user', ?, 'Philosophical', ?)",
            (session_id, "request A", time.time()),
        )
        # An unrelated session may receive rows between turns; the session
        # predicate must prevent those rows from leaking into either history.
        self._seed("S-ID-CUTOFF-OTHER", [("user", "foreign session turn")])
        current_b_id = writer.write(
            "INSERT INTO messages (session_id, role, content, register, timestamp) "
            "VALUES (?, 'user', ?, 'Philosophical', ?)",
            (session_id, "request B", time.time()),
        )
        self.assertLess(current_a_id, current_b_id)

        def history_before(message_id):
            rows = self.readers["conversations"].read(
                "SELECT role, content FROM messages "
                "WHERE session_id=? AND role IN ('user','nex') AND id < ? "
                "ORDER BY id DESC LIMIT ?",
                (session_id, message_id, 7),
            )
            return list(reversed([dict(row) for row in rows]))

        history_a = history_before(current_a_id)
        history_b = history_before(current_b_id)

        self.assertEqual(
            [(row["role"], row["content"]) for row in history_a],
            [("user", "prior request"), ("nex", "prior answer")],
        )
        self.assertEqual(
            [(row["role"], row["content"]) for row in history_b],
            [
                ("user", "prior request"),
                ("nex", "prior answer"),
                ("user", "request A"),
            ],
        )
        self.assertNotIn("request B", [row["content"] for row in history_b])
        self.assertNotIn(
            "foreign session turn", [row["content"] for row in history_a + history_b]
        )



if __name__ == "__main__":
    import unittest
    unittest.main()
