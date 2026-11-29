"""Functional tests for admin chat conversation-memory + anti-repeat
(NEX5_CHAT_MEMORY). Admin-scoped; non-admin/public chat untouched.

(a) recent turns are threaded into the compose prompt (she tracks the dialogue).
(b) a reply that repeats a recent one (same opening / paragraph) is regenerated
    once and varied.

Driven through the real Flask handler with voice_engine=None (so composition
runs) and a controllable, prompt-capturing voice.
"""
from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from tests import _bootstrap  # noqa: F401


class _ChatMemBase(unittest.TestCase):
    def _build(self, request_fn):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        os.environ["NEX5_DATA_DIR"] = t
        os.environ["NEX5_ADMIN_HASH_FILE"] = str(Path(t) / "admin.argon2")
        from substrate.init_db import init_all
        init_all()
        from admin.auth import set_password
        set_password("pw")
        from substrate import Reader, Writer, db_paths
        from voice.llm import VoiceClient
        from gui.server import AppState, create_app
        paths = db_paths()
        self.writers = {n: Writer(p, name=n) for n, p in paths.items()}
        self.readers = {n: Reader(p) for n, p in paths.items()}
        self.state = AppState(writers=self.writers, readers=self.readers,
                              voice=VoiceClient(request_fn=request_fn),
                              voice_engine=None, voice_mode="use_substrate")
        self.app = create_app(self.state)

    def tearDown(self):
        try:
            self.state.close()
        finally:
            self.tmp.cleanup()
            for k in ("NEX5_DATA_DIR", "NEX5_ADMIN_HASH_FILE", "NEX5_CHAT_MEMORY"):
                os.environ.pop(k, None)

    def _seed(self, session_id, turns):
        import time
        self.writers["conversations"].write(
            "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 1)",
            (session_id, time.time()))
        for role, content in turns:
            self.writers["conversations"].write(
                "INSERT INTO messages (session_id, role, content, register, timestamp) "
                "VALUES (?, ?, ?, 'Philosophical', ?)",
                (session_id, role, content, time.time()))
            time.sleep(0.01)


class TestChatMemory(_ChatMemBase):

    def test_a_recent_turns_threaded_into_prompt(self):
        captured = []
        self._build(lambda url, payload: (captured.append(payload),
                    {"choices": [{"message": {"content": "a fresh reply"}}]})[1])
        os.environ["NEX5_CHAT_MEMORY"] = "1"
        c = self.app.test_client()
        with c.session_transaction() as sess:
            sess["admin"] = True
            sess["chat_session_id"] = "S1"
        self._seed("S1", [("user", "what did we say about the collider"),
                          ("nex", "the collider result was a resonance peak")])
        c.post("/api/chat", json={"prompt": "and what about since then"})
        blob = json.dumps(captured[-1])
        self.assertIn("The conversation so far", blob)
        self.assertIn("resonance peak", blob)   # her prior turn is threaded in

    def test_a_nonadmin_gets_no_memory_block(self):
        captured = []
        self._build(lambda url, payload: (captured.append(payload),
                    {"choices": [{"message": {"content": "a fresh reply"}}]})[1])
        os.environ["NEX5_CHAT_MEMORY"] = "1"
        c = self.app.test_client()          # no admin in session
        with c.session_transaction() as sess:
            sess["chat_session_id"] = "S2"
        self._seed("S2", [("user", "prior q"), ("nex", "prior answer body here")])
        c.post("/api/chat", json={"prompt": "next"})
        blob = json.dumps(captured[-1]) if captured else ""
        self.assertNotIn("The conversation so far", blob)   # admin-scoped

    def test_b_repeated_reply_regenerated(self):
        _REPEAT = "Tonight's stars intrigue more than usual, a quiet pull inward."
        _VARIED = "Bitcoin broke resistance at 77k today, that is worth noting."
        calls = {"n": 0}
        def rf(url, payload):
            calls["n"] += 1
            # 1st compose -> a repeat of her prior reply; 2nd (retry) -> varied
            return {"choices": [{"message": {"content": _REPEAT if calls["n"] == 1 else _VARIED}}]}
        self._build(rf)
        os.environ["NEX5_CHAT_MEMORY"] = "1"
        c = self.app.test_client()
        with c.session_transaction() as sess:
            sess["admin"] = True
            sess["chat_session_id"] = "S3"
        # her recent reply she must not repeat:
        self._seed("S3", [("user", "earlier"),
                          ("nex", "Tonight's stars intrigue more than usual, a distant hum.")])
        r = c.post("/api/chat", json={"prompt": "a new and different question"})
        reply = r.get_json().get("text") or r.get_json().get("reply") or ""
        self.assertEqual(calls["n"], 2, "should have regenerated once on repeat")
        self.assertIn("Bitcoin broke resistance", reply)   # varied reply used
        self.assertNotIn("Tonight's stars intrigue", reply)

    def test_b_no_regen_when_reply_is_fresh(self):
        calls = {"n": 0}
        def rf(url, payload):
            calls["n"] += 1
            return {"choices": [{"message": {"content": "A genuinely novel thought about tides."}}]}
        self._build(rf)
        os.environ["NEX5_CHAT_MEMORY"] = "1"
        c = self.app.test_client()
        with c.session_transaction() as sess:
            sess["admin"] = True
            sess["chat_session_id"] = "S4"
        self._seed("S4", [("nex", "Something completely unrelated about mountains.")])
        c.post("/api/chat", json={"prompt": "hello"})
        self.assertEqual(calls["n"], 1, "no regeneration when the reply is already fresh")


