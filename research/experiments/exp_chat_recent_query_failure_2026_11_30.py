#!/usr/bin/env python3
"""Actual recent-query failure/restoration with unchanged source decisions.

Reuse the retained initial-window case-A corpus in canonical temporary storage:
rows at T-1, T, T+1 and T+60 precede initialization at virtual T+60; row 5 at
T+74 is committed after source-ready and before the first callback at T+75.
Compare successful polling with one exception at the exact recent-query Reader
delegation, then restore that Reader before a second callback at virtual T+90.

The adjacent Node observer executes pinned source excerpts with a mutable
virtual clock, minimal element model and request-owned response/body gates.
It transparently taps the ORIGINAL apiFetch promise and returns that same
promise; the binding is interposed, its source body is unchanged. The actual
non-OK rejection is observed separately from source json() invocation/consumption.

Each case also makes one observer-requested /api/errors/recent GET after both
polling callbacks. These diagnostic GETs are NOT source requests/JSON calls.
Real errors.record/_to_disk/lazy _disk_sink execute with their disk destination
redirected into evidence and isolated rings; original globals/logger state are
restored and fixture handlers are closed. Raw logging timestamps, tracebacks
and diagnostic bodies remain in the receipt. An explicit semantic projection
normalizes only that declared volatile error evidence across independent runs.
The app factory's persistent session-secret helper is replaced by a fixture
provider during each case, then restored; session initialization is not tested.

python exp_chat_recent_query_failure_2026_11_30.py --code /tmp/fresh-505 \
  --workdir /tmp/new-query-failure-evidence --output /tmp/new-query-failure.results.json

Requires a clean exact-505 checkout and new evidence/output paths outside it.
Output refusals precede fixture setup; final receipt creation is exclusive.
No production files, actual browser, live outage, native timer or automatic
retry guarantee are involved. The second callback is explicitly dispatched.
"""
from __future__ import annotations

import argparse
from collections import deque
import copy
import logging
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import selectors
import subprocess
import sys
import time


RUNTIME_HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
SOURCE_PINS = {
    "gui/server.py": "9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735",
    "gui/static/app.js": "8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768",
    "gui/templates/index.html": "d5860e0fc9f6d05ef8244f34de37bb1468e210acec8fac7436c525f3bd9bf8d3",
    "substrate/reader.py": "e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824",
    "substrate/writer.py": "20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0",
    "substrate/init_db.py": "6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d",
    "substrate/schema/conversations.sql": "e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b",
    "substrate/paths.py": "964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b",
    "errors.py": "86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf",
}
T = 1_700_000_000
CLOCK_TS = T + 60
INITIAL_CURSOR = T
SESSION = "internal_fixture"
OFFSETS = (-1, 0, 1, 60, 74)
RECENT_SQL = ("SELECT id, session_id, role, content, register, timestamp "
              "FROM messages WHERE timestamp > ? ORDER BY timestamp DESC LIMIT 50")
FAULT_MESSAGE = "research fixture: one exact recent-query delegation fails"
CONTROLS = (
    {"name": "successful_baseline", "inject_first_query_failure": False,
     "expected_statuses": [200, 200], "expected_request_cursors": [T, T + 74],
     "expected_ids": [[5, 4, 3], []], "expected_source_json_calls": [1, 1],
     "expected_cumulative_appends": [3, 3], "expected_new_appends": [3, 0],
     "expected_cursors": [T + 74, T + 74]},
    {"name": "failed_query_then_restored", "inject_first_query_failure": True,
     "expected_statuses": [500, 200], "expected_request_cursors": [T, T],
     "expected_ids": [[], [5, 4, 3]], "expected_source_json_calls": [0, 1],
     "expected_cumulative_appends": [0, 3], "expected_new_appends": [0, 3],
     "expected_cursors": [T, T + 74]},
)
EXCERPT_MARKERS = (
    ("async function apiFetch(url, options = {}) {", "function esc(s) {"),
    ("function esc(s) {", "function fmtTs(sec) {"),
    ("function appendChat(role, text, meta) {", "function streamIntoDiv("),
    ("let lastChatTs = ", "// ── Read aloud"),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(code, *args):
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def verify_sources(code):
    actual = {name: sha((code / name).read_bytes()) for name in SOURCE_PINS}
    if actual != SOURCE_PINS:
        raise RuntimeError(f"Production source pin mismatch: {actual}")
    return actual


def excerpt_receipts(code):
    source = (code / "gui/static/app.js").read_text(encoding="utf-8")
    out = []
    for start, end in EXCERPT_MARKERS:
        assert source.count(start) == 1
        a = source.index(start)
        b = source.index(end, a + len(start))
        out.append({"sha256": sha(source[a:b].encode()),
                    "start_line": source[:a].count("\n") + 1,
                    "end_line": source[:b].count("\n")})
    return out


class JsonlBridge:
    """Bounded binary framing; transcripts retain every command/checkpoint."""
    def __init__(self, command, folder):
        self.folder = folder
        self.stderr = (folder / "node.stderr.txt").open("wb")
        self.to_node = (folder / "to_node.jsonl").open("wb")
        self.from_node = (folder / "from_node.jsonl").open("wb")
        env = dict(os.environ)
        env.pop("NODE_OPTIONS", None)
        self.process = subprocess.Popen(command, cwd=folder, env=env, stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=self.stderr, bufsize=0)
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.process.stdout, selectors.EVENT_READ)
        self.buffer = b""
        self.closed = False

    def send(self, value):
        raw = (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
        self.to_node.write(raw)
        self.to_node.flush()
        self.process.stdin.write(raw)
        self.process.stdin.flush()

    def receive(self, kind, callback=None, request_id=None, timeout=20):
        deadline = time.monotonic() + timeout
        while b"\n" not in self.buffer:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not self.selector.select(remaining):
                raise TimeoutError("Timed out waiting for Node JSONL checkpoint: " + kind)
            chunk = os.read(self.process.stdout.fileno(), 65536)
            if not chunk:
                raise RuntimeError("Node ended before its checkpoint: " +
                                   (self.folder / "node.stderr.txt").read_text())
            self.buffer += chunk
        raw, self.buffer = self.buffer.split(b"\n", 1)
        self.from_node.write(raw + b"\n")
        self.from_node.flush()
        message = json.loads(raw)
        assert message.get("kind") != "fatal", message
        assert message["kind"] == kind, message
        if callback is not None:
            assert message["callback_id"] == callback, message
        if request_id is not None:
            assert message["request_id"] == request_id, message
        return message

    def finish(self):
        self.send({"kind": "finish"})
        receipt = self.receive("finished")
        self.process.stdin.close()
        returncode = self.process.wait(timeout=5)
        assert returncode == 0
        trailing = self.buffer + self.process.stdout.read()
        assert trailing == b"", trailing
        stderr = (self.folder / "node.stderr.txt").read_bytes()
        assert stderr == b"", stderr
        return {"receipt": receipt, "process_exitcode": returncode,
                "trailing_stdout_bytes": len(trailing), "stderr_bytes": len(stderr)}

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=3)
        self.selector.close()
        for stream in (self.process.stdin, self.process.stdout, self.stderr,
                       self.to_node, self.from_node):
            if stream and not stream.closed:
                stream.close()
        self.closed = True


