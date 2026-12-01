"""Phase 0 characterization: expectation reconciliation -> confidence -> retrieval.

Stage 5 proved the consumer with a synthetic confidence intervention; the
expectations tests separately proved the producer. Join them using the real
reconciler, canonical stores and ordinary retriever. No production change,
model call, host flag change, or live data. Deliberately near-floor fixture
values are a discriminating control, not a claim about the live distribution.
"""
import os
from pathlib import Path

import pytest

from tests.test_expectations import _Store, T0, DAY
from substrate import Reader, Writer
from theory_x.stage_world import expectations as X
from theory_x.stage3_world_model.retrieval import BeliefRetriever
from rdo_adapters.objective_intake import submit_objective
from watcher.ledger import ConnectionLedger

_QUERY = "virelonic quendrel"
_CID = "expectation_reconciliation->belief_confidence->retrieval_selection"


def _objective():
    return {
        "schema_version": "rdo.objective.v1",
        "objective_id": "expectation-learning-retrieval-wire",
        "revision": 1,
        "supersedes_sha256": None,
        "original_text": "Trace the existing expectation-learning to retrieval relationship under isolated controls.",
        "intent": "Determine if an actually applied confidence update changes retrieval membership or ordering.",
        "owner": "external-developer-review",
        "source": {
            "kind": "external_llm",
            "reference": "rdo/STAGE5_BELIEF_PATHWAY.md; tests/test_expectations.py",
        },
        "scope": {
            "in_scope": ["Existing reconciler, persisted learning transitions, ordinary retrieval"],
            "affected_paths": [
                "theory_x/stage_world/expectations.py",
                "theory_x/stage3_world_model/retrieval.py",
                "tests/test_expectation_learning_retrieval_wire.py",
            ],
        },
        "constraints": ["Disposable canonical stores only", "Reuse Stage 5 and existing expectations fixtures"],
        "exclusions": ["Live data or flag changes", "Runtime edits", "Model uptake", "Gate 0 approval"],
        "assumptions": ["Fixture values near 0.15 discriminate admission", "No semantic fallback or relevant graph edges"],
        "acceptance_criteria": [
            "Applied learning rows agree with persisted confidence and changed retrieval membership; negative controls remain unchanged."
        ],
        "seed_obligations": [{
            "key": "learning_wire",
            "title": "Trace actual applied learning to retrieval",
            "kind": "consumer",
            "classification": "necessary",
            "rationale": "A producer and consumer verified separately do not establish their joined effect.",
            "impact": "A corrected or reinforced belief may enter, leave or change rank in subsequent cognition.",
            "evidence_needs": [
                "Original reconcile and retrieve source",
                "Matched applied and non-applied transitions with actual returned IDs",
            ],
            "assumptions": ["No production intervention"],
            "confidence": "inferred",
        }],
        "relationships": [],
        "reconciliation_signatures": {"learning_wire": [
            {"pattern": "def reconcile", "path": "theory_x/stage_world/expectations.py", "label": "producer"},
            {"pattern": "def retrieve", "path": "theory_x/stage3_world_model/retrieval.py", "label": "consumer"},
        ]},
        "max_depth": 1,
    }