class TestWorkingMemoryMembraneBoundary(_ChatMemBase):
    def test_inside_route_can_receive_unfiltered_focal_memory(self):
        """Characterize the secondary no-side-filter retrieval and prompt path."""
        import time
        import pytest
        from unittest.mock import patch
        import gui.server as gui_server
        from theory_x.focal_set import FocalSet
        from theory_x.working_memory import WorkingMemory

        captured = []
        self._build(lambda url, payload: (
            captured.append(payload),
            {"choices": [{"message": {"content": "fresh reply"}}]},
        )[1])

        inside = [
            {"id": 1101, "content": "inside-only belief alpha", "tier": 5,
             "source": "precipitated_from_dynamic"},
            {"id": 1102, "content": "inside-only belief beta", "tier": 5,
             "source": "precipitated_from_sense"},
        ]
        outside = [
            {"id": 2201, "content": "outside-only focal memory alpha", "tier": 5,
             "source": "web_scrape"},
            {"id": 2202, "content": "outside-only focal memory beta", "tier": 5,
             "source": "web_scrape"},
        ]

        class Retriever:
            def __init__(self):
                self.calls = []

            def retrieve(self, query, branch_hints=None, limit=10,
                         side_filter=None):
                self.calls.append((side_filter, limit))
                if side_filter == "INSIDE":
                    return list(inside)
                return list(inside + outside)

        class Harmonizer:
            def tick(self):
                return {"active_paradox": 0}

            def format_for_prompt(self):
                return ""

        class WorldModel:
            def __init__(self):
                self.retriever = Retriever()
                self.harmonizer = Harmonizer()

            def get_disturbance(self):
                return None

        class InsideMembrane:
            behavioural = None

            def route(self, query, belief_retriever, dynamic_state=None,
                      trace=None):
                rows = belief_retriever.retrieve(
                    query=query, branch_hints=["systems"], limit=5,
                    side_filter="INSIDE",
                )
                belief_text = "\n".join(
                    f"- [Tier {row['tier']}] {row['content']}" for row in rows
                )
                return {
                    "side": "INSIDE",
                    "belief_text": belief_text,
                    "register_hint": "philosophical",
                    "self_model_snap": None,
                }

        world_model = WorldModel()
        self.state.world_model = world_model
        self.state.membrane = InsideMembrane()

        session_id = "WM-MEMBRANE-SESSION"
        self.writers["conversations"].write(
            "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
            (session_id, time.time()),
        )
        c = self.app.test_client()
        with c.session_transaction() as sess:
            sess["chat_session_id"] = session_id

        # The outside-source rows are deliberately ranked above the inside
        # rows if the secondary FocalSet retrieval remains unfiltered.
        working_memory = WorkingMemory()
        focal = FocalSet(
            K=2,
            min_hold_ticks=0,
            salience_fn=lambda bid, row, tick: (
                10.0 if row.get("source") == "web_scrape" else 1.0
            ),
        )
        with patch.object(gui_server, "_focal_set", focal):
            with patch.object(gui_server, "_working_memory_by_session", {
                session_id: working_memory
            }):
                with patch.dict(os.environ, {"NEX5_TRACE_OVERLAY": "0"}):
                    response = c.post(
                        "/api/chat",
                        json={
                            "prompt": "how are you feeling?",
                            # Explicit register takes precedence over the INSIDE route hint.
                            "register": "Conversational",
                        },
                    )

        self.assertEqual(response.status_code, 200, response.get_json())
        self.assertEqual(world_model.retriever.calls[0], ("INSIDE", 5))
        self.assertEqual(world_model.retriever.calls[1][1], 10)
        self.assertTrue(captured, "the route should reach the prompt-capturing voice")

        prompt_blob = json.dumps(captured[-1])
        self.assertIn("inside-only belief alpha", prompt_blob)
        active_contents = [item["content"] for item in working_memory.get_active()]
        outside_is_active = any(
            "outside-only focal memory" in item for item in active_contents
        )
        outside_is_in_prompt = "outside-only focal memory" in prompt_blob

        if outside_is_in_prompt:
            if outside_is_active:
                pytest.xfail(
                    "the secondary attention path selected outside-source beliefs "
                    "and appended them to the INSIDE route's current model prompt"
                )
            self.fail(
                "outside-source text reached the prompt without appearing in the "
                "session WorkingMemory snapshot; an alternate source path is active"
            )
        self.assertFalse(outside_is_in_prompt)