def runtime_snapshot(code):
    """Include ignored files and directory/symlink names, not merely git status."""
    snapshot = {}
    for path in sorted(code.rglob("*")):
        relative = path.relative_to(code).as_posix()
        if path.is_symlink():
            snapshot[relative] = {"kind": "symlink", "target": os.readlink(path)}
        elif path.is_file():
            snapshot[relative] = {"kind": "file", "sha256": sha(path.read_bytes())}
        elif path.is_dir():
            snapshot[relative] = {"kind": "directory"}
        else:
            raise AssertionError("Unexpected runtime filesystem entry: " + relative)
    return snapshot


class IsolatedErrorChannel:
    """Exercise the real channel/sink while keeping its writes in evidence."""
    def __init__(self, channel, folder):
        self.channel, self.folder = channel, folder
        self.log_dir = folder / "error-channel"
        self.log_path = self.log_dir / "errors.log"
        self.receipt = {
            "record_and_disk_functions_execute_original_code": True,
            "substitutions": ["Per-case _LOG_DIR/_LOG_PATH under evidence",
                              "Fresh same-capacity real deque ring instances",
                              "Fresh lazy _disk/_disk_failed state, restored afterward"],
            "disk_destination_relative_to_case": "error-channel/errors.log",
            "named_logger_configuration_restored": False,
            "channel_globals_restored_by_identity": False,
            "fixture_handlers_closed": False,
        }

    def __enter__(self):
        channel = self.channel
        names = ("_LOG_DIR", "_LOG_PATH", "_disk", "_disk_failed", "_events", "_errors")
        self.original = {name: getattr(channel, name) for name in names}
        self.functions = {name: getattr(channel, name) for name in ("record", "_to_disk", "_disk_sink", "recent")}
        self.logger = logging.getLogger("nex5._error_channel_disk")
        self.old_handlers = self.logger.handlers
        self.old_level, self.old_propagate = self.logger.level, self.logger.propagate
        channel._LOG_DIR, channel._LOG_PATH = str(self.log_dir), str(self.log_path)
        channel._disk, channel._disk_failed = None, False
        channel._events = deque(maxlen=self.original["_events"].maxlen)
        channel._errors = deque(maxlen=self.original["_errors"].maxlen)
        assert self.events() == []
        return self

    def events(self):
        return [event.to_dict() for event in self.channel.recent(limit=500)]

    def observe_disk(self):
        handlers = list(self.channel._disk.handlers) if self.channel._disk is not None else []
        for handler in handlers:
            handler.flush()
            assert Path(handler.baseFilename).resolve() == self.log_path.resolve()
        raw = self.log_path.read_bytes() if self.log_path.exists() else b""
        return {"exists": self.log_path.exists(), "relative_path": "error-channel/errors.log",
                "raw_text": raw.decode("utf-8"), "raw_sha256": sha(raw),
                "handler_count": len(handlers), "lazy_sink_failed": self.channel._disk_failed}

    def __exit__(self, exc_type, exc, tb):
        new_handlers = [handler for handler in self.logger.handlers if handler not in self.old_handlers]
        try:
            for handler in new_handlers:
                handler.flush()
                handler.close()
        finally:
            self.logger.handlers = self.old_handlers
            self.logger.setLevel(self.old_level)
            self.logger.propagate = self.old_propagate
            for name, value in self.original.items():
                setattr(self.channel, name, value)
        assert self.logger.handlers is self.old_handlers
        assert self.logger.level == self.old_level and self.logger.propagate == self.old_propagate
        assert all(getattr(self.channel, name) is value for name, value in self.original.items())
        assert all(getattr(self.channel, name) is value for name, value in self.functions.items())
        assert all(handler._closed and getattr(handler, "stream", None) is None for handler in new_handlers)
        self.receipt.update({"named_logger_configuration_restored": True,
                             "channel_globals_restored_by_identity": True,
                             "original_function_identities_preserved": True,
                             "fixture_handlers_created_and_closed": len(new_handlers),
                             "fixture_handlers_closed": True,
                             "prior_handlers_closed_by_fixture": 0})
        return False


