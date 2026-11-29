"""Characterize the production beliefs-writer wrapper against its transaction callers.

Production wiring replaces writers["beliefs"] with TaggingBeliefWriter(Writer(...))
(run.py:163-164; gui/server.py:975-976) before build_world_model() hands that
object to BeliefPromoter (stage3_world_model/__init__.py:253) and before the
SignalToProblem loop passes state.writers["beliefs"] to prose_stats.build()
(signals/signal_to_problem.py:590).

TaggingBeliefWriter forwards write, write_many, write_many_with_counts,
queue_depth, close and start. It does not forward Writer.transaction(), which
three beliefs-writer callers use:
- BeliefPromoter.corroborate()             (stage3_world_model/promotion.py:169)
- BeliefPromoter.decisive_contradiction()  (stage3_world_model/promotion.py:352)
- prose_stats.build()                      (signals/prose_stats.py:119)

Pinned here on isolated temporary databases with the real Writer, the real
wrapper and the real consumers. Each condition gets its own store.
1. The wrapper's public Writer surface lacks exactly {submit, transaction}.
2. corroborate(): the raw Writer increments and, at threshold, promotes
   (positive control); through the wrapper it raises AttributeError and the row
   is unchanged.
3. PipelineHooks.on_pipeline_event(), the production caller: the same
   high-magnitude event corroborates with the raw Writer; with the wrapper the
   exception is caught inside the hook and nothing commits.
4. decisive_contradiction(): the raw Writer demotes by two tiers; through the
   wrapper it returns False and the tier is unchanged.
5. Its only runtime caller, Harmonizer._apply_synthesis(), retires both
   beliefs to tier 8 first. With the raw Writer the demotion then moves the
   retired belief back to tier 7; through the wrapper it stays at 8. The
   wrapper failure currently masks that older behaviour.
6. prose_stats.build(): the raw Writer records token stats, so the entity
   corpus check answers; through the wrapper it returns 0, the table stays
   empty and prose_cap_count() returns None, so the check is skipped.

7. Boot premise: run.py::main and gui/server.py::build_state install the
   wrapper before calling build_world_model() (static order pin).

This records current behaviour only. No runtime code is changed; whether and
how the wrapper should forward transaction() is a founder decision.
"""
from __future__ import annotations

import inspect
import os
import time

import pytest

from tests import _bootstrap  # noqa: F401


def _env(tmp_path, monkeypatch, *, wrapped: bool):
    """Fresh store; beliefs writer constructed exactly as run.py does when wrapped."""
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    # The tracked launcher sets this; it keeps the intake probe off the network.
    monkeypatch.setenv("NEX5_INTAKE_RESONANCE_OFF", "1")
    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    raw = writers["beliefs"]
    if wrapped:
        from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter
        writers["beliefs"] = TaggingBeliefWriter(raw)
    return writers, readers, raw


def _close(writers):
    for writer in writers.values():
        try:
            writer.close()
        except Exception:
            pass


def _belief(raw_writer, content, *, tier, count=0, source="test"):
    # The insert is not under test, so both arms use the raw inner Writer.
    return raw_writer.write(
        "INSERT INTO beliefs (content, tier, confidence, created_at, source, "
        "corroboration_count) VALUES (?, ?, ?, ?, ?, ?)",
        (content, tier, 0.5, int(time.time()), source, count),
    )


def _row(reader, belief_id):
    row = reader.read_one(
        "SELECT tier, corroboration_count FROM beliefs WHERE id = ?", (belief_id,))
    return dict(row)


def _promoter(writers, readers):
    """Construct the promoter as build_world_model() does (__init__.py:250-253)."""
    from theory_x.stage3_world_model.erosion import ProvenanceErosion
    from theory_x.stage3_world_model.promotion import BeliefPromoter
    erosion = ProvenanceErosion(writers["beliefs"], readers["beliefs"])
    return BeliefPromoter(writers["beliefs"], readers["beliefs"], erosion=erosion)


def _public_methods(cls):
    return {name for name, member in inspect.getmembers(cls, callable)
            if not name.startswith("_")}


def _boot_order(path, func_name):
    """Line numbers of the beliefs-wrapper install and the world-model build in one function."""
    import ast
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    tree = ast.parse((root / path).read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree)
              if isinstance(n, ast.FunctionDef) and n.name == func_name)
    wrap = build = None
    for node in ast.walk(fn):
        if (isinstance(node, ast.Assign) and isinstance(node.value, ast.Call)
                and ast.unparse(node.value.func) == "_TBW"
                and [ast.unparse(t) for t in node.targets] == ["writers['beliefs']"]):
            wrap = node.lineno
        if (isinstance(node, ast.Call) and ast.unparse(node.func) == "build_world_model"
                and node.args and ast.unparse(node.args[0]) == "writers"):
            build = node.lineno
    return wrap, build