class TestWorkingMemoryBeforeGapRefusal(_ChatMemBase):
    def test_attended_context_from_gap_refused_turn_can_reach_next_prompt(self):
        """A thin turn can populate WM before gap refusal; later turn can consume it."""
        import time
        from unittest.mock import patch
        import gui.server as gui_server
        from gui.server import CHAT_GAP_REFUSAL
        from theory_x.focal_set import FocalSet
        from theory_x.working_memory import WorkingMemory

        captured = []
        self._build(lambda url, payload: (
            captured.append(payload),
            {"choices": [{"message": {"content": "fresh follow-up reply"}}]},
        )[1])

        primary_one = {
            "id": 3311, "content": "inside primary belief one", "tier": 5,
            "source": "precipitated_from_dynamic",
        }
        primary_two = {
            "id": 3312, "content": "inside primary belief two", "tier": 5,
            "source": "precipitated_from_sense",
        }
        attended = {
            "id": 3399, "content": "outside attended from refused turn", "tier": 5,
            "source": "web_scrape",
        }

        class Retriever:
            def __init__(self):
                self.calls = []

            def retrieve(self, query, branch_hints=None, limit=10,
                         side_filter=None):
                if side_filter == "INSIDE":
                    if query == "thin non-social turn":
                        rows = [primary_one]
                    else:
                        rows = [primary_one, primary_two]
                elif query == "thin non-social turn":
                    rows = [attended]
                else:
                    rows = []
                self.calls.append((query, side_filter, limit, len(rows)))
                return rows

        class Harmonizer:
            def tick(self):
                return {"active_paradox": 0}

            def format_for_prompt(self):
                return ""

        class WorldModel:
            def __init__(self):
                self.retriever = Retriever()
                self.harmonizer = Harmonizer()

            def get_disturbance(self):
                return None

        class InsideMembrane:
            behavioural = None

            def route(self, query, belief_retriever, dynamic_state=None,
                      trace=None):
                rows = belief_retriever.retrieve(
                    query=query, branch_hints=["systems"], limit=5,
                    side_filter="INSIDE",
                )
                return {
                    "side": "INSIDE",
                    "belief_text": "\n".join(
                        f"- [Tier {row['tier']}] {row['content']}" for row in rows
                    ),
                    "register_hint": "philosophical",
                    "self_model_snap": None,
                }

        world_model = WorldModel()
        self.state.world_model = world_model
        self.state.membrane = InsideMembrane()

        session_id = "WM-GAP-CARRYOVER-SESSION"
        self.writers["conversations"].write(
            "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
            (session_id, time.time()),
        )
        c = self.app.test_client()
        with c.session_transaction() as sess:
            sess["chat_session_id"] = session_id

        working_memory = WorkingMemory()
        focal = FocalSet(
            K=1,
            min_hold_ticks=0,
            salience_fn=lambda bid, row, tick: (
                10.0 if row.get("source") == "web_scrape" else 1.0
            ),
        )
        with patch.object(gui_server, "_focal_set", focal):
            with patch.object(gui_server, "_working_memory_by_session", {
                session_id: working_memory
            }):
                with patch.dict(os.environ, {"NEX5_TRACE_OVERLAY": "0"}):
                    first = c.post(
                        "/api/chat",
                        json={
                            "prompt": "thin non-social turn",
                            "register": "Conversational",
                        },
                    )
                    self.assertEqual(first.status_code, 200, first.get_json())
                    self.assertEqual(first.get_json().get("text"), CHAT_GAP_REFUSAL)
                    self.assertEqual(captured, [])
                    self.assertIn(
                        "outside attended from refused turn",
                        [item["content"] for item in working_memory.get_active()],
                    )

                    second = c.post(
                        "/api/chat",
                        json={
                            "prompt": "qualifying follow-up",
                            "register": "Conversational",
                        },
                    )

        self.assertEqual(second.status_code, 200, second.get_json())
        self.assertTrue(captured, "the qualifying follow-up should reach the voice")
        self.assertIn(
            "outside attended from refused turn",
            json.dumps(captured[-1]),
        )
        self.assertTrue(
            any(
                call[0] == "thin non-social turn" and call[1] is None
                for call in world_model.retriever.calls
            ),
            "the first turn must have taken the secondary unfiltered retrieval path",
        )
        self.assertFalse(
            any(
                call[0] == "qualifying follow-up" and call[1] is None
                and call[3] > 0
                for call in world_model.retriever.calls
            ),
            "the second turn must consume retained context without new focal candidates",
        )


