"""Phase 0: characterize the split-store learning/retry boundary.

PRs #183 and #272 explicitly preserve beliefs-before-conversations commit
ordering, not distributed atomicity. This matched fixture tests its downstream
consequence, including original retrieval and recorded-delta replay. It is
not a proposal to change cognitive policy, an observed live failure, or proof
of the frequency of such failures. All writes target disposable canonical DBs.
"""
import os
import sqlite3
from pathlib import Path

import pytest

from tests.test_expectations import _Store, T0
from substrate import Reader, Writer
from theory_x.stage_world import expectations as X, owned_belief
from theory_x.stage3_world_model.retrieval import BeliefRetriever
from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter
from rdo_adapters.objective_intake import submit_objective
from watcher.ledger import ConnectionLedger

_QUERY = "virelonic quendrel"
_START = 0.149
_COMPETITOR = 0.152
_FAULT = "fixture refused learning log insert"


def _objective():
    return {
        "schema_version": "rdo.objective.v1",
        "objective_id": "expectation-learning-ledger-retry",
        "revision": 1,
        "supersedes_sha256": None,
        "original_text": "Characterize a single split-store learning failure and its retry.",
        "intent": "Check whether one expectation can influence later retrieval twice if its learning ledger insert is refused after the belief write.",
        "owner": "external-developer-review",
        "source": {"kind": "external_llm", "reference": "PR #183; PR #272; rdo/STAGE5_BELIEF_PATHWAY.md"},
        "scope": {
            "in_scope": ["Original producer, reconciler, split Writer commits, replay and retrieval"],
            "affected_paths": [
                "theory_x/stage_world/owned_belief.py",
                "theory_x/stage_world/expectations.py",
                "theory_x/stage3_world_model/retrieval.py",
                "theory_x/tag_protocol/writer_wrapper.py",
                "substrate/writer.py",
                "tests/test_expectation_learning_ledger_retry.py",
            ],
        },
        "constraints": ["Same single expectation and horizon in both cohorts",
                        "One targeted SQLite refusal only in treatment",
                        "No new evidence between attempts"],
        "exclusions": ["Production changes", "Live data or flags", "Host incidence",
                       "Automatic retry or repair", "Policy and Gate 0 decisions"],
        "assumptions": ["Synthetic near-floor authored belief and unchanged competitor",
                        "Direct calls using boot-like wrapped beliefs Writer"],
        "acceptance_criteria": [
            "Compare actual confidence, full linked adjudication records, returned retrieval IDs and replay for healthy versus refused-and-retried cohorts."
        ],
        "seed_obligations": [{
            "key": "learning_retry_wire",
            "title": "Characterize repeated learning across the split-store failure boundary",
            "kind": "consumer",
            "classification": "necessary",
            "rationale": "The committed belief update and its explanatory ledger can diverge.",
            "impact": "A later selection may reflect an unrecorded or repeated influence.",
            "evidence_needs": ["Original transaction and replay source",
                               "Matched healthy and targeted-refusal controls",
                               "Canonical readback of confidence, expectation and learning records"],
            "assumptions": ["Characterization only"],
            "confidence": "inferred",
        }],
        "relationships": [],
        "reconciliation_signatures": {"learning_retry_wire": [
            {"pattern": "def reconcile", "path": "theory_x/stage_world/expectations.py", "label": "adjudication"},
            {"pattern": "def replay", "path": "theory_x/stage_world/expectations.py", "label": "counterfactual reader"},
            {"pattern": "def retrieve", "path": "theory_x/stage3_world_model/retrieval.py", "label": "selection"},
            {"pattern": "def transaction", "path": "substrate/writer.py", "label": "canonical transaction"},
        ]},
        "max_depth": 1,
    }


