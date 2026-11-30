"""Trace-only operation-verification probe (research artifact; not a CI test).

The file name deliberately does not match test_*.py, so CI does not collect it.
Run: copy to <dir>/test_probe.py and run pytest with the checkout on sys.path
(requires tests/test_chat_turn_lineage_characterization.py from the #491 stack).
Expected on #505 head 997d8dac: 14 passed.

Real influence_trace.TraceContext, real ToolCaller / ToolRegistry, real
expectations.adjudicate (only for mapping a caller-computed exact-label
discrepancy to a verdict). Disposable scratch directory and temporary JSONL.
The expected value is supplied by the fixture, never taken from the tool.

No production code, schema, producer, database or event store is added. The
verification event below is written by this test only.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os

import pytest

SENTENCE = "calculate 15 * 37"
EXPECTED = "555"          # independently supplied by the fixture (15 * 37 computed by hand)
WRONG_EXPECTED = "554"


# ---------------------------------------------------------------- helpers --

def _env(tmp_path, monkeypatch, *, overlay="1"):
    data = tmp_path / "data"
    data.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data))
    monkeypatch.setenv("NEX5_TRACE_OVERLAY", overlay)
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
    sink = tmp_path / "trace.jsonl"
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_PATH", str(sink))
    return sink


def _lines(sink):
    if not sink.exists():
        return []
    return [json.loads(line) for line in sink.read_text(encoding="utf-8").splitlines() if line]


def _sha(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def _route_error_type(result):
    # identical expression to gui/server.py tool_execution metadata
    return type(getattr(result, "error", None)).__name__ if getattr(result, "error", None) else None


def record_verification(trace, *, execution_event_id, tool_name, kwargs, result, expected):
    """TEST-ONLY verifier. Never records `confirmed` without parent, success and a result."""
    from theory_x.stage_world.expectations import adjudicate
    if not execution_event_id:
        decision, reason = "unverified", "missing_execution_parent"
    elif result is None:
        decision, reason = "unverified", "missing_result"
    elif not result.success:
        decision, reason = "unverified", "execution_failed"
    elif result.output in (None, ""):
        decision, reason = "unverified", "missing_result"
    else:
        # The fixture supplies `expected`; this test computes the exact-label
        # discrepancy. adjudicate() only maps 0/1 to confirmed/violated.
        discrepancy = 0.0 if result.output == expected else 1.0
        decision, _, _ = adjudicate("exact_label", None, None, discrepancy)
        reason = "match" if discrepancy == 0.0 else "mismatch"
    metadata = {
        "tool_name": tool_name,
        "operation": "tool_result_verification",
        "strategy": "exact_label",
        "decision": decision,
        "reason_code": reason,
        "success": bool(result.success) if result is not None else None,
        # strings under non-label keys are digested by the existing sanitizer
        "typed_input": json.dumps(kwargs, sort_keys=True),
        "expected_result": expected,
        "actual_result": "" if result is None else result.output,
    }
    event_id = trace.record(
        "tool_use", "tool_verification",
        parent_ids=[execution_event_id] if execution_event_id else [],
        metadata=metadata,
    )
    return event_id, decision, reason


def _direct_turn(trace, *, expected=EXPECTED, code=None, perturb=None, drop_parent=False):
    """Real selection, typed input and execution; route-identical execution event."""
    from theory_x.stage_capability.tool_caller import ToolCaller
    from theory_x.stage_capability.tools import ToolRegistry
    registry = ToolRegistry(beliefs_reader=None)
    caller = ToolCaller(registry)
    input_id = trace.input(SENTENCE, source="probe")
    tool_name = caller.should_use_tool(SENTENCE)
    kwargs = caller.build_tool_kwargs(SENTENCE, tool_name) if code is None else {"code": code}
    result = registry.execute(tool_name, **kwargs)
    if perturb is not None:
        result = perturb(result)
    exec_id = trace.record("tool_use", "tool_execution", parent_ids=[input_id], metadata={
        "tool_name": tool_name, "success": bool(result.success),
        "error_type": _route_error_type(result)})
    return record_verification(trace, execution_event_id=None if drop_parent else exec_id,
                               tool_name=tool_name, kwargs=kwargs, result=result,
                               expected=expected), result


# ------------------------------------------------- Experiment A (direct) --

def test_A_direct_correct_result_confirms_and_is_parented(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    trace = TraceContext("probe", sink_path=sink)
    (vid, decision, reason), result = _direct_turn(trace)
    assert (decision, reason) == ("confirmed", "match")
    events = _lines(sink)
    by_event = {e["event"]: e for e in events}
    ver, exe = by_event["tool_verification"], by_event["tool_execution"]
    assert ver["parent_ids"] == [exe["event_id"]]
    md = ver["metadata"]
    assert (md["tool_name"], md["decision"], md["reason_code"], md["success"]) == \
        ("python_exec", "confirmed", "match", True)
    assert md["typed_input"]["sha256"] == _sha(json.dumps({"code": "print(15 * 37)"}, sort_keys=True))
    assert md["expected_result"]["sha256"] == md["actual_result"]["sha256"] == _sha("555")


# --------------------------------------------------- Experiment A (route) --

def test_A_route_verification_parents_to_the_real_route_execution_event(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    from theory_x.stage_capability import tools as tools_mod
    from tests.test_chat_turn_lineage_characterization import _run_turn
    captured = []
    real_execute = tools_mod.ToolRegistry.execute

    def spy(self, tool_name, **kwargs):            # observes; does not alter behaviour
        result = real_execute(self, tool_name, **kwargs)
        captured.append((tool_name, kwargs, result))
        return result

    monkeypatch.setattr(tools_mod.ToolRegistry, "execute", spy)
    run = _run_turn(tmp_path, monkeypatch, sentence=SENTENCE)
    sink = tmp_path / "trace.jsonl" if (tmp_path / "trace.jsonl").exists() else None
    events = run["events"]
    exe = next(e for e in events if e["event"] == "tool_execution")
    tool_name, kwargs, result = captured[-1]
    sink_path = next(p for p in tmp_path.rglob("*.jsonl"))
    trace = TraceContext("probe", sink_path=sink_path, trace_id=exe["trace_id"])
    vid, decision, reason = record_verification(
        trace, execution_event_id=exe["event_id"], tool_name=tool_name,
        kwargs=kwargs, result=result, expected=EXPECTED)
    assert (decision, reason) == ("confirmed", "match")
    after = _lines(sink_path)
    ver = next(e for e in after if e["event"] == "tool_verification")
    assert ver["parent_ids"] == [exe["event_id"]] and ver["trace_id"] == exe["trace_id"]
    print("route event sequence:", [(e["stage"], e["event"]) for e in after])


# -------------------------------------------- Experiment B (falsification) --

def test_B2_wrong_expected_is_violated(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    (vid, decision, reason), _ = _direct_turn(TraceContext("probe", sink_path=sink),
                                              expected=WRONG_EXPECTED)
    assert (decision, reason) == ("violated", "mismatch")
    ver = next(e for e in _lines(sink) if e["event"] == "tool_verification")
    assert ver["metadata"]["expected_result"]["sha256"] != ver["metadata"]["actual_result"]["sha256"]


def test_B3_missing_result_is_never_confirmed(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    (vid, decision, reason), _ = _direct_turn(
        TraceContext("probe", sink_path=sink),
        perturb=lambda r: dataclasses.replace(r, output=""))
    assert (decision, reason) == ("unverified", "missing_result")


def test_B4_failed_execution_is_never_confirmed(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    (vid, decision, reason), result = _direct_turn(TraceContext("probe", sink_path=sink),
                                                   code="import os")
    assert result.success is False
    assert (decision, reason) == ("unverified", "execution_failed")
    exe = next(e for e in _lines(sink) if e["event"] == "tool_execution")
    assert exe["metadata"] == {"tool_name": "python_exec", "success": False, "error_type": "str"}


def test_B5_missing_execution_parent_is_never_confirmed(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    (vid, decision, reason), _ = _direct_turn(TraceContext("probe", sink_path=sink),
                                              drop_parent=True)
    assert (decision, reason) == ("unverified", "missing_execution_parent")
    ver = next(e for e in _lines(sink) if e["event"] == "tool_verification")
    assert ver["parent_ids"] == []


def test_B5b_trace_accepts_a_fabricated_parent_id(tmp_path, monkeypatch):
    """The trace does not validate parent references: integrity is the reader's job."""
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    trace = TraceContext("probe", sink_path=sink)
    eid = trace.record("tool_use", "tool_verification", parent_ids=["not-a-real-event"],
                       metadata={"decision": "confirmed"})
    assert eid is not None
    ids = {e["event_id"] for e in _lines(sink)}
    assert "not-a-real-event" not in ids


