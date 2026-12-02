"""Disposable-database experiment: can existing NEX infrastructure verify 15 x 37 = 555?

Reproducible research artifact, not a CI test: the file name deliberately does
not match test_*.py, so the default pytest collection ignores it. It uses the
real ToolCaller / ToolRegistry / expectations / commitments / chat route on
temporary stores only. No production schema change, no permanent producer.

Run from a checkout that contains tests/test_commitments.py and
tests/test_chat_turn_lineage_characterization.py (PR #491 stack):
    cp research/experiments/exp_operation_verification_2026_11_29.py /tmp/x/test_exp.py
    cd /tmp/x && NEX5_INTAKE_RESONANCE_OFF=1 python -I -c "import sys; \
        sys.path.insert(0, '<checkout>'); import pytest; sys.exit(pytest.main(['-q', 'test_exp.py']))"
Expected on main b0b1171d + the #491 test stack: 13 passed.
"""
from __future__ import annotations

import json
import time

import pytest

# ---------------------------------------------------------------- Tier A ----
# Operation identity, expected/actual result and verdict with existing pure code.

def test_A1_real_selection_typed_input_and_execution():
    from theory_x.stage_capability.tool_caller import ToolCaller
    from theory_x.stage_capability.tools import ToolRegistry
    registry = ToolRegistry(beliefs_reader=None)
    caller = ToolCaller(registry)
    sentence = "calculate 15 * 37"
    assert caller.should_use_tool(sentence) == "python_exec"
    kwargs = caller.build_tool_kwargs(sentence, "python_exec")
    assert kwargs == {"code": "print(15 * 37)"}
    result = registry.execute("python_exec", **kwargs)
    assert (result.tool_name, result.input, result.output, result.success, result.error) == \
        ("python_exec", "print(15 * 37)", "555", True, "")
    assert isinstance(result.output, str)          # untyped: the number is a string


def test_A2_existing_adjudication_math_verifies_and_falsifies():
    from theory_x.stage_world.expectations import adjudicate, LABEL_BASES
    assert "exact_label" in LABEL_BASES
    # exact label: caller supplies discrepancy 0/1
    assert adjudicate("exact_label", None, None, 0.0) == ("confirmed", None, 0.0)
    assert adjudicate("exact_label", None, None, 1.0) == ("violated", None, 1.0)
    # magnitude basis with a tolerance
    state, ratio, sal = adjudicate("absolute", 0.5, 4.0, abs(555 - 555.0))
    assert (state, ratio) == ("confirmed", 0.0)
    state, ratio, sal = adjudicate("absolute", 0.5, 4.0, abs(555 - 554.0))
    assert (state, ratio) == ("violated", 2.0)
    with pytest.raises(ValueError):                  # no evidence is not a verdict
        adjudicate("exact_label", None, None, None)


def test_A3_failure_kinds_collapse_to_one_trace_type():
    from theory_x.stage_capability.tools import ToolRegistry
    registry = ToolRegistry(beliefs_reader=None)
    blocked = registry.execute("python_exec", code="import os")
    refused = registry.execute("web_fetch", url="https://example.invalid/x")
    unknown = registry.execute("no_such_tool")
    kinds = []
    for r in (blocked, refused, unknown):
        assert r.success is False and r.error
        # the exact expression gui/server.py uses for trace metadata
        kinds.append(type(getattr(r, "error", None)).__name__ if getattr(r, "error", None) else None)
    print("errors:", [blocked.error, refused.error, unknown.error], "trace error_type:", kinds)
    assert kinds == ["str", "str", "str"]


# ---------------------------------------------------------------- Tier B ----
# Can the expectations ledger carry an operation claim without code changes?

from tests.test_commitments import _Store, C, X, T0, HOUR  # noqa: E402


def _header_values(subject, producer, rid, horizon):
    return (subject, producer, rid, T0, json.dumps({"op": "python_exec", "expected": "555"}),
            1.0, "test", 0.0, "exact_label", 1.0, "authored", horizon, "deadline")


_INSERT = ("INSERT INTO expectations (subject, producer, producer_row_id, made_at, claimed_state, "
           "confidence, confidence_basis, tolerance, tolerance_basis, ownership, basis_kind, "
           "horizon_at, horizon_kind) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)")