def _run_case(*, refuse):
    store = _Store()
    store.setUp()
    try:
        os.environ["NEX5_EXPECT_LEARN"] = "1"
        os.environ["NEX5_EXPECT_MOOD"] = "0"
        os.environ["NEX5_SEMANTIC_RETRIEVAL"] = "0"
        os.environ["NEX5_RETRIEVAL_DEBOILER"] = "0"

        target = store._belief(_QUERY + " inspection", "wonder_loop", conf=_START, tier=4)
        peer = store._belief(_QUERY + " reference", "fetch_loop", conf=_COMPETITOR, tier=4)
        br, cr = Reader(store.bel), Reader(store.conv)
        assert owned_belief.eligible_ids(beliefs_reader=br) == [target]
        assert not br.read(
            "SELECT id FROM belief_edges WHERE source_id IN (?,?) OR target_id IN (?,?)",
            (target, peer, target, peer))

        cw = Writer(store.conv, name="retry-wire-conversations")
        try:
            bw = TaggingBeliefWriter(Writer(store.bel, name="retry-wire-beliefs"))
            try:
                made = owned_belief.make_owned_belief_expectation(
                    now=T0, conversations_writer=cw,
                    conversations_reader=cr, beliefs_reader=br)
                assert made["belief_id"] == target
                pid = made["id"]
                assert X.ingest(now=T0, conversations_writer=cw) == 1
                initial_header = dict(cr.read_one(
                    "SELECT * FROM expectations WHERE producer='owned_belief_expectations' "
                    "AND producer_row_id=?", (pid,)))
                eid = initial_header["id"]
                initial_producer = dict(cr.read_one(
                    "SELECT * FROM owned_belief_expectations WHERE id=?", (pid,)))
                due = initial_producer["resolve_at"] + 1

                def snapshot():
                    target_row = dict(br.read_one("SELECT * FROM beliefs WHERE id=?", (target,)))
                    peer_row = dict(br.read_one("SELECT * FROM beliefs WHERE id=?", (peer,)))
                    header = dict(cr.read_one("SELECT * FROM expectations WHERE id=?", (eid,)))
                    producer = dict(cr.read_one(
                        "SELECT * FROM owned_belief_expectations WHERE id=?", (pid,)))
                    logs = [dict(row) for row in cr.read(
                        "SELECT * FROM expectation_learning_log WHERE expectation_id=? ORDER BY id",
                        (eid,))]
                    valence = [dict(row) for row in cr.read(
                        "SELECT * FROM event_valence WHERE expectation_id=?", (eid,))]
                    ids = [r["id"] for r in BeliefRetriever(br).retrieve(_QUERY)]
                    return target_row, peer_row, header, producer, logs, valence, ids

                start = snapshot()
                assert start[2]["state"] == start[3]["state"] == "open"
                assert start[4] == start[5] == []
                assert start[6] == [peer]

                if refuse:
                    # This failure occurs after the original counted beliefs
                    # write: _learn inserts the log only after that call returns.
                    cw.write("CREATE TRIGGER retry_fixture_refuse BEFORE INSERT ON "
                             "expectation_learning_log WHEN NEW.belief_id = "
                             + str(int(target)) + " BEGIN SELECT RAISE(ABORT, '"
                             + _FAULT + "'); END")
                    try:
                        with pytest.raises(sqlite3.IntegrityError, match=_FAULT):
                            X.reconcile(now=due, conversations_writer=cw, beliefs_writer=bw)
                    finally:
                        cw.write("DROP TRIGGER retry_fixture_refuse")
                else:
                    first_stats = X.reconcile(
                        now=due, conversations_writer=cw, beliefs_writer=bw)
                    assert first_stats["confirmed"] == first_stats["learned"] == 1

                first = snapshot()
                factor = 1 + X.LEARN_CONFIRM
                once = _START * factor
                assert first[0] == {**start[0], "confidence": pytest.approx(once)}
                assert first[1] == start[1]
                assert first[6] == [peer, target]
                if refuse:
                    assert first[2] == initial_header and first[3] == initial_producer
                    assert first[4] == first[5] == []
                    reconstruction = X.replay(target, first[0]["confidence"],
                                              lambda row: True, False, store.conv)
                    assert reconstruction == {
                        "reconstructable": True, "confidence": pytest.approx(once),
                        "deltas": 0, "subtracted": 0}
                else:
                    assert first[2]["state"] == first[3]["state"] == "confirmed"
                    assert len(first[4]) == len(first[5]) == 1

                # Same frozen producer, same due time, no new evidence. Only
                # the treatment had a rolled-back conversations transaction.
                stats = X.reconcile(now=due, conversations_writer=cw, beliefs_writer=bw)
                final = snapshot()
                assert stats["ingested"] == 0
                assert stats["confirmed"] == stats["learned"] == int(refuse)
                assert final[2]["id"] == eid and final[3]["id"] == pid
                assert final[2]["state"] == final[3]["state"] == "confirmed"
                assert final[2]["coverage"] == "full"
                assert final[1] == start[1]
                assert len(final[4]) == len(final[5]) == 1
                row = final[4][0]
                assert row["belief_id"] == target and not row["skipped"]
                assert row["factor"] == pytest.approx(factor)
                assert row["before"] == pytest.approx(once if refuse else _START)
                expected = once * factor if refuse else once
                assert final[0] == {**start[0], "confidence": pytest.approx(expected)}
                assert row["after"] == pytest.approx(expected)
                assert final[6] == ([target, peer] if refuse else [peer, target])
                assert len(cr.read("SELECT id FROM expectations WHERE producer='owned_belief_expectations'")) == 1
                assert len(cr.read("SELECT id FROM owned_belief_expectations")) == 1

                replay = X.replay(target, final[0]["confidence"],
                                  lambda row: True, False, store.conv)
                assert replay == {
                    "reconstructable": True,
                    "confidence": pytest.approx(once if refuse else _START),
                    "deltas": 1, "subtracted": 1}
                return final[0]["confidence"], replay["confidence"], final[6][0] == target
            finally:
                bw.close()
        finally:
            cw.close()
    finally:
        store.tearDown()


