"""Characterize where a verified commitment outcome goes (issue #490 H3).

Question: once the reconciler adjudicates one of NEX's own time-bound
commitments, does the verdict reach the next chat or Fountain prompt?

Real production code throughout, on isolated temporary databases:
commitments.scan(), expectations.reconcile(), AffectState._background_tick(),
the real /api/chat route with a real MembraneState and BeliefRetriever, and a
real FountainGenerator._build_prompt(). Only the model is a deterministic
function. Flags follow the tracked launcher: NEX5_COMMITMENTS, NEX5_RECONCILER,
NEX5_COMMITMENT_VALENCE and NEX5_EXPECT_LEARN on; NEX5_EXPECT_MOOD unset.

Pinned current behaviour (not a verdict):
1. A breached commitment produces an admitted negative event_valence row and
   an affect_nudges row (the affect record).
2. AffectState's update pass does not apply that nudge while NEX5_EXPECT_MOOD
   is unset: no mood_nudge_applied row.
3. Neither the next chat model request nor the next Fountain prompt contains
   the commitment's statement or any verdict text.
4. Positive control for the learning path: a CONFIRMED owned-belief
   expectation raises its basis belief's confidence, and the real chat route
   then renders that belief first with the raised badge. So the harness can
   see a verified outcome reach the prompt when a consumer exists.

Not established: model uptake, behavioural effect, live host flags or the
intended contract. No runtime code is changed.
"""
from __future__ import annotations

import os
import time
import types

_STATEMENT = "I will think about lattice resonance by tomorrow"
_VERDICT_WORDS = ("breach", "commitment", _STATEMENT.lower())