def _run_case(*, learning, violation=False, band=1):
    # Reuse the canonical init_all, future fixture clock, producer and basis
    # construction already exercised by the expectations suite.
    store = _Store()
    store.setUp()
    try:
        os.environ["NEX5_EXPECT_LEARN"] = "1" if learning else "0"
        os.environ["NEX5_SEMANTIC_RETRIEVAL"] = "0"
        os.environ["NEX5_RETRIEVAL_DEBOILER"] = "0"
        target = store._belief(_QUERY + " inspection", "wonder_loop",
                               conf=0.151 if violation else 0.149)
        competitor = store._belief(_QUERY + " reference", "synergized", conf=0.1505)
        if violation:
            # Keep the queried basis peer unpaused: loss of membership must
            # come from confidence, not the subject's paused flag.
            subject = store._belief("separate fixture observation", "wonder_loop")
            pid = store._expect([subject, target], band=band, target=subject)
            store._break(subject)
        else:
            pid = store._expect([target], band=band)
        beliefs_reader = Reader(store.bel)
        conv_reader = Reader(store.conv)

        def selected():
            return [row["id"] for row in BeliefRetriever(beliefs_reader).retrieve(_QUERY)]

        def persisted(bid):
            row = beliefs_reader.read_one(
                "SELECT confidence, tier, paused, locked FROM beliefs WHERE id=?", (bid,))
            assert row is not None
            return dict(row)

        assert not beliefs_reader.read(
            "SELECT id FROM belief_edges WHERE source_id IN (?,?) OR target_id IN (?,?)",
            (target, competitor, target, competitor))
        before_ids = selected()
        before = persisted(target)
        competitor_before = persisted(competitor)
        assert before_ids == ([target, competitor] if violation else [competitor])

        cw = Writer(store.conv, name="learning-wire-conversations")
        bw = Writer(store.bel, name="learning-wire-beliefs")
        try:
            stats = X.reconcile(now=T0 + DAY + 1,
                                conversations_writer=cw, beliefs_writer=bw)
        finally:
            bw.close()
            cw.close()

        after = persisted(target)
        after_ids = selected()
        verdict = conv_reader.read_one(
            "SELECT id, state FROM expectations WHERE producer='owned_belief_expectations' "
            "AND producer_row_id=?", (pid,))
        assert verdict is not None
        assert verdict["state"] == ("violated" if violation else "confirmed")
        assert stats[verdict["state"]] == 1
        logs = conv_reader.read(
            "SELECT before, after, factor, COALESCE(skipped,0) AS skipped "
            "FROM expectation_learning_log WHERE expectation_id=? AND belief_id=?",
            (verdict["id"], target))
        # Do not treat stats["learned"] (basis count) as a write receipt.
        assert persisted(competitor) == competitor_before
        assert (after["tier"], after["paused"], after["locked"]) == (
            before["tier"], before["paused"], before["locked"])
        if not learning or (not violation and band == 0):
            assert logs == []
            assert after == before
            assert after_ids == before_ids
        else:
            factor = (1 - X.LEARN_VIOLATE / 2) if violation else (1 + X.LEARN_CONFIRM)
            assert len(logs) == 1
            log = logs[0]
            assert log["skipped"] == 0
            assert log["before"] == pytest.approx(before["confidence"])
            assert log["factor"] == pytest.approx(factor)
            assert log["after"] == pytest.approx(before["confidence"] * factor)
            assert after["confidence"] == pytest.approx(log["after"])
            assert after_ids == ([competitor] if violation else [target, competitor])
        return {
            "before_ids": before_ids, "after_ids": after_ids,
            "target": target, "competitor": competitor,
            "before": before["confidence"], "after": after["confidence"],
            "verdict": verdict["state"], "applied_rows": sum(not row["skipped"] for row in logs),
        }
    finally:
        store.tearDown()


def test_expectation_learning_reaches_actual_retrieval_with_native_development_tools(tmp_path):
    """Native RDO intake runs the Extrapolator; Watcher records the actual test.

    RDO's initial acceptance remains UNKNOWN; the Watcher ledger is a separate
    evidence record. The repository must satisfy the same clean-checkout
    contract as the existing real RDO intake smoke test.
    """
    root = Path(__file__).resolve().parents[1]
    result = submit_objective(_objective(), repo_dir=str(root),
                              workdir=str(tmp_path / "cycles"))
    cycle = result["cycle"]
    assert result["status"] == "created"
    assert cycle["objective_input"]["objective_id"] == "expectation-learning-retrieval-wire"
    assert any(o["key"] == "learning_wire" for o in cycle["obligations"])
    assert any(o["kind"] == "runtime_verification" for o in cycle["obligations"])
    assert Path(result["persisted_to"]).is_file()

    ledger_path = str(tmp_path / "connection.jsonl")
    watcher = ConnectionLedger(ledger_path)
    sha = result["repository_revision"]
    watcher.record(_CID, "DECLARED", note="Existing wire, not a new feature")
    watcher.record(_CID, "SOURCE_CONFIRMED", evidence_refs=[
        f"{sha}:theory_x/stage_world/expectations.py:reconcile/_learn",
        f"{sha}:theory_x/stage3_world_model/retrieval.py:BeliefRetriever.retrieve",
    ])
    test_ref = f"{sha}:tests/test_expectation_learning_retrieval_wire.py"
    watcher.record(_CID, "TEST_WRITTEN", evidence_refs=[test_ref])
    try:
        confirmed = _run_case(learning=True)
        off = _run_case(learning=False)
        zero_band = _run_case(learning=True, band=0)
        violated = _run_case(learning=True, violation=True)
        assert confirmed["applied_rows"] == violated["applied_rows"] == 1
        assert off["applied_rows"] == zero_band["applied_rows"] == 0
    except Exception:
        watcher.record(_CID, "TEST_FAILED", evidence_refs=[test_ref],
                       note="A discriminating isolated assertion did not pass")
        raise
    watcher.record(_CID, "TEST_PASSED", evidence_refs=[test_ref],
                   note="Four canonical fixture cohorts; host behavior UNKNOWN")
    assert ConnectionLedger(ledger_path).current_state(_CID) == "TEST_PASSED"