class TestFocalSetRequestInterleaving(_ChatMemBase):
    def test_concurrent_requests_can_read_the_other_requests_focal_ids(self):
        """Characterize the non-atomic next_tick/update/get_focal_ids route seam."""
        import threading
        import time
        import pytest
        from unittest.mock import patch
        import gui.server as gui_server
        from theory_x.focal_set import FocalSet
        from theory_x.working_memory import WorkingMemory

        self._build(lambda url, payload: {
            "choices": [{"message": {"content": "fresh reply"}}]
        })

        inside = [
            {"id": 9001, "content": "inside primary alpha", "tier": 5,
             "source": "precipitated_from_dynamic"},
            {"id": 9002, "content": "inside primary beta", "tier": 5,
             "source": "precipitated_from_sense"},
        ]
        candidate_a = {
            "id": "A", "content": "request A focal candidate", "tier": 5,
            "source": "precipitated_from_dynamic",
        }
        candidate_b = {
            "id": "B", "content": "request B focal candidate", "tier": 5,
            "source": "precipitated_from_dynamic",
        }

        class Retriever:
            def retrieve(self, query, branch_hints=None, limit=10,
                         side_filter=None):
                if side_filter == "INSIDE":
                    return list(inside)
                return [candidate_a if query == "request A" else candidate_b]

        class Harmonizer:
            def tick(self):
                return {"active_paradox": 0}

            def format_for_prompt(self):
                return ""

        class WorldModel:
            def __init__(self):
                self.retriever = Retriever()
                self.harmonizer = Harmonizer()

            def get_disturbance(self):
                return None

        class InsideMembrane:
            behavioural = None

            def route(self, query, belief_retriever, dynamic_state=None,
                      trace=None):
                rows = belief_retriever.retrieve(
                    query=query, branch_hints=["systems"], limit=5,
                    side_filter="INSIDE",
                )
                return {
                    "side": "INSIDE",
                    "belief_text": "\n".join(
                        f"- [Tier {row['tier']}] {row['content']}" for row in rows
                    ),
                    "register_hint": "philosophical",
                    "self_model_snap": None,
                }

        self.state.world_model = WorldModel()
        self.state.membrane = InsideMembrane()

        session_a = "FOCAL-INTERLEAVE-A"
        session_b = "FOCAL-INTERLEAVE-B"
        for session_id in (session_a, session_b):
            self.writers["conversations"].write(
                "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
                (session_id, time.time()),
            )

        client_a = self.app.test_client()
        client_b = self.app.test_client()
        with client_a.session_transaction() as sess:
            sess["chat_session_id"] = session_a
        with client_b.session_transaction() as sess:
            sess["chat_session_id"] = session_b

        a_updated = threading.Event()
        b_updated = threading.Event()

        class InterleavingFocalSet(FocalSet):
            def update(self, candidates, current_tick):
                event = super().update(candidates, current_tick)
                if "A" in candidates:
                    a_updated.set()
                    # If a future route-level transaction lock is introduced,
                    # let A continue after the bounded wait; B then runs after A.
                    b_updated.wait(timeout=5.0)
                elif "B" in candidates:
                    a_updated.wait(timeout=5.0)
                    b_updated.set()
                return event

        focal = InterleavingFocalSet(
            K=1,
            min_hold_ticks=0,
            salience_fn=lambda belief_id, data, tick: 1.0,
        )
        wm_a = WorkingMemory()
        wm_b = WorkingMemory()
        responses = {}
        errors = []

        def post(client, session_id, prompt):
            try:
                responses[session_id] = client.post(
                    "/api/chat",
                    json={"prompt": prompt, "register": "Conversational"},
                )
            except Exception as exc:
                errors.append((session_id, repr(exc)))

        with patch.object(gui_server, "_focal_set", focal):
            with patch.object(gui_server, "_working_memory_by_session", {
                session_a: wm_a,
                session_b: wm_b,
            }):
                with patch.dict(os.environ, {"NEX5_TRACE_OVERLAY": "0"}):
                    thread_a = threading.Thread(
                        target=post, args=(client_a, session_a, "request A")
                    )
                    thread_b = threading.Thread(
                        target=post, args=(client_b, session_b, "request B")
                    )
                    thread_a.start()
                    self.assertTrue(
                        a_updated.wait(timeout=10.0),
                        "request A did not reach the FocalSet update seam",
                    )
                    thread_b.start()
                    thread_a.join(timeout=15.0)
                    thread_b.join(timeout=15.0)

        self.assertFalse(thread_a.is_alive(), "request A did not finish")
        self.assertFalse(thread_b.is_alive(), "request B did not finish")
        self.assertEqual(errors, [])
        self.assertEqual(responses[session_a].status_code, 200)
        self.assertEqual(responses[session_b].status_code, 200)

        active_a = [item["content"] for item in wm_a.get_active()]
        active_b = [item["content"] for item in wm_b.get_active()]
        self.assertIn(
            "request B focal candidate",
            active_b,
            "positive control: request B must consume its own selected candidate",
        )
        if "request A focal candidate" not in active_a:
            pytest.xfail(
                "request A updated the shared FocalSet, request B replaced its "
                "focal IDs, then request A read request B's selection"
            )
        self.assertIn("request A focal candidate", active_a)


if __name__ == "__main__":
    unittest.main()