def _env(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    for flag in ("NEX5_COMMITMENTS", "NEX5_RECONCILER",
                 "NEX5_COMMITMENT_VALENCE", "NEX5_EXPECT_LEARN"):
        monkeypatch.setenv(flag, "1")

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    return writers, readers


def _chat_request(writers, readers, prompt, *, affect_state=None):
    """One real chat turn; returns the user-role content sent to the model."""
    from voice.llm import VoiceClient
    from gui.server import AppState, create_app, _working_memory_by_session
    from theory_x.stage3_world_model.retrieval import BeliefRetriever
    from theory_x.stage4_membrane import MembraneState
    from theory_x.stage4_membrane.classifier import CLASSIFIER
    from theory_x.stage4_membrane.router import QueryRouter
    from theory_x.stage4_membrane.self_model import SelfModel

    requests = []

    def model(url, payload):
        requests.append(payload)
        return {"choices": [{"message": {"content": "A reply."}}]}

    _working_memory_by_session.clear()
    state = AppState(writers=writers, readers=readers,
                     voice=VoiceClient(request_fn=model), now_fn=lambda: int(time.time()))
    state.membrane = MembraneState(
        classifier=CLASSIFIER,
        self_model=SelfModel(readers["sense"], readers["beliefs"]),
        router=QueryRouter(), behavioural=None,
    )
    state.world_model = types.SimpleNamespace(
        retriever=BeliefRetriever(readers["beliefs"]), get_disturbance=lambda: None)
    state.affect_state = affect_state
    writers["conversations"].write(
        "INSERT OR IGNORE INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
        ("h3-session", time.time()),
    )
    client = create_app(state).test_client()
    with client.session_transaction() as session:
        session["chat_session_id"] = "h3-session"
    response = client.post("/api/chat", json={"prompt": prompt})
    assert response.status_code == 200, response.get_json()
    return requests[-1]["messages"][-1]["content"]


def _close(writers):
    for writer in writers.values():
        writer.close()


def test_breached_commitment_reaches_affect_records_but_not_prompts(tmp_path, monkeypatch):
    writers, readers = _env(tmp_path, monkeypatch)
    try:
        from theory_x.stage_world import commitments, expectations
        from theory_x.stage_affect.affect_state import AffectState
        from tests.test_retrieval import _make_generator

        # Made three days ago, so "by tomorrow" has already passed and the
        # reconciler runs at the real current time (AffectState reads nudges in
        # the window ending at its own time.time()).
        made_at = time.time() - 3 * 86400
        writers["conversations"].write(
            "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
            ("utterance-session", made_at))
        writers["conversations"].write(
            "INSERT INTO messages (session_id, role, content, register, timestamp) "
            "VALUES (?, 'nex', ?, 'Philosophical', ?)",
            ("utterance-session", _STATEMENT + ".", made_at))
        # She had the opportunity to discharge, and thought about something else.
        writers["dynamic"].write(
            "INSERT INTO fountain_events (ts, thought, readiness) VALUES (?, ?, ?)",
            (made_at + 3600, "the harbour light returns slowly over water", 0.9))

        stats = commitments.scan(conversations_writer=writers["conversations"],
                                 dynamic_reader=readers["dynamic"])
        assert stats["commitments"] == 1
        row = readers["conversations"].read_one(
            "SELECT id, kind, checkable, resolve_at FROM commitments")
        assert (row["kind"], row["checkable"]) == ("commitment", 1)
        assert row["resolve_at"] < time.time()

        result = expectations.reconcile(now=time.time(),
                                        conversations_writer=writers["conversations"],
                                        beliefs_writer=writers["beliefs"])
        assert result.get("breached") == 1
        valence = readers["conversations"].read_one(
            "SELECT admitted, valence, state FROM event_valence")
        assert valence["state"] == "breached"
        assert valence["admitted"] == 1 and valence["valence"] < 0
        nudge = readers["conversations"].read_one("SELECT valence FROM affect_nudges")
        assert nudge is not None and nudge["valence"] < 0

        # The affect reader is gated: no nudge is applied while the flag is unset.
        # (With the flag set, mood_eligible() would still block one-sided valence.)
        affect = AffectState(writers["conversations"], readers["conversations"],
                             readers["beliefs"], dynamic_reader=readers["dynamic"])
        affect._background_tick()
        assert readers["conversations"].count("mood_nudge_applied") == 0

        chat = _chat_request(writers, readers, "what about lattice resonance",
                             affect_state=affect)
        assert "Affective state:" in chat   # the affect consumer itself does run
        fountain_prompt, _ = _make_generator(writers, readers)._build_prompt({}, 10, {})
        for text in (chat.lower(), fountain_prompt.lower()):
            for word in _VERDICT_WORDS:
                assert word not in text, word
    finally:
        _close(writers)


def test_positive_control_confirmed_owned_belief_reorders_the_chat_prompt(
        tmp_path, monkeypatch):
    writers, readers = _env(tmp_path, monkeypatch)
    try:
        import random
        from theory_x.stage_world import expectations, owned_belief

        made_at = time.time()
        ids = []
        for content in ("lattice resonance held bravo", "lattice resonance held alpha"):
            ids.append(writers["beliefs"].write(
                "INSERT INTO beliefs (content, tier, confidence, created_at, source, "
                "source_kind, use_count) VALUES (?, 5, 0.70, ?, 'fountain_insight', "
                "'authored', ?)",
                (content, made_at, owned_belief.MIN_OBSERVATIONS)))
        target = ids[1]

        class _Pick(random.Random):
            def choice(self, seq):
                assert target in seq
                return target

        made = owned_belief.make_owned_belief_expectation(
            rng=_Pick(), now=made_at,
            conversations_writer=writers["conversations"],
            conversations_reader=readers["conversations"],
            beliefs_reader=readers["beliefs"])
        assert "skipped" not in made, made
        result = expectations.reconcile(now=made_at + owned_belief.HORIZON_S + 60,
                                        conversations_writer=writers["conversations"],
                                        beliefs_writer=writers["beliefs"])
        assert result.get("confirmed") == 1 and result.get("learned") == 1
        raised = readers["beliefs"].read_one(
            "SELECT confidence FROM beliefs WHERE id = ?", (target,))["confidence"]
        assert raised > 0.70

        chat = _chat_request(writers, readers, "tell me about lattice resonance")
        lines = [line for line in chat.splitlines() if line.startswith("- [Tier")]
        assert lines[0] == f"- [Tier 5 | {raised:.2f}] lattice resonance held alpha", lines
        assert "- [Tier 5 | 0.70] lattice resonance held bravo" in lines
    finally:
        _close(writers)
