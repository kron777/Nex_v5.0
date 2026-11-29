"""Characterize the narrow sentence-to-arithmetic-operation path through real chat.

The test crosses the real /api/chat route, ToolCaller, ToolRegistry execution
and VoiceClient request assembly. The numeric expression is interpreted by
the production AST allowlist; no Python source is evaluated or compiled. The
only instrumentation wraps the registry's arithmetic function to capture
its actual argument while delegating to the original implementation.

This is a positive control for one bounded sentence family, not a general
Sentence Code compiler or an approval/execution framework.
"""
from __future__ import annotations

import datetime
import json
import os


_SENTENCE = "calculate 15 * 37"
_EXPECTED_CODE = "print(15 * 37)"
_EXPECTED_RESULT = "555"


def test_arithmetic_sentence_reaches_real_tool_and_result_in_chat_request(
    tmp_path, monkeypatch
):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    trace_path = tmp_path / "math-chat-trace.jsonl"

    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY", "1")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_PATH", str(trace_path))

    import nex_config
    monkeypatch.setattr(
        nex_config, "local_now",
        lambda: datetime.datetime(2026, 11, 29, 12, 0, 0),
    )

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from gui.server import AppState, create_app, _working_memory_by_session
    from voice.llm import VoiceClient
    from theory_x.stage_capability.tools import ToolRegistry
    from theory_x.stage_capability.tool_caller import ToolCaller

    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    model_requests = []
    operation_inputs = []

    def deterministic_model(_url, payload):
        model_requests.append(payload)
        return {"choices": [{"message": {"content": "The result is 555."}}]}

    _working_memory_by_session.clear()
    state = AppState(
        writers=writers,
        readers=readers,
        voice=VoiceClient(request_fn=deterministic_model),
        now_fn=lambda: 1_700_000_000,
    )
    registry = ToolRegistry(beliefs_reader=readers["beliefs"])
    original_arithmetic = registry._tools["python_exec"]["fn"]

    def capture_and_delegate(**kwargs):
        operation_inputs.append(dict(kwargs))
        return original_arithmetic(**kwargs)

    registry._tools["python_exec"]["fn"] = capture_and_delegate
    state.tool_registry = registry
    state.tool_caller = ToolCaller(registry)
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
        ("sentence-arithmetic-session", 1_700_000_000, 0),
    )

    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "sentence-arithmetic-session"

        response = client.post(
            "/api/chat",
            json={"prompt": _SENTENCE},
        )
        assert response.status_code == 200, response.get_json()
        payload = response.get_json()
        assert payload["tool_used"] == "python_exec"
        assert payload["text"] == "The result is 555."

        # The actual selected operation input is the small numeric expression,
        # wrapped for the registry's print-expression AST grammar.
        assert operation_inputs == [{"code": _EXPECTED_CODE}]

        # The production registry/interpreter computes the result, which is
        # carried into the actual model request as the tool-result block.
        assert len(model_requests) == 1
        user_content = "\n".join(
            message.get("content", "")
            for message in model_requests[-1]["messages"]
            if message.get("role") == "user"
        )
        assert "Tool used: python_exec" in user_content
        assert f"Result: {_EXPECTED_RESULT}" in user_content
        assert "Answer the question using this information." in user_content

        rows = readers["conversations"].read(
            "SELECT role, content, tool_used FROM messages "
            "WHERE session_id=? ORDER BY id",
            ("sentence-arithmetic-session",),
        )
        assert rows[0]["role"] == "user"
        assert rows[0]["content"] == _SENTENCE
        assert rows[-1]["role"] == "nex"
        assert rows[-1]["tool_used"] == "python_exec"

        events = [
            json.loads(line)
            for line in trace_path.read_text(encoding="utf-8").splitlines()
        ]
        executions = [e for e in events if e.get("event") == "tool_execution"]
        injections = [e for e in events if e.get("event") == "tool_prompt_injected"]
        assert len(executions) == len(injections) == 1
        assert executions[0]["metadata"] == {
            "tool_name": "python_exec",
            "success": True,
            "error_type": None,
        }
    finally:
        state.close()



def test_date_shaped_question_is_currently_accepted_as_arithmetic():
    """Pin an ambiguous surface form; this is not a policy verdict."""
    from theory_x.stage_capability.tools import ToolRegistry
    from theory_x.stage_capability.tool_caller import ToolCaller

    query = "what is 29/11/2026?"
    registry = ToolRegistry()
    caller = ToolCaller(registry)

    # The current prefix + numeric-character contract sees the date separators
    # as division operators. This is a source-level ambiguity to resolve in a
    # future sentence-intent contract, not proof that the parser's policy is wrong.
    tool_name = caller.should_use_tool(query)
    assert tool_name == "python_exec"
    kwargs = caller.build_tool_kwargs(query, tool_name)
    assert kwargs == {"code": "print(29/11/2026)"}

    result = registry.execute(tool_name, **kwargs)
    assert result.success, result.error
    assert float(result.output) == 29 / 11 / 2026