def test_B6_trace_disabled_records_nothing(tmp_path, monkeypatch):
    from influence_trace import TraceContext, new_trace
    sink = _env(tmp_path, monkeypatch, overlay="0")
    assert new_trace("chat_turn") is None
    trace = TraceContext("probe", sink_path=sink, enabled=False)
    (vid, decision, reason), _ = _direct_turn(trace)
    assert vid is None and not sink.exists()
    # the in-process verdict exists but nothing durable records it
    assert decision == "unverified" and reason == "missing_execution_parent"


@pytest.mark.parametrize("bad", ["trace.txt", "link.jsonl"])
def test_B7_rejected_sink_records_nothing(tmp_path, monkeypatch, bad):
    from influence_trace import TraceContext
    _env(tmp_path, monkeypatch)
    target = tmp_path / bad
    if bad == "link.jsonl":
        real = tmp_path / "real.jsonl"
        real.write_text("", encoding="utf-8")
        os.symlink(real, target)
    trace = TraceContext("probe", sink_path=target)
    (vid, decision, reason), _ = _direct_turn(trace)
    assert vid is None
    assert decision == "unverified" and reason == "missing_execution_parent"
    if bad == "trace.txt":
        assert not target.exists()
    else:
        assert (tmp_path / "real.jsonl").read_text(encoding="utf-8") == ""