@pytest.mark.parametrize("path,func", [("run.py", "main"), ("gui/server.py", "build_state")])
def test_production_boot_wraps_the_beliefs_writer_before_building_the_world_model(path, func):
    """The premise of this file: both boot paths install the wrapper, then build Stage 3.

    Without this pin, removing the wrapper from boot would leave every other
    test here green while they no longer describe production.
    """
    wrap, build = _boot_order(path, func)
    assert wrap is not None and build is not None
    assert wrap < build


def test_wrapper_surface_lacks_exactly_submit_and_transaction():
    from substrate import Writer
    from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter
    missing = _public_methods(Writer) - _public_methods(TaggingBeliefWriter)
    assert missing == {"submit", "transaction"}
    assert not hasattr(TaggingBeliefWriter, "__getattr__")


@pytest.mark.parametrize("wrapped", [False, True], ids=["raw", "wrapped"])
def test_corroborate_through_wrapper_raises_and_commits_nothing(tmp_path, monkeypatch, wrapped):
    writers, readers, raw = _env(tmp_path, monkeypatch, wrapped=wrapped)
    try:
        promoter = _promoter(writers, readers)
        below = _belief(raw, "corroboration subject below threshold", tier=6)
        at = _belief(raw, "corroboration subject at threshold", tier=7, count=2)
        if wrapped:
            for bid in (below, at):
                with pytest.raises(AttributeError, match="transaction"):
                    promoter.corroborate(bid)
            assert _row(readers["beliefs"], below) == {"tier": 6, "corroboration_count": 0}
            assert _row(readers["beliefs"], at) == {"tier": 7, "corroboration_count": 2}
        else:
            assert promoter.corroborate(below) is False
            assert promoter.corroborate(at) is True
            assert _row(readers["beliefs"], below) == {"tier": 6, "corroboration_count": 1}
            assert _row(readers["beliefs"], at) == {"tier": 6, "corroboration_count": 0}
    finally:
        _close(writers)


@pytest.mark.parametrize("wrapped", [False, True], ids=["raw", "wrapped"])
def test_pipeline_hook_swallows_the_failure(tmp_path, monkeypatch, wrapped):
    from theory_x.stage3_world_model.pipeline_hooks import PipelineHooks
    writers, readers, raw = _env(tmp_path, monkeypatch, wrapped=wrapped)
    try:
        promoter = _promoter(writers, readers)
        hooks = PipelineHooks(promoter=promoter, beliefs_reader=readers["beliefs"])
        bid = _belief(raw, "orbital launch cadence rising", tier=6)
        # Must not raise in either arm: the hook catches and records.
        hooks.on_pipeline_event({"sensation_source": "orbital launch cadence",
                                 "branch_id": "", "magnitude": 0.9, "valence": 0.0})
        expected = 0 if wrapped else 1
        assert _row(readers["beliefs"], bid) == {"tier": 6, "corroboration_count": expected}
    finally:
        _close(writers)


@pytest.mark.parametrize("wrapped", [False, True], ids=["raw", "wrapped"])
def test_decisive_contradiction_through_wrapper_is_a_silent_no_op(tmp_path, monkeypatch, wrapped):
    writers, readers, raw = _env(tmp_path, monkeypatch, wrapped=wrapped)
    try:
        promoter = _promoter(writers, readers)
        bid = _belief(raw, "contradiction subject", tier=5)
        demoted = promoter.decisive_contradiction(bid)
        assert demoted is (not wrapped)
        assert _row(readers["beliefs"], bid)["tier"] == (5 if wrapped else 7)
    finally:
        _close(writers)


