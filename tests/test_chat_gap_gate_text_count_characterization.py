"""Characterize whether non-belief prompt text can satisfy the chat gap gate.

The production chat route appends ProblemMemory text to belief_text before
counting occurrences of the literal "- [Tier" marker. This test uses the real
ProblemMemory formatter, real Membrane/QueryRouter/BeliefRetriever, real Flask
/api/chat route, and a deterministic VoiceClient capture.

Three conditions use isolated temporary databases. The standard initializer also seeds baseline beliefs, so the query uses unique tokens and the test directly asserts the real retriever returns exactly the one fixture belief:
1. One real matching belief, no matching problem -> gap refusal.
2. One real matching belief plus a benign ProblemMemory observation -> gap refusal.
3. One real matching belief plus an observation whose text begins "[Tier ..."
   -> its formatted "- [Tier ..." line increases the count and the route calls
   the model, although there remains exactly one belief row.

This records the current source behaviour; it does not decide whether the
threshold should count beliefs alone or all evidence blocks. No runtime code
is changed.
"""
from __future__ import annotations

import datetime
import os
import time
import types

_QUERY = "What is quuxion zorbital fluminal?"
_BELIEF = "Quuxion zorbital fluminal is one stored substrate belief."
_BENIGN_OBSERVATION = (
    "Quuxion zorbital fluminal research remains open while the experiment is reviewed. "
    "The observation records that quuxion measurements are still being checked. "
    "No conclusion is being asserted, and the next experiment is not yet scheduled. "
    "This ordinary note is deliberately long enough to pass the FocusLoop producer guard. "
    "It contains the unique topic words but no belief-format marker. "
) * 3
_MARKER_OBSERVATION = (
    "[Tier 6 | 0.99] Quuxion zorbital fluminal is still being reviewed as an "
    "observation, not a belief row. The marker is quoted text from a prior prompt "
    "and does not represent a separately stored belief. "
) * 3
_GAP_REFUSAL = "That doesn't reach my graph right now."


