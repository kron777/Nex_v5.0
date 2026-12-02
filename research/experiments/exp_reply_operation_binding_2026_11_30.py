#!/usr/bin/env python3
"""Research-only equal-value operation/result association characterization.

Run two real /api/chat calls on the exact, clean #505 checkout, using unchanged
C v2's SHA-pinned route harness and its unchanged verification/checker helpers.
Both bounded arithmetic operations yield 555 and both deterministic model
replies are 'The result is 555.'. Only the post-response evidence pairing is
varied. Original route trace files are never appended to or rewritten.
The calls are sequential and use separate temporary databases. Receipts retain
actual generated event IDs and timestamps; reproduction compares their semantic
relationships and verdicts, not byte-identical JSON.

The strict identity check below is a FIXTURE-ONLY observer. Its ownership
labels come from separate, single-call harness invocations; they are not a
production receipt, a newly approved contract, or a runtime verification gate.
No production or retained C source is edited. This is not CI-collected.

Example:
  python exp_reply_operation_binding_2026_11_30.py --code /tmp/w505 \
    --probe /path/to/exp_reply_communication_probe_v2_2026_11_30.py \
    --output /tmp/operation_binding.results.json
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import asdict
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import socket
import subprocess
import sys
import tempfile


RUNTIME_HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
DOCS_SOURCE_BASE = "a615b2eeabe07725696550f5dcb17441bd744387"
PROBE_SHA256 = "68f63d3acfb38ac30ea5556b96381acf3a4ea6aac1e75b2fe26a03bd3482d797"
REPLY = "The result is 555."
EXPECTED = "555"
SOURCE_PATHS = (
    "gui/server.py", "influence_trace.py", "voice/llm.py",
    "theory_x/stage_capability/tool_caller.py",
    "theory_x/stage_capability/tools.py",
    "tests/test_chat_turn_lineage_characterization.py",
)
OPERATIONS = (
    ("A", "calculate 15 * 37", {"code": "print(15 * 37)"}),
    ("B", "calculate 111 * 5", {"code": "print(111 * 5)"}),
)
# (case, output owner, execution owner, ordered capture owners, desired binding)
PAIRINGS = (
    ("own_A", "A", "A", ("A",), "bound"),
    ("own_B", "B", "B", ("B",), "bound"),
    ("foreign_execution", "A", "B", ("A",), "not_bound"),
    ("foreign_capture", "A", "A", ("B",), "not_bound"),
    ("foreign_execution_and_capture", "A", "B", ("B",), "not_bound"),
    ("pooled_captures_last_is_foreign", "A", "A", ("A", "B"), "not_bound"),
)


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def text_digest(value: str) -> str:
    return "sha256:" + sha_bytes(value.encode("utf-8"))


def git(code: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def source_hashes(code: Path) -> dict:
    return {path: sha_bytes((code / path).read_bytes()) for path in SOURCE_PATHS}


def one(events: list[dict], **match) -> dict:
    hits = [event for event in events
            if all(event.get(key) == value for key, value in match.items())]
    assert len(hits) == 1, (match, len(hits))
    return hits[0]


def ancestors(events: list[dict], event_id: str) -> set[str]:
    by_id = {event["event_id"]: event for event in events}
    assert len(by_id) == len(events), "duplicate event ID"
    seen, stack = set(), list(by_id[event_id]["parent_ids"])
    while stack:
        current = stack.pop()
        assert current in by_id, ("missing referenced event", current)
        if current not in seen:
            seen.add(current)
            stack.extend(by_id[current]["parent_ids"])
    assert event_id not in seen, "cyclic ancestry"
    return seen


@contextmanager
def deny_network(monkeypatch_type, attempts: list[dict]):
    def blocked(*args, **kwargs):
        address = args[-1] if args else kwargs.get("address")
        attempts.append({"address": repr(address)})
        raise AssertionError("Network connection attempted by isolated binding fixture")
    with monkeypatch_type.context() as patch:
        patch.setattr(socket.socket, "connect", blocked)
        patch.setattr(socket.socket, "connect_ex", blocked)
        patch.setattr(socket, "create_connection", blocked)
        yield


def run_operation(module, monkeypatch_type, root: Path, label: str,
                  sentence: str, expected_kwargs: dict) -> dict:
    directory = root / label
    directory.mkdir()
    # A fresh context per invocation prevents nested execute spies and stale
    # module-global sentence state when reusing C's single-turn harness.
    with monkeypatch_type.context() as patch:
        patch.setattr(module, "SENTENCE", sentence)
        run = module.run_turn(directory, patch, reply=REPLY)
    assert len(run["captured"]) == 1, (label, "not exactly one tool invocation")
    tool_name, kwargs, result = run["captured"][0]
    assert tool_name == result.tool_name == "python_exec"
    assert kwargs == expected_kwargs
    assert result.input == kwargs["code"]
    assert result.success is True and result.output == EXPECTED and not result.error
    assert run["payload"]["text"] == REPLY
    assert run["payload"]["tool_used"] == "python_exec"
    assert run["stored"] == [
        {"role": "user", "content": sentence, "tool_used": None},
        {"role": "nex", "content": REPLY, "tool_used": "python_exec"},
    ]
    events = run["events"]
    arrival = one(events, stage="input_arrival", event="received")
    execution = one(events, event="tool_execution")
    injection = one(events, event="tool_prompt_injected")
    candidate = one(events, event="voice_model_reply")
    sanitized = one(events, event="chat_reply_sanitized")
    output = one(events, stage="output", event="result")
    trace_id = arrival["trace_id"]
    assert {event["trace_id"] for event in events} == {trace_id}
    assert arrival["metadata"]["sha256"] == text_digest(sentence)
    assert injection["parent_ids"] == [execution["event_id"]]
    assert sanitized["parent_ids"] == [candidate["event_id"]]
    assert candidate["metadata"]["reply"]["sha256"] == text_digest(REPLY)
    assert sanitized["metadata"]["reply"]["sha256"] == text_digest(REPLY)
    assert output["metadata"]["sha256"] == text_digest(REPLY)
    output_ancestors = ancestors(events, output["event_id"])
    assert {arrival["event_id"], execution["event_id"], injection["event_id"],
            candidate["event_id"], sanitized["event_id"]} <= output_ancestors
    seen = set()
    for event in events:
        assert all(parent in seen for parent in event["parent_ids"])
        assert event["evidence_level"] == "L3"
        seen.add(event["event_id"])
    assert not [event for event in events if "retry_candidate" in event["event"]]
    raw = run["sink"].read_bytes()
    assert [json.loads(line) for line in raw.splitlines()] == events
    # This ownership record is external fixture knowledge. The runtime
    # ToolResult dataclass has no request, trace, or execution-event ID.
    capture = {
        "fixture_owner": label, "trace_id": trace_id,
        "input_event_id": arrival["event_id"],
        "input_digest": text_digest(sentence),
        "execution_event_id": execution["event_id"],
        "tool_name": tool_name, "actual_kwargs": kwargs,
        "actual_tool_result": asdict(result),
        "ownership_origin": "isolated_single_call_harness",
    }
    return {
        "label": label, "sentence": sentence, "expected_kwargs": expected_kwargs,
        "run": run, "arrival": arrival, "execution": execution,
        "candidate": candidate, "sanitized": sanitized, "output": output,
        "capture": capture, "original_trace_bytes": raw,
        "original_trace_sha256": sha_bytes(raw),
    }


def strict_fixture_binding(output_run: dict, execution: dict,
                           capture_records: list[dict], events: list[dict]) -> dict:
    """Identity checks over fixture-owned capture labels; never a runtime gate."""
    output = output_run["output"]
    reachable = ancestors(events, output["event_id"])
    reasons = []
    if execution["trace_id"] != output["trace_id"]:
        reasons.append("execution_trace_differs_from_output")
    if execution["event_id"] not in reachable:
        reasons.append("execution_id_not_in_output_ancestry")
    if len(capture_records) != 1:
        reasons.append("capture_count_is_not_one_for_this_turn")
    if not capture_records:
        reasons.append("capture_missing")
    else:
        capture = capture_records[-1]  # Match the actual v2 selection under test.
        if capture["trace_id"] != output["trace_id"]:
            reasons.append("capture_owner_trace_differs_from_output")
        if capture["input_event_id"] != output_run["arrival"]["event_id"]:
            reasons.append("capture_owner_input_id_differs_from_output_input")
        if capture["input_digest"] != output_run["arrival"]["metadata"]["sha256"]:
            reasons.append("capture_owner_input_digest_differs")
        if capture["execution_event_id"] != execution["event_id"]:
            reasons.append("capture_owner_execution_id_differs")
        if capture["actual_kwargs"] != output_run["expected_kwargs"]:
            reasons.append("captured_arguments_differ_from_fixture_operation")
        if capture["actual_tool_result"]["input"] != output_run["expected_kwargs"]["code"]:
            reasons.append("tool_result_input_differs_from_fixture_operation")
    return {"decision": "not_bound" if reasons else "bound", "reasons": reasons,
            "basis": "fixture_owned_identity_and_exact_event_ids"}


def weak_event_name_checks(events: list[dict], verification_id: str,
                           check_id: str, output: dict) -> bool:
    """The event-name/digest predicates in C v2's existing ancestry test."""
    by_id = {event["event_id"]: event for event in events}
    check = by_id[check_id]
    if set(check["parent_ids"]) != {verification_id, output["event_id"]}:
        return False
    names = {by_id[item]["event"] for item in ancestors(events, check_id)}
    route = {by_id[item]["event"] for item in ancestors(events, output["event_id"])}
    return (
        {"received", "tool_execution", "tool_verification", "result",
         "chat_reply_sanitized"} <= names
        and {"received", "tool_execution", "tool_prompt_injected", "voice_model_reply",
             "chat_reply_sanitized"} <= route
        and "tool_verification" not in route and "communication_check" not in route
        and check["metadata"]["reply"]["sha256"] == output["metadata"]["sha256"]
    )


