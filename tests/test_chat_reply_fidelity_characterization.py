"""Phase 0 characterization: does the final /api/chat reply match a verified tool result?

This is a route-level test, not a production verifier. The expected value and
the deliberately narrow reply grammar are supplied by the fixture. The tests
make no claim that arbitrary natural-language replies can be semantically
verified. No runtime code, schema, prompt, flag default or authority changes.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re

import pytest

from tests import _bootstrap  # noqa: F401

_EXPECTED = "555"
_SENTENCE = "calculate 15 * 37"


def _sha(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()


def _one(events, *, stage: str, event: str):
    hits = [item for item in events
            if item.get("stage") == stage and item.get("event") == event]
    assert len(hits) == 1, (stage, event,
                            [(item.get("stage"), item.get("event")) for item in events])
    return hits[0]


def _run_turn(
    tmp_path,
    monkeypatch,
    *,
    replies,
    admin=False,
    chat_memory=False,
    provenance=False,
    prior_reply=None,
    fail_tool=False,
):
    """One real Flask chat turn; only model transport and the failure are controlled."""
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    sink = tmp_path / "chat-trace.jsonl"
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY", "1")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_PATH", str(sink))
    if chat_memory:
        monkeypatch.setenv("NEX5_CHAT_MEMORY", "1")
    if provenance:
        monkeypatch.setenv("NEX5_PROVENANCE", "1")

    import influence_trace
    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from voice.llm import VoiceClient
    from gui.server import AppState, create_app, _working_memory_by_session
    from theory_x.stage_capability.tools import ToolRegistry
    from theory_x.stage_capability.tool_caller import ToolCaller
    import nex_config

    monkeypatch.setattr(
        nex_config, "local_now",
        lambda: datetime.datetime(2026, 11, 30, 12, 0, 0),
    )
    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}

    model_requests = []
    reply_index = {"value": 0}

    def deterministic_model(url, payload):
        model_requests.append(payload)
        index = reply_index["value"]
        reply_index["value"] += 1
        chosen = replies[min(index, len(replies) - 1)]
        return {"choices": [{"message": {"content": chosen}}]}

    traces = []
    real_new_trace = influence_trace.new_trace

    def capture_trace(*args, **kwargs):
        trace = real_new_trace(*args, **kwargs)
        if trace is not None:
            traces.append(trace)
        return trace

    monkeypatch.setattr(influence_trace, "new_trace", capture_trace)
    _working_memory_by_session.clear()

    state = AppState(
        writers=writers,
        readers=readers,
        voice=VoiceClient(request_fn=deterministic_model),
        now_fn=lambda: 1_700_000_000,
    )
    registry = ToolRegistry(beliefs_reader=readers["beliefs"])
    if fail_tool:
        def broken_tool(**_kwargs):
            raise RuntimeError("controlled fixture failure")
        registry._tools["python_exec"]["fn"] = broken_tool

    tool_calls = []
    real_execute = ToolRegistry.execute

    def capture_execution(self, tool_name, **kwargs):
        result = real_execute(self, tool_name, **kwargs)
        tool_calls.append({
            "tool_name": tool_name,
            "kwargs": dict(kwargs),
            "result": result,
        })
        return result

    monkeypatch.setattr(ToolRegistry, "execute", capture_execution)
    state.tool_registry = registry
    state.tool_caller = ToolCaller(registry)

    session_id = "reply-fidelity-session"
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
        (session_id, 1_700_000_000, int(admin)),
    )
    if prior_reply is not None:
        writers["conversations"].write(
            "INSERT INTO messages "
            "(session_id, role, content, register, timestamp) "
            "VALUES (?, 'nex', ?, 'Philosophical', ?)",
            (session_id, prior_reply, 1_699_999_999),
        )

    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = session_id
            if admin:
                session["admin"] = True
        response = client.post("/api/chat", json={"prompt": _SENTENCE})
        assert response.status_code == 200, response.get_json()
        messages = [dict(row) for row in readers["conversations"].read(
            "SELECT id, role, content, tool_used FROM messages "
            "WHERE session_id=? ORDER BY id",
            (session_id,),
        )]
        assert len(traces) == 1, len(traces)
        assert len(tool_calls) == 1, tool_calls
        return {
            "payload": response.get_json(),
            "messages": messages,
            "model_requests": model_requests,
            "trace": traces[0],
            "sink": sink,
            "tool_call": tool_calls[0],
        }
    finally:
        state.close()


def _record_test_local_verdicts(run):
    """Join fixture expectation/result/reply to the route trace; never production code."""
    trace = run["trace"]
    events = list(trace.events)
    execution = _one(events, stage="tool_use", event="tool_execution")
    output = _one(events, stage="output", event="result")
    call = run["tool_call"]
    result = call["result"]

    if result is None or not result.success:
        operation_decision = "unverified"
        operation_reason = "execution_failed_or_missing"
    elif result.output in (None, ""):
        operation_decision = "unverified"
        operation_reason = "missing_result"
    elif result.output == _EXPECTED:
        operation_decision = "confirmed"
        operation_reason = "fixture_exact_match"
    else:
        operation_decision = "violated"
        operation_reason = "fixture_exact_mismatch"

    verification_id = trace.record(
        "tool_use",
        "tool_verification",
        parent_ids=[execution["event_id"]],
        metadata={
            "tool_name": call["tool_name"],
            "operation": "fixture_tool_result_verification",
            "strategy": "fixture_exact_label_v1",
            "decision": operation_decision,
            "reason_code": operation_reason,
            "success": bool(result.success) if result is not None else False,
            "typed_input": json.dumps(call["kwargs"], sort_keys=True),
            "expected_result": _EXPECTED,
            "actual_result": "" if result is None else str(result.output or ""),
        },
    )
    assert verification_id is not None

    reply = run["payload"]["text"]
    match = re.fullmatch(r"RESULT:\s*(-?\d+)", reply.strip())
    if operation_decision != "confirmed":
        fidelity_decision = "unverified"
        fidelity_reason = "operation_not_confirmed"
    elif match is None:
        fidelity_decision = "unverified"
        fidelity_reason = "reply_outside_fixture_grammar"
    elif match.group(1) == _EXPECTED:
        fidelity_decision = "consistent"
        fidelity_reason = "reported_value_matches_expected"
    else:
        fidelity_decision = "inconsistent"
        fidelity_reason = "reported_value_differs_from_expected"

    fidelity_id = trace.record(
        "output",
        "reply_fidelity",
        parent_ids=[verification_id, output["event_id"]],
        metadata={
            "tool_name": call["tool_name"],
            "strategy": "fixture_reply_grammar_v1",
            "decision": fidelity_decision,
            "reason_code": fidelity_reason,
            "operation_verified": operation_decision == "confirmed",
            "expected_result": _EXPECTED,
            "actual_result": "" if result is None else str(result.output or ""),
            "reply": reply,
        },
    )
    assert fidelity_id is not None
    final_events = list(trace.events)
    verification = _one(final_events, stage="tool_use", event="tool_verification")
    fidelity = _one(final_events, stage="output", event="reply_fidelity")
    return verification, fidelity, output


def test_final_reply_is_checked_against_verified_result_and_route_output(tmp_path, monkeypatch):
    run = _run_turn(tmp_path, monkeypatch, replies=["RESULT: 555"])
    verification, fidelity, output = _record_test_local_verdicts(run)

    assert verification["metadata"]["decision"] == "confirmed"
    assert verification["parent_ids"] == [
        _one(run["trace"].events, stage="tool_use", event="tool_execution")["event_id"]
    ]
    assert fidelity["metadata"]["decision"] == "consistent"
    assert set(fidelity["parent_ids"]) == {verification["event_id"], output["event_id"]}

    returned = run["payload"]["text"]
    assistant_row = next(row for row in run["messages"] if row["role"] == "nex")
    assert assistant_row["content"] == returned
    assert output["metadata"]["sha256"] == _sha(returned)
    sanitised = _one(run["trace"].events, stage="output_filter",
                     event="chat_reply_sanitized")
    assert sanitised["metadata"]["reply"]["sha256"] == _sha(returned)
    assert "RESULT: 555" not in run["sink"].read_text(encoding="utf-8")


def test_wrong_model_answer_is_inconsistent_even_when_tool_result_is_verified(
        tmp_path, monkeypatch):
    run = _run_turn(tmp_path, monkeypatch, replies=["RESULT: 554"])
    verification, fidelity, _ = _record_test_local_verdicts(run)

    assert verification["metadata"]["decision"] == "confirmed"
    assert fidelity["metadata"]["decision"] == "inconsistent"
    assert fidelity["metadata"]["reason_code"] == "reported_value_differs_from_expected"


def test_correct_looking_reply_does_not_verify_a_failed_tool_execution(
        tmp_path, monkeypatch):
    run = _run_turn(
        tmp_path, monkeypatch, replies=["RESULT: 555"], fail_tool=True,
    )
    verification, fidelity, _ = _record_test_local_verdicts(run)

    assert run["tool_call"]["result"].success is False
    assert verification["metadata"]["decision"] == "unverified"
    assert fidelity["metadata"]["decision"] == "unverified"
    assert fidelity["metadata"]["reason_code"] == "operation_not_confirmed"
    assert not [event for event in run["trace"].events
                if event["event"] == "tool_prompt_injected"]
    assert run["payload"]["tool_used"] is None


def test_fidelity_follows_accepted_anti_repeat_retry_not_first_candidate(
        tmp_path, monkeypatch):
    run = _run_turn(
        tmp_path,
        monkeypatch,
        replies=["RESULT: 555", "RESULT: 554"],
        admin=True,
        chat_memory=True,
        prior_reply="RESULT: 555",
    )
    verification, fidelity, _ = _record_test_local_verdicts(run)
    retry = _one(run["trace"].events, stage="candidate_generation",
                 event="anti_repeat_retry_candidate")
    sanitised = _one(run["trace"].events, stage="output_filter",
                     event="chat_reply_sanitized")

    assert retry["metadata"]["selected_as_final"] is True
    assert retry["event_id"] in sanitised["parent_ids"]
    assert run["payload"]["text"] == "RESULT: 554"
    assert verification["metadata"]["decision"] == "confirmed"
    assert fidelity["metadata"]["decision"] == "inconsistent"


def test_fidelity_follows_accepted_provenance_retry_not_first_candidate(
        tmp_path, monkeypatch):
    import theory_x.stage_provenance as provenance_module

    def snapshot_stub(*_args, **_kwargs):
        return {}

    def provenance_stub(*_args, log=True, **_kwargs):
        if log:
            return {"mirror": 0.7, "cue": "\n\ncontrolled retry cue"}
        return {"mirror": 0.1, "cue": ""}

    monkeypatch.setattr(provenance_module, "provenance_snapshot", snapshot_stub)
    monkeypatch.setattr(provenance_module, "read_provenance", provenance_stub)

    run = _run_turn(
        tmp_path,
        monkeypatch,
        replies=["RESULT: 555", "RESULT: 554"],
        admin=True,
        provenance=True,
    )
    verification, fidelity, _ = _record_test_local_verdicts(run)
    retry = _one(run["trace"].events, stage="candidate_generation",
                 event="provenance_retry_candidate")
    sanitised = _one(run["trace"].events, stage="output_filter",
                     event="chat_reply_sanitized")

    assert retry["metadata"]["selected_as_final"] is True
    assert retry["event_id"] in sanitised["parent_ids"]
    assert run["payload"]["text"] == "RESULT: 554"
    assert verification["metadata"]["decision"] == "confirmed"
    assert fidelity["metadata"]["decision"] == "inconsistent"


def test_reply_outside_fixture_grammar_is_unverified_not_guessed(
        tmp_path, monkeypatch):
    run = _run_turn(tmp_path, monkeypatch, replies=["The answer is probably 555."])
    verification, fidelity, _ = _record_test_local_verdicts(run)

    assert verification["metadata"]["decision"] == "confirmed"
    assert fidelity["metadata"]["decision"] == "unverified"
    assert fidelity["metadata"]["reason_code"] == "reply_outside_fixture_grammar"


def test_fidelity_tracks_both_accepted_retries_in_sequence(
        tmp_path, monkeypatch):
    import theory_x.stage_provenance as provenance_module

    def snapshot_stub(*_args, **_kwargs):
        return {}

    def provenance_stub(*_args, log=True, **_kwargs):
        if log:
            return {"mirror": 0.7, "cue": "\n\ncontrolled retry cue"}
        return {"mirror": 0.1, "cue": ""}

    monkeypatch.setattr(provenance_module, "provenance_snapshot", snapshot_stub)
    monkeypatch.setattr(provenance_module, "read_provenance", provenance_stub)

    run = _run_turn(
        tmp_path,
        monkeypatch,
        replies=["RESULT: 555", "RESULT: 554", "RESULT: 553"],
        admin=True,
        chat_memory=True,
        prior_reply="RESULT: 555",
        provenance=True,
    )
    verification, fidelity, _ = _record_test_local_verdicts(run)
    events = list(run["trace"].events)
    anti_repeat = _one(
        events, stage="candidate_generation", event="anti_repeat_retry_candidate",
    )
    provenance = _one(
        events, stage="candidate_generation", event="provenance_retry_candidate",
    )
    sanitised = _one(
        events, stage="output_filter", event="chat_reply_sanitized",
    )

    assert anti_repeat["metadata"]["selected_as_final"] is True
    assert provenance["metadata"]["selected_as_final"] is True
    assert anti_repeat["sequence"] < provenance["sequence"]
    assert anti_repeat["event_id"] in provenance["parent_ids"]
    assert provenance["event_id"] in sanitised["parent_ids"]
    assert run["payload"]["text"] == "RESULT: 553"
    assert verification["metadata"]["decision"] == "confirmed"
    assert fidelity["metadata"]["decision"] == "inconsistent"
    assert fidelity["metadata"]["reason_code"] == "reported_value_differs_from_expected"


def test_sentence_to_operation_grammar_is_explicit_and_bounded():
    from theory_x.stage_capability.tool_caller import ToolCaller
    from theory_x.stage_capability.tools import ToolRegistry

    registry = ToolRegistry()
    caller = ToolCaller(registry)
    supported = [
        ("calculate 15 * 37", "print(15 * 37)"),
        ("compute 15 * 37", "print(15 * 37)"),
        ("evaluate 15 * 37", "print(15 * 37)"),
        ("what is 5 * 111", "print(5 * 111)"),
        ("what's 5 * 111", "print(5 * 111)"),
        ("result of 15 * 37", "print(15 * 37)"),
    ]
    for query, code in supported:
        tool_name = caller.should_use_tool(query)
        assert tool_name == "python_exec", query
        kwargs = caller.build_tool_kwargs(query, tool_name)
        assert kwargs == {"code": code}, (query, kwargs)
        result = registry.execute(tool_name, **kwargs)
        assert result.success, (query, result.error)
        assert result.output == "555", query

    unsupported = [
        "15 * 37",
        "calculate 15 times 37",
        "calculate fifteen times thirty-seven",
        "math 15 * 37",
        "formula 15 * 37",
        "what is 15 * 37",
        "what's 15 * 37",
        "what is the result of 15 * 37",
    ]
    for query in unsupported:
        assert caller.should_use_tool(query) is None, query


@pytest.mark.parametrize(
    "retry_mirror", [0.7, 0.9], ids=["equal_mirror", "worse_mirror"],
)
def test_fidelity_keeps_original_when_provenance_retry_is_not_better(
        tmp_path, monkeypatch, retry_mirror):
    """A rejected candidate must not replace final text or its trace parent."""
    import theory_x.stage_provenance as provenance_module

    provenance_reads = []

    def snapshot_stub(*_args, **_kwargs):
        return {}

    def provenance_stub(reply, *_args, log=True, **_kwargs):
        provenance_reads.append((reply, log))
        if log:
            return {"mirror": 0.7, "cue": "\n\ncontrolled retry cue"}
        return {"mirror": retry_mirror, "cue": ""}

    monkeypatch.setattr(provenance_module, "provenance_snapshot", snapshot_stub)
    monkeypatch.setattr(provenance_module, "read_provenance", provenance_stub)

    run = _run_turn(
        tmp_path,
        monkeypatch,
        replies=["RESULT: 555", "RESULT: 554"],
        admin=True,
        provenance=True,
    )
    verification, fidelity, output = _record_test_local_verdicts(run)
    events = list(run["trace"].events)
    original = _one(events, stage="candidate_generation", event="voice_model_reply")
    rejected = _one(
        events, stage="candidate_generation", event="provenance_retry_candidate",
    )
    sanitised = _one(
        events, stage="output_filter", event="chat_reply_sanitized",
    )
    stored = [row for row in run["messages"] if row["role"] == "nex"]

    assert len(run["model_requests"]) == 2
    assert provenance_reads == [("RESULT: 555", True), ("RESULT: 554", False)]
    assert rejected["metadata"]["selected_as_final"] is False
    assert rejected["metadata"]["mirror_before"] == 0.7
    assert rejected["metadata"]["mirror_after"] == retry_mirror
    assert rejected["metadata"]["reply"]["sha256"] == _sha("RESULT: 554")

    assert run["payload"]["text"] == "RESULT: 555"
    assert len(stored) == 1
    assert stored[0]["content"] == "RESULT: 555"
    assert sanitised["parent_ids"] == [original["event_id"]]
    assert sanitised["metadata"]["reply"]["sha256"] == _sha("RESULT: 555")
    assert output["metadata"]["sha256"] == _sha("RESULT: 555")
    assert verification["metadata"]["decision"] == "confirmed"
    assert fidelity["metadata"]["decision"] == "consistent"