def expected_elements(pairs):
    return [{"model_element_id": index, "created_by_callback": callback, "tag": "div",
             "class_name": "chat-msg nex-msg",
             "inner_html": f'<div class="who">nex</div><div class="text">row-{row_id}</div><div class="chat-meta">(unprompted: fixture)</div>'}
            for index, (callback, row_id) in enumerate(pairs, 1)]


def run_case(code, workdir, node_script, node_binary, node_hash, control, monkeypatch_type):
    folder = workdir / control["name"]
    data = folder / "data"
    data.mkdir(parents=True)
    model_calls, tool_calls, flask_calls = [], [], []
    bridge, result, state = None, None, None
    with monkeypatch_type.context() as patch:
        for key in list(os.environ):
            if key.startswith("NEX5_"):
                patch.delenv(key, raising=False)
        patch.setenv("NEX5_DATA_DIR", str(data))
        patch.setenv("NEX5_ADMIN_HASH_FILE", str(data / "admin.argon2"))
        patch.setenv("NEX5_SPEECH_ENABLED", "false")
        patch.setenv("NEX5_TRACE_OVERLAY", "0")
        import errors as channel
        with IsolatedErrorChannel(channel, folder) as error_scope:
            # Sink containment precedes imports which could record errors.
            from flask import request
            import gui.server as server_module
            from gui.server import AppState, create_app
            from substrate import Reader, Writer, db_paths
            from substrate.init_db import init_all
            from theory_x.stage_capability.tools import ToolRegistry
            from voice.llm import VoiceClient

            def forbidden_model(url, payload):
                model_calls.append({"url": url})
                raise AssertionError("GET-only fixture must not compose a reply")

            def forbidden_tool(registry, tool_name, **kwargs):
                tool_calls.append({"tool_name": tool_name})
                raise AssertionError("GET-only fixture must not execute a tool")

            patch.setattr(ToolRegistry, "execute", forbidden_tool)
            original_ensure_secret = server_module._ensure_secret
            secret_provider_calls = []
            fixture_secret = b"research-query-failure-fixture-only"

            def fixture_session_secret():
                secret_provider_calls.append("create_app")
                return fixture_secret

            patch.setattr(server_module, "_ensure_secret", fixture_session_secret)
            init_all()
            paths = db_paths()
            assert all(Path(path).resolve().is_relative_to(data.resolve()) for path in paths.values())
            writers = {key: Writer(path, name=key) for key, path in paths.items()}
            readers = {key: Reader(path) for key, path in paths.items()}
            state = AppState(writers=writers, readers=readers,
                             voice=VoiceClient(request_fn=forbidden_model), now_fn=lambda: T)
            writer, reader = writers["conversations"], readers["conversations"]
            original_read = reader.read
            original_read_function, original_read_code = original_read.__func__, original_read.__func__.__code__
            wrapper_calls, fault_calls = [], []
            restoration = None
            injected_exception = RuntimeError(FAULT_MESSAGE)

            def rows():
                return [dict(row) for row in reader.read(
                    "SELECT id, session_id, role, content, register, timestamp FROM messages ORDER BY id")]

            def fail_exact_query_once(sql, params=()):
                matched = sql == RECENT_SQL
                call = {"sql": sql, "params": list(params), "exact_recent_query_match": matched}
                wrapper_calls.append(call)
                if matched:
                    assert not fault_calls, "The exact-query failure must happen once"
                    call.update({"delegated_to_canonical_Reader": False,
                                 "injected_exception_type": type(injected_exception).__name__,
                                 "injected_exception_message": str(injected_exception)})
                    fault_calls.append(call)
                    raise injected_exception
                values = original_read(sql, params)
                call.update({"delegated_to_canonical_Reader": True,
                             "returned_message_ids": [row["id"] for row in values]})
                return values

            def restore_reader():
                reader.read = original_read
                assert reader.read is original_read and reader.read.__self__ is reader
                assert reader.read.__func__ is original_read_function
                assert reader.read.__func__.__code__ is original_read_code
                assert type(reader).read is original_read_function
                return {"captured_bound_method_identity_restored": True,
                        "same_reader_receiver": True, "same_function_and_code_identity": True,
                        "Reader_class_method_unchanged": True}

            try:
                assert rows() == [] and error_scope.events() == []
                writer.write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)", (SESSION, T, 0))
                commits = []

                def commit_row(index):
                    offset = OFFSETS[index - 1]
                    row_id = writer.write(
                        "INSERT INTO messages (session_id, role, content, register, timestamp) VALUES (?, ?, ?, ?, ?)",
                        (SESSION, "nex", f"row-{index}", "fixture", T + offset))
                    expected = {"id": row_id, "session_id": SESSION, "role": "nex",
                                "content": f"row-{index}", "register": "fixture", "timestamp": T + offset}
                    assert row_id == index
                    visible = reader.read_one(
                        "SELECT id, session_id, role, content, register, timestamp FROM messages WHERE id=?", (row_id,))
                    assert visible is not None and dict(visible) == expected
                    commit = {"writer_returned_row_id": row_id, "reader_confirmed_row": expected}
                    commits.append(commit)
                    return commit

                for index in range(1, 5):
                    commit_row(index)
                four_rows = rows()
                assert len(four_rows) == 4 and error_scope.events() == []
                app = create_app(state)
                assert app.secret_key == fixture_secret and secret_provider_calls == ["create_app"]

                @app.before_request
                def observe_http_request():
                    role = "polling_source" if request.path == "/api/chat/recent" else "observer_diagnostic"
                    flask_calls.append({"method": request.method, "path": request.full_path,
                                        "traffic_role": role})
                    assert request.method == "GET"
                    assert request.path in ("/api/chat/recent", "/api/errors/recent")

                client = app.test_client()
                bridge = JsonlBridge([node_binary, str(node_script), str(code), control["name"], str(CLOCK_TS)], folder)
                ready = bridge.receive("ready")
                assert ready["case"] == control["name"] and ready["initial_cursor"] == INITIAL_CURSOR
                assert ready["interval_ms"] == 15000 and ready["vm_contexts_created"] == 1
                assert ready["source_sha256"] == SOURCE_PINS and ready["node_instrument_sha256"] == node_hash
                assert ready["initial_snapshot"]["cursor"] == T
                assert ready["initial_snapshot"]["virtual_clock_epoch_seconds"] == T + 60
                assert ready["initial_snapshot"]["appended_elements"] == []
                assert ready["initial_snapshot"]["callback_count"] == ready["initial_snapshot"]["fetch_count"] == 0
                assert rows() == four_rows and len(flask_calls) == 0 and error_scope.events() == []
                clocks, held, starts, polls, append_pairs = [], [], [], [], []

                def set_clock(epoch):
                    bridge.send({"kind": "clock", "epoch_seconds": epoch})
                    receipt = bridge.receive("clock_set")
                    assert receipt["after"] == epoch and receipt["snapshot"]["virtual_clock_epoch_seconds"] == epoch
                    assert receipt["snapshot"]["pending_fetch_request_ids"] == []
                    assert receipt["snapshot"]["pending_json_request_ids"] == []
                    clocks.append(receipt)
                    return receipt

                def checkpoint(label):
                    bridge.send({"kind": "checkpoint", "label": label})
                    point = bridge.receive("checkpoint")
                    assert point["case"] == control["name"] and point["label"] == label
                    assert not point["violations"]
                    held.append(point)
                    return point

                clock_before_late = set_clock(T + 74)
                assert clock_before_late["snapshot"]["cursor"] == T and clock_before_late["snapshot"]["fetch_count"] == 0
                late_commit = commit_row(5)
                all_rows = rows()
                assert len(all_rows) == 5 and all_rows == [item["reader_confirmed_row"] for item in commits]
                after_late = checkpoint("late_row_committed_after_ready_before_first_callback")
                assert after_late["snapshot"]["callback_count"] == after_late["snapshot"]["fetch_count"] == 0
                assert after_late["snapshot"]["cursor"] == T and after_late["snapshot"]["virtual_clock_epoch_seconds"] == T + 74
                if control["inject_first_query_failure"]:
                    reader.read = fail_exact_query_once

                for callback, epoch in ((1, T + 75), (2, T + 90)):
                    clock_set = set_clock(epoch)
                    before_callback = rows()
                    assert before_callback == all_rows
                    if callback == 2:
                        assert len(polls) == 1 and polls[0]["completed_callback"]["callback_completed"]
                        if control["inject_first_query_failure"]:
                            assert reader.read is original_read and restoration is not None
                    bridge.send({"kind": "start", "callback_id": callback})
                    started = bridge.receive("callback_started", callback)
                    request_generated = bridge.receive("get_request", callback, callback)
                    pending = bridge.receive("callback_pending", callback, callback)
                    assert started["event_seq"] < request_generated["event_seq"] < pending["event_seq"]
                    assert request_generated["url"] == f"/api/chat/recent?since={control['expected_request_cursors'][callback - 1]}"
                    assert request_generated["method"] == "GET"
                    assert pending["snapshot"]["virtual_clock_epoch_seconds"] == epoch
                    assert pending["snapshot"]["pending_fetch_request_ids"] == [callback]
                    error_count_before = len(error_scope.events())
                    response = client.get(request_generated["url"])
                    raw_body = response.get_data()
                    body_text = raw_body.decode("utf-8")
                    payload = response.get_json()
                    assert json.loads(body_text) == payload and body_text.encode() == raw_body
                    status = response.status_code
                    assert status == control["expected_statuses"][callback - 1]
                    if status == 500:
                        assert payload == {"error": FAULT_MESSAGE}
                        assert len(fault_calls) == 1 and fault_calls[0]["params"] == [T]
                        actual_ids = []  # Error payload contains no messages; this is not source JSON consumption.
                        assert len(error_scope.events()) == error_count_before + 1
                    else:
                        assert set(payload) == {"messages"}
                        actual_ids = [row["id"] for row in payload["messages"]]
                        expected_rows = [all_rows[row_id - 1] for row_id in control["expected_ids"][callback - 1]]
                        assert payload["messages"] == expected_rows
                        assert len(error_scope.events()) == error_count_before
                    assert actual_ids == control["expected_ids"][callback - 1]
                    assert rows() == all_rows
                    assert flask_calls[-1] == {"method": "GET", "path": request_generated["url"], "traffic_role": "polling_source"}
                    (folder / f"poll_{callback}.response.json").write_bytes(raw_body)
                    body_hash = sha(raw_body)
                    bridge.send({"kind": "release_response", "request_id": callback,
                                 "status": status, "body_sha256": body_hash})
                    available = bridge.receive("response_available", callback, callback)
                    gates = {"response_available": available}
                    json_before = pending["snapshot"]["json_call_count"]
                    consumed_before = pending["snapshot"]["json_consumption_count"]
                    assert available["snapshot"]["json_call_count"] == json_before
                    assert available["snapshot"]["json_consumption_count"] == consumed_before
                    if status == 200:
                        json_requested = bridge.receive("json_requested", callback, callback)
                        assert json_requested["snapshot"]["pending_json_request_ids"] == [callback]
                        assert json_requested["snapshot"]["json_call_count"] == json_before + 1
                        assert json_requested["snapshot"]["json_consumption_count"] == consumed_before
                        bridge.send({"kind": "release_body", "request_id": callback,
                                     "body": body_text, "body_sha256": body_hash})
                        body_released = bridge.receive("body_released", callback, callback)
                        consumed = bridge.receive("body_consumed", callback, callback)
                        assert available["event_seq"] < json_requested["event_seq"] < body_released["event_seq"] < consumed["event_seq"]
                        assert consumed["body_sha256"] == body_hash and consumed["returned_message_ids"] == actual_ids
                        assert consumed["snapshot"]["json_consumption_count"] == consumed_before + 1
                        gates.update({"json_requested": json_requested, "body_released": body_released,
                                      "source_body_consumed": consumed})
                    settled = bridge.receive("api_fetch_settled", callback)
                    done = bridge.receive("callback_done", callback)
                    assert available["event_seq"] < settled["event_seq"] < done["event_seq"]
                    assert done["callback_completed"] and not done["violations"]
                    assert done["response_status"] == status
                    assert done["own_json_call_count"] == done["own_json_consumption_count"] == control["expected_source_json_calls"][callback - 1]
                    assert done["request"] == {"request_id": callback, "callback_id": callback, "method": "GET", "url": request_generated["url"]}
                    expected_outcome = "fulfilled" if status == 200 else "rejected"
                    assert settled["outcome"] == done["api_fetch_settlement"]["outcome"] == expected_outcome
                    if status == 500:
                        assert settled["vm_realm_Error"] and settled["exception_name"] == "Error"
                        assert settled["exception_message"] == request_generated["url"] + " → 500"
                        assert done["consumed_response"] is None
                        assert done["snapshot"]["json_call_count"] == json_before
                        assert done["snapshot"]["json_consumption_count"] == consumed_before
                        assert callback not in done["snapshot"]["released_body_request_ids"]
                    else:
                        assert settled["returned_message_ids"] == actual_ids
                        assert done["consumed_response"] == {"request_id": callback, "callback_id": callback,
                                                             "body_sha256": body_hash, "returned_message_ids": actual_ids}
                        append_pairs.extend((callback, row_id) for row_id in actual_ids)
                    snap = done["snapshot"]
                    assert snap["appended_elements"] == expected_elements(append_pairs)
                    assert snap["cursor"] == control["expected_cursors"][callback - 1]
                    assert snap["append_count"] == control["expected_cumulative_appends"][callback - 1]
                    assert done["append_delta_since_previous_completion"] == control["expected_new_appends"][callback - 1]
                    assert snap["created_element_count"] == snap["append_count"]
                    assert snap["document_lookups"] == [{"callback_id": owner, "id": "chat-log"} for owner, row_id in append_pairs]
                    assert snap["callback_completion_order"] == list(range(1, callback + 1))
                    assert snap["active_callback_ids"] == snap["pending_fetch_request_ids"] == snap["pending_json_request_ids"] == []
                    assert rows() == all_rows
                    starts.append({"clock_set": clock_set, "started": started, "pending": pending})
                    polls.append({"callback_id": callback, "virtual_clock_epoch_seconds": epoch,
                                  "source_request": request_generated, "status": status,
                                  "content_type": response.content_type, "actual_response_body": body_text,
                                  "actual_response_body_sha256": body_hash, "python_inspected_payload": payload,
                                  "response_message_ids": actual_ids,
                                  "virtual_returned_row_ages_seconds": {str(row_id): epoch - all_rows[row_id - 1]["timestamp"] for row_id in actual_ids},
                                  "source_body_released_and_consumed": status == 200,
                                  "response_body_gates": gates, "api_fetch_settlement": settled,
                                  "completed_callback": done,
                                  "database_rows_before_callback": before_callback,
                                  "database_rows_after_callback": rows(),
                                  "error_ring_count_before_GET": error_count_before,
                                  "error_ring_count_after_GET": len(error_scope.events())})
                    if callback == 1 and control["inject_first_query_failure"]:
                        restoration = restore_reader()
                        restoration["after_completed_callback_id"] = 1
                        restoration["before_next_callback_id"] = 2
                        assert rows() == all_rows
                terminal = bridge.finish()
                final_node = terminal["receipt"]
                assert final_node["source_sha256"] == SOURCE_PINS and final_node["executed_excerpts"] == excerpt_receipts(code)
                assert final_node["node_instrument_sha256"] == node_hash and final_node["vm_contexts_created"] == 1
                assert final_node["final_snapshot"] == polls[-1]["completed_callback"]["snapshot"]
                assert not final_node["violations"]
                assert final_node["clock_changes"] == [{"before": T + 60, "after": T + 74},
                                                       {"before": T + 74, "after": T + 75},
                                                       {"before": T + 75, "after": T + 90}]
                last = final_node["final_snapshot"]
                assert last["callback_count"] == last["fetch_count"] == last["completed_callback_count"] == 2
                assert last["json_call_count"] == last["json_consumption_count"] == sum(control["expected_source_json_calls"])
                assert last["api_call_count"] == last["api_settlement_count"] == 2
                assert len(flask_calls) == 2 and all(call["traffic_role"] == "polling_source" for call in flask_calls)
                expected_error_count = int(control["inject_first_query_failure"])
                events = error_scope.events()
                assert len(events) == len(fault_calls) == expected_error_count
                if expected_error_count:
                    event = events[0]
                    assert event["source"] == "gui.server" and event["level"] == "ERROR"
                    assert event["message"] == "chat recent read failed: " + FAULT_MESSAGE
                    assert type(event["timestamp"]) is int and event["timestamp"] > 0
                    assert "RuntimeError: " + FAULT_MESSAGE in event["traceback"]
                    assert "fail_exact_query_once" in event["traceback"]
                diagnostic = client.get("/api/errors/recent")
                diagnostic_raw = diagnostic.get_data()
                diagnostic_payload = diagnostic.get_json()
                assert diagnostic.status_code == 200 and diagnostic_payload == {"events": events}
                assert json.loads(diagnostic_raw) == diagnostic_payload
                (folder / "diagnostic_errors.response.json").write_bytes(diagnostic_raw)
                assert flask_calls[-1] == {"method": "GET", "path": "/api/errors/recent?", "traffic_role": "observer_diagnostic"}
                assert error_scope.events() == events and rows() == all_rows
                disk = error_scope.observe_disk()
                assert not disk["lazy_sink_failed"]
                assert disk["exists"] == bool(expected_error_count)
                assert disk["handler_count"] == expected_error_count
                if expected_error_count:
                    assert disk["raw_text"].count("ERROR gui.server chat recent read failed: " + FAULT_MESSAGE) == 1
                    assert "RuntimeError: " + FAULT_MESSAGE in disk["raw_text"]
                else:
                    assert disk["raw_text"] == ""
                assert not model_calls and not tool_calls
                assert len(flask_calls) == 3 and all(call["method"] == "GET" for call in flask_calls)
                result = {
                    "case": control["name"], "control": control,
                    "initialization_ready": {"node_ready": ready, "database_rows_at_ready": four_rows},
                    "message_commits": commits,
                    "late_commit_ordering": {"clock_ack_before_commit": clock_before_late,
                                              "real_writer_and_reader_receipt": late_commit,
                                              "checkpoint_after_commit": after_late},
                    "callback_starts": starts, "polls": polls, "node_terminal": terminal,
                    "observer_checkpoints": held, "database_rows_final": rows(),
                    "query_wrapper": {"installed": control["inject_first_query_failure"],
                                      "calls": wrapper_calls, "exact_query_failure_count": len(fault_calls),
                                      "injected_exception_type": type(injected_exception).__name__ if fault_calls else None,
                                      "original_bound_read_restoration": restoration},
                    "error_channel": {"raw_events": events, "disk": disk, "isolation": error_scope.receipt},
                    "session_secret_boundary": {"fixture_provider_calls": len(secret_provider_calls),
                                                "persistent_helper_substituted": True,
                                                "session_initialization_tested": False,
                                                "original_helper_binding_restored": False},
                    "diagnostic_GET": {"observer_requested": True, "source_requested": False,
                                       "path": "/api/errors/recent", "status": diagnostic.status_code,
                                       "content_type": diagnostic.content_type,
                                       "body": diagnostic_raw.decode("utf-8"), "body_sha256": sha(diagnostic_raw),
                                       "payload": diagnostic_payload,
                                       "payload_events_equal_actual_ring": diagnostic_payload["events"] == events},
                    "actual_flask_requests": flask_calls,
                    "actual_polling_GET_calls": sum(call["traffic_role"] == "polling_source" for call in flask_calls),
                    "actual_diagnostic_GET_calls": sum(call["traffic_role"] == "observer_diagnostic" for call in flask_calls),
                    "actual_GET_calls": sum(call["method"] == "GET" for call in flask_calls),
                    "chat_POST_calls": sum(call["method"] == "POST" for call in flask_calls),
                    "model_request_fn_calls": len(model_calls), "tool_registry_execute_calls": len(tool_calls),
                }
            finally:
                if control["inject_first_query_failure"]:
                    restore_reader()
                if bridge is not None:
                    bridge.close()
                if state is not None:
                    close_report = state.close()
                    assert close_report["success"], close_report
                    if result is not None:
                        result["state_closed_successfully"] = True
                        result["bridge_closed_successfully"] = bridge.closed
                        assert error_scope.events() == result["error_channel"]["raw_events"]
                        assert error_scope.observe_disk() == result["error_channel"]["disk"]
    assert result is not None
    assert result["error_channel"]["isolation"]["channel_globals_restored_by_identity"]
    assert server_module._ensure_secret is original_ensure_secret
    result["session_secret_boundary"]["original_helper_binding_restored"] = True
    return result