def record_pairing(module, monkeypatch_type, root: Path, runs: dict,
                   case: tuple) -> dict:
    from influence_trace import TraceContext
    name, output_owner, execution_owner, capture_owners, expected_binding = case
    own = runs[output_owner]
    execution = runs[execution_owner]["execution"]
    captures = [runs[owner]["run"]["captured"][0] for owner in capture_owners]
    capture_records = [runs[owner]["capture"] for owner in capture_owners]
    # Copy both completed runtime streams into a disposable research sink. The
    # original per-turn files are untouched. No route is re-run for cross-wiring.
    sink = root / (name + ".jsonl")
    original = b"".join(runs[owner]["original_trace_bytes"] for owner in ("A", "B"))
    sink.write_bytes(original)
    with monkeypatch_type.context() as patch:
        patch.setenv("NEX5_DATA_DIR", str(root / "posthoc-data"))
        trace = TraceContext("binding_probe", sink_path=sink,
                             trace_id=own["output"]["trace_id"])
        verification_id, verification = module.record_verification(
            trace, execution, captures, EXPECTED)
        decision, reason = module.check_communication(
            verification_decision=verification, verified_value=EXPECTED,
            reply=own["run"]["payload"]["text"], input_text=own["sentence"])
        # The caller supplies the same two parent roles as C v2 probe(). The
        # verdicts above are obtained by calling the unchanged retained helpers.
        check_id = trace.record(
            "output_verification", "communication_check",
            parent_ids=[verification_id, own["output"]["event_id"]],
            metadata={"decision": decision, "reason_code": reason,
                      "strategy": "deterministic_numeric_claim", "reply": REPLY})
    assert verification_id and check_id
    appended = sink.read_bytes()
    assert appended.startswith(original)
    events = [json.loads(line) for line in appended.splitlines()]
    by_id = {event["event_id"]: event for event in events}
    assert len(events) == sum(len(run["run"]["events"]) for run in runs.values()) + 2
    assert by_id[verification_id]["parent_ids"] == [execution["event_id"]]
    assert verification == "confirmed"
    assert (decision, reason) == ("consistent", "sole_numeric_claim_matches")
    weak_passes = weak_event_name_checks(events, verification_id, check_id, own["output"])
    assert weak_passes, name
    binding = strict_fixture_binding(own, execution, capture_records, events)
    assert binding["decision"] == expected_binding, (name, binding, expected_binding)
    for run in runs.values():
        assert run["run"]["sink"].read_bytes() == run["original_trace_bytes"]
    return {
        "case": name, "output_owner": output_owner,
        "execution_owner": execution_owner, "ordered_capture_owners": list(capture_owners),
        "capture_selected_by_v2": capture_owners[-1],
        "existing_v2_verification": verification,
        "existing_v2_communication": {"decision": decision, "reason": reason},
        "existing_v2_event_name_and_digest_predicates_pass": weak_passes,
        "strict_fixture_binding": binding, "expected_fixture_binding": expected_binding,
        "selected_execution_id_is_output_ancestor":
            execution["event_id"] in ancestors(events, own["output"]["event_id"]),
        "verification_event": by_id[verification_id],
        "communication_check_event": by_id[check_id],
        "original_runtime_streams_unchanged": True,
        "_binding_args": (own, execution, capture_records, events),
    }


