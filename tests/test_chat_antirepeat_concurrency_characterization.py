"""Characterize a later reply changing an earlier in-flight chat's retry.

Two real Flask clients share the production route and isolated test substrate.
Events hold A inside its model call until B has persisted a reply. This records
current behavior, not an approved concurrent-turn contract or live occurrence.
"""
from __future__ import annotations

import os
import threading
from unittest.mock import patch

from flask import request

from tests.test_chat_memory import _ChatMemBase


class TestConcurrentAntiRepeat(_ChatMemBase):
    _SHARED = "The river bends quietly beyond the old stone bridge."
    _VARIED = "Orchids thrive under filtered light and regular gentle watering."
    _RETRY_CUE = "Do NOT reuse your previous opening or phrasing"

    def _run_with_later_reply(self, *, same_session):
        import gui.server as server_module

        a_in_model = threading.Event()
        release_a = threading.Event()
        calls = []
        decisions = []
        errors = []
        responses = {}
        original_repeat = server_module._is_repeat_reply

        def model_reply(_url, payload):
            # Read the current HTTP request instead of matching a prompt string
            # that can also occur in the other request's conversation history.
            current = request.get_json()["prompt"]
            voice_prompt = next(
                message["content"] for message in payload["messages"]
                if message["role"] == "user"
            )
            calls.append((current, voice_prompt))
            if current == "request A":
                if self._RETRY_CUE in voice_prompt:
                    return {"choices": [{"message": {"content": self._VARIED}}]}
                a_in_model.set()
                if not release_a.wait(timeout=10):
                    errors.append("request A was not released after B completed")
                    raise AssertionError(errors[-1])
            return {"choices": [{"message": {"content": self._SHARED}}]}

        def record_repeat(text, prior):
            decisions.append((request.get_json()["prompt"], text, tuple(prior)))
            return original_repeat(text, prior)

        self._build(model_reply)
        session_a = "S-ANTIREPEAT-A"
        session_b = session_a if same_session else "S-ANTIREPEAT-B"
        self._seed(session_a, [])
        if not same_session:
            self._seed(session_b, [])
        client_a, client_b = self.app.test_client(), self.app.test_client()
        for client, session_id in ((client_a, session_a), (client_b, session_b)):
            with client.session_transaction() as session:
                session["admin"] = True
                session["chat_session_id"] = session_id

        def post_a():
            try:
                responses["A"] = client_a.post("/api/chat", json={"prompt": "request A"})
            except BaseException as exc:
                errors.append(exc)

        thread_a = threading.Thread(target=post_a, daemon=True)
        with patch.dict(os.environ, {
            "NEX5_CHAT_MEMORY": "1", "NEX5_PROVENANCE": "0",
            "NEX5_TRACE_OVERLAY": "0",
        }), patch.object(server_module, "_is_repeat_reply", side_effect=record_repeat):
            thread_a.start()
            try:
                self.assertTrue(a_in_model.wait(timeout=10), "A never entered its model call")
                responses["B"] = client_b.post("/api/chat", json={"prompt": "request B"})
                self.assertEqual(responses["B"].status_code, 200)
                self.assertEqual(responses["B"].get_json()["text"], self._SHARED)
                rows_before_a_returns = self.readers["conversations"].read(
                    "SELECT id, session_id, role, content FROM messages ORDER BY id"
                )
                self.assertEqual(
                    [(row["session_id"], row["role"], row["content"])
                     for row in rows_before_a_returns],
                    [(session_a, "user", "request A"),
                     (session_b, "user", "request B"),
                     (session_b, "nex", self._SHARED)],
                )
            finally:
                release_a.set()
                thread_a.join(timeout=20)

        self.assertFalse(thread_a.is_alive(), "A did not finish")
        self.assertEqual(errors, [])
        self.assertEqual(responses["A"].status_code, 200)
        # A's original prompt was assembled before B existed: any effect of B
        # below entered at the post-model anti-repeat read, not prompt assembly.
        first_a_prompt = next(prompt for current, prompt in calls if current == "request A")
        self.assertNotIn("request B", first_a_prompt)
        self.assertNotIn(self._SHARED, first_a_prompt)
        initial_a_decisions = [
            prior for current, text, prior in decisions
            if current == "request A" and text == self._SHARED
        ]
        self.assertEqual(len(initial_a_decisions), 1)
        return responses["A"].get_json()["text"], calls, initial_a_decisions[0]

    def test_later_same_session_reply_changes_earlier_response(self):
        reply, calls, prior = self._run_with_later_reply(same_session=True)

        self.assertEqual(prior, (self._SHARED,))
        self.assertEqual([current for current, _ in calls], ["request A", "request B", "request A"])
        self.assertIn(self._RETRY_CUE, calls[-1][1])
        self.assertEqual(reply, self._VARIED)

    def test_later_other_session_reply_does_not_change_earlier_response(self):
        reply, calls, prior = self._run_with_later_reply(same_session=False)

        self.assertEqual(prior, ())
        self.assertEqual([current for current, _ in calls], ["request A", "request B"])
        self.assertEqual(reply, self._SHARED)