def _run_chat(tmp_path, monkeypatch, *, observation: str | None):
    import nex_config

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setenv("NEX5_INTAKE_RESONANCE_OFF", "1")
    monkeypatch.setattr(
        nex_config, "local_now",
        lambda: datetime.datetime(2026, 11, 29, 12, 0, 0),
    )

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from gui.server import AppState, create_app, _working_memory_by_session
    from voice.llm import VoiceClient
    from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter
    from theory_x.stage3_world_model.retrieval import BeliefRetriever
    from theory_x.stage4_membrane import MembraneState
    from theory_x.stage4_membrane.classifier import CLASSIFIER
    from theory_x.stage4_membrane.router import QueryRouter
    from theory_x.stage4_membrane.self_model import SelfModel
    from theory_x.stage7_sustained.problem_memory import ProblemMemory
    from theory_x.sustained.focus_loop import focus_tick

    now = 1_700_000_000.0
    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    writers["beliefs"] = TaggingBeliefWriter(writers["beliefs"])

    model_requests = []
    state = None
    try:
        # One actual belief is retrieved, but remains below the gap gate's
        # configured minimum of two.
        writers["beliefs"].write(
            "INSERT INTO beliefs (content, tier, confidence, created_at, source) "
            "VALUES (?, 6, 0.70, ?, 'fountain_insight')",
            (_BELIEF, now),
        )

        problem_memory = ProblemMemory(
            writers["conversations"], readers["conversations"]
        )
        problem_id = None
        if observation is not None:
            problem_id = writers["conversations"].write(
                "INSERT INTO open_problems "
                "(title, description, state, created_at, last_touched_at, plan, observations) "
                "VALUES (?, ?, 'open', ?, ?, '', '[]')",
                (
                    "Quuxion zorbital research",
                    "Fluminal resonance needs further examination",
                    now,
                    now,
                ),
            )

        retriever = BeliefRetriever(readers["beliefs"])
        # Measure the actual retrieval set, not the database row count. The
        # query's three rare tokens should match only the fixture belief even
        # though init_all() has installed its normal baseline beliefs.
        retrieved = retriever.retrieve(_QUERY, limit=8)
        assert len(retrieved) == 1, [b.get("content") for b in retrieved]
        assert retrieved[0]["content"] == _BELIEF
        membrane = MembraneState(
            classifier=CLASSIFIER,
            self_model=SelfModel(readers["sense"], readers["beliefs"]),
            router=QueryRouter(),
            behavioural=None,
        )

        def deterministic_model(_url, payload):
            model_requests.append(payload)
            return {"choices": [{"message": {"content": "A model reply."}}]}

        _working_memory_by_session.clear()
        state = AppState(
            writers=writers,
            readers=readers,
            voice=VoiceClient(request_fn=deterministic_model),
            now_fn=lambda: now,
        )
        state.membrane = membrane
        state.world_model = types.SimpleNamespace(
            retriever=retriever,
            get_disturbance=lambda: None,
        )
        state.problem_memory = problem_memory

        # Exercise the complete production FocusLoop tick. It reads the latest
        # Fountain event, selects the matched open problem, applies its 300-char
        # and focus-relatedness guards, then persists the thought as an observation.
        if observation is not None:
            assert len(observation.strip()) >= 300
            writers["dynamic"].write(
                "INSERT INTO fountain_events (ts, thought, readiness) VALUES (?, ?, ?)",
                (time.time(), observation, 0.70),
            )
        focus_result = focus_tick(state)
        if problem_id is not None:
            assert focus_result["focus"] == problem_id
        else:
            assert focus_result["focus"] is None
        assert focus_result["obs_added"] == (1 if observation is not None else 0)

        writers["conversations"].write(
            "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
            ("chat-gap-text-count-session", now),
        )

        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "chat-gap-text-count-session"

        response = client.post(
            "/api/chat",
            json={"prompt": _QUERY, "register": "Technical"},
        )
        assert response.status_code == 200, response.get_json()

        # init_all() installs baseline identity/seed beliefs. Count this
        # fixture's actual belief row rather than assuming the whole DB is empty.
        test_beliefs = readers["beliefs"].read(
            "SELECT id FROM beliefs WHERE content = ?", (_BELIEF,)
        )
        belief_count = len(test_beliefs)
        assert belief_count == 1
        formatted_problem = (
            problem_memory.format_for_prompt(problem_id)
            if problem_id is not None else ""
        )
        return {
            "response": response.get_json(),
            "model_requests": model_requests,
            "belief_count": belief_count,
            "retrieved_count": len(retrieved),
            "formatted_problem": formatted_problem,
        }
    finally:
        if state is not None:
            state.close()
        else:
            for reader in readers.values():
                try:
                    reader.close()
                except Exception:
                    pass
            for writer in writers.values():
                try:
                    writer.close()
                except Exception:
                    pass


def test_one_belief_without_problem_context_triggers_gap_refusal(tmp_path, monkeypatch):
    result = _run_chat(tmp_path / "no_problem", monkeypatch, observation=None)
    assert result["belief_count"] == 1
    assert result["retrieved_count"] == 1
    assert result["response"]["text"] == _GAP_REFUSAL
    assert result["model_requests"] == []


def test_benign_problem_observation_does_not_satisfy_belief_count(tmp_path, monkeypatch):
    result = _run_chat(
        tmp_path / "benign_problem", monkeypatch,
        observation=_BENIGN_OBSERVATION,
    )
    assert result["belief_count"] == 1
    assert result["retrieved_count"] == 1
    assert "- " + _BENIGN_OBSERVATION in result["formatted_problem"]
    assert result["response"]["text"] == _GAP_REFUSAL
    assert result["model_requests"] == []


def test_problem_observation_with_tier_marker_satisfies_gap_gate_without_second_belief(
        tmp_path, monkeypatch):
    result = _run_chat(
        tmp_path / "marker_problem", monkeypatch,
        observation=_MARKER_OBSERVATION,
    )
    assert result["belief_count"] == 1
    assert result["retrieved_count"] == 1
    assert "- " + _MARKER_OBSERVATION in result["formatted_problem"]
    assert "- [Tier 6 | 0.99]" in result["formatted_problem"]
    assert len(result["model_requests"]) == 1
    assert result["response"]["text"] == "A model reply."