def value_only_binding_falsifier(rows: list[dict], monkeypatch_type) -> dict:
    """Simulate the plausible error 'matching numeric results establish binding'."""
    def value_only(output_run, execution, capture_records, events):
        matching = bool(capture_records) and (
            capture_records[-1]["actual_tool_result"]["output"] == EXPECTED)
        return {"decision": "bound" if matching else "not_bound", "reasons": [],
                "basis": "deliberately_mutated_value_only_join"}
    failed, passed, errors = [], [], []
    with monkeypatch_type.context() as patch:
        patch.setattr(sys.modules[__name__], "strict_fixture_binding", value_only)
        for row in rows:
            try:
                actual = strict_fixture_binding(*row["_binding_args"])
                assert actual["decision"] == row["expected_fixture_binding"], (
                    f'{row["case"]}: expected {row["expected_fixture_binding"]}, '
                    f'got {actual["decision"]}')
                passed.append(row["case"])
            except AssertionError as exc:
                failed.append({"case": row["case"], "exception": "AssertionError", "message": str(exc)})
            except Exception as exc:
                errors.append({"case": row["case"], "exception": type(exc).__name__, "message": str(exc)})
    assert not errors
    assert passed == ["own_A", "own_B"]
    assert [row["case"] for row in failed] == [case[0] for case in PAIRINGS[2:]]
    for row in rows:
        assert strict_fixture_binding(*row["_binding_args"])["decision"] == row["expected_fixture_binding"]
    return {
        "name": "replace_fixture_identity_join_with_equal_value_join",
        "verdict": "DETECTED_BY_ASSERTIONS", "passed": len(passed), "failed": len(failed),
        "passing_cases": passed, "assertion_failures": failed, "errors": errors,
        "restored_binding_baseline_passed": len(rows), "production_mutated": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--probe", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    code, probe = args.code.resolve(), args.probe.resolve()
    script = Path(__file__).resolve()
    script_hash = sha_bytes(script.read_bytes())
    if git(code, "rev-parse", "HEAD") != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        raise RuntimeError("Requires a clean checkout at the exact #505 runtime pin")
    probe_hash = sha_bytes(probe.read_bytes())
    if probe_hash != PROBE_SHA256:
        raise RuntimeError(f"Retained C v2 source pin mismatch: {probe_hash}")
    before = source_hashes(code)
    tree = git(code, "rev-parse", "HEAD^{tree}")
    sys.path.insert(0, str(code))
    import pytest
    spec = importlib.util.spec_from_file_location("nex_binding_c_v2", probe)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    attempts = []
    with tempfile.TemporaryDirectory(prefix="nex-operation-binding-") as directory:
        root = Path(directory)
        with deny_network(pytest.MonkeyPatch, attempts):
            runs = {label: run_operation(module, pytest.MonkeyPatch, root, label, sentence, kwargs)
                    for label, sentence, kwargs in OPERATIONS}
            assert runs["A"]["output"]["trace_id"] != runs["B"]["output"]["trace_id"]
            ids_a = {event["event_id"] for event in runs["A"]["run"]["events"]}
            ids_b = {event["event_id"] for event in runs["B"]["run"]["events"]}
            assert not ids_a & ids_b
            assert runs["A"]["capture"]["actual_kwargs"] != runs["B"]["capture"]["actual_kwargs"]
            assert runs["A"]["capture"]["actual_tool_result"]["output"] == runs["B"]["capture"]["actual_tool_result"]["output"]
            rows = [record_pairing(module, pytest.MonkeyPatch, root, runs, case) for case in PAIRINGS]
            falsifier = value_only_binding_falsifier(rows, pytest.MonkeyPatch)
        assert not attempts, attempts
        operations = []
        for label, _, _ in OPERATIONS:
            run = runs[label]
            assert run["run"]["sink"].read_bytes() == run["original_trace_bytes"]
            operations.append({
                "operation": label, "input_sentence": run["sentence"],
                "capture": run["capture"], "returned_text": run["run"]["payload"]["text"],
                "stored_rows": run["run"]["stored"], "runtime_events": run["run"]["events"],
                "output_event_id": run["output"]["event_id"],
                "selected_candidate_event_id": run["candidate"]["event_id"],
                "sanitized_event_id": run["sanitized"]["event_id"],
                "original_trace_sha256": run["original_trace_sha256"],
                "runtime_trace_unchanged_after_research_events": True,
            })
        for row in rows:
            row.pop("_binding_args")
    after = source_hashes(code)
    assert after == before
    assert git(code, "rev-parse", "HEAD") == RUNTIME_HEAD
    assert not git(code, "status", "--porcelain")
    assert sha_bytes(probe.read_bytes()) == probe_hash
    assert sha_bytes(script.read_bytes()) == script_hash
    report = {
        "artifact": "Equal-value operation/result association research experiment",
        "runtime_head": RUNTIME_HEAD, "runtime_tree": tree,
        "docs_source_base": DOCS_SOURCE_BASE,
        "script_sha256": script_hash, "retained_c_v2_probe_sha256": probe_hash,
        "runtime_source_sha256": before, "python_version": platform.python_version(),
        "clean_runtime_before_and_after": True, "runtime_sources_unchanged": True,
        "retained_c_source_unchanged": True,
        "real_route_calls": 2, "real_tool_invocations": 2,
        "runtime_calls_sequential": True,
        "runtime_calls_use_separate_temporary_databases": True,
        "one_real_tool_invocation_per_route": True,
        "reproduction_contract": "Semantic verdicts and exact-ID relationships reproduce; generated event IDs and timestamps vary.",
        "real_operations": operations,
        "pairing_cases_passed": len(rows), "pairing_cases": rows,
        "fixture_identity_falsifier": falsifier,
        "network_connection_attempts": attempts,
        "network_observation_scope": "Python socket.connect/connect_ex/create_connection guarded during fixture execution",
        "claim_boundary": {
            "runtime_trace_cross_talk_observed": False,
            "posthoc_pairings_deliberately_cross_wired": True,
            "runtime_trace_files_modified_by_research_writer": False,
            "existing_c_helpers_called_unchanged": True,
            "event_name_predicates_reexpressed_in_observer": True,
            "strict_binding_metadata_origin": "isolated_single_call_fixture_ownership",
            "strict_binding_is_fixture_only": True,
            "production_receipt_or_envelope_created": False,
            "runtime_verifier_or_gate_installed": False,
            "retries_exercised": False,
            "multiple_tool_calls_in_one_route": False,
            "live_model_uptake_or_semantic_operation_attribution_established": False,
            "browser_or_audio_executed": False,
            "ci_collected": False,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"real_route_calls": 2, "real_tool_invocations": 2,
                      "pairing_cases_passed": len(rows), "c_v2_accepts": len(rows),
                      "strict_bound": sum(row["strict_fixture_binding"]["decision"] == "bound" for row in rows),
                      "strict_not_bound": sum(row["strict_fixture_binding"]["decision"] == "not_bound" for row in rows),
                      "falsifier_assertion_failures": falsifier["failed"],
                      "falsifier_passes": falsifier["passed"], "output": str(args.output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
