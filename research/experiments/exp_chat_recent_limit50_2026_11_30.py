#!/usr/bin/env python3
"""Seeded newest-50 GET/source-consumer characterization; not a CI test.

Five observations use four canonical temporary database fixtures. Each
observation executes two actual Flask GETs driven by one persistent Node VM's
unchanged polling source. The fit fixture has one internal row followed by 49
ordinary rows; overflow has one internal row followed by 50 ordinary rows.
All timestamps differ and all rows are committed before the first callback.

The in-memory falsifier delegates one Reader instance's exact recent-message
query with LIMIT 51 instead of LIMIT 50. Every other read and every write use
the real canonical implementation. The overflow database and Reader are reused
after restoration, with a fresh VM reset to the same initial cursor. All ten
GETs, both callbacks per observation, final database snapshots, Node completion,
wrapper restoration, and state cleanup finish before baseline assessment.

Keep this file beside exp_chat_recent_limit50_source_2026_11_30.cjs, whose bytes
are pinned to the published predecessor's generic JSONL observer. Requires
Node and the existing Python/pytest runtime dependencies. Example:
  python exp_chat_recent_limit50_2026_11_30.py --code /tmp/fresh-505 \
    --workdir /tmp/new-limit50-evidence --output /tmp/new-limit50.results.json
--code must be a clean disposable exact-505 checkout; --workdir must be new.
--output must be new and outside --code, never an existing file or symlink.
This is source-model evidence, not a native browser or network measurement.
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
STORAGE_PINS = {
    "substrate/reader.py": "e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824",
    "substrate/writer.py": "20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0",
    "substrate/init_db.py": "6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d",
    "substrate/db.py": "711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9",
}
PREDECESSOR = {
    "published_commit": "d3c73dace31458dce344607a77264fed2b2573e7",
    "python_path": "research/experiments/exp_chat_cursor_arrival_2026_11_30.py",
    "python_sha256": "aefe97f5f1e02cdc03f3254e2df864f8632178d6eda5a3b2d611e8609ac79227",
    "node_path": "research/experiments/exp_chat_cursor_arrival_source_2026_11_30.cjs",
    "node_sha256": "e0b842a3f1a7868023f09c576c47e11909dbb22a7b4f7b1d67873e53e8cc02f4",
    "receipt_path": "research/experiments/exp_chat_cursor_arrival_2026_11_30.results.json",
    "receipt_sha256": "73adc892a18cea23c236e315aa59e7c1252f883a990bc98cb43ddd5960a2061a",
}
T = 1_700_000_000
CLOCK_TS = T + 60
INITIAL_CURSOR = CLOCK_TS - 60
ORDINARY_SESSION = "limit50-ordinary"
INTERNAL_SESSION = "internal_limit50_control"
INTERNAL_TEXT = "Internal newest-50 control."
RECENT_SQL = (
    "SELECT id, session_id, role, content, register, timestamp "
    "FROM messages WHERE timestamp > ? "
    "ORDER BY timestamp DESC LIMIT 50"
)
FALSIFIER_SQL = RECENT_SQL.removesuffix("50") + "51"
ALL_ROWS_SQL = "SELECT id, session_id, role, content, register, timestamp FROM messages ORDER BY id"
APPENDED_ELEMENT = {
    "model_element_id": 1, "tag": "div", "class_name": "chat-msg nex-msg",
    "inner_html": '<div class="who">nex</div><div class="text">Internal newest-50 control.</div><div class="chat-meta">(unprompted: Analytical)</div>',
}
GROUPS = (
    {"fixture": "baseline_fit", "ordinary_rows": 49, "falsifier": False},
    {"fixture": "baseline_overflow", "ordinary_rows": 50, "falsifier": False},
    {"fixture": "falsifier_fit", "ordinary_rows": 49, "falsifier": True},
    {"fixture": "falsifier_overflow", "ordinary_rows": 50, "falsifier": True,
     "restore_and_repeat": True},
)
CONTROL_INVENTORY = [
    {"observation": "baseline_fit", "fixture": "baseline_fit", "ordinary_rows": 49,
     "query_limit": 50, "expected_baseline_assessment": "pass"},
    {"observation": "baseline_overflow", "fixture": "baseline_overflow", "ordinary_rows": 50,
     "query_limit": 50, "expected_baseline_assessment": "pass"},
    {"observation": "falsifier_fit", "fixture": "falsifier_fit", "ordinary_rows": 49,
     "query_limit": 51, "expected_baseline_assessment": "pass"},
    {"observation": "falsifier_overflow", "fixture": "falsifier_overflow", "ordinary_rows": 50,
     "query_limit": 51, "expected_baseline_assessment": "AssertionError"},
    {"observation": "restored_overflow", "fixture": "falsifier_overflow", "ordinary_rows": 50,
     "query_limit": 50, "expected_baseline_assessment": "pass"},
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(code, *args):
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def verify_sources(code):
    pins = {**SOURCE_PINS, **STORAGE_PINS}
    actual = {name: sha((code / name).read_bytes()) for name in pins}
    if actual != pins:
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
            raise RuntimeError(f"Node instrument failure: {message}")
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


def collect_observation(code, folder, node_script, node_binary, name, fixture,
                        query_limit, client, rows, route_requests):
    """Collect both callbacks before applying any baseline semantic expectation."""
    folder.mkdir()
    initial_rows = rows()
    request_start = len(route_requests)
    bridge = JsonlBridge([node_binary, str(node_script), str(code), name, str(CLOCK_TS)], folder)
    try:
        ready = bridge.receive()
        assert ready["kind"] == "ready" and ready["case"] == name
        assert ready["initial_cursor"] == INITIAL_CURSOR and ready["interval_ms"] == 15000
        assert ready["vm_contexts_created"] == 1 and ready["source_sha256"] == SOURCE_PINS
        assert ready["initial_snapshot"]["appended_elements"] == []
        polls = []
        for index in (1, 2):
            bridge.send({"kind": "poll", "poll": index})
            trips = []
            while True:
                message = bridge.receive()
                assert message["case"] == name and message["poll"] == index
                if message["kind"] == "get_request":
                    assert not trips and message["method"] == "GET"
                    assert re.fullmatch(r"/api/chat/recent\?since=\d+", message["url"])
                    # Actual unchanged JS generates this URL, including poll two's cursor.
                    response = client.get(message["url"])
                    body = response.get_data(as_text=True)
                    payload = response.get_json()
                    assert response.status_code == 200 and set(payload) == {"messages"}
                    assert isinstance(payload["messages"], list)
                    body_hash = sha(body.encode())
                    (folder / f"poll_{index}.response.json").write_text(body, encoding="utf-8")
                    trip = {"request": message, "status": response.status_code,
                            "body": body, "body_sha256": body_hash, "payload": payload,
                            "returned_message_ids": [row["id"] for row in payload["messages"]]}
                    trips.append(trip)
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
                    assert consumed["returned_message_ids"] == trip["returned_message_ids"]
                    assert message["vm_contexts_created"] == 1 and not message["violations"]
                    assert message["callback_count"] == message["fetch_count"] == message["json_count"] == index
                    polls.append({"round_trip": trip, "completed_callback_checkpoint": message,
                                  "database_rows_after_callback": rows()})
                    break
        # finish requires two completed callbacks, two fetches and two consumed JSON bodies.
        finished = bridge.finish()
        assert finished["polls"] == [poll["completed_callback_checkpoint"] for poll in polls]
        assert finished["final_snapshot"] == polls[-1]["completed_callback_checkpoint"]["snapshot"]
        assert finished["vm_contexts_created"] == 1 and not finished["violations"]
        final_rows = rows()
        actual_requests = route_requests[request_start:]
        assert actual_requests == [{"method": "GET", "url": poll["round_trip"]["request"]["url"]} for poll in polls]
        result = {
            "observation": name, "fixture": fixture, "effective_recent_query_limit": query_limit,
            "clock_epoch_seconds": CLOCK_TS, "initial_cursor": INITIAL_CURSOR,
            "database_rows_before_poll_one": initial_rows,
            "node_ready": ready, "polls": polls, "node_finished": finished,
            "database_rows_after_node_finished": final_rows,
            "actual_flask_requests": actual_requests,
            "actual_GET_calls": sum(request["method"] == "GET" for request in actual_requests),
            "chat_POST_calls": sum(request["method"] == "POST" for request in actual_requests),
            "node_exited_successfully": True,
        }
    finally:
        bridge.close()
    result["node_pipes_closed"] = True
    return result


def run_fixture(code, workdir, node_script, node_binary, group, monkeypatch_type):
    folder = workdir / group["fixture"]
    data = folder / "data"
    data.mkdir(parents=True)
    observations, model_calls, tool_calls, route_requests = [], [], [], []
    result = None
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
        original_bound = reader.read
        original_function, original_code = original_bound.__func__, original_bound.__func__.__code__
        wrapper_calls = []

        def rows():
            return [dict(row) for row in reader.read(ALL_ROWS_SQL)]

        def commit_message(session, role, text, timestamp, register):
            row_id = writer.write(
                "INSERT INTO messages (session_id, role, content, register, timestamp) VALUES (?, ?, ?, ?, ?)",
                (session, role, text, register, timestamp))
            visible = reader.read_one(ALL_ROWS_SQL.replace(" ORDER BY id", " WHERE id = ?"), (row_id,))
            expected = {"id": row_id, "session_id": session, "role": role,
                        "content": text, "register": register, "timestamp": timestamp}
            assert visible is not None and dict(visible) == expected
            return {"writer_returned_row_id": row_id, "reader_confirmed_row": expected}

        def query_only_limit51(sql, params=()):
            matched = sql == RECENT_SQL
            applied_sql = FALSIFIER_SQL if matched else sql
            actual_rows = original_bound(applied_sql, params)
            wrapper_calls.append({"exact_recent_query_match": matched, "supplied_sql": sql,
                                  "delegated_sql": applied_sql, "params": list(params),
                                  "returned_message_ids": [row["id"] for row in actual_rows]})
            return actual_rows

        try:
            for session in (ORDINARY_SESSION, INTERNAL_SESSION):
                writer.write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)", (session, T, 0))
            commits = [commit_message(INTERNAL_SESSION, "nex", INTERNAL_TEXT, T + 1, "Analytical")]
            for index in range(1, group["ordinary_rows"] + 1):
                commits.append(commit_message(ORDINARY_SESSION, "user", f"Ordinary row {index}.",
                                              T + index + 1, "Conversational"))
            seed_rows = rows()
            assert seed_rows == [commit["reader_confirmed_row"] for commit in commits]
            assert [row["id"] for row in seed_rows] == list(range(1, len(seed_rows) + 1))
            assert [row["timestamp"] for row in seed_rows] == list(range(T + 1, T + len(seed_rows) + 1))
            app = create_app(state)

            @app.before_request
            def record_request():
                route_requests.append({"method": request.method, "url": request.full_path})

            client = app.test_client()
            restoration = None
            if group["falsifier"]:
                reader.read = query_only_limit51
            try:
                observations.append(collect_observation(
                    code, folder / "first_observation", node_script, node_binary,
                    group["fixture"], group["fixture"], 51 if group["falsifier"] else 50,
                    client, rows, route_requests))
            finally:
                if group["falsifier"]:
                    reader.read = original_bound
                    assert reader.read is original_bound
                    assert reader.read.__self__ is reader and reader.read.__func__ is original_function
                    assert reader.read.__func__.__code__ is original_code and type(reader).read is original_function
                    verify_sources(code)
                    assert not git(code, "status", "--porcelain")
                    restoration = {
                        "captured_bound_method_identity_restored": True,
                        "reader_receiver_identity_preserved": True,
                        "canonical_function_and_code_identity_preserved": True,
                        "Reader_class_method_unchanged": True,
                        "source_pins_rechecked": True, "runtime_clean_at_restoration": True,
                        "restoration_method": "Assign the captured canonical bound method back to the same private Reader instance",
                    }
            if group.get("restore_and_repeat"):
                assert reader is readers["conversations"] and reader.read is original_bound
                observations.append(collect_observation(
                    code, folder / "restored_observation", node_script, node_binary,
                    "restored_overflow", group["fixture"], 50, client, rows, route_requests))
            final_rows = rows()
            assert not model_calls and not tool_calls
            result = {
                "fixture": group["fixture"], "ordinary_row_count": group["ordinary_rows"],
                "internal_row_count": 1, "initial_commits": commits, "seeded_database_rows": seed_rows,
                "internal_row_id": commits[0]["writer_returned_row_id"],
                "rows_after_all_observations": final_rows,
                "post_seed_write_schedule": "The fixture issues no explicit message writes after seeding; Writer activity is not instrumented.",
                "observation_names": [observation["observation"] for observation in observations],
                "same_database_and_Reader_reused_for_restored_observation": bool(group.get("restore_and_repeat")),
                "restored_observation_has_fresh_VM_and_same_initial_cursor": bool(group.get("restore_and_repeat")),
                "query_wrapper_installed": group["falsifier"], "wrapper_read_calls": wrapper_calls,
                "wrapper_restoration": restoration,
                "model_request_fn_calls": len(model_calls), "tool_registry_execute_calls": len(tool_calls),
                "actual_flask_requests": route_requests,
            }
        finally:
            # This cleanup is outside the dedicated baseline-assessment catch.
            if group["falsifier"]:
                reader.read = original_bound
                assert reader.read is original_bound and type(reader).read is original_function
            close_report = state.close()
            assert close_report["success"], close_report
            if result is not None:
                result["state_closed_successfully"] = True
                for observation in observations:
                    observation["fixture_state_closed_before_baseline_assessment"] = True
    return result, observations


def validate_completed_observation(observation, fixture):
    """Validate execution and the applied query outside the falsifier catch."""
    seed_rows = fixture["seeded_database_rows"]
    internal_id = fixture["internal_row_id"]
    expected_first = sorted(seed_rows, key=lambda row: row["timestamp"], reverse=True)[
        :observation["effective_recent_query_limit"]]
    maximum_ts = max(row["timestamp"] for row in seed_rows)
    assert observation["database_rows_before_poll_one"] == seed_rows
    assert observation["database_rows_after_node_finished"] == seed_rows
    assert fixture["rows_after_all_observations"] == seed_rows
    assert observation["node_exited_successfully"] and observation["node_pipes_closed"]
    assert observation["fixture_state_closed_before_baseline_assessment"]
    assert observation["actual_GET_calls"] == 2 and observation["chat_POST_calls"] == 0
    append_expected = [APPENDED_ELEMENT] if internal_id in [row["id"] for row in expected_first] else []
    for index, poll in enumerate(observation["polls"]):
        checkpoint, trip = poll["completed_callback_checkpoint"], poll["round_trip"]
        assert poll["database_rows_after_callback"] == seed_rows
        assert trip["payload"]["messages"] == (expected_first if index == 0 else [])
        assert trip["request"]["url"] == f"/api/chat/recent?since={INITIAL_CURSOR if index == 0 else maximum_ts}"
        assert trip["body_sha256"] == sha(trip["body"].encode())
        assert json.loads(trip["body"]) == trip["payload"]
        snapshot = checkpoint["snapshot"]
        assert snapshot["cursor"] == maximum_ts and snapshot["appended_elements"] == append_expected
        assert snapshot["created_element_count"] == len(append_expected)
        assert snapshot["document_lookups"] == ["chat-log"] * len(append_expected)
    cumulative = [len(poll["completed_callback_checkpoint"]["snapshot"]["appended_elements"])
                  for poll in observation["polls"]]
    observation["summary"] = {
        "returned_message_ids_per_poll": [poll["round_trip"]["returned_message_ids"] for poll in observation["polls"]],
        "response_body_sha256_per_poll": [poll["round_trip"]["body_sha256"] for poll in observation["polls"]],
        "internal_row_returned_per_poll": [internal_id in poll["round_trip"]["returned_message_ids"] for poll in observation["polls"]],
        "cumulative_appended_counts": cumulative,
        "newly_appended_counts": [cumulative[0], cumulative[1] - cumulative[0]],
        "cursors_after_callbacks": [poll["completed_callback_checkpoint"]["snapshot"]["cursor"] for poll in observation["polls"]],
        "database_row_count_after_each_callback": [len(poll["database_rows_after_callback"]) for poll in observation["polls"]],
        "internal_row_present_in_DB_after_each_callback": [any(row["id"] == internal_id for row in poll["database_rows_after_callback"]) for poll in observation["polls"]],
        "callback_count": observation["node_finished"]["callback_count"],
        "fetch_count": observation["node_finished"]["fetch_count"],
        "json_count": observation["node_finished"]["json_count"],
        "violations": observation["node_finished"]["violations"],
    }


def original_limit50_expectation(observation, fixture):
    """The only assertion eligible for the expected falsifier classification."""
    expected_first = sorted(fixture["seeded_database_rows"], key=lambda row: row["timestamp"], reverse=True)[:50]
    internal_id = fixture["internal_row_id"]
    included = internal_id in [row["id"] for row in expected_first]
    expected_internal = [included, False]
    expected_appends = [int(included), int(included)]
    actual_internal = observation["summary"]["internal_row_returned_per_poll"]
    actual_appends = observation["summary"]["cumulative_appended_counts"]
    assert actual_internal == expected_internal and actual_appends == expected_appends, (
        f"Original LIMIT 50 expectation: internal row id={internal_id}; "
        f"expected internal-ID inclusion per poll {expected_internal}, observed {actual_internal}; "
        f"expected cumulative appended counts {expected_appends}, observed {actual_appends}."
    )


def assess_original_expectation(observation, fixture):
    expected_failure = observation["observation"] == "falsifier_overflow"
    # Only the deliberately narrow assertion above is inside this catch.
    try:
        original_limit50_expectation(observation, fixture)
    except AssertionError as exc:
        if not expected_failure:
            raise
        assert type(exc) is AssertionError and str(exc).startswith("Original LIMIT 50 expectation:")
        return {"status": "expected_assertion_failure", "exception_type": type(exc).__name__,
                "exception_message": str(exc), "both_callbacks_and_node_finish_observed_before_assessment": True,
                "fixture_cleanup_completed_before_assessment": True,
                "classification_scope": "Dedicated original LIMIT 50 internal-ID/append expectation only; execution errors are not caught"}
    assert not expected_failure, "LIMIT 51 overflow failed to falsify the original LIMIT 50 assertion"
    return {"status": "pass", "exception_type": None,
            "both_callbacks_and_node_finish_observed_before_assessment": True,
            "fixture_cleanup_completed_before_assessment": True}


def semantic_projection(observation):
    return {
        "initial_rows": observation["database_rows_before_poll_one"],
        "final_rows": observation["database_rows_after_node_finished"],
        "polls": [{"url": poll["round_trip"]["request"]["url"],
                   "body": poll["round_trip"]["body"], "body_sha256": poll["round_trip"]["body_sha256"],
                   "snapshot": poll["completed_callback_checkpoint"]["snapshot"],
                   "rows_after_callback": poll["database_rows_after_callback"]} for poll in observation["polls"]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--node", default="node")
    args = parser.parse_args()
    code, workdir = args.code.resolve(), args.workdir.resolve()
    output = args.output.resolve()
    # All destination refusals precede evidence creation and fixture execution.
    if output.is_relative_to(code):
        raise RuntimeError("Receipt output must be outside the runtime checkout")
    if args.output.exists() or args.output.is_symlink() or output.exists():
        raise RuntimeError("Receipt output must be a new path, not an existing file or symlink")
    if workdir.is_relative_to(code):
        raise RuntimeError("Evidence workdir must be outside the disposable runtime checkout")
    if output == workdir:
        raise RuntimeError("Receipt output cannot be the evidence directory")
    if git(code, "rev-parse", "HEAD") != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        raise RuntimeError("Requires a clean disposable exact-505 checkout")
    before = verify_sources(code)
    script = Path(__file__).resolve()
    node_script = script.with_name("exp_chat_recent_limit50_source_2026_11_30.cjs")
    python_hash, node_hash = sha(script.read_bytes()), sha(node_script.read_bytes())
    if node_hash != PREDECESSOR["node_sha256"]:
        raise RuntimeError("Node observer must be byte-identical to the pinned published predecessor")
    workdir.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, str(code))
    import pytest
    fixtures, observations = [], []
    for group in GROUPS:
        fixture, collected = run_fixture(code, workdir, node_script, args.node, group, pytest.MonkeyPatch)
        fixtures.append(fixture)
        observations.extend(collected)
    # All observations and all state cleanup have finished before any semantic assessment.
    assert len(fixtures) == 4 and len(observations) == 5
    fixture_by_name = {fixture["fixture"]: fixture for fixture in fixtures}
    for fixture in fixtures:
        matches = [call for call in fixture["wrapper_read_calls"] if call["exact_recent_query_match"]]
        if fixture["query_wrapper_installed"]:
            maximum_ts = T + fixture["ordinary_row_count"] + 1
            assert len(matches) == 2
            assert [call["params"] for call in matches] == [[INITIAL_CURSOR], [maximum_ts]]
            assert all(call["supplied_sql"] == RECENT_SQL and call["delegated_sql"] == FALSIFIER_SQL for call in matches)
            assert fixture["wrapper_restoration"]["captured_bound_method_identity_restored"]
        else:
            assert not matches and not fixture["wrapper_read_calls"]
        assert all(call["supplied_sql"] == call["delegated_sql"] for call in fixture["wrapper_read_calls"] if not call["exact_recent_query_match"])
        fixture["exact_recent_query_interceptions"] = len(matches)
    for observation in observations:
        fixture = fixture_by_name[observation["fixture"]]
        validate_completed_observation(observation, fixture)
    by_name = {observation["observation"]: observation for observation in observations}
    assert semantic_projection(by_name["baseline_fit"]) == semantic_projection(by_name["falsifier_fit"])
    assert semantic_projection(by_name["baseline_overflow"]) == semantic_projection(by_name["restored_overflow"])
    assert by_name["falsifier_overflow"]["database_rows_after_node_finished"] == by_name["restored_overflow"]["database_rows_before_poll_one"]
    after = verify_sources(code)
    assert before == after and not git(code, "status", "--porcelain")
    assert sha(script.read_bytes()) == python_hash and sha(node_script.read_bytes()) == node_hash
    # Source/cleanup/comparison assertions above also cannot be classified as falsifier kills.
    for observation in observations:
        observation["original_limit50_assessment"] = assess_original_expectation(observation, fixture_by_name[observation["fixture"]])
    counts = {
        "passed": sum(observation["original_limit50_assessment"]["status"] == "pass" for observation in observations),
        "expected_assertion_failures": sum(observation["original_limit50_assessment"]["status"] == "expected_assertion_failure" for observation in observations),
    }
    assert counts == {"passed": 4, "expected_assertion_failures": 1}
    result = {
        "artifact": "Seeded newest-50 GET/source-consumer boundary with query-only LIMIT 51 falsifier",
        "runtime_head": RUNTIME_HEAD, "runtime_tree": git(code, "rev-parse", "HEAD^{tree}"),
        "python_instrument_sha256": python_hash, "node_instrument_sha256": node_hash,
        "predecessor": PREDECESSOR, "node_observer_byte_identical_to_predecessor": True,
        "source_sha256_before": before, "source_sha256_after": after,
        "python_version": platform.python_version(), "pytest_version": pytest.__version__,
        "clock_epoch_seconds": CLOCK_TS, "T": T, "initial_cursor": INITIAL_CURSOR,
        "recent_query": RECENT_SQL, "in_memory_falsifier_query": FALSIFIER_SQL,
        "control_inventory": CONTROL_INVENTORY,
        "database_fixtures_seeded": len(fixtures), "observations_completed": len(observations),
        "original_limit50_assessment_counts": counts,
        "fixtures": fixtures, "observations": observations,
        "fit_falsifier_semantically_identical_to_baseline": True,
        "restored_overflow_semantically_identical_to_baseline": True,
        "actual_GET_calls": sum(observation["actual_GET_calls"] for observation in observations),
        "chat_POST_calls": sum(observation["chat_POST_calls"] for observation in observations),
        "model_request_fn_calls": sum(fixture["model_request_fn_calls"] for fixture in fixtures),
        "tool_registry_execute_calls": sum(fixture["tool_registry_execute_calls"] for fixture in fixtures),
        "runtime_clean_before_and_after": True, "current_instrument_files_unchanged": True,
        "browser_verified": False, "full_app_executed": False,
        "native_DOM_or_HTML_parser_executed": False, "network_monitoring": False,
        "transport": "Actual source-generated URLs and real Flask GET response bodies carried over local JSONL stdio pipes",
        "claim_boundaries": [
            "Four canonical temporary DB fixtures contain explicitly seeded rows; five complete polling observations are recorded.",
            "Each observation uses one persistent Node VM and lexical cursor across exactly two completed callbacks; a new VM is used for each observation.",
            "Every row is Writer-committed and Reader-visible before poll one; timestamps are distinct and no SQL tie-order contract is assumed.",
            "The real endpoint chooses the newest rows across ordinary and internal sessions before the unchanged JS filters for internal_ sessions.",
            "The LIMIT 51 falsifier changes only exact recent-message SQL delegated by one private Reader instance; it is not a production remedy.",
            "Both callbacks, raw GET bodies, final DB observations, Node completion, wrapper restoration and resource cleanup finish before baseline assessment.",
            "The expected AssertionError comes only from the original internal-ID/append expectation; setup, transport, cleanup and other validation failures are not accepted as falsifier evidence.",
            "Restored overflow reuses the same DB and Reader as falsifier overflow, with no fixture-issued writes and a fresh VM reset to T.",
            "The omitted internal row remains in the database after the two observed baseline polls; permanent loss, later recovery and a completeness contract are not established.",
            "The Node element-property model performs no native HTML parsing, layout, browser reload or full-app execution, and this run does not monitor network activity.",
            "The initial cursor is deliberately fixed at T; initial-window behavior and overlapping callbacks are separate experiments.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as receipt:
        receipt.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"database_fixtures_seeded": len(fixtures), "observations_completed": len(observations),
                      "actual_GET_calls": result["actual_GET_calls"], "original_limit50_assessment_counts": counts,
                      "cumulative_appended_counts": {observation["observation"]: observation["summary"]["cumulative_appended_counts"] for observation in observations},
                      "output": str(output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
