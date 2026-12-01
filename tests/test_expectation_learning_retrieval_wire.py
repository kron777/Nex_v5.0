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


def _run_native_producer_case(*, contradiction, learning):
    """Use the original owned-belief producer, not a supplied claim row.

    An explicit fixture invocation of decisive_contradiction exercises the
    real tier-transition/undo writer, not the upstream contradiction detector.
    Tier 4 -> 6 remains retrieval-eligible until learning lowers confidence.
    """
    import random
    import types
    from unittest import mock
    from theory_x.stage_world import owned_belief
    from theory_x.stage3_world_model import promotion

    store = _Store()
    store.setUp()
    try:
        os.environ["NEX5_EXPECT_LEARN"] = "1" if learning else "0"
        os.environ["NEX5_SEMANTIC_RETRIEVAL"] = "0"
        os.environ["NEX5_RETRIEVAL_DEBOILER"] = "0"
        starting_confidence = 0.151 if contradiction else 0.149
        target = store._belief(_QUERY + " inspection", "wonder_loop",
                               conf=starting_confidence, tier=4)
        competitor = store._belief(_QUERY + " reference", "synergized",
                                   conf=0.1505, tier=4)
        br, cr = Reader(store.bel), Reader(store.conv)
        cw = Writer(store.conv, name="native-learning-wire-conversations")
        bw = Writer(store.bel, name="native-learning-wire-beliefs")

        class PickTarget(random.Random):
            def choice(self, candidates):
                assert target in candidates
                return target

        def selected():
            return [row["id"] for row in BeliefRetriever(br).retrieve(_QUERY)]

        def belief(bid):
            return dict(br.read_one(
                "SELECT tier, paused, locked, confidence, source_kind FROM beliefs WHERE id=?",
                (bid,)))

        try:
            # Historical use_count is an explicit fixture precondition, not
            # evidence of previous natural retrieval of the below-floor row.
            assert target in owned_belief.eligible_ids(beliefs_reader=br)
            assert belief(target)["source_kind"] == "authored"
            before = belief(target)
            before_ids = selected()
            peer = belief(competitor)
            assert before_ids == ([target, competitor] if contradiction else [competitor])

            made = owned_belief.make_owned_belief_expectation(
                rng=PickTarget(), now=T0, conversations_writer=cw,
                conversations_reader=cr, beliefs_reader=br)
            assert made["belief_id"] == target
            claim = cr.read_one(
                "SELECT confidence, cost_band, basis_snapshot, resolve_at "
                "FROM owned_belief_expectations WHERE id=?", (made["id"],))
            import json
            assert json.loads(claim["basis_snapshot"]) == [
                {"belief_id": target, "source_kind": "authored",
                 "confidence": starting_confidence}]
            assert claim["cost_band"] == 4
            assert claim["confidence"] == pytest.approx(starting_confidence)

            if contradiction:
                # Explicit caller-selected transition; control only the
                # promotion module's clock, preserving undo provenance.
                with mock.patch.object(promotion, "time",
                                       types.SimpleNamespace(time=lambda: T0 + 60)):
                    assert promotion.BeliefPromoter(bw, br).decisive_contradiction(target)
                demoted = belief(target)
                assert demoted == {**before, "tier": 6}
                assert selected() == before_ids
                undo = br.read(
                    "SELECT kind, at, cause_ref FROM undo_events WHERE belief_id=?",
                    (target,))
                assert [(r["kind"], r["at"], r["cause_ref"]) for r in undo] == [
                    ("demoted", T0 + 60, "decisive_contradiction:4->6")]
            assert not br.read(
                "SELECT id FROM belief_edges WHERE source_id IN (?,?) OR target_id IN (?,?)",
                (target, competitor, target, competitor))

            stats = X.reconcile(now=claim["resolve_at"] + 1,
                                conversations_writer=cw, beliefs_writer=bw)
        finally:
            bw.close()
            cw.close()

        e = cr.read_one(
            "SELECT id, state, coverage, undo_eligible FROM expectations "
            "WHERE producer='owned_belief_expectations' AND producer_row_id=?", (made["id"],))
        expected_state = "violated" if contradiction else "confirmed"
        assert e["state"] == expected_state and e["coverage"] == "full"
        assert stats[expected_state] == 1
        assert e["undo_eligible"] == int(contradiction)
        v = cr.read_one(
            "SELECT admitted, valence, reason FROM event_valence WHERE expectation_id=?",
            (e["id"],))
        assert (v["admitted"], v["valence"], v["reason"]) == (
            0, 0.0, "confidence_not_admitted")
        rows = cr.read(
            "SELECT before, after, factor, COALESCE(skipped,0) AS skipped "
            "FROM expectation_learning_log WHERE expectation_id=? AND belief_id=?",
            (e["id"], target))
        actual = belief(target)
        assert actual["tier"] == (6 if contradiction else 4)
        assert actual["paused"] == actual["locked"] == 0
        assert belief(competitor) == peer
        if learning:
            factor = 1 - X.LEARN_VIOLATE if contradiction else 1 + X.LEARN_CONFIRM
            expected = starting_confidence * factor
            assert len(rows) == 1 and rows[0]["skipped"] == 0
            assert rows[0]["before"] == pytest.approx(starting_confidence)
            assert rows[0]["after"] == pytest.approx(expected)
            assert rows[0]["factor"] == pytest.approx(factor)
            assert actual["confidence"] == pytest.approx(expected)
            assert selected() == ([competitor] if contradiction else [target, competitor])
        else:
            assert rows == []
            assert actual["confidence"] == pytest.approx(starting_confidence)
            assert selected() == before_ids
    finally:
        store.tearDown()