class TestLedger(_Store):

    def _cx(self):
        from substrate import connect
        return connect(self.conv)

    def test_B1_operation_subject_is_rejected_by_schema(self):
        X.ensure_schema() if hasattr(X, "ensure_schema") else None
        cx = self._cx()
        try:
            # No direct sqlite3 import outside substrate/ (repository compliance
            # scan): check the exception class by name instead.
            with pytest.raises(Exception, match="CHECK") as excinfo:
                cx.execute(_INSERT, _header_values("operation", "operation_probe", 1, T0 + HOUR))
            assert type(excinfo.value).__name__ == "IntegrityError"
        finally:
            cx.close()

    def test_B2_goal_subject_is_rejected_as_deferred(self):
        cx = self._cx()
        try:
            with pytest.raises(Exception, match="deferred subject") as excinfo:
                cx.execute(_INSERT, _header_values("goal", "operation_probe", 1, T0 + HOUR))
            assert type(excinfo.value).__name__ in ("IntegrityError", "DatabaseError")
        finally:
            cx.close()

    def test_B3_unknown_producer_is_accepted_and_poisons_the_whole_reconcile_pass(self):
        # A legitimate commitment, due at the same time as the foreign row.
        self._fire(T0, "I will reflect on the threshold problem by tomorrow.")
        C.scan()
        commitment = self._rows()[0]
        self._fire(T0 + HOUR, "The threshold problem looks clearer now.")
        due = float(commitment["resolve_at"])
        cx = self._cx()
        try:   # no producer constraint: the foreign header is accepted
            cx.execute(_INSERT, _header_values("world", "operation_probe", 999, due))
            cx.commit()
        finally:
            cx.close()
        with pytest.raises(Exception) as excinfo:
            X.reconcile(now=due + 1)
        print("reconcile raised:", type(excinfo.value).__name__, excinfo.value)
        # the legitimate commitment was NOT resolved in that pass
        assert next(r for r in self._rows() if r["id"] == commitment["id"])["state"] == "open"

    def test_B4_control_without_foreign_row_the_commitment_resolves(self):
        self._fire(T0, "I will reflect on the threshold problem by tomorrow.")
        C.scan()
        commitment = self._rows()[0]
        self._fire(T0 + HOUR, "The threshold problem looks clearer now.")
        X.reconcile(now=float(commitment["resolve_at"]) + 1)
        assert next(r for r in self._rows() if r["id"] == commitment["id"])["state"] == "confirmed"


# ---------------------------------------------------------------- Tier C ----
# What provenance does the real chat route record for the operation?

def test_C1_real_route_trace_and_persistence(tmp_path, monkeypatch):
    from tests.test_chat_turn_lineage_characterization import _run_turn
    run = _run_turn(tmp_path, monkeypatch, sentence="calculate 15 * 37")
    by_event = {e.get("event"): e for e in run["events"]}
    execution = by_event["tool_execution"]
    injection = by_event["tool_prompt_injected"]
    print("execution metadata:", execution["metadata"], "parents:", execution.get("parent_ids"))
    print("injection metadata:", injection["metadata"], "parents:", injection.get("parent_ids"))
    print("tool tables:", run.get("tool_tables"))
    print("messages:", [(m["role"], m["tool_used"]) for m in run["messages"]])
    assert execution["metadata"] == {"tool_name": "python_exec", "success": True, "error_type": None}
    assert injection["parent_ids"] == [execution["event_id"]] or execution["event_id"] in injection["parent_ids"]
    blob = json.dumps(run["events"])
    assert "print(15 * 37)" not in blob and '"555"' not in blob   # no typed input/result carried
    assert run["messages"][-1]["tool_used"] == "python_exec"
    assert all(not tables for tables in run["tool_tables"].values())  # no tool execution table


def test_C2_failed_operation_is_indistinguishable_from_no_operation_in_messages(tmp_path, monkeypatch):
    from tests.test_chat_turn_lineage_characterization import _run_turn
    (tmp_path / "f").mkdir(); (tmp_path / "p").mkdir()
    failed = _run_turn(tmp_path / "f", monkeypatch, fail_tool=True, sentence="calculate 15 * 37")
    plain = _run_turn(tmp_path / "p", monkeypatch, sentence="hello there")
    assert failed["messages"][-1]["tool_used"] is None
    assert plain["messages"][-1]["tool_used"] is None
    ex = [e for e in failed["events"] if e.get("event") == "tool_execution"]
    print("failed execution trace:", ex[0]["metadata"] if ex else None)
    assert ex and ex[0]["metadata"]["success"] is False and ex[0]["metadata"]["error_type"] == "str"


class TestLedgerWithOwnedTable(TestLedger):
    """Production-like: the launcher arms NEX5_OWNED_BELIEF=1, so the owned table exists."""

    def setUp(self):
        super().setUp()
        from theory_x.stage_world import owned_belief
        owned_belief.ensure_schema()

    def test_B1_operation_subject_is_rejected_by_schema(self):
        pass  # covered by the parent class

    def test_B2_goal_subject_is_rejected_as_deferred(self):
        pass
