#!/usr/bin/env python3
"""Actual GET / unchanged-source polling overlap characterization.

Seed one internal row through a canonical Writer, confirm it with a Reader,
and execute two registered polling callbacks in one persistent Node VM per
case. Compare serialized callbacks with overlapping source fetches released
in request order and reverse order. Flask GETs execute sequentially in Python;
their actual bodies are buffered before release to the corresponding source
request. This does not reproduce concurrent Flask processing or live latency.

The adjacent exp_chat_poll_overlap_source_2026_11_30.cjs executes verbatim
source excerpts with a minimal element model and request-owned promises.
Separate checkpoints distinguish source request issuance, fetch response
availability, JSON request/body consumption, and callback completion.
No native browser, HTML parser, network transport, or 15-second wait is run.

python exp_chat_poll_overlap_2026_11_30.py --code /tmp/fresh-505 \
  --workdir /tmp/new-overlap-evidence --output /tmp/new-overlap.results.json

The code checkout must be clean, isolated and exact #505. Evidence/output paths
must be outside it. Both paths must be new; existing files/symlinks are refused
before execution. The final JSON receipt is created exclusively.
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
    "substrate/reader.py": "e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824",
    "substrate/writer.py": "20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0",
    "substrate/init_db.py": "6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d",
    "substrate/schema/conversations.sql": "e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b",
    "substrate/paths.py": "964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b",
}
T = 1_700_000_000
CLOCK_TS = T + 60
INITIAL_CURSOR = T
MESSAGE_TS = T + 1
SESSION = "internal_poll_overlap_control"
TEXT = "Internal overlap control."
HTML = ('<div class="who">nex</div><div class="text">Internal overlap control.</div>'
        '<div class="chat-meta">(unprompted: Analytical)</div>')
CONTROLS = (
    {"name": "serialized", "overlap": False, "release_order": [1, 2],
     "expected_request_cursors": [T, T + 1], "expected_returned_row_counts": [1, 0],
     "expected_cumulative_appends": [1, 1], "expected_per_completion_appends": [1, 0]},
    {"name": "overlap_request_order", "overlap": True, "release_order": [1, 2],
     "expected_request_cursors": [T, T], "expected_returned_row_counts": [1, 1],
     "expected_cumulative_appends": [1, 2], "expected_per_completion_appends": [1, 1]},
    {"name": "overlap_reverse_order", "overlap": True, "release_order": [2, 1],
     "expected_request_cursors": [T, T], "expected_returned_row_counts": [1, 1],
     "expected_cumulative_appends": [1, 2], "expected_per_completion_appends": [1, 1]},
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


def expected_elements(owners):
    return [{"model_element_id": i, "created_by_callback": owner, "tag": "div",
             "class_name": "chat-msg nex-msg", "inner_html": HTML}
            for i, owner in enumerate(owners, 1)]


def run_case(code, workdir, node_script, node_binary, node_hash, control, monkeypatch_type):
    folder = workdir / control["name"]
    data = folder / "data"
    data.mkdir(parents=True)
    model_calls, tool_calls, flask_calls = [], [], []
    bridge, result = None, None
    with monkeypatch_type.context() as patch:
        for key in list(os.environ):
            if key.startswith("NEX5_"):
                patch.delenv(key, raising=False)
        patch.setenv("NEX5_DATA_DIR", str(data))
        patch.setenv("NEX5_ADMIN_HASH_FILE", str(data / "admin.argon2"))
        patch.setenv("NEX5_SPEECH_ENABLED", "false")
        patch.setenv("NEX5_TRACE_OVERLAY", "0")
        from flask import request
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
        init_all()
        paths = db_paths()
        assert all(Path(path).resolve().is_relative_to(data.resolve()) for path in paths.values())
        writers = {key: Writer(path, name=key) for key, path in paths.items()}
        readers = {key: Reader(path) for key, path in paths.items()}
        state = AppState(writers=writers, readers=readers,
                         voice=VoiceClient(request_fn=forbidden_model), now_fn=lambda: T)
        writer, reader = writers["conversations"], readers["conversations"]

        def rows():
            return [dict(row) for row in reader.read(
                "SELECT id, session_id, role, content, register, timestamp FROM messages ORDER BY id")]

        try:
            assert rows() == []
            writer.write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)", (SESSION, T, 0))
            row_id = writer.write(
                "INSERT INTO messages (session_id, role, content, register, timestamp) VALUES (?, ?, ?, ?, ?)",
                (SESSION, "nex", TEXT, "Analytical", MESSAGE_TS))
            seeded = {"id": row_id, "session_id": SESSION, "role": "nex",
                      "content": TEXT, "register": "Analytical", "timestamp": MESSAGE_TS}
            assert rows() == [seeded]
            app = create_app(state)

            @app.before_request
            def observe_http_request():
                flask_calls.append({"method": request.method, "path": request.full_path})
                assert request.method == "GET" and request.path == "/api/chat/recent"

            client = app.test_client()
            bridge = JsonlBridge([node_binary, str(node_script), str(code), control["name"], str(CLOCK_TS)], folder)
            ready = bridge.receive("ready")
            assert ready["case"] == control["name"] and ready["initial_cursor"] == INITIAL_CURSOR
            assert ready["interval_ms"] == 15000 and ready["vm_contexts_created"] == 1
            assert ready["source_sha256"] == SOURCE_PINS and ready["node_instrument_sha256"] == node_hash
            initial = ready["initial_snapshot"]
            assert initial["cursor"] == T and initial["appended_elements"] == []
            assert initial["callback_count"] == initial["fetch_count"] == initial["json_call_count"] == 0
            assert initial["json_consumption_count"] == initial["completed_callback_count"] == 0
            trips, starts, completions, gates, held = {}, [], [], [], []
            append_owners = []

            def checkpoint(label):
                bridge.send({"kind": "checkpoint", "label": label})
                point = bridge.receive("checkpoint")
                assert point["label"] == label and point["case"] == control["name"]
                assert point["violations"] == []
                held.append(point)
                return point["snapshot"]

            def start(callback):
                bridge.send({"kind": "start", "callback_id": callback})
                started = bridge.receive("callback_started", callback)
                generated = bridge.receive("get_request", callback, callback)
                pending = bridge.receive("callback_pending", callback, callback)
                assert started["event_seq"] < generated["event_seq"] < pending["event_seq"]
                assert generated["method"] == "GET" and re.fullmatch(r"/api/chat/recent\?since=\d+", generated["url"])
                expected_url = "/api/chat/recent?since=" + str(control["expected_request_cursors"][callback - 1])
                assert generated["url"] == expected_url
                assert pending["snapshot"]["pending_fetch_request_ids"][-1] == callback
                before_get = rows()
                assert before_get == [seeded]
                # Use the source-generated URL verbatim. Actual Flask calls are
                # sequential; overlapping source fetches remain unresolved.
                response = client.get(generated["url"])
                body_bytes = response.get_data()
                body = body_bytes.decode("utf-8")
                payload = response.get_json()
                assert response.status_code == 200 and set(payload) == {"messages"}
                assert json.loads(body) == payload and body.encode() == body_bytes
                expected_rows = [seeded] if control["expected_returned_row_counts"][callback - 1] else []
                assert payload["messages"] == expected_rows
                assert rows() == before_get
                assert flask_calls[-1] == {"method": "GET", "path": generated["url"]}
                (folder / ("get_" + str(callback) + ".response.json")).write_bytes(body_bytes)
                trips[callback] = {"source_request": generated, "flask_request": flask_calls[-1],
                                   "sample_order": len(trips) + 1,
                                   "response_releases_when_sampled": list(pending["snapshot"]["released_response_ids"]),
                                   "status": response.status_code, "content_type": response.content_type,
                                   "body": body, "body_sha256": sha(body_bytes), "payload": payload,
                                   "database_rows_before_GET": before_get, "database_rows_after_GET": rows()}
                starts.append({"started": started, "pending": pending})
                return pending["snapshot"]

            def release(callback):
                trip = trips[callback]
                before = checkpoint("before_release_" + str(callback))
                assert callback in before["pending_fetch_request_ids"]
                assert before["pending_json_request_ids"] == []
                bridge.send({"kind": "release_response", "request_id": callback,
                             "status": trip["status"], "body_sha256": trip["body_sha256"]})
                available = bridge.receive("response_available", callback, callback)
                json_requested = bridge.receive("json_requested", callback, callback)
                assert available["snapshot"]["json_call_count"] == before["json_call_count"]
                assert available["snapshot"]["json_consumption_count"] == before["json_consumption_count"]
                assert json_requested["snapshot"]["pending_json_request_ids"] == [callback]
                assert json_requested["snapshot"]["json_call_count"] == before["json_call_count"] + 1
                assert json_requested["snapshot"]["json_consumption_count"] == before["json_consumption_count"]
                assert json_requested["snapshot"]["cursor"] == before["cursor"]
                assert json_requested["snapshot"]["appended_elements"] == before["appended_elements"]
                bridge.send({"kind": "release_body", "request_id": callback,
                             "body": trip["body"], "body_sha256": trip["body_sha256"]})
                body_released = bridge.receive("body_released", callback, callback)
                consumed = bridge.receive("body_consumed", callback, callback)
                done = bridge.receive("callback_done", callback)
                assert available["event_seq"] < json_requested["event_seq"] < body_released["event_seq"] < consumed["event_seq"] < done["event_seq"]
                assert body_released["snapshot"]["json_consumption_count"] == before["json_consumption_count"]
                assert consumed["snapshot"]["json_consumption_count"] == before["json_consumption_count"] + 1
                assert consumed["snapshot"]["cursor"] == before["cursor"]
                assert consumed["snapshot"]["appended_elements"] == before["appended_elements"]
                consumed_identity = {"request_id": callback, "callback_id": callback,
                                     "body_sha256": trip["body_sha256"],
                                     "returned_message_ids": [row["id"] for row in trip["payload"]["messages"]]}
                assert {key: consumed[key] for key in consumed_identity} == consumed_identity
                assert done["consumed_response"] == consumed_identity
                assert done["request"] == {"request_id": callback, "callback_id": callback,
                                           "method": "GET", "url": trip["source_request"]["url"]}
                assert done["callback_completed"] and not done["violations"]
                if trip["payload"]["messages"]:
                    append_owners.append(callback)
                expected = expected_elements(append_owners)
                snap = done["snapshot"]
                assert snap["cursor"] == MESSAGE_TS
                assert snap["appended_elements"] == expected
                assert snap["created_element_count"] == snap["append_count"] == len(expected)
                assert snap["scroll_top"] == len(expected)
                assert snap["document_lookups"] == [{"callback_id": owner, "id": "chat-log"} for owner in append_owners]
                assert done["own_appended_elements"] == [e for e in expected if e["created_by_callback"] == callback]
                index = len(completions)
                assert done["append_delta_since_previous_completion"] == control["expected_per_completion_appends"][index]
                assert snap["append_count"] == control["expected_cumulative_appends"][index]
                assert snap["callback_completion_order"] == control["release_order"][:index + 1]
                assert callback not in snap["active_callback_ids"]
                assert callback not in snap["pending_fetch_request_ids"] and not snap["pending_json_request_ids"]
                assert rows() == [seeded]
                gates.append({"callback_id": callback, "response_available": available,
                              "json_requested": json_requested, "body_released": body_released,
                              "body_consumed": consumed})
                completions.append(done)

            start(1)
            if control["overlap"]:
                start(2)
                overlap = checkpoint("both_requests_held_before_any_response")
                assert overlap["callback_start_order"] == [1, 2]
                assert overlap["active_callback_ids"] == overlap["pending_fetch_request_ids"] == [1, 2]
                assert overlap["released_response_ids"] == overlap["released_body_request_ids"] == []
                assert overlap["pending_json_request_ids"] == [] and overlap["callback_completion_order"] == []
                assert overlap["json_call_count"] == overlap["json_consumption_count"] == 0
                assert overlap["append_count"] == 0 and overlap["cursor"] == T
                assert all(trip["response_releases_when_sampled"] == [] for trip in trips.values())
                assert trips[1]["body"] == trips[2]["body"]
                for callback in control["release_order"]:
                    release(callback)
            else:
                release(1)
                start(2)
                assert trips[2]["response_releases_when_sampled"] == [1]
                release(2)
            terminal = bridge.finish()
            final = terminal["receipt"]
            assert final["case"] == control["name"] and final["vm_contexts_created"] == 1
            assert final["source_sha256"] == SOURCE_PINS and final["node_instrument_sha256"] == node_hash
            assert final["executed_excerpts"] == excerpt_receipts(code)
            assert final["final_snapshot"] == completions[-1]["snapshot"] and not final["violations"]
            last = final["final_snapshot"]
            assert last["callback_count"] == last["fetch_count"] == last["json_call_count"] == last["json_consumption_count"] == last["completed_callback_count"] == 2
            assert last["active_callback_ids"] == last["pending_fetch_request_ids"] == last["pending_json_request_ids"] == []
            assert last["released_response_ids"] == last["released_body_request_ids"] == control["release_order"]
            assert len(flask_calls) == 2 and not model_calls and not tool_calls
            for callback in (1, 2):
                own = [e for e in final["events"] if e.get("callback_id") == callback]
                kinds = ["callback_started", "fetch_requested", "callback_pending", "response_available",
                         "json_requested", "body_released", "body_consumed", "callback_completed"]
                sequences = []
                for kind in kinds:
                    matching = [e for e in own if e["kind"] == kind]
                    assert len(matching) == 1, (callback, kind, matching)
                    sequences.append(matching[0]["event_seq"])
                assert sequences == sorted(sequences) and len(set(sequences)) == len(sequences)
            if control["overlap"]:
                request_seqs = [e["event_seq"] for e in final["events"] if e["kind"] == "fetch_requested"]
                release_seqs = [e["event_seq"] for e in final["events"] if e["kind"] == "response_available"]
                assert max(request_seqs) < min(release_seqs)
            result = {"case": control["name"], "control": control,
                      "seeded_write": {"writer_returned_row_id": row_id, "reader_confirmed_row": seeded},
                      "node_ready": ready, "callback_starts": starts,
                      "actual_GET_round_trips": [trips[i] for i in (1, 2)],
                      "held_checkpoints": held, "response_body_gates": gates,
                      "callback_completions": completions, "node_terminal": terminal,
                      "database_rows_final": rows(), "actual_flask_requests": flask_calls,
                      "actual_GET_calls": len(flask_calls), "chat_POST_calls": 0,
                      "model_request_fn_calls": len(model_calls), "tool_registry_execute_calls": len(tool_calls)}
            return result
        finally:
            if bridge is not None:
                bridge.close()
            close_report = state.close()
            assert close_report["success"], close_report
            if result is not None:
                result["state_closed_successfully"] = True
                result["bridge_closed_successfully"] = bridge.closed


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
    script = Path(__file__).resolve()
    node_script = script.with_name("exp_chat_poll_overlap_source_2026_11_30.cjs")
    python_hash, node_hash = sha(script.read_bytes()), sha(node_script.read_bytes())
    workdir.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, str(code))
    import pytest
    cases = [run_case(code, workdir, node_script, args.node, node_hash, control, pytest.MonkeyPatch)
             for control in CONTROLS]
    after = verify_sources(code)
    assert before == after and not git(code, "status", "--porcelain")
    assert sha(script.read_bytes()) == python_hash and sha(node_script.read_bytes()) == node_hash
    result = {
        "artifact": "Actual GET and unchanged-source polling overlap characterization",
        "runtime_head": RUNTIME_HEAD, "runtime_tree": git(code, "rev-parse", "HEAD^{tree}"),
        "python_instrument_sha256": python_hash, "node_instrument_sha256": node_hash,
        "source_sha256_before": before, "source_sha256_after": after,
        "python_version": platform.python_version(), "pytest_version": pytest.__version__,
        "T": T, "clock_epoch_seconds": CLOCK_TS, "initial_cursor": INITIAL_CURSOR,
        "stored_message_timestamp": MESSAGE_TS, "control_inventory": list(CONTROLS),
        "cases_passed": len(cases), "cases": cases,
        "actual_GET_calls": sum(c["actual_GET_calls"] for c in cases),
        "chat_POST_calls": sum(c["chat_POST_calls"] for c in cases),
        "model_request_fn_calls": sum(c["model_request_fn_calls"] for c in cases),
        "tool_registry_execute_calls": sum(c["tool_registry_execute_calls"] for c in cases),
        "runtime_clean_before_and_after": True,
        "browser_verified": False, "full_app_executed": False, "network_monitoring": False,
        "native_timer_waited": False,
        "transport": "Source-generated GET URLs and actual Flask response bytes over request-owned JSONL gates",
        "claim_boundaries": [
            "Rows are deliberately seeded through canonical Writers and confirmed with canonical Readers; they remain stored in every schedule.",
            "Every case has one persistent VM, one lexical cursor, and two manually invoked actual registered async interval callbacks.",
            "Overlapping source fetch requests are outstanding before any response is released to Node; Flask GETs themselves execute sequentially and are buffered in Python.",
            "Fetch availability, json() invocation, raw body release, json() continuation parsing, and callback completion have separate checkpoints.",
            "Callback/request/element IDs and AsyncLocalStorage ownership labels belong to the instrument, not production trace or browser/network receipt fields.",
            "The element model records property assignments and distinct append objects; it performs no native HTML parsing, layout, full application, or browser execution.",
            "No real 15-second wait, live latency distribution, server concurrency, native-browser recovery, or actual host state is established.",
            "This does not exercise the newest-50 cap or initial-window boundary, select a deduplication remedy, or establish a delivery contract.",
            "GET-only fixtures execute no chat POST, model transport callback, or ToolRegistry execution; system-wide network isolation is not measured.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as receipt:
        receipt.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"cases_passed": len(cases), "actual_GET_calls": result["actual_GET_calls"],
                      "completion_orders": [c["node_terminal"]["receipt"]["final_snapshot"]["callback_completion_order"] for c in cases],
                      "cumulative_appends": [[p["snapshot"]["append_count"] for p in c["callback_completions"]] for c in cases],
                      "per_completion_appends": [[p["append_delta_since_previous_completion"] for p in c["callback_completions"]] for c in cases],
                      "output": str(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