def test_single_learning_ledger_refusal_can_repeat_influence_on_retry(tmp_path):
    """Matched failure and healthy cases through original functions, no repair."""
    root = Path(__file__).resolve().parents[1]
    result = submit_objective(_objective(), repo_dir=str(root),
                              workdir=str(tmp_path / "cycles"))
    assert result["status"] == "created"
    assert Path(result["persisted_to"]).is_file()
    assert any(o["kind"] == "runtime_verification" for o in result["cycle"]["obligations"])

    sha = result["repository_revision"]
    ledger_path = str(tmp_path / "connection.jsonl")
    ledger = ConnectionLedger(ledger_path)
    cid = "split_store_learning_failure->retry->retrieval"
    unique = "single_expectation->single_applied_confidence_step_under_retry"
    refs = [
        f"{sha}:theory_x/stage_world/expectations.py:reconcile/_learn/replay",
        f"{sha}:substrate/writer.py:Writer.transaction",
        f"{sha}:theory_x/stage3_world_model/retrieval.py:BeliefRetriever.retrieve",
    ]
    test_ref = f"{sha}:tests/test_expectation_learning_ledger_retry.py"
    for key in (cid, unique):
        ledger.record(key, "DECLARED")
        ledger.record(key, "SOURCE_CONFIRMED", evidence_refs=refs)
        ledger.record(key, "TEST_WRITTEN", evidence_refs=[test_ref])
    try:
        healthy = _run_case(refuse=False)
        fault = _run_case(refuse=True)
        assert fault[0] > healthy[0] and fault[1] > healthy[1]
        assert healthy[2] is False and fault[2] is True
    except Exception:
        ledger.record(cid, "TEST_FAILED", evidence_refs=[test_ref],
                      note="Fixture assertion failed; causal prediction not established")
        ledger.record(unique, "BLOCKED", note="No completed matched causal comparison")
        raise
    ledger.record(cid, "TEST_PASSED", evidence_refs=[test_ref],
                  note="Matched isolated characterization; host UNKNOWN")
    ledger.record(unique, "TEST_FAILED", evidence_refs=[test_ref],
                  note="Same expectation applied twice after refusal; only the retry has a log row")
    readback = ConnectionLedger(ledger_path)
    assert readback.current_state(cid) == "TEST_PASSED"
    assert readback.current_state(unique) == "TEST_FAILED"