@pytest.mark.parametrize("wrapped", [False, True], ids=["raw", "wrapped"])
def test_synthesis_retirement_survives_only_because_the_demotion_fails(
        tmp_path, monkeypatch, wrapped):
    """One boundary past decisive_contradiction(): its only runtime caller.

    Harmonizer._apply_synthesis() retires both originals to tier 8 (the
    harmonizer's retired tier), then calls decisive_contradiction(b).
    min(7, 8 + 2) is 7, so a committed demotion moves the retired belief back
    to tier 7, inside the tier < 8 / tier <= 7 pools. Through the wrapper the
    demotion fails, so b stays retired.
    """
    from theory_x.stage3_world_model.harmonizer import Harmonizer
    writers, readers, raw = _env(tmp_path, monkeypatch, wrapped=wrapped)
    try:
        promoter = _promoter(writers, readers)
        harmonizer = Harmonizer(
            beliefs_writer=writers["beliefs"], beliefs_reader=readers["beliefs"],
            dynamic_writer=writers["dynamic"], promoter=promoter,
            dynamic_reader=readers["dynamic"])
        a = _belief(raw, "markets will rise this quarter", tier=5)
        b = _belief(raw, "markets will fall this quarter", tier=5)
        bridge = _belief(raw, "markets move with liquidity this quarter", tier=6)
        rows = {bid: readers["beliefs"].read_one(
            "SELECT id, content FROM beliefs WHERE id = ?", (bid,)) for bid in (a, b)}
        harmonizer._apply_synthesis(a, b, rows[a], rows[b], bridge)
        after = {bid: dict(readers["beliefs"].read_one(
            "SELECT tier, content FROM beliefs WHERE id = ?", (bid,))) for bid in (a, b)}
        assert after[a]["tier"] == 8
        assert after[b]["content"].startswith("[RETIRED] ")
        assert after[b]["tier"] == (8 if wrapped else 7)
    finally:
        _close(writers)


@pytest.mark.parametrize("wrapped", [False, True], ids=["raw", "wrapped"])
def test_prose_stats_build_through_wrapper_leaves_the_corpus_check_unanswered(
        tmp_path, monkeypatch, wrapped):
    from theory_x.signals import prose_stats
    writers, readers, raw = _env(tmp_path, monkeypatch, wrapped=wrapped)
    try:
        _belief(raw, "engineers said the new release of Postgres is stable today",
                tier=6, source="precipitated_from_sense")
        built = prose_stats.build(writers["beliefs"], readers["beliefs"])
        with readers["beliefs"].connection() as cx:
            stored = cx.execute("SELECT COUNT(*) FROM token_prose_stats").fetchone()[0]
            answer = prose_stats.prose_cap_count(cx, "postgres")
        if wrapped:
            assert (built, stored, answer) == (0, 0, None)
        else:
            assert built > 0 and stored == built
            assert answer == 1
    finally:
        _close(writers)



def test_real_world_factory_registers_hook_with_production_wrapped_writer(
        tmp_path, monkeypatch):
    """Cross the actual factory boundary with the same wrapper used at boot.

    The other tests construct the consumers directly. This test calls the
    production World Model factory, verifies that it injected the wrapped
    Writer into the promoter and registered the real PipelineHooks callback
    on the supplied dynamic-state object, then drives one event through that
    registered callback. Background loop bodies are replaced with no-ops;
    the factory's real construction, start gate, thread creation and returned
    worker registry remain in use.
    """
    from types import SimpleNamespace
    import theory_x.stage3_world_model as world_model_module

    # Keep this an integration test of factory wiring, not six live daemon
    # loops. The actual factory still creates and starts its worker threads.
    def _no_op_loop(*_args):
        return None

    for name in (
        "_decay_loop",
        "_harmonizer_loop",
        "_cross_domain_loop",
        "_erosion_loop",
        "_synergizer_loop",
        "_world_consolidation_loop",
    ):
        monkeypatch.setattr(world_model_module, name, _no_op_loop)

    writers, readers, raw = _env(tmp_path, monkeypatch, wrapped=True)
    world_model = None
    surviving_workers = []
    try:
        dynamic_state = SimpleNamespace()
        world_model = world_model_module.build_world_model(
            writers, readers, dynamic_state=dynamic_state
        )

        # Prove the real factory passed the exact production wrapper into the
        # actual promoter, and registered its actual hook on dynamic state.
        assert world_model.promoter._writer is writers["beliefs"]
        assert getattr(dynamic_state, "_pipeline_hook").__self__ is world_model.hooks
        assert len(world_model._threads) == 6

        belief_id = _belief(
            raw, "orbital launch cadence is increasing", tier=6
        )
        # This is the callback the real dynamic pipeline receives after F.
        # The production hook catches the promoter's missing transaction()
        # and therefore returns normally without incrementing the belief.
        dynamic_state._pipeline_hook({
            "sensation_source": "orbital launch cadence",
            "branch_id": "",
            "magnitude": 0.9,
            "valence": 0.0,
        })
        assert _row(readers["beliefs"], belief_id) == {
            "tier": 6, "corroboration_count": 0
        }
    finally:
        if world_model is not None:
            world_model._stop.set()
            for thread in world_model._threads:
                thread.join(timeout=2.0)
            surviving_workers = [
                thread.name for thread in world_model._threads if thread.is_alive()
            ]
        _close(writers)

    assert surviving_workers == [], (
        "World Model test workers remained alive after bounded shutdown: "
        f"{surviving_workers}"
    )