def test_B8_no_raw_sentence_arguments_or_result_in_jsonl(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    _direct_turn(TraceContext("probe", sink_path=sink))
    text = sink.read_text(encoding="utf-8")
    values = []

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        else:
            values.append(o)
    for e in _lines(sink):
        walk(e)
    for raw in (SENTENCE, "print(15 * 37)", '{"code": "print(15 * 37)"}', "555"):
        assert raw not in values
    assert '"555"' not in text and "15 * 37" not in text


def test_B8b_numeric_values_are_not_digested(tmp_path, monkeypatch):
    """Contract nuance: only strings are digested; a numeric result is written verbatim."""
    from influence_trace import TraceContext
    sink = _env(tmp_path, monkeypatch)
    TraceContext("probe", sink_path=sink).record("tool_use", "probe_numeric",
                                                 metadata={"actual_value": 555})
    assert _lines(sink)[0]["metadata"]["actual_value"] == 555


# -------------------------------------------- Experiment C (answerability) --

def test_C_answerability_from_the_trace_file_alone(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    from theory_x.stage_capability import tools as tools_mod
    from tests.test_chat_turn_lineage_characterization import _run_turn
    captured = []
    real_execute = tools_mod.ToolRegistry.execute
    monkeypatch.setattr(tools_mod.ToolRegistry, "execute",
                        lambda self, n, **k: captured.append((n, k, real_execute(self, n, **k)))
                        or captured[-1][2])
    run = _run_turn(tmp_path, monkeypatch, sentence=SENTENCE)
    sink = next(p for p in tmp_path.rglob("*.jsonl"))
    exe = next(e for e in run["events"] if e["event"] == "tool_execution")
    n, k, r = captured[-1]
    record_verification(TraceContext("probe", sink_path=sink, trace_id=exe["trace_id"]),
                        execution_event_id=exe["event_id"], tool_name=n, kwargs=k,
                        result=r, expected=EXPECTED)
    # ---- from here on: ONLY the file ----
    events = _lines(sink)
    kinds = [(e["stage"], e["event"]) for e in events]
    by = {}
    for e in events:
        by.setdefault(e["event"], []).append(e)
    print("events:", kinds)
    for e in events:
        print("  ", e["stage"], e["event"], "parents=", len(e["parent_ids"]), "md=", sorted(e["metadata"]))
    ver = by["tool_verification"][0]
    ids = {e["event_id"]: e for e in events}
    chain = []
    cur = ver
    while cur["parent_ids"]:
        cur = ids.get(cur["parent_ids"][0])
        if cur is None:
            break
        chain.append(cur["event"])
    print("verification ancestry:", chain)
    assert by["tool_execution"][0]["metadata"]["tool_name"] == "python_exec"     # selected op
    assert ver["metadata"]["decision"] == "confirmed"                              # verdict
    assert chain[0] == "tool_execution"
    assert chain[-1] == "received"                    # input_arrival event name


def test_C2_second_context_on_same_trace_reuses_sequence_numbers(tmp_path, monkeypatch):
    """A verifier writing from another TraceContext collides with the route's sequence."""
    from influence_trace import TraceContext
    from tests.test_chat_turn_lineage_characterization import _run_turn
    run = _run_turn(tmp_path, monkeypatch, sentence=SENTENCE)
    sink = next(p for p in tmp_path.rglob("*.jsonl"))
    exe = next(e for e in run["events"] if e["event"] == "tool_execution")
    TraceContext("probe", sink_path=sink, trace_id=exe["trace_id"]).record(
        "tool_use", "tool_verification", parent_ids=[exe["event_id"]], metadata={"decision": "confirmed"})
    seqs = [(e["sequence"], e["producer"], e["event"]) for e in _lines(sink)
            if e["trace_id"] == exe["trace_id"]]
    numbers = [s for s, _, _ in seqs]
    print("sequences:", seqs[:2], "...", seqs[-1])
    assert len(numbers) != len(set(numbers))          # duplicate sequence within one trace_id