def test_original_owned_belief_producer_and_demotion_reach_retrieval(tmp_path):
    """Producer reachability and a discriminating real transition.

    A structural confirmation is not independent truth evidence. A direct
    demotion invocation is not proof of natural contradiction detection.
    Neither case is a live host observation or an approved policy change.
    """
    root = Path(__file__).resolve().parents[1]
    objective = _objective()
    objective.update(
        objective_id="owned-belief-producer-retrieval-boundary",
        original_text="Trace the original owned-belief producer and real tier transition to retrieval.",
        intent="Determine whether the natural producer admits a low-confidence basis and whether an explicit real demotion changes retrieval only via subsequent learning.",
    )
    objective["scope"]["affected_paths"].extend([
        "theory_x/stage_world/owned_belief.py",
        "theory_x/stage3_world_model/promotion.py",
    ])
    objective["acceptance_criteria"] = [
        "The original producer admits an eligible near-floor authored belief; "
        "confirmation or a recorded tier-4-to-6 contradiction changes membership "
        "only through an applied learning step, with zero event valence at low confidence."
    ]
    objective["reconciliation_signatures"]["learning_wire"].extend([
        {"pattern": "def make_owned_belief_expectation",
         "path": "theory_x/stage_world/owned_belief.py", "label": "original producer"},
        {"pattern": "def decisive_contradiction",
         "path": "theory_x/stage3_world_model/promotion.py", "label": "actual tier transition"},
    ])
    result = submit_objective(objective, repo_dir=str(root),
                              workdir=str(tmp_path / "cycles"))
    assert result["status"] == "created"
    assert any(o["kind"] == "runtime_verification" for o in result["cycle"]["obligations"])
    assert Path(result["persisted_to"]).is_file()
    sha = result["repository_revision"]
    cid = "owned_belief_producer->reconcile->retrieval_threshold"
    ledger_path = str(tmp_path / "connection.jsonl")
    watcher = ConnectionLedger(ledger_path)
    watcher.record(cid, "DECLARED", note="Bounded producer/consumer question")
    watcher.record(cid, "SOURCE_CONFIRMED", evidence_refs=[
        f"{sha}:theory_x/stage_world/owned_belief.py:make_owned_belief_expectation",
        f"{sha}:theory_x/stage3_world_model/promotion.py:decisive_contradiction",
        f"{sha}:theory_x/stage_world/expectations.py:reconcile/_learn",
        f"{sha}:theory_x/stage3_world_model/retrieval.py:BeliefRetriever.retrieve",
    ])
    test_ref = f"{sha}:tests/test_expectation_learning_retrieval_wire.py"
    watcher.record(cid, "TEST_WRITTEN", evidence_refs=[test_ref])
    try:
        _run_native_producer_case(contradiction=False, learning=True)
        _run_native_producer_case(contradiction=True, learning=True)
        _run_native_producer_case(contradiction=True, learning=False)
    except Exception:
        watcher.record(cid, "TEST_FAILED", evidence_refs=[test_ref],
                       note="At least one isolated producer/consumer assertion failed")
        raise
    watcher.record(cid, "TEST_PASSED", evidence_refs=[test_ref],
                   note="Three canonical fixture cohorts; no host or detector observation")
    assert ConnectionLedger(ledger_path).current_state(cid) == "TEST_PASSED"


