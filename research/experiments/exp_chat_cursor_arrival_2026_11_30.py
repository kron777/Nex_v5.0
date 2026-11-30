#!/usr/bin/env python3
"""Seeded two-poll arrival characterization; research artifact, not a CI test.

Uses canonical temporary Readers/Writers and actual GET /api/chat/recent. Each
case has one persistent Node VM. Its unchanged source generates both GET URLs;
Python services those URLs verbatim through the Flask test client and returns
the actual status/body over JSONL pipes. Late writes occur only after Node's
completed-callback checkpoint, then a real Reader verifies their presence
before poll two. No chat POST, model composition, or tool execution is needed.

Keep this script beside exp_chat_cursor_arrival_source_2026_11_30.cjs.
Requires the existing Python/pytest runtime dependencies and Node:
  python exp_chat_cursor_arrival_2026_11_30.py --code /tmp/fresh-505 \
    --workdir /tmp/fresh-cursor-evidence --output /tmp/cursor.results.json
--code must be a clean disposable exact-505 checkout; --workdir must be new.
--output must be a new receipt path outside --code, not an existing file or symlink.
This is source-model evidence, not a native browser or transport measurement.
"""
from __future__ import annotations

import argparse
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
}
T = 1_700_000_000
CLOCK_TS = T + 10
INITIAL_CURSOR = CLOCK_TS - 60
ORDINARY_SESSION = "cursor-arrival-ordinary"
INTERNAL_SESSION = "internal_cursor_arrival_control"
ORDINARY_TEXT = "Ordinary cursor control."
INTERNAL_TEXT = "Internal arrival control."
APPENDED_ELEMENT = {
    "model_element_id": 1, "tag": "div", "class_name": "chat-msg nex-msg",
    "inner_html": '<div class="who">nex</div><div class="text">Internal arrival control.</div><div class="chat-meta">(unprompted: Analytical)</div>',
}
CONTROLS = (
    {"name": "late_same_timestamp", "internal_before_poll_one": False,
     "internal_timestamp": T, "expected_append_counts": [0, 0]},
    {"name": "late_next_second", "internal_before_poll_one": False,
     "internal_timestamp": T + 1, "expected_append_counts": [0, 1]},
    {"name": "same_batch_equal_timestamp", "internal_before_poll_one": True,
     "internal_timestamp": T, "expected_append_counts": [1, 1]},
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


class JsonlBridge:
    """Bounded binary-pipe framing avoids TextIO buffering/select mismatches."""
    def __init__(self, command, folder):
        self.folder = folder
        self.stderr = (folder / "node.stderr.txt").open("wb")
        self.to_node = (folder / "to_node.jsonl").open("wb")
        self.from_node = (folder / "from_node.jsonl").open("wb")
        self.process = subprocess.Popen(command, cwd=folder, stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=self.stderr, bufsize=0)
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.process.stdout, selectors.EVENT_READ)
        self.buffer = b""

    def send(self, value):
        raw = (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
        self.to_node.write(raw)
        self.to_node.flush()
        self.process.stdin.write(raw)
        self.process.stdin.flush()

    def receive(self, timeout=20):
        deadline = time.monotonic() + timeout
        while b"\n" not in self.buffer:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not self.selector.select(remaining):
                raise TimeoutError("Timed out waiting for Node JSONL checkpoint")
            chunk = os.read(self.process.stdout.fileno(), 65536)
            if not chunk:
                raise RuntimeError("Node ended before its checkpoint: " +
                                   (self.folder / "node.stderr.txt").read_text())
            self.buffer += chunk
        raw, self.buffer = self.buffer.split(b"\n", 1)
        self.from_node.write(raw + b"\n")
        self.from_node.flush()
        message = json.loads(raw)
        if message.get("kind") == "fatal":
            raise AssertionError(message)
        return message

    def finish(self):
        self.send({"kind": "finish"})
        result = self.receive()
        assert result["kind"] == "finished"
        self.process.stdin.close()
        assert self.process.wait(timeout=5) == 0
        return result

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=3)
        self.selector.close()
        for stream in (self.process.stdin, self.process.stdout, self.stderr, self.to_node, self.from_node):
            if stream and not stream.closed:
                stream.close()


