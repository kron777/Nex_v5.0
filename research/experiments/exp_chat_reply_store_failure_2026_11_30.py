#!/usr/bin/env python3
"""Research-only reply storage failure and next-turn history characterization.

Requires a clean disposable checkout of exact #505. Each of two cases runs the
real route twice in one session: A executes bounded arithmetic and returns a
fixed correct reply; C captures the next model request with admin memory on.
The failure case raises at A's assistant-only Writer.write call before the real
writer is delegated to. User rows, session creation, C's assistant row and all
other ordinary writes use the real writer. This does not emulate a SQLite or
disk failure, a commit-then-error ambiguity, or live-host behavior.

No production source is edited. The observer adds no trace events or runtime
policy. Correct answer, emitted response, committed row and history transport
are separate observations. Generated IDs/timestamps vary between reproductions.

Example:
  python exp_chat_reply_store_failure_2026_11_30.py --code /tmp/fresh-505 \
    --output /tmp/chat_reply_store_failure.results.json
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import asdict
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys
import tempfile


RUNTIME_HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
REVIEWED_RETRY_TEST_HEAD = "45ecc9a3dda39e73a77a415c6d00ec52eb421d8b"
SOURCE_PATHS = (
    "gui/server.py", "influence_trace.py", "substrate/writer.py",
    "theory_x/stage_capability/tool_caller.py",
    "theory_x/stage_capability/tools.py", "voice/llm.py",
)
PROMPT_A = "calculate 15 * 37"
REPLY_A = "The result is 555."
PROMPT_C = "Please acknowledge the previous exchange."
REPLY_C = "Acknowledged."
EXPECTED_VALUE = "555"


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def digest(text: str) -> str:
    return "sha256:" + sha_bytes(text.encode("utf-8"))


def git(code: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def source_hashes(code: Path) -> dict:
    return {path: sha_bytes((code / path).read_bytes()) for path in SOURCE_PATHS}


def one(events: list[dict], **match) -> dict:
    found = [event for event in events
             if all(event.get(key) == value for key, value in match.items())]
    assert len(found) == 1, (match, len(found))
    return found[0]


def row_writes(events: list[dict], role: str) -> list[dict]:
    return [event for event in events
            if event["stage"] == "sqlite_writer_delta"
            and event["metadata"].get("database") == "conversations"
            and event["metadata"].get("table") == "messages"
            and event["metadata"].get("role") == role]


def ancestors(events: list[dict], event_id: str) -> set[str]:
    by_id = {event["event_id"]: event for event in events}
    assert len(by_id) == len(events)
    seen, stack = set(), list(by_id[event_id]["parent_ids"])
    while stack:
        current = stack.pop()
        assert current in by_id, ("missing parent", current)
        if current not in seen:
            seen.add(current)
            stack.extend(by_id[current]["parent_ids"])
    assert event_id not in seen
    return seen


@contextmanager
def deny_network(monkeypatch_type, attempts: list[dict]):
    def blocked(*args, **kwargs):
        address = args[-1] if args else kwargs.get("address")
        attempts.append({"address": repr(address)})
        raise AssertionError("Network connection attempted by isolated store fixture")
    with monkeypatch_type.context() as patch:
        patch.setattr(socket.socket, "connect", blocked)
        patch.setattr(socket.socket, "connect_ex", blocked)
        patch.setattr(socket, "create_connection", blocked)
        yield


def run_case(root: Path, monkeypatch_type, *, fail_assistant: bool) -> dict:
    name = "assistant_insert_failure" if fail_assistant else "successful_store"
    case_dir = root / name
    data_dir = case_dir / "data"
    data_dir.mkdir(parents=True)
    sink = case_dir / "chat-trace.jsonl"
    current = {"turn": None}
    requests, traces, tool_calls, write_calls = [], [], [], []
    with monkeypatch_type.context() as patch:
        for key in list(os.environ):
            if key.startswith("NEX5_"):
                patch.delenv(key, raising=False)
        patch.setenv("NEX5_DATA_DIR", str(data_dir))
        patch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
        patch.setenv("NEX5_SPEECH_ENABLED", "false")
        patch.setenv("NEX5_TRACE_OVERLAY", "1")
        patch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
        patch.setenv("NEX5_TRACE_OVERLAY_PATH", str(sink))

        import influence_trace
        import nex_config
        from substrate.init_db import init_all
        from substrate import Reader, Writer, db_paths
        from voice.llm import VoiceClient
        from gui.server import AppState, create_app, _working_memory_by_session
        from theory_x.stage_capability.tools import ToolRegistry
        from theory_x.stage_capability.tool_caller import ToolCaller

        patch.setattr(nex_config, "local_now",
                      lambda: datetime.datetime(2026, 11, 30, 12, 0, 0))
        init_all()
        paths = db_paths()
        writers = {key: Writer(path, name=key) for key, path in paths.items()}
        readers = {key: Reader(path) for key, path in paths.items()}

        def model(_url, payload):
            owner = current["turn"]
            assert owner in ("A", "C")
            requests.append({"turn": owner, "payload": payload})
            reply = REPLY_A if owner == "A" else REPLY_C
            return {"choices": [{"message": {"content": reply}}]}

        real_new_trace = influence_trace.new_trace

        def capture_trace(*args, **kwargs):
            trace = real_new_trace(*args, **kwargs)
            assert trace is not None
            traces.append((current["turn"], trace))
            return trace

        patch.setattr(influence_trace, "new_trace", capture_trace)
        _working_memory_by_session.clear()
        state = AppState(writers=writers, readers=readers,
                         voice=VoiceClient(request_fn=model),
                         now_fn=lambda: 1_700_000_000)
        registry = ToolRegistry(beliefs_reader=readers["beliefs"])
        real_execute = registry.execute

        def capture_execution(tool_name, **kwargs):
            result = real_execute(tool_name, **kwargs)
            tool_calls.append({"turn": current["turn"], "tool_name": tool_name,
                               "kwargs": dict(kwargs), "result": asdict(result)})
            return result

        patch.setattr(registry, "execute", capture_execution)
        state.tool_registry = registry
        state.tool_caller = ToolCaller(registry)
        session_id = "store-failure-session"
        writer = writers["conversations"]
        writer.write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
                     (session_id, 1_700_000_000, 1))
        real_write = writer.write

        def controlled_write(sql, params=()):
            normalized = " ".join(sql.split())
            is_message = normalized.startswith("INSERT INTO messages ")
            role = ("nex" if "VALUES (?, 'nex'," in normalized else
                    "user" if "VALUES (?, 'user'," in normalized else None)
            target = is_message and role == "nex" and current["turn"] == "A"
            record = {"turn": current["turn"], "role": role,
                      "targeted_A_assistant_insert": target, "delegated_to_real_writer": False}
            if is_message:
                assert role in ("user", "nex")
                assert params[0] == session_id
                record["content"] = params[1]
                write_calls.append(record)
            if target:
                assert params[1] == REPLY_A
                if fail_assistant:
                    record["injected_failure"] = "RuntimeError"
                    raise RuntimeError("fixture failure before A assistant INSERT delegation")
            row_id = real_write(sql, params)
            if is_message:
                record["delegated_to_real_writer"] = True
                record["returned_row_id"] = row_id
            return row_id

        patch.setattr(writer, "write", controlled_write)

        def stored_rows():
            return [dict(row) for row in readers["conversations"].read(
                "SELECT id, role, content, tool_used FROM messages WHERE session_id=? ORDER BY id",
                (session_id,))]

        try:
            client = create_app(state).test_client()
            with client.session_transaction() as session:
                session["chat_session_id"] = session_id
                session["admin"] = True
            current["turn"] = "A"
            response_a = client.post("/api/chat", json={"prompt": PROMPT_A})
            assert response_a.status_code == 200
            payload_a = response_a.get_json()
            assert payload_a["text"] == REPLY_A
            assert payload_a["voice_ok"] is True and payload_a["tool_used"] == "python_exec"
            assert "assistant_store_status" not in payload_a and "assistant_message_id" not in payload_a
            after_a = stored_rows()
            expected_a = [("user", PROMPT_A, None)]
            if not fail_assistant:
                expected_a.append(("nex", REPLY_A, "python_exec"))
            assert [(row["role"], row["content"], row["tool_used"]) for row in after_a] == expected_a
            assert len(tool_calls) == 1
            call = tool_calls[0]
            assert call["turn"] == "A" and call["tool_name"] == "python_exec"
            assert call["kwargs"] == {"code": "print(15 * 37)"}
            assert call["result"] == {"tool_name": "python_exec", "input": "print(15 * 37)",
                                      "output": EXPECTED_VALUE, "success": True, "error": ""}
            a_runtime_bytes = sink.read_bytes()

            # Memory is explicitly enabled only for the next request. No retry
            # or history mechanism changes A's chosen answer in either case.
            patch.setenv("NEX5_CHAT_MEMORY", "1")
            current["turn"] = "C"
            response_c = client.post("/api/chat", json={"prompt": PROMPT_C})
            assert response_c.status_code == 200
            payload_c = response_c.get_json()
            assert payload_c["text"] == REPLY_C and payload_c["tool_used"] is None
            after_c = stored_rows()
            assert [(row["role"], row["content"], row["tool_used"]) for row in after_c] == (
                expected_a + [("user", PROMPT_C, None), ("nex", REPLY_C, None)])
            assert len(tool_calls) == 1
            assert [request["turn"] for request in requests] == ["A", "C"]
            assert [owner for owner, _ in traces] == ["A", "C"]
            trace_map = dict(traces)
            assert trace_map["A"].trace_id != trace_map["C"].trace_id
            events_a, events_c = list(trace_map["A"].events), list(trace_map["C"].events)
            persisted = [json.loads(line) for line in sink.read_bytes().splitlines()]
            assert persisted == events_a + events_c
            assert sink.read_bytes().startswith(a_runtime_bytes)
            for events in (events_a, events_c):
                seen = set()
                for event in events:
                    assert all(parent in seen for parent in event["parent_ids"])
                    assert event["evidence_level"] == "L3"
                    seen.add(event["event_id"])

            arrival_a = one(events_a, stage="input_arrival", event="received")
            execution = one(events_a, stage="tool_use", event="tool_execution")
            injection = one(events_a, stage="tool_use", event="tool_prompt_injected")
            candidate = one(events_a, stage="candidate_generation", event="voice_model_reply")
            sanitized = one(events_a, stage="output_filter", event="chat_reply_sanitized")
            output_a = one(events_a, stage="output", event="result")
            gate = one(events_a, stage="gate", event="decision")
            assert arrival_a["metadata"]["sha256"] == digest(PROMPT_A)
            assert execution["metadata"]["success"] is True
            assert injection["parent_ids"] == [execution["event_id"]]
            assert sanitized["parent_ids"] == [candidate["event_id"]]
            assert candidate["metadata"]["reply"]["sha256"] == digest(REPLY_A)
            assert sanitized["metadata"]["reply"]["sha256"] == digest(REPLY_A)
            assert output_a["metadata"]["sha256"] == digest(REPLY_A)
            assert output_a["metadata"]["status"] == "produced"
            assert execution["event_id"] in ancestors(events_a, output_a["event_id"])
            user_delta = row_writes(events_a, "user")
            assistant_delta = row_writes(events_a, "nex")
            assert len(user_delta) == 1 and user_delta[0]["metadata"]["row_id"] == after_a[0]["id"]
            if fail_assistant:
                assert assistant_delta == []
                assert output_a["metadata"]["assistant_store_status"] == "failed"
                assert output_a["metadata"]["assistant_message_id"] is None
                assert output_a["parent_ids"] == [sanitized["event_id"], gate["event_id"]]
            else:
                assert len(assistant_delta) == 1
                assert assistant_delta[0]["metadata"]["row_id"] == after_a[1]["id"]
                assert assistant_delta[0]["parent_ids"] == [sanitized["event_id"]]
                assert output_a["metadata"]["assistant_store_status"] == "committed"
                assert output_a["metadata"]["assistant_message_id"] == after_a[1]["id"]
                assert output_a["parent_ids"] == [sanitized["event_id"], assistant_delta[0]["event_id"], gate["event_id"]]

            user_prompts = []
            for request in requests:
                assert [message["role"] for message in request["payload"]["messages"]] == ["system", "user"]
                user_prompts.append(request["payload"]["messages"][1]["content"])
            assert "Tool used: python_exec\nResult: 555" in user_prompts[0]
            assert all("Tool used: python_exec\nResult: 555" not in message["content"]
                       for message in requests[1]["payload"]["messages"])
            history = [line for line in user_prompts[1].splitlines()
                       if line.startswith(("  Jon: ", "  You: "))]
            expected_history = ["  Jon: " + PROMPT_A]
            if not fail_assistant:
                expected_history.append("  You: " + REPLY_A)
            assert history == expected_history
            assert not [event for event in events_c if event["stage"] == "tool_use"]
            assert not [event for event in events_a + events_c if "retry_candidate" in event["event"]]
            c_prompt = one(events_c, stage="prompt_assembly", event="chat_prompt_ready")
            assert c_prompt["metadata"]["prompt"]["sha256"] == digest(user_prompts[1])
            assert c_prompt["metadata"]["prompt"]["length"] == len(user_prompts[1].encode("utf-8"))
            output_c = one(events_c, stage="output", event="result")
            assert output_c["metadata"]["assistant_store_status"] == "committed"
            assert output_c["metadata"]["assistant_message_id"] == after_c[-1]["id"]
            assert output_c["metadata"]["sha256"] == digest(REPLY_C)
            target_writes = [item for item in write_calls if item["targeted_A_assistant_insert"]]
            assert len(target_writes) == 1
            assert len(write_calls) == 4
            assert [(item["turn"], item["role"]) for item in write_calls] == [
                ("A", "user"), ("A", "nex"), ("C", "user"), ("C", "nex")]
            for item in write_calls:
                should_delegate = not (fail_assistant and item["targeted_A_assistant_insert"])
                assert item["delegated_to_real_writer"] is should_delegate
            return {
                "case": name, "injected_assistant_write_failure": fail_assistant,
                "fault_location": "A assistant Writer.write entry, before delegation" if fail_assistant else None,
                "real_tool_calls": tool_calls,
                "A": {"http_status": response_a.status_code, "payload": payload_a,
                      "fixture_tool_result_matches_independent_expected": True,
                      "fixed_returned_reply_is_fixture_correct": True,
                      "stored_rows_after_response": after_a,
                      "output_event_id": output_a["event_id"],
                      "candidate_event_id": candidate["event_id"],
                      "sanitized_event_id": sanitized["event_id"],
                      "assistant_store_status": output_a["metadata"]["assistant_store_status"],
                      "assistant_message_id": output_a["metadata"]["assistant_message_id"],
                      "assistant_write_trace_event_ids": [event["event_id"] for event in assistant_delta],
                      "runtime_trace": events_a},
                "C": {"http_status": response_c.status_code, "payload": payload_c,
                      "memory_enabled_for_admin_session": True,
                      "actual_model_request_history_lines": history,
                      "actual_model_user_prompt_digest": digest(user_prompts[1]),
                      "actual_model_user_prompt_utf8_bytes": len(user_prompts[1].encode("utf-8")),
                      "original_tool_wrapper_in_model_messages": False,
                      "new_tool_calls": 0, "runtime_trace": events_c},
                "actual_model_calls": len(requests), "message_write_observations": write_calls,
                "final_stored_rows": after_c,
                "persisted_jsonl_equals_A_then_C_events": True,
                "A_trace_prefix_unchanged_during_C": True,
                "trace_sha256": sha_bytes(sink.read_bytes()),
            }
        finally:
            state.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    code = args.code.resolve()
    script = Path(__file__).resolve()
    script_hash = sha_bytes(script.read_bytes())
    sys.dont_write_bytecode = True
    if git(code, "rev-parse", "HEAD") != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        raise RuntimeError("Requires a clean disposable checkout at exact #505")
    before = source_hashes(code)
    tree = git(code, "rev-parse", "HEAD^{tree}")
    sys.path.insert(0, str(code))
    import pytest
    attempts = []
    with tempfile.TemporaryDirectory(prefix="nex-store-history-") as directory:
        with deny_network(pytest.MonkeyPatch, attempts):
            cases = [run_case(Path(directory), pytest.MonkeyPatch, fail_assistant=flag)
                     for flag in (False, True)]
    assert not attempts, attempts
    assert source_hashes(code) == before
    assert git(code, "rev-parse", "HEAD") == RUNTIME_HEAD
    assert not git(code, "status", "--porcelain")
    assert sha_bytes(script.read_bytes()) == script_hash
    result = {
        "artifact": "Chat reply assistant-store failure and next-turn history characterization",
        "runtime_head": RUNTIME_HEAD, "runtime_tree": tree,
        "retry_coverage_reviewed_at": REVIEWED_RETRY_TEST_HEAD,
        "script_sha256": script_hash, "runtime_source_sha256": before,
        "python_version": platform.python_version(), "cases_passed": len(cases), "cases": cases,
        "real_route_calls": 4, "real_tool_invocations": 2, "actual_model_calls": 4,
        "clean_runtime_before_and_after": True, "runtime_sources_unchanged": True,
        "network_connection_attempts": attempts,
        "network_observation_scope": "Python socket.connect/connect_ex/create_connection guarded during fixture execution",
        "reproduction_contract": "Semantic observations and exact-ID relationships reproduce; generated IDs/timestamps vary.",
        "claim_boundary": {
            "two_cases_use_separate_temporary_databases": True,
            "A_and_C_share_one_session_and_database_within_each_case": True,
            "assistant_failure_is_before_real_writer_delegation": True,
            "actual_SQLite_disk_or_commit_failure_reproduced": False,
            "all_non_targeted_writes_use_real_writer": True,
            "new_research_trace_events_written": False,
            "production_source_or_policy_changed": False,
            "persistence_remedy_selected": False,
            "real_model_uptake_measured": False,
            "native_browser_or_audio_executed": False,
            "ci_collected": False,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"cases_passed": len(cases), "real_route_calls": 4, "real_tool_invocations": 2,
                      "A_store_statuses": [case["A"]["assistant_store_status"] for case in cases],
                      "C_history_lines": [case["C"]["actual_model_request_history_lines"] for case in cases],
                      "output": str(args.output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
