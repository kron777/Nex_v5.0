#!/usr/bin/env python3
"""Three bounded GET/source-consumer controls; research artifact, not a CI test.

Two cases stop after A: real chat route/tool/writer with a fixed model reply,
paired with an assistant-only failure before Writer.write delegation. A third
case seeds one internal_ row through the real writer. Each case reads the real
GET /api/chat/recent and GET / in a Flask test client. The actual recent GET
bodies then feed unchanged JavaScript excerpts in an explicitly minimal Node
VM model. This is not native browser reload/session-restore evidence.

Requires the existing Python/pytest runtime dependencies and Node. Keep this
file beside exp_chat_recent_consumer_source_2026_11_30.cjs after retention.
Example:
  python exp_chat_recent_consumer_2026_11_30.py --code /tmp/fresh-505 \
    --workdir /tmp/fresh-recent-review --output /tmp/recent.results.json
--code must be a clean disposable exact-505 checkout; --workdir must be new.
"""
from __future__ import annotations

import argparse
import builtins
from contextlib import contextmanager
from dataclasses import asdict
import datetime
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys


RUNTIME_HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
MATCHING_MAIN_SNAPSHOT = "b0b1171dce7757daa20ce1f417de2530b789b6cc"
SOURCE_PINS = {
    "gui/server.py": "9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735",
    "gui/static/app.js": "8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768",
    "gui/templates/index.html": "d5860e0fc9f6d05ef8244f34de37bb1468e210acec8fac7436c525f3bd9bf8d3",
}
ROW_TS = 1_700_000_000
CLOCK_TS = ROW_TS + 10
SINCE_TS = CLOCK_TS - 60
INTERNAL_TS = ROW_TS + 5
GET_PATH = f"/api/chat/recent?since={SINCE_TS}"
ORDINARY_SESSION = "recent-consumer-ordinary"
INTERNAL_SESSION = "internal_recent_consumer_control"
PROMPT = "calculate 15 * 37"
REPLY = "The result is 555."
INTERNAL_TEXT = "Internal control message."
GET_FIELDS = {"id", "session_id", "role", "content", "register", "timestamp"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(code, *args):
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def check_sources(code):
    observed = {name: sha((code / name).read_bytes()) for name in SOURCE_PINS}
    if observed != SOURCE_PINS:
        raise RuntimeError(f"Production source pin mismatch: {observed}")
    return observed


class InitialChatLog(HTMLParser):
    def __init__(self):
        super().__init__()
        self.matches, self.depth, self.children, self.text = 0, 0, 0, ""

    def handle_starttag(self, tag, attrs):
        if dict(attrs).get("id") == "chat-log":
            self.matches += 1
            self.depth = 1
        elif self.depth:
            self.children += 1
            self.depth += 1

    def handle_endtag(self, tag):
        if self.depth:
            self.depth -= 1

    def handle_startendtag(self, tag, attrs):
        if self.depth:
            self.children += 1

    def handle_data(self, text):
        if self.depth:
            self.text += text

    def receipt(self):
        return {"matching_elements": self.matches, "child_elements": self.children, "text": self.text}


@contextmanager
def guard_connections(monkeypatch_type, attempts):
    def blocked_connect(sock, address):
        attempts.append({"method": "socket.connect", "family": int(sock.family), "address": repr(address)})
        raise AssertionError("Unexpected socket connection in isolated fixture")

    def blocked_connect_ex(sock, address):
        attempts.append({"method": "socket.connect_ex", "family": int(sock.family), "address": repr(address)})
        raise AssertionError("Unexpected socket connection in isolated fixture")

    def blocked_create(address, *args, **kwargs):
        attempts.append({"method": "socket.create_connection", "address": repr(address)})
        raise AssertionError("Unexpected socket connection in isolated fixture")

    with monkeypatch_type.context() as patch:
        patch.setattr(socket.socket, "connect", blocked_connect)
        patch.setattr(socket.socket, "connect_ex", blocked_connect_ex)
        patch.setattr(socket, "create_connection", blocked_create)
        yield


def run_case(workdir, monkeypatch_type, name):
    internal = name == "internal_positive"
    fail_assistant = name == "ordinary_assistant_insert_failure"
    folder = workdir / name
    data = folder / "data"
    logs = folder / "debug-logs"
    data.mkdir(parents=True)
    logs.mkdir()
    model_calls, tool_calls, writes, traces, redirected_logs = [], [], [], [], []
    with monkeypatch_type.context() as patch:
        for key in list(os.environ):
            if key.startswith("NEX5_"):
                patch.delenv(key, raising=False)
        patch.setenv("NEX5_DATA_DIR", str(data))
        patch.setenv("NEX5_ADMIN_HASH_FILE", str(data / "admin.argon2"))
        patch.setenv("NEX5_SPEECH_ENABLED", "false")
        patch.setenv("NEX5_TRACE_OVERLAY", "1")
        patch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
        patch.setenv("NEX5_TRACE_OVERLAY_PATH", str(folder / "chat-trace.jsonl"))
        import influence_trace
        import nex_config
        from gui import server
        from substrate import Reader, Writer, db_paths
        from substrate.init_db import init_all
        from theory_x.stage_capability.tool_caller import ToolCaller
        from theory_x.stage_capability.tools import ToolRegistry
        from voice.llm import VoiceClient

        # Confine the route's debug-log side effects to this fixture directory.
        def fixture_open(file, *args, **kwargs):
            if isinstance(file, (str, Path)) and str(file).startswith("/tmp/nex5_"):
                redirected_logs.append(str(file))
                file = logs / Path(file).name
            return builtins.open(file, *args, **kwargs)

        patch.setattr(server, "open", fixture_open, raising=False)
        patch.setattr(nex_config, "local_now", lambda: datetime.datetime(2026, 11, 30, 12, 0, 0))
        init_all()
        paths = db_paths()
        writers = {key: Writer(path, name=key) for key, path in paths.items()}
        readers = {key: Reader(path) for key, path in paths.items()}

        def model(_url, payload):
            assert not internal, "GET/internal-row control must not compose a reply"
            model_calls.append(payload)
            return {"choices": [{"message": {"content": REPLY}}]}

        real_new_trace = influence_trace.new_trace

        def capture_trace(*args, **kwargs):
            trace = real_new_trace(*args, **kwargs)
            traces.append(trace)
            return trace

        patch.setattr(influence_trace, "new_trace", capture_trace)
        server._working_memory_by_session.clear()
        state = server.AppState(writers=writers, readers=readers,
                                voice=VoiceClient(request_fn=model), now_fn=lambda: ROW_TS)
        registry = ToolRegistry(beliefs_reader=readers["beliefs"])
        real_execute = registry.execute

        def capture_execute(tool_name, **kwargs):
            result = real_execute(tool_name, **kwargs)
            tool_calls.append({"tool_name": tool_name, "kwargs": kwargs, "result": asdict(result)})
            return result

        patch.setattr(registry, "execute", capture_execute)
        state.tool_registry, state.tool_caller = registry, ToolCaller(registry)
        writer = writers["conversations"]
        writer.write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
                     (ORDINARY_SESSION, ROW_TS, 1))
        real_write = writer.write

        def controlled_write(sql, params=()):
            normalized = " ".join(sql.split())
            targeted = normalized.startswith("INSERT INTO messages ") and "VALUES (?, 'nex'," in normalized
            if targeted:
                assert params[0] == ORDINARY_SESSION and params[1] == REPLY
                record = {"assistant_insert_targeted": True, "delegated": False}
                writes.append(record)
                if fail_assistant:
                    record["injected_failure"] = "RuntimeError before real Writer.write delegation"
                    raise RuntimeError("fixture assistant INSERT failure before delegation")
                result = real_write(sql, params)
                record.update(delegated=True, row_id=result)
                return result
            return real_write(sql, params)

        try:
            client = server.create_app(state).test_client()
            with client.session_transaction() as session:
                session["chat_session_id"], session["admin"] = ORDINARY_SESSION, True
            post = None
            if internal:
                writer.write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
                             (INTERNAL_SESSION, ROW_TS, 0))
                writer.write("INSERT INTO messages (session_id, role, content, register, timestamp) VALUES (?, ?, ?, ?, ?)",
                             (INTERNAL_SESSION, "nex", INTERNAL_TEXT, "Analytical", INTERNAL_TS))
            else:
                patch.setattr(writer, "write", controlled_write)
                response = client.post("/api/chat", json={"prompt": PROMPT})
                payload = response.get_json()
                assert response.status_code == 200 and payload["text"] == REPLY
                assert payload["voice_ok"] is True and payload["tool_used"] == "python_exec"
                assert payload["session_id"] == ORDINARY_SESSION
                assert "assistant_store_status" not in payload and "assistant_message_id" not in payload
                assert len(model_calls) == len(tool_calls) == len(writes) == len(traces) == 1
                assert tool_calls[0]["kwargs"] == {"code": "print(15 * 37)"}
                assert tool_calls[0]["result"]["output"] == "555" and tool_calls[0]["result"]["success"]
                output = [event for event in traces[0].events if event["stage"] == "output" and event["event"] == "result"]
                assert len(output) == 1
                status = output[0]["metadata"]["assistant_store_status"]
                assert status == ("failed" if fail_assistant else "committed")
                post = {"status": response.status_code, "payload": payload, "assistant_store_status_from_trace": status,
                        "assistant_write_observation": writes[0], "tool_execution": tool_calls[0], "model_stub_calls": len(model_calls)}

            rows = [dict(row) for row in readers["conversations"].read(
                "SELECT id, session_id, role, content, register, timestamp, tool_used FROM messages ORDER BY id")]
            expected = [("nex", INTERNAL_TEXT, None)] if internal else [("user", PROMPT, None)]
            if not internal and not fail_assistant:
                expected.append(("nex", REPLY, "python_exec"))
            assert [(r["role"], r["content"], r["tool_used"]) for r in rows] == expected
            assert {r["session_id"] for r in rows} == {INTERNAL_SESSION if internal else ORDINARY_SESSION}
            assert {r["timestamp"] for r in rows} == {INTERNAL_TS if internal else ROW_TS}
            get_response = client.get(GET_PATH)
            assert get_response.status_code == 200
            body = get_response.get_data(as_text=True)
            get_payload = get_response.get_json()
            assert set(get_payload) == {"messages"}
            assert all(set(row) == GET_FIELDS for row in get_payload["messages"])
            # Equal timestamps do not imply an ordered user/assistant contract.
            assert sorted(get_payload["messages"], key=lambda r: r["id"]) == [
                {field: row[field] for field in GET_FIELDS} for row in rows]
            page = client.get("/")
            assert page.status_code == 200
            parser = InitialChatLog()
            parser.feed(page.get_data(as_text=True))
            initial_log = parser.receipt()
            assert initial_log == {"matching_elements": 1, "child_elements": 0, "text": ""}
            with client.session_transaction() as session:
                assert session["chat_session_id"] == ORDINARY_SESSION
            if internal:
                assert not model_calls and not tool_calls and not traces and not writes
            appended = [] if not internal else [{
                "tag": "div", "class_name": "chat-msg nex-msg",
                "inner_html": '<div class="who">nex</div><div class="text">Internal control message.</div><div class="chat-meta">(unprompted: Analytical)</div>',
            }]
            return {
                "case": name, "post_A": post, "stored_rows": rows,
                "get_path": GET_PATH, "get_status": get_response.status_code,
                "get_response_body": body, "get_response_body_sha256": sha(body.encode()),
                "get_payload": get_payload, "fresh_GET_page_status": page.status_code,
                "fresh_GET_page_sha256": sha(page.data), "initial_chat_log": initial_log,
                "same_flask_chat_session_after_GET_page": True,
                "clock_epoch_seconds": CLOCK_TS, "expected_initial_cursor": SINCE_TS,
                "expected_final_cursor": INTERNAL_TS if internal else ROW_TS,
                "expected_appended_elements": appended,
                "redirected_debug_log_paths": sorted(set(redirected_logs)),
            }
        finally:
            state.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    code, workdir = args.code.resolve(), args.workdir.resolve()
    if workdir.is_relative_to(code):
        raise RuntimeError("Evidence workdir must be outside the runtime checkout")
    if git(code, "rev-parse", "HEAD") != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        raise RuntimeError("Requires a clean disposable exact-505 checkout")
    before = check_sources(code)
    for relative, expected in SOURCE_PINS.items():
        blob = subprocess.check_output(["git", "-C", str(code), "show", f"{MATCHING_MAIN_SNAPSHOT}:{relative}"])
        assert sha(blob) == expected
    workdir.mkdir(parents=True, exist_ok=False)
    script = Path(__file__).resolve()
    node_script = script.with_name("exp_chat_recent_consumer_source_2026_11_30.cjs")
    script_hash, node_hash = sha(script.read_bytes()), sha(node_script.read_bytes())
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, str(code))
    import pytest
    attempts = []
    with guard_connections(pytest.MonkeyPatch, attempts):
        cases = [run_case(workdir, pytest.MonkeyPatch, name) for name in
                 ("ordinary_successful_store", "ordinary_assistant_insert_failure", "internal_positive")]
    assert not attempts
    node_input = workdir / "node-input.json"
    node_input.write_text(json.dumps({"cases": cases}, indent=2) + "\n")
    command = [args.node, str(node_script), str(code), str(node_input)]
    proc = subprocess.run(command, capture_output=True, text=True, timeout=30)
    (workdir / "node.stdout.json").write_text(proc.stdout)
    (workdir / "node.stderr.txt").write_text(proc.stderr)
    if proc.returncode:
        raise RuntimeError(f"Node source-consumer assertions failed: {proc.stderr}")
    node = json.loads(proc.stdout)
    assert node["source_sha256"] == before
    assert [case["case"] for case in node["cases"]] == [case["case"] for case in cases]
    assert [len(case["appended_elements"]) for case in node["cases"]] == [0, 0, 1]
    assert check_sources(code) == before and not git(code, "status", "--porcelain")
    assert sha(script.read_bytes()) == script_hash and sha(node_script.read_bytes()) == node_hash
    result = {
        "artifact": "Recent-chat GET and source-consumer characterization",
        "runtime_head": RUNTIME_HEAD, "matching_main_source_snapshot": MATCHING_MAIN_SNAPSHOT,
        "python_instrument_sha256": script_hash, "node_instrument_sha256": node_hash,
        "source_sha256_before": before, "source_sha256_after": check_sources(code),
        "python_version": platform.python_version(), "pytest_version": pytest.__version__,
        "cases_passed": len(cases), "cases": cases, "node_observer": node,
        "real_flask_client_calls": {"POST /api/chat": 2, "GET /api/chat/recent": 3, "GET /": 3},
        "real_tool_invocations": 2, "fixed_model_stub_invocations": 2,
        "browser_verified": False, "full_app_executed": False,
        "runtime_clean_before_and_after": True,
        "python_socket_connection_attempts": attempts,
        "network_observation_scope": "Python socket.connect/connect_ex/create_connection guarded during server fixtures; Node fetch transport is mocked, not system-wide network-monitored.",
        "claim_boundaries": [
            "Ordinary successful and failed stores are paired controls; neither ordinary session is appended by the inspected polling source.",
            "GET / is observed as server-rendered HTML with an empty chat-log, not as a native browser reload or session restore.",
            "The internal_ positive row proves the source polling callback, fetch/json path, and appendChat path run in the minimal model despite the source's silent catch.",
            "One callback per case is executed. Cursor movement is observed; same-timestamp late arrivals and LIMIT50 completeness are not tested.",
            "Equal-timestamp payload order is recorded but no tie-order contract is asserted.",
            "The assistant failure occurs before real writer delegation; SQLite/disk/commit ambiguity is not reproduced.",
            "No next-turn C request runs, no original storage/UI observer is changed, and no persistence or recovery policy is selected.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"cases_passed": len(cases), "GET_message_counts": [len(c["get_payload"]["messages"]) for c in cases],
                      "appended_element_counts": [len(c["appended_elements"]) for c in node["cases"]],
                      "final_cursors": [c["final_cursor"] for c in node["cases"]], "output": str(args.output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
