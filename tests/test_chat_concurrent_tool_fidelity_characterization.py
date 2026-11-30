"""Phase 0: trace a concurrent tool-answer replacement into later chat history.

The model transport and interleaving are controlled; the Flask route, tool,
repeat detector, Writer and trace implementation are real. This records current
behavior and a missing history-read edge, not an approved concurrency contract,
production answer verifier, or evidence of a live occurrence. The follow-up
model output is fixed: its captured request proves history transport, not that
a real model adopts the incorrect answer. Both initial model calls are held
before either completes so completion-order controls preserve real overlap.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading

import pytest
from flask import request

from tests.test_influence_trace_integration import _make_trace_test_substrate

_A = "calculate 15 * 37"
_B = "describe the nearby river"
_C = "describe the last reply"
_CORRECT = "RESULT: 555"
_WRONG = "RESULT: 554"
_UNRELATED = "The river bends beyond the reeds."
_FOLLOWUP = "Acknowledged."
_RETRY_CUE = "Do NOT reuse your previous opening or phrasing"


def _sha(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def _one(events, stage, event):
    matches = [item for item in events
               if item["stage"] == stage and item["event"] == event]
    assert len(matches) == 1, (stage, event, matches)
    return matches[0]


@pytest.mark.parametrize(
    "same_session,b_matches,followup_memory,a_finishes_first",
    [
        pytest.param(True, True, True, False, id="same_session_matching"),
        pytest.param(False, True, True, False, id="different_session_matching"),
        pytest.param(True, False, True, False, id="same_session_nonmatching"),
        pytest.param(True, True, False, False, id="followup_memory_disabled"),
        pytest.param(True, True, True, True, id="a_finishes_before_b"),
    ],
)
def test_concurrent_reply_effect_on_tool_answer_and_request_trace(
        tmp_path, monkeypatch, same_session, b_matches, followup_memory,
        a_finishes_first):
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_CHAT_MEMORY", "1")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY", "1")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
    sink = tmp_path / "concurrent-tool-trace.jsonl"
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_PATH", str(sink))
    writers, readers = _make_trace_test_substrate(tmp_path, monkeypatch)

    import influence_trace
    import gui.server as server
    from theory_x.stage_capability.tool_caller import ToolCaller
    from theory_x.stage_capability.tools import ToolRegistry
    from voice.llm import VoiceClient

    # Do not reuse process-global working memory from a previous test session.
    monkeypatch.setattr(server, "_working_memory_by_session", {})
    a_in_model = threading.Event()
    b_in_model = threading.Event()
    release_a = threading.Event()
    release_b = threading.Event()
    model_calls, repeat_reads, tool_calls, captures, errors = [], [], [], [], []
    model_messages = []
    responses = {}
    b_reply = _CORRECT if b_matches else _UNRELATED
    replaced = same_session and b_matches and not a_finishes_first
    real_repeat = server._is_repeat_reply
    real_new_trace = influence_trace.new_trace

    def model_reply(_url, payload):
        current = request.get_json()["prompt"]
        voice_prompt = next(message["content"] for message in payload["messages"]
                            if message["role"] == "user")
        model_calls.append((current, voice_prompt))
        model_messages.append((current, [dict(message)
                                         for message in payload["messages"]]))
        if current == _B:
            if _RETRY_CUE not in voice_prompt:
                b_in_model.set()
                if not release_b.wait(timeout=10):
                    errors.append("B's initial model call was not released")
                    raise AssertionError(errors[-1])
            return {"choices": [{"message": {"content": b_reply}}]}
        if current == _C:
            return {"choices": [{"message": {"content": _FOLLOWUP}}]}
        if current == _A:
            if _RETRY_CUE in voice_prompt:
                return {"choices": [{"message": {"content": _WRONG}}]}
            a_in_model.set()
            if not release_a.wait(timeout=10):
                errors.append("A's initial model call was not released")
                raise AssertionError(errors[-1])
        return {"choices": [{"message": {"content": _CORRECT}}]}

    def capture_trace(*args, **kwargs):
        trace = real_new_trace(*args, **kwargs)
        captures.append((request.get_json()["prompt"], trace))
        return trace

    def capture_repeat(text, prior):
        repeat_reads.append((request.get_json()["prompt"], text, tuple(prior)))
        return real_repeat(text, prior)

    monkeypatch.setattr(influence_trace, "new_trace", capture_trace)
    monkeypatch.setattr(server, "_is_repeat_reply", capture_repeat)
    registry = ToolRegistry(beliefs_reader=readers["beliefs"])
    real_execute = registry.execute

    def capture_execute(tool_name, **kwargs):
        result = real_execute(tool_name, **kwargs)
        tool_calls.append((request.get_json()["prompt"], tool_name, kwargs, result))
        return result

    monkeypatch.setattr(registry, "execute", capture_execute)
    state = server.AppState(
        writers=writers, readers=readers,
        voice=VoiceClient(request_fn=model_reply),
        now_fn=lambda: 1_700_000_000,
        tool_registry=registry, tool_caller=ToolCaller(registry),
    )
    session_a = "composed-tool-A"
    session_b = session_a if same_session else "composed-tool-B"
    for session_id in dict.fromkeys((session_a, session_b)):
        writers["conversations"].write(
            "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 1)",
            (session_id, 1_700_000_000),
        )
    app = server.create_app(state)
    client_a, client_b = app.test_client(), app.test_client()
    for client, session_id in ((client_a, session_a), (client_b, session_b)):
        with client.session_transaction() as session:
            session["admin"] = True
            session["chat_session_id"] = session_id

    def post_turn(key, client, prompt):
        try:
            responses[key] = client.post("/api/chat", json={"prompt": prompt})
        except BaseException as exc:
            errors.append(exc)

    thread_a = threading.Thread(
        target=post_turn, args=("A", client_a, _A), daemon=True,
    )
    thread_b = threading.Thread(
        target=post_turn, args=("B", client_b, _B), daemon=True,
    )
    first_thread = thread_a if a_finishes_first else thread_b
    second_thread = thread_b if a_finishes_first else thread_a
    first_release = release_a if a_finishes_first else release_b
    first_key, second_key = ("A", "B") if a_finishes_first else ("B", "A")
    first_session = session_a if a_finishes_first else session_b
    first_reply = _CORRECT if a_finishes_first else b_reply
    try:
        thread_a.start()
        try:
            assert a_in_model.wait(timeout=10), "A never entered its model call"
            thread_b.start()
            assert b_in_model.wait(timeout=10), "B never entered its model call"
            # Both requests are in flight and both prompts have been assembled.
            # Vary completion order without turning the control into serial calls.
            before_either_finishes = readers["conversations"].read(
                "SELECT session_id, role, content FROM messages ORDER BY id"
            )
            assert [(row["session_id"], row["role"], row["content"])
                    for row in before_either_finishes] == [
                (session_a, "user", _A), (session_b, "user", _B),
            ]
            first_release.set()
            first_thread.join(timeout=20)
            assert not first_thread.is_alive(), f"{first_key} did not finish first"
            assert second_thread.is_alive(), f"{second_key} finished before release"
            assert second_key not in responses
            assert responses[first_key].status_code == 200
            assert responses[first_key].get_json()["text"] == first_reply
            before_release = [dict(row) for row in readers["conversations"].read(
                "SELECT id, session_id, role, content, tool_used "
                "FROM messages ORDER BY id"
            )]
            assert [(row["session_id"], row["role"], row["content"])
                    for row in before_release] == [
                (session_a, "user", _A),
                (session_b, "user", _B),
                (first_session, "nex", first_reply),
            ]
        finally:
            release_a.set()
            release_b.set()
            thread_a.join(timeout=20)
            if thread_b.ident is not None:
                thread_b.join(timeout=20)

        assert not thread_a.is_alive(), "A did not finish"
        assert not thread_b.is_alive(), "B did not finish"
        assert errors == []
        assert responses["A"].status_code == 200
        assert responses["B"].status_code == 200
        expected_reply = _WRONG if replaced else _CORRECT
        assert responses["A"].get_json()["text"] == expected_reply
        assert responses["B"].get_json()["text"] == b_reply
        assert responses["A"].get_json()["tool_used"] == "python_exec"
        assert responses["B"].get_json()["tool_used"] is None
        assert [current for current, _ in model_calls] == (
            [_A, _B, _A] if replaced else
            [_A, _B, _B] if a_finishes_first else [_A, _B]
        )
        assert _B not in model_calls[0][1]
        assert "Tool used: python_exec\nResult: 555" in model_calls[0][1]
        assert [prior for current, text, prior in repeat_reads
                if current == _A and text == _CORRECT] == [
            (b_reply,) if same_session and not a_finishes_first else ()
        ]
        assert [prior for current, text, prior in repeat_reads
                if current == _B and text == b_reply] == (
            [(_CORRECT,), (_CORRECT,)] if a_finishes_first else [()]
        )
        b_initial_prompt = next(text for current, text in model_calls if current == _B)
        assert _CORRECT not in b_initial_prompt

        # The operation is fixture-checked directly, not verified by the route.
        assert len(tool_calls) == 1
        current, tool_name, kwargs, result = tool_calls[0]
        assert (current, tool_name, kwargs) == (
            _A, "python_exec", {"code": "print(15 * 37)"},
        )
        assert result.success is True
        assert result.output == "555"
        assert (expected_reply != "RESULT: " + result.output) is replaced

        stored = [dict(row) for row in readers["conversations"].read(
            "SELECT id, session_id, role, content, tool_used FROM messages ORDER BY id"
        )]
        assert stored[:-1] == before_release
        assistant_a = stored[2] if a_finishes_first else stored[3]
        assistant_b = stored[3] if a_finishes_first else stored[2]
        assert (assistant_a["session_id"], assistant_a["role"],
                assistant_a["content"], assistant_a["tool_used"]) == (
            session_a, "nex", expected_reply, "python_exec")
        assert (assistant_b["session_id"], assistant_b["role"],
                assistant_b["content"], assistant_b["tool_used"]) == (
            session_b, "nex", b_reply, None)
        assert len(captures) == 2
        traces = dict(captures)
        assert set(traces) == {_A, _B}
        assert all(trace is not None for trace in traces.values())
        assert traces[_A].trace_id != traces[_B].trace_id
        events_a, events_b = list(traces[_A].events), list(traces[_B].events)

        # Verify request identity using actual inputs, outputs and committed IDs.
        # The common JSONL sink may interleave complete records from both turns.
        persisted = [json.loads(line) for line in sink.read_text().splitlines()]
        assert {event["trace_id"] for event in persisted} == {
            traces[_A].trace_id, traces[_B].trace_id,
        }
        for prompt, events, user_row, assistant_row in (
            (_A, events_a, before_release[0], assistant_a),
            (_B, events_b, before_release[1], assistant_b),
        ):
            assert [event for event in persisted
                    if event["trace_id"] == traces[prompt].trace_id] == events
            assert _one(events, "input_arrival", "received")["metadata"]["sha256"] == _sha(prompt)
            output = _one(events, "output", "result")
            assert output["metadata"]["sha256"] == _sha(assistant_row["content"])
            assert output["metadata"]["assistant_message_id"] == assistant_row["id"]
            assert output["metadata"]["assistant_store_status"] == "committed"
            writes = [event for event in events
                      if event["stage"] == "sqlite_writer_delta"
                      and event["metadata"].get("database") == "conversations"
                      and event["metadata"].get("table") == "messages"]
            assert [(event["metadata"]["role"], event["metadata"]["row_id"])
                    for event in writes] == [
                ("user", user_row["id"]), ("nex", assistant_row["id"]),
            ]
            assert writes[-1]["event_id"] in output["parent_ids"]
            seen = set()
            for event in events:
                assert all(parent in seen for parent in event["parent_ids"])
                assert event["evidence_level"] == "L3"
                seen.add(event["event_id"])

        execution = _one(events_a, "tool_use", "tool_execution")
        injected = _one(events_a, "tool_use", "tool_prompt_injected")
        assembled = _one(events_a, "prompt_assembly", "chat_prompt_ready")
        original = _one(events_a, "candidate_generation", "voice_model_reply")
        sanitised = _one(events_a, "output_filter", "chat_reply_sanitized")
        assert execution["metadata"]["success"] is True
        assert injected["parent_ids"] == [execution["event_id"]]
        assert injected["event_id"] in assembled["parent_ids"]
        assert original["parent_ids"] == [assembled["event_id"]]
        assert original["metadata"]["reply"]["sha256"] == _sha(_CORRECT)
        assert sanitised["metadata"]["reply"]["sha256"] == _sha(expected_reply)
        retries = [event for event in events_a
                   if event["event"] == "anti_repeat_retry_candidate"]
        if replaced:
            assert len(retries) == 1
            retry = retries[0]
            assert retry["metadata"]["selected_as_final"] is True
            assert retry["metadata"]["reply"]["sha256"] == _sha(_WRONG)
            # Current retry metadata has no influencing history-row identity.
            # This is characterization, not a ban on future attribution fields.
            assert set(retry["metadata"]) == {"reply", "selected_as_final"}
            assert retry["parent_ids"] == [assembled["event_id"], original["event_id"]]
            assert sanitised["parent_ids"] == [retry["event_id"]]
        else:
            assert retries == []
            assert sanitised["parent_ids"] == [original["event_id"]]
        assert not [event for event in events_b if event["stage"] == "tool_use"]
        b_retries = [event for event in events_b
                     if event["event"] == "anti_repeat_retry_candidate"]
        if a_finishes_first:
            # B still receives the same stubbed reply on its retry; the real
            # detector rejects it and retains B's original candidate.
            assert len(b_retries) == 1
            assert b_retries[0]["metadata"]["selected_as_final"] is False
            assert b_retries[0]["metadata"]["reply"]["sha256"] == _sha(b_reply)
            assert set(b_retries[0]["metadata"]) == {"reply", "selected_as_final"}
            b_assembled = _one(events_b, "prompt_assembly", "chat_prompt_ready")
            b_original = _one(events_b, "candidate_generation", "voice_model_reply")
            assert b_retries[0]["parent_ids"] == [
                b_assembled["event_id"], b_original["event_id"],
            ]
            assert _one(events_b, "output_filter", "chat_reply_sanitized")["parent_ids"] == [
                b_original["event_id"],
            ]
        else:
            assert b_retries == []

        # Current trace structure omits B's causal history-read edge even when
        # B changed A's answer. This is an observed gap, not a desired invariant
        # forbidding future explicit cross-request lineage.
        b_event_ids = {event["event_id"] for event in events_b}
        assert not b_event_ids.intersection(
            parent for event in events_a for parent in event["parent_ids"]
        )
        a_event_ids = {event["event_id"] for event in events_a}
        assert not a_event_ids.intersection(
            parent for event in events_b for parent in event["parent_ids"]
        )

        # Follow the stored answer into the next real route/model request. The
        # flag control changes only C; the incorrect A row remains committed.
        monkeypatch.setenv("NEX5_CHAT_MEMORY", "1" if followup_memory else "0")
        responses["C"] = client_a.post("/api/chat", json={"prompt": _C})
        assert responses["C"].status_code == 200
        assert responses["C"].get_json()["text"] == _FOLLOWUP
        assert responses["C"].get_json()["tool_used"] is None
        assert len(tool_calls) == 1
        c_prompts = [text for current, text in model_calls if current == _C]
        assert len(c_prompts) == 1
        c_prompt = c_prompts[0]
        history_lines = [line for line in c_prompt.splitlines()
                         if line.startswith(("  Jon: ", "  You: "))]
        expected_history = [f"  Jon: {_A}"]
        if same_session:
            expected_history.append(f"  Jon: {_B}")
            expected_history += (
                [f"  You: {expected_reply}", f"  You: {b_reply}"]
                if a_finishes_first else
                [f"  You: {b_reply}", f"  You: {expected_reply}"]
            )
        else:
            expected_history.append(f"  You: {expected_reply}")
        assert history_lines == (expected_history if followup_memory else [])
        if followup_memory:
            assert "The conversation so far (most recent last)" in c_prompt
        else:
            assert "The conversation so far" not in c_prompt
            assert _A not in c_prompt
            assert _WRONG not in c_prompt
        c_messages = [messages for current, messages in model_messages if current == _C]
        assert len(c_messages) == 1
        assert [message["role"] for message in c_messages[0]] == ["system", "user"]
        assert all("Tool used: python_exec\nResult: 555" not in message["content"]
                   for message in c_messages[0])

        after_followup = [dict(row) for row in readers["conversations"].read(
            "SELECT id, session_id, role, content, tool_used FROM messages ORDER BY id"
        )]
        assert after_followup[:-2] == stored
        assert [(row["session_id"], row["role"], row["content"], row["tool_used"])
                for row in after_followup[-2:]] == [
            (session_a, "user", _C, None),
            (session_a, "nex", _FOLLOWUP, None),
        ]

        assert len(captures) == 3
        trace_c = dict(captures)[_C]
        assert trace_c.trace_id not in {traces[_A].trace_id, traces[_B].trace_id}
        events_c = list(trace_c.events)
        assert _one(events_c, "input_arrival", "received")["metadata"]["sha256"] == _sha(_C)
        prompt_c = _one(events_c, "prompt_assembly", "chat_prompt_ready")
        assert prompt_c["metadata"]["prompt"]["sha256"] == _sha(c_prompt)
        assert prompt_c["metadata"]["prompt"]["length"] == len(c_prompt.encode("utf-8"))
        candidate_c = _one(events_c, "candidate_generation", "voice_model_reply")
        assert candidate_c["parent_ids"] == [prompt_c["event_id"]]
        output_c = _one(events_c, "output", "result")
        assert output_c["metadata"]["sha256"] == _sha(_FOLLOWUP)
        assert output_c["metadata"]["assistant_message_id"] == after_followup[-1]["id"]
        assert output_c["metadata"]["assistant_store_status"] == "committed"
        assert not [event for event in events_c if event["stage"] == "tool_use"]

        # Aggregate prompt/faculty tracing exists. The actual history text above
        # proves transport; a 'convo' kind alone can also describe an empty block.
        # No previous request's event is a parent in C's current trace.
        earlier_ids = {event["event_id"] for event in events_a + events_b}
        assert not earlier_ids.intersection(
            parent for event in events_c for parent in event["parent_ids"]
        )
        seen = set()
        for event in events_c:
            assert all(parent in seen for parent in event["parent_ids"])
            assert event["evidence_level"] == "L3"
            seen.add(event["event_id"])
        persisted_after = [json.loads(line) for line in sink.read_text().splitlines()]
        assert persisted_after == persisted + events_c
    finally:
        release_a.set()
        release_b.set()
        if thread_a.ident is not None:
            thread_a.join(timeout=20)
        if thread_b.ident is not None:
            thread_b.join(timeout=20)
        state.close()