def run_case(code, workdir, node_script, node_binary, control, monkeypatch_type):
    folder = workdir / control["name"]
    data = folder / "data"
    data.mkdir(parents=True)
    model_calls, tool_calls = [], []
    bridge = None
    result = None
    with monkeypatch_type.context() as patch:
        for key in list(os.environ):
            if key.startswith("NEX5_"):
                patch.delenv(key, raising=False)
        patch.setenv("NEX5_DATA_DIR", str(data))
        patch.setenv("NEX5_ADMIN_HASH_FILE", str(data / "admin.argon2"))
        patch.setenv("NEX5_SPEECH_ENABLED", "false")
        patch.setenv("NEX5_TRACE_OVERLAY", "0")
        from gui.server import AppState, create_app
        from substrate import Reader, Writer, db_paths
        from substrate.init_db import init_all
        from theory_x.stage_capability.tools import ToolRegistry
        from voice.llm import VoiceClient

        def forbidden_model(url, payload):
            model_calls.append({"url": url})
            raise AssertionError("Seeded GET-only fixture must not compose a reply")

        def forbidden_tool(registry, tool_name, **kwargs):
            tool_calls.append({"tool_name": tool_name})
            raise AssertionError("Seeded GET-only fixture must not execute a tool")

        patch.setattr(ToolRegistry, "execute", forbidden_tool)
        init_all()
        paths = db_paths()
        writers = {key: Writer(path, name=key) for key, path in paths.items()}
        readers = {key: Reader(path) for key, path in paths.items()}
        state = AppState(writers=writers, readers=readers,
                         voice=VoiceClient(request_fn=forbidden_model), now_fn=lambda: T)
        writer, reader = writers["conversations"], readers["conversations"]

        def rows():
            return [dict(row) for row in reader.read(
                "SELECT id, session_id, role, content, register, timestamp FROM messages ORDER BY id")]

        def commit_message(session, role, text, timestamp, register):
            row_id = writer.write(
                "INSERT INTO messages (session_id, role, content, register, timestamp) VALUES (?, ?, ?, ?, ?)",
                (session, role, text, register, timestamp))
            visible = [row for row in rows() if row["id"] == row_id]
            assert len(visible) == 1
            assert visible[0] == {"id": row_id, "session_id": session, "role": role,
                                  "content": text, "register": register, "timestamp": timestamp}
            return {"writer_returned_row_id": row_id, "reader_confirmed_row": visible[0]}

        try:
            for session in (ORDINARY_SESSION, INTERNAL_SESSION):
                writer.write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)", (session, T, 0))
            ordinary = commit_message(ORDINARY_SESSION, "user", ORDINARY_TEXT, T, "Conversational")
            internal = None
            if control["internal_before_poll_one"]:
                internal = commit_message(INTERNAL_SESSION, "nex", INTERNAL_TEXT,
                                          control["internal_timestamp"], "Analytical")
            initial_commits = [ordinary] + ([internal] if internal else [])
            client = create_app(state).test_client()
            command = [node_binary, str(node_script), str(code), control["name"], str(CLOCK_TS)]
            bridge = JsonlBridge(command, folder)
            ready = bridge.receive()
            assert ready["kind"] == "ready" and ready["case"] == control["name"]
            assert ready["initial_cursor"] == INITIAL_CURSOR and ready["interval_ms"] == 15000
            assert ready["vm_contexts_created"] == 1 and ready["source_sha256"] == SOURCE_PINS
            assert ready["initial_snapshot"]["appended_elements"] == []

            def poll(index):
                bridge.send({"kind": "poll", "poll": index})
                trips = []
                while True:
                    message = bridge.receive()
                    assert message["case"] == control["name"] and message["poll"] == index
                    if message["kind"] == "get_request":
                        assert not trips and message["method"] == "GET"
                        assert re.fullmatch(r"/api/chat/recent\?since=\d+", message["url"])
                        # This is the actual JS-generated URL, not a predicted cursor URL.
                        response = client.get(message["url"])
                        body = response.get_data(as_text=True)
                        payload = response.get_json()
                        assert response.status_code == 200 and set(payload) == {"messages"}
                        body_hash = sha(body.encode())
                        (folder / f"poll_{index}.response.json").write_text(body)
                        trips.append({"request": message, "status": response.status_code,
                                      "body": body, "body_sha256": body_hash, "payload": payload})
                        bridge.send({"kind": "get_response", "request_id": message["request_id"],
                                     "status": response.status_code, "body": body, "body_sha256": body_hash})
                    else:
                        assert message["kind"] == "poll_done" and message["callback_completed"] is True
                        assert len(trips) == 1
                        trip = trips[0]
                        assert message["request"] == trip["request"]
                        consumed = message["consumed_response"]
                        assert consumed["request_id"] == trip["request"]["request_id"]
                        assert consumed["body_sha256"] == trip["body_sha256"]
                        assert consumed["returned_message_ids"] == [row["id"] for row in trip["payload"]["messages"]]
                        assert message["vm_contexts_created"] == 1 and not message["violations"]
                        assert message["callback_count"] == message["fetch_count"] == message["json_count"] == index
                        return {"round_trip": trip, "completed_callback_checkpoint": message,
                                "database_rows_after_callback": rows()}

            first = poll(1)
            ordinary_id = ordinary["writer_returned_row_id"]
            first_expected_ids = [ordinary_id] + ([internal["writer_returned_row_id"]] if internal else [])
            assert first["round_trip"]["request"]["url"] == f"/api/chat/recent?since={INITIAL_CURSOR}"
            assert sorted(row["id"] for row in first["round_trip"]["payload"]["messages"]) == sorted(first_expected_ids)
            assert [row["id"] for row in first["database_rows_after_callback"]] == sorted(first_expected_ids)
            first_snapshot = first["completed_callback_checkpoint"]["snapshot"]
            assert first_snapshot["cursor"] == T
            assert first_snapshot["appended_elements"] == ([APPENDED_ELEMENT] if control["internal_before_poll_one"] else [])

            late_commit = None
            if not control["internal_before_poll_one"]:
                # Node has finished its callback, not merely received an HTTP body.
                assert first["completed_callback_checkpoint"]["callback_completed"]
                internal = commit_message(INTERNAL_SESSION, "nex", INTERNAL_TEXT,
                                          control["internal_timestamp"], "Analytical")
                late_commit = {"after_completed_poll": 1,
                               "cursor_at_completed_checkpoint": first_snapshot["cursor"], **internal}
            before_second = rows()
            internal_id = internal["writer_returned_row_id"]
            assert [row["id"] for row in before_second] == sorted([ordinary_id, internal_id])
            assert next(row for row in before_second if row["id"] == internal_id) == internal["reader_confirmed_row"]

            second = poll(2)
            assert second["round_trip"]["request"]["url"] == f"/api/chat/recent?since={T}"
            expected_second_ids = [internal_id] if control["internal_timestamp"] > T else []
            actual_second_ids = [row["id"] for row in second["round_trip"]["payload"]["messages"]]
            assert sorted(actual_second_ids) == sorted(expected_second_ids)
            assert second["database_rows_after_callback"] == before_second
            second_snapshot = second["completed_callback_checkpoint"]["snapshot"]
            assert second_snapshot["cursor"] == (T + 1 if expected_second_ids else T)
            expected_append = [] if control["name"] == "late_same_timestamp" else [APPENDED_ELEMENT]
            assert second_snapshot["appended_elements"] == expected_append
            assert [len(snapshot["appended_elements"]) for snapshot in (first_snapshot, second_snapshot)] == control["expected_append_counts"]
            for snapshot in (first_snapshot, second_snapshot):
                assert snapshot["created_element_count"] == len(snapshot["appended_elements"])
                assert snapshot["document_lookups"] == ["chat-log"] * len(snapshot["appended_elements"])
            finished = bridge.finish()
            assert finished["polls"] == [first["completed_callback_checkpoint"], second["completed_callback_checkpoint"]]
            assert finished["initial_cursor"] == INITIAL_CURSOR and finished["vm_contexts_created"] == 1
            assert finished["final_snapshot"] == second_snapshot and not finished["violations"]
            assert not model_calls and not tool_calls
            result = {
                "case": control["name"], "control": control,
                "initial_commits": initial_commits, "node_ready": ready,
                "poll_one": first, "late_commit": late_commit,
                "database_rows_confirmed_before_poll_two": before_second,
                "poll_two": second, "node_finished": finished,
                "internal_row_returned_on_poll_two": internal_id in actual_second_ids,
                "model_request_fn_calls": len(model_calls), "tool_registry_execute_calls": len(tool_calls),
                "chat_POST_calls": 0, "actual_GET_calls": 2,
            }
            return result
        finally:
            if bridge is not None:
                bridge.close()
            close_report = state.close()
            assert close_report["success"], close_report
            if result is not None:
                result["state_closed_successfully"] = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    code, workdir = args.code.resolve(), args.workdir.resolve()
    output = args.output.resolve()
    # Refuse unsafe destinations before creating evidence or executing fixtures.
    if output.is_relative_to(code):
        raise RuntimeError("Receipt output must be outside the runtime checkout")
    if args.output.exists() or args.output.is_symlink() or output.exists():
        raise RuntimeError("Receipt output must be a new path, not an existing file or symlink")
    if workdir.is_relative_to(code):
        raise RuntimeError("Evidence workdir must be outside the disposable runtime checkout")
    if git(code, "rev-parse", "HEAD") != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        raise RuntimeError("Requires a clean disposable exact-505 checkout")
    before = verify_sources(code)
    script = Path(__file__).resolve()
    node_script = script.with_name("exp_chat_cursor_arrival_source_2026_11_30.cjs")
    python_hash, node_hash = sha(script.read_bytes()), sha(node_script.read_bytes())
    workdir.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, str(code))
    import pytest
    cases = [run_case(code, workdir, node_script, args.node, control, pytest.MonkeyPatch) for control in CONTROLS]
    after = verify_sources(code)
    assert before == after and not git(code, "status", "--porcelain")
    assert sha(script.read_bytes()) == python_hash and sha(node_script.read_bytes()) == node_hash
    result = {
        "artifact": "Seeded two-poll late-arrival GET/source-consumer characterization",
        "runtime_head": RUNTIME_HEAD, "runtime_tree": git(code, "rev-parse", "HEAD^{tree}"),
        "python_instrument_sha256": python_hash, "node_instrument_sha256": node_hash,
        "source_sha256_before": before, "source_sha256_after": after,
        "python_version": platform.python_version(), "pytest_version": pytest.__version__,
        "clock_epoch_seconds": CLOCK_TS, "T": T, "initial_cursor": INITIAL_CURSOR,
        "control_inventory": list(CONTROLS), "cases_passed": len(cases), "cases": cases,
        "actual_GET_calls": sum(case["actual_GET_calls"] for case in cases),
        "chat_POST_calls": 0, "model_request_fn_calls": 0, "tool_registry_execute_calls": 0,
        "runtime_clean_before_and_after": True,
        "browser_verified": False, "full_app_executed": False, "network_monitoring": False,
        "transport": "Actual source-generated URLs and real Flask GET response bodies carried over local JSONL stdio pipes",
        "claim_boundaries": [
            "Rows are deliberately seeded through real Writers and confirmed with real Readers; this fixture does not measure live arrival rates or clock distributions.",
            "Each case retains one Node VM/lexical cursor across exactly two completed polling callbacks.",
            "Late writes occur after poll-one callback completion and are Reader-visible before authorizing poll two.",
            "The same-timestamp late row is observed as absent from GET poll two despite committed DB presence; permanent loss or later recovery is not tested.",
            "Actual SQL-returned array order and raw body hashes are retained; equal-timestamp order is not a required assertion.",
            "The same-batch equal-T control tests inclusion before the first poll, not all SQL tie orders.",
            "The Node element-property model performs no native HTML parsing, layout, browser reload or full-app execution.",
            "No pagination boundary, existing artifact modification, production remedy, or delivery-completeness contract is introduced.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation also refuses a path created after the preflight.
    with output.open("x", encoding="utf-8") as receipt:
        receipt.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"cases_passed": len(cases), "actual_GET_calls": result["actual_GET_calls"],
                      "poll_two_returned_ids": [[row["id"] for row in case["poll_two"]["round_trip"]["payload"]["messages"]] for case in cases],
                      "append_counts": [[len(case[p]["completed_callback_checkpoint"]["snapshot"]["appended_elements"]) for p in ("poll_one", "poll_two")] for case in cases],
                      "output": str(output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