def semantic_projection(result, code, script):
    """Normalize only raw error-channel/diagnostic wall-clock and path fields."""
    projection = copy.deepcopy(result)

    def normalize_text(text):
        return text.replace(str(code), "<RUNTIME>").replace(str(script), "<INSTRUMENT>")

    def normalize_event(event):
        event = copy.deepcopy(event)
        assert type(event["timestamp"]) is int and event["timestamp"] > 0
        event["timestamp"] = "<OBSERVED_WALL_CLOCK_INTEGER>"
        if event["traceback"] is not None:
            event["traceback"] = normalize_text(event["traceback"])
        return event

    for case in projection["cases"]:
        case["error_channel"]["raw_events"] = [normalize_event(event) for event in case["error_channel"]["raw_events"]]
        disk = case["error_channel"]["disk"]
        normalized_disk = re.sub(r"(?m)^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2} ",
                                 "<OBSERVED_LOG_WALL_CLOCK> ", normalize_text(disk.pop("raw_text")))
        disk.pop("raw_sha256")
        disk["normalized_text"] = normalized_disk
        disk["normalized_text_sha256"] = sha(normalized_disk.encode())
        diagnostic = case["diagnostic_GET"]
        diagnostic.pop("body")
        diagnostic.pop("body_sha256")
        diagnostic["payload"]["events"] = [normalize_event(event) for event in diagnostic["payload"]["events"]]
    return projection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    code, workdir, output = args.code.resolve(), args.workdir.resolve(), args.output.resolve()
    problem = None
    if output == code or output.is_relative_to(code):
        problem = "output_inside_runtime"
    elif args.output.exists() or args.output.is_symlink() or output.exists():
        problem = "output_already_exists_or_symlink"
    elif workdir == code or workdir.is_relative_to(code):
        problem = "workdir_inside_runtime"
    elif args.workdir.exists() or args.workdir.is_symlink() or workdir.exists():
        problem = "workdir_already_exists_or_symlink"
    elif workdir == output or workdir.is_relative_to(output):
        problem = "output_would_be_evidence_directory"
    if problem:
        print(json.dumps({"exitcode": 3, "abort_reason": "unsafe_output_or_workdir",
                          "detail": problem, "receipt_written": False}, sort_keys=True))
        return 3
    if git(code, "rev-parse", "HEAD") != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        raise RuntimeError("Requires a clean disposable exact-505 checkout")
    before = verify_sources(code)
    runtime_before = runtime_snapshot(code)
    script = Path(__file__).resolve()
    node_script = script.with_name("exp_chat_recent_query_failure_source_2026_11_30.cjs")
    python_hash, node_hash = sha(script.read_bytes()), sha(node_script.read_bytes())
    workdir.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, str(code))
    import pytest
    cases = [run_case(code, workdir, node_script, args.node, node_hash, control, pytest.MonkeyPatch)
             for control in CONTROLS]
    after = verify_sources(code)
    runtime_after = runtime_snapshot(code)
    assert before == after and not git(code, "status", "--porcelain")
    assert runtime_before == runtime_after, "Runtime files/ignored paths changed"
    assert sha(script.read_bytes()) == python_hash and sha(node_script.read_bytes()) == node_hash
    result = {
        "artifact": "Actual recent-query failure/restoration with existing error-record reader",
        "runtime_head": RUNTIME_HEAD, "runtime_tree": git(code, "rev-parse", "HEAD^{tree}"),
        "python_instrument_sha256": python_hash, "node_instrument_sha256": node_hash,
        "source_sha256_before": before, "source_sha256_after": after,
        "python_version": platform.python_version(), "pytest_version": pytest.__version__,
        "T": T, "initial_clock_epoch_seconds": CLOCK_TS, "initial_cursor": INITIAL_CURSOR,
        "corpus_message_offsets": list(OFFSETS), "control_inventory": list(CONTROLS),
        "cases_passed": len(cases), "cases": cases,
        "actual_polling_GET_calls": sum(case["actual_polling_GET_calls"] for case in cases),
        "actual_diagnostic_GET_calls": sum(case["actual_diagnostic_GET_calls"] for case in cases),
        "actual_GET_calls": sum(case["actual_GET_calls"] for case in cases),
        "chat_POST_calls": sum(case["chat_POST_calls"] for case in cases),
        "model_request_fn_calls": sum(case["model_request_fn_calls"] for case in cases),
        "tool_registry_execute_calls": sum(case["tool_registry_execute_calls"] for case in cases),
        "runtime_integrity": {"tracked_checkout_clean_before_and_after": True,
                              "all_files_directories_and_symlinks_unchanged_including_ignored": True,
                              "regular_files_checked": sum(entry["kind"] == "file" for entry in runtime_before.values()),
                              "filesystem_entries_checked": len(runtime_before),
                              "runtime_error_log_paths_before": [name for name in runtime_before if name.startswith("logs/errors.log")],
                              "runtime_error_log_paths_after": [name for name in runtime_after if name.startswith("logs/errors.log")]},
        "browser_verified": False, "full_app_executed": False, "network_monitoring": False,
        "native_timer_waited": False,
        "claim_boundaries": [
            "The successful and one-failure/restored cases reuse the retained initialization case-A row corpus and virtual times.",
            "Row 5 is Writer-committed and Reader-confirmed after source-ready at virtual T+74, before callback one at T+75.",
            "One persistent source VM per case generates both polling URLs; callbacks at virtual T+75/T+90 are manually dispatched.",
            "The first exact recent-query delegation alone raises the controlled exception; the original bound Reader is restored after callback one and before callback two.",
            "Actual route status/body and real error-channel recording are observed; this is an injected query exception, not an observed live outage.",
            "A transparent instrument binding taps original apiFetch settlement but returns its original promise; the original body and polling catch remain unchanged.",
            "The failed callback's raw error body is retained and inspected in Python; Node receives real status/hash metadata but never requests or consumes that body via source json().",
            "Real errors.record/_to_disk/lazy disk sink run with evidence-owned disk paths and fresh ring instances; original module/logger state is restored and only fixture-owned handlers close.",
            "create_app uses a fixture session-secret provider instead of its persistent _ensure_secret helper, which is restored after each case; session/authentication initialization is outside scope.",
            "The two /api/errors/recent GETs are observer-requested diagnostic reads, distinct from four source-driven polling GETs and all source JSON counters.",
            "Actual logging wall-clock values, tracebacks and diagnostic bytes remain in the full receipt; only declared volatile error fields are normalized in the semantic comparison.",
            "Canonical storage and real Flask test-client routes execute, while frontend elements/virtual clock/fetch delivery are explicitly modeled; no native DOM, full application, external HTTP transport or network isolation is verified.",
            "The second callback's retrieval and virtual row age establish a controlled restoration observation, not an automatic retry, complete-delivery or recovery guarantee.",
        ],
    }
    projection = semantic_projection(result, code, script)
    semantic_bytes = json.dumps(projection, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    result["semantic_comparison"] = {
        "sha256": sha(semantic_bytes),
        "method": "deep copy plus exact error-channel/diagnostic normalization; source-driven statuses/URLs/bodies/hashes/rows/cursors/counters remain unchanged",
        "normalizations": [
            "error_channel.raw_events and diagnostic_GET.payload.events: replace only observed positive integer wall-clock timestamp values with a typed marker",
            "error-channel tracebacks and disk text: replace exact runtime/instrument absolute prefixes with <RUNTIME>/<INSTRUMENT>",
            "disk log: replace only ISO-second timestamp prefixes; retain normalized text/hash and all message/traceback content",
            "diagnostic_GET: compare normalized payload/status/type/path; omit raw body/hash from semantic projection because it serializes volatile timestamp/path fields",
            "No normalization of canonical message timestamps, source GET bodies/hashes, virtual clocks, source counts, callback states, source pins, or restoration/integrity observations",
        ],
        "raw_receipt_byte_identity_claimed": False,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as receipt:
        receipt.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"cases_passed": len(cases), "actual_polling_GET_calls": result["actual_polling_GET_calls"],
                      "actual_diagnostic_GET_calls": result["actual_diagnostic_GET_calls"],
                      "actual_GET_calls": result["actual_GET_calls"],
                      "statuses": [[poll["status"] for poll in case["polls"]] for case in cases],
                      "source_json_calls": [[poll["completed_callback"]["own_json_call_count"] for poll in case["polls"]] for case in cases],
                      "cumulative_appends": [[poll["completed_callback"]["snapshot"]["append_count"] for poll in case["polls"]] for case in cases],
                      "semantic_sha256": result["semantic_comparison"]["sha256"], "output": str(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