def _run_prediction_tick_case(*, producer_on, reconciler_on, caplog):
    """Run two original SelfPredictionLoop ticks with shared boot-like owners.

    Unrelated fire/authored/self-description prediction work is substituted.
    Owned-belief due/selection, ledger ingestion/resolution, counted Writer
    update, and retrieval run unmodified. A controlled clock advances without
    sleeping. This is not factory construction, natural cadence or host proof.
    """
    from contextlib import ExitStack
    import logging
    import types
    from unittest import mock
    from theory_x.stage_world import owned_belief, self_prediction as SP
    from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter

    store = _Store()
    store.setUp()
    try:
        for flag, enabled in {
            "NEX5_OWNED_BELIEF": producer_on,
            "NEX5_RECONCILER": reconciler_on,
            "NEX5_EXPECT_LEARN": True,
            "NEX5_COMMITMENTS": False,
            "NEX5_SEMANTIC_RETRIEVAL": False,
            "NEX5_RETRIEVAL_DEBOILER": False,
        }.items():
            os.environ[flag] = "1" if enabled else "0"

        target = store._belief(_QUERY + " inspection", "wonder_loop",
                               conf=0.149, tier=4)
        competitor = store._belief(_QUERY + " reference", "fetch_loop",
                                   conf=0.1505, tier=4)
        br, cr, dr = Reader(store.bel), Reader(store.conv), Reader(store.dyn)
        assert owned_belief.eligible_ids(beliefs_reader=br) == [target]
        cw = Writer(store.conv, name="tick-learning-conversations")
        bw = TaggingBeliefWriter(Writer(store.bel, name="tick-learning-beliefs"))
        clock = [T0]

        def selected():
            return [r["id"] for r in BeliefRetriever(br).retrieve(_QUERY)]

        def target_row():
            return dict(br.read_one(
                "SELECT confidence, tier, paused, locked FROM beliefs WHERE id=?", (target,)))

        def raw_claims():
            return [dict(r) for r in cr.read(
                "SELECT id, belief_id, made_at, resolve_at, state FROM "
                "owned_belief_expectations ORDER BY id")]

        def headers():
            return [dict(r) for r in cr.read(
                "SELECT id, producer_row_id, state, coverage FROM expectations "
                "WHERE producer='owned_belief_expectations' ORDER BY id")]

        before = target_row()
        assert selected() == [competitor]
        assert raw_claims() == [] and headers() == []
        loop = SP.SelfPredictionLoop(
            conversations_writer=cw, beliefs_writer=bw,
            conversations_reader=cr, beliefs_reader=br, dynamic_reader=dr)
        try:
            with ExitStack() as stack:
                stack.enter_context(mock.patch.object(
                    owned_belief, "time", types.SimpleNamespace(time=lambda: clock[0])))
                stack.enter_context(mock.patch.object(
                    X, "time", types.SimpleNamespace(time=lambda: clock[0])))
                for name in ("resolve_due", "adapt_threshold", "resolve_authored",
                             "make_authored_prediction", "resolve_selfdesc",
                             "make_selfdesc_prediction"):
                    stack.enter_context(mock.patch.object(SP, name, return_value=None))
                stack.enter_context(mock.patch.object(
                    SP, "make_self_prediction", return_value={"error": "unrelated fixture path"}))
                with caplog.at_level(logging.WARNING, logger=SP.logger.name):
                    loop.tick()
                    first_raw, first_headers = raw_claims(), headers()
                    assert len(first_raw) == int(producer_on)
                    assert len(first_headers) == int(producer_on and reconciler_on)
                    if producer_on:
                        assert first_raw[0]["belief_id"] == target
                        assert first_raw[0]["state"] == "open"
                        assert first_raw[0]["made_at"] == T0
                        assert first_raw[0]["resolve_at"] == T0 + owned_belief.HORIZON_S
                    if first_headers:
                        assert first_headers[0]["producer_row_id"] == first_raw[0]["id"]
                        assert first_headers[0]["state"] == "open"
                    assert target_row() == before
                    assert selected() == [competitor]
                    assert cr.read("SELECT id FROM expectation_learning_log") == []

                    clock[0] += owned_belief.HORIZON_S + 1
                    loop.tick()
                assert not any(
                    "self_pred owned_belief error" in r.getMessage()
                    or "self_pred reconciler error" in r.getMessage()
                    for r in caplog.records)
        finally:
            bw.close()
            cw.close()

        final_raw, final_headers = raw_claims(), headers()
        assert len(final_raw) == int(producer_on)
        assert len(final_headers) == int(producer_on and reconciler_on)
        after = target_row()
        assert (after["tier"], after["paused"], after["locked"]) == (
            before["tier"], before["paused"], before["locked"])
        assert br.read_one(
            "SELECT confidence FROM beliefs WHERE id=?", (competitor,))["confidence"] == 0.1505
        rows = cr.read(
            "SELECT belief_id, before, after, factor, COALESCE(skipped,0) AS skipped "
            "FROM expectation_learning_log")
        if producer_on and reconciler_on:
            assert final_raw[0]["id"] == first_raw[0]["id"]
            assert final_raw[0]["state"] == "confirmed"
            assert final_headers[0]["id"] == first_headers[0]["id"]
            assert (final_headers[0]["state"], final_headers[0]["coverage"]) == ("confirmed", "full")
            assert len(rows) == 1
            log = rows[0]
            assert (log["belief_id"], log["skipped"]) == (target, 0)
            assert log["before"] == pytest.approx(0.149)
            assert log["factor"] == pytest.approx(1 + X.LEARN_CONFIRM)
            assert after["confidence"] == pytest.approx(log["after"])
            assert after["confidence"] == pytest.approx(0.149 * (1 + X.LEARN_CONFIRM))
            assert selected() == [target, competitor]
        else:
            if producer_on:
                assert final_raw == first_raw
            assert rows == []
            assert after == before
            assert selected() == [competitor]
    finally:
        store.tearDown()


def test_prediction_tick_carries_learning_to_retrieval_through_tagging_writer(tmp_path, caplog):
    """Separate actual tick reachability from known isolated producer effects."""
    root = Path(__file__).resolve().parents[1]
    objective = _objective()
    objective.update(
        objective_id="prediction-tick-learning-retrieval-boundary",
        original_text="Trace the original prediction tick into learning and later retrieval.",
        intent="Determine whether the real gated tick reaches the existing learning-to-retrieval relationship using the boot-like wrapped beliefs Writer.",
    )
    objective["scope"]["affected_paths"].extend([
        "theory_x/stage_world/self_prediction.py",
        "theory_x/stage_world/owned_belief.py",
        "theory_x/tag_protocol/writer_wrapper.py",
    ])
    objective["assumptions"].append(
        "Unrelated prediction tasks substituted; explicit virtual clock; no factory or daemon start")
    objective["acceptance_criteria"] = [
        "Two original ticks with both gates enabled create then resolve one producer claim "
        "and a real counted confidence transition; either relevant gate off prevents retrieval admission."
    ]
    objective["reconciliation_signatures"]["learning_wire"].extend([
        {"pattern": "class SelfPredictionLoop",
         "path": "theory_x/stage_world/self_prediction.py", "label": "original tick owner"},
        {"pattern": "def make_owned_belief_expectation",
         "path": "theory_x/stage_world/owned_belief.py", "label": "original producer"},
        {"pattern": "def write_many_with_counts",
         "path": "theory_x/tag_protocol/writer_wrapper.py", "label": "wrapped counted update"},
    ])
    result = submit_objective(objective, repo_dir=str(root),
                              workdir=str(tmp_path / "cycles"))
    assert result["status"] == "created"
    assert any(o["kind"] == "runtime_verification" for o in result["cycle"]["obligations"])
    assert Path(result["persisted_to"]).is_file()

    sha = result["repository_revision"]
    cid = "self_prediction_tick->owned_expectation->wrapped_learning->retrieval"
    ledger_path = str(tmp_path / "connection.jsonl")
    watcher = ConnectionLedger(ledger_path)
    watcher.record(cid, "DECLARED", note="Existing boot-like tick path")
    watcher.record(cid, "SOURCE_CONFIRMED", evidence_refs=[
        f"{sha}:run.py:SelfPredictionLoop",
        f"{sha}:theory_x/stage_world/self_prediction.py:SelfPredictionLoop.tick",
        f"{sha}:theory_x/tag_protocol/writer_wrapper.py:write_many_with_counts",
        f"{sha}:theory_x/stage_world/expectations.py:reconcile/_learn",
        f"{sha}:theory_x/stage3_world_model/retrieval.py:BeliefRetriever.retrieve",
    ])
    test_ref = f"{sha}:tests/test_expectation_learning_retrieval_wire.py"
    watcher.record(cid, "TEST_WRITTEN", evidence_refs=[test_ref])
    try:
        _run_prediction_tick_case(producer_on=True, reconciler_on=True, caplog=caplog)
        _run_prediction_tick_case(producer_on=True, reconciler_on=False, caplog=caplog)
        _run_prediction_tick_case(producer_on=False, reconciler_on=True, caplog=caplog)
    except Exception:
        watcher.record(cid, "TEST_FAILED", evidence_refs=[test_ref],
                       note="One or more tick-to-retrieval assertions failed")
        raise
    watcher.record(cid, "TEST_PASSED", evidence_refs=[test_ref],
                   note="Six direct ticks in three canonical fixture cohorts; host UNKNOWN")
    assert ConnectionLedger(ledger_path).current_state(cid) == "TEST_PASSED"
