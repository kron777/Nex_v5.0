"""Deterministic characterization of shared Stage-2 mutation interleavings.

These tests force source-traced interleavings with Events. A reproduced lost
update is reported as xfail rather than being accepted as desired behavior;
when a future ownership/synchronization fix closes it, the same test passes.
"""
from __future__ import annotations

import threading
import time

import pytest

from theory_x.stage2_dynamic.bonsai import BonsaiTree
from theory_x.stage2_dynamic.membrane import Membrane


def _join(*threads: threading.Thread) -> None:
    for thread in threads:
        thread.join(timeout=3)
    assert all(not thread.is_alive() for thread in threads), "probe thread did not finish"


def _pausing_list(entries, captured: threading.Event, resume: threading.Event):
    class PausingList(list):
        def __iter__(self):
            snapshot = tuple(list.__iter__(self))
            if not snapshot:
                return
            yield snapshot[0]
            captured.set()
            if not resume.wait(3):
                raise TimeoutError("test did not resume accumulator iteration")
            yield from snapshot[1:]

    return PausingList(entries)


def _start_append(membrane, started, done):
    def append():
        started.set()
        membrane.add_to_accumulator("concurrent", "probe", 1.0)
        done.set()

    thread = threading.Thread(target=append)
    thread.start()
    assert started.wait(2), "append thread did not start"
    return thread


def test_bonsai_prune_does_not_delete_branch_after_attend_wins_the_race():
    delete_entered = threading.Event()
    resume_delete = threading.Event()
    attend_started = threading.Event()
    attend_done = threading.Event()
    result = {}

    class PausingDict(dict):
        def __delitem__(self, key):
            delete_entered.set()
            if not resume_delete.wait(3):
                raise TimeoutError("test did not resume prune deletion")
            super().__delitem__(key)

    tree = BonsaiTree()
    node = tree.add_branch("race_probe", curiosity_weight=1.0)
    node.focus_num = 0.0
    node.prune_counter = 5
    tree._nodes = PausingDict(tree._nodes)

    prune_thread = threading.Thread(target=tree.prune_pass)
    prune_thread.start()
    assert delete_entered.wait(2), "prune did not reach the check-to-delete seam"

    def attend():
        attend_started.set()
        result["node"] = tree.attend("race_probe", 1.0)
        attend_done.set()

    attend_thread = threading.Thread(target=attend)
    attend_thread.start()
    assert attend_started.wait(2), "attendance thread did not start"
    attend_completed_before_delete = attend_done.wait(1)
    resume_delete.set()
    _join(prune_thread, attend_thread)

    if (
        attend_completed_before_delete
        and result.get("node") is not None
        and tree.get("race_probe") is None
    ):
        pytest.xfail("reproduced: prune deletes a branch after concurrent attend succeeded")

    assert not (
        result.get("node") is not None and tree.get("race_probe") is None
    ), "successful attendance must not be followed by deletion from the stale prune decision"


def test_membrane_decay_does_not_drop_concurrent_append():
    captured = threading.Event()
    resume = threading.Event()
    append_started = threading.Event()
    append_done = threading.Event()
    errors = []

    membrane = Membrane()
    membrane.add_to_accumulator("initial", "probe", 1.0)
    membrane._accumulator = _pausing_list(membrane._accumulator, captured, resume)

    def decay():
        try:
            membrane.decay_accumulator()
        except Exception as exc:
            errors.append(exc)

    decay_thread = threading.Thread(target=decay)
    decay_thread.start()
    assert captured.wait(2), "decay did not reach its iteration seam"
    append_thread = _start_append(membrane, append_started, append_done)
    append_done.wait(1)
    resume.set()
    _join(decay_thread, append_thread)
    assert not errors, errors

    retained = any(e["branch_id"] == "concurrent" for e in membrane._accumulator)
    if not retained and append_done.is_set():
        pytest.xfail("reproduced: decay replaces the accumulator and loses a concurrent append")
    assert retained, "accepted accumulator entry disappeared during decay"


def test_membrane_flush_does_not_drop_concurrent_append():
    captured = threading.Event()
    resume = threading.Event()
    append_started = threading.Event()
    append_done = threading.Event()
    errors = []
    flushed = {}

    membrane = Membrane()
    membrane.add_to_accumulator("initial", "probe", 5.1)
    membrane._accumulator = _pausing_list(membrane._accumulator, captured, resume)

    def flush():
        try:
            flushed["entries"] = membrane.flush_accumulator()
        except Exception as exc:
            errors.append(exc)

    flush_thread = threading.Thread(target=flush)
    flush_thread.start()
    assert captured.wait(2), "flush did not reach its list-copy seam"
    append_thread = _start_append(membrane, append_started, append_done)
    append_done.wait(1)
    resume.set()
    _join(flush_thread, append_thread)
    assert not errors, errors

    in_batch = any(e["branch_id"] == "concurrent" for e in flushed.get("entries", []))
    retained = any(e["branch_id"] == "concurrent" for e in membrane._accumulator)
    if not in_batch and not retained and append_done.is_set():
        pytest.xfail("reproduced: flush resets a concurrent append without returning it")
    assert in_batch or retained, (
        "accepted accumulator entry must be returned by flush or remain pending"
    )


def test_bonsai_decay_does_not_overwrite_concurrent_attend():
    setter_entered = threading.Event()
    resume_decay = threading.Event()
    attend_started = threading.Event()
    attend_done = threading.Event()
    result = {}

    class PausingNode:
        def __init__(self):
            self._focus_num = 0.5
            self.pause_decay_write = True
            self.branch_id = "decay_probe"
            self.curiosity_weight = 1.0
            self.texture_num = 0.5
            self.last_attended_at = time.time()
            self.prune_counter = 0
            self.is_seed = False
            self.parent_id = None

        @property
        def focus_num(self):
            return self._focus_num

        @focus_num.setter
        def focus_num(self, value):
            if (
                threading.current_thread().name == "bonsai-decay"
                and self.pause_decay_write
            ):
                self.pause_decay_write = False
                setter_entered.set()
                if not resume_decay.wait(3):
                    raise TimeoutError("test did not resume Bonsai decay write")
            self._focus_num = value

    tree = BonsaiTree()
    node = PausingNode()
    tree._nodes = {"decay_probe": node}

    decay_thread = threading.Thread(target=tree.decay_pass, name="bonsai-decay")
    decay_thread.start()
    assert setter_entered.wait(2), "decay did not reach its focus write seam"

    def attend():
        attend_started.set()
        result["node"] = tree.attend("decay_probe", 1.0)
        result["focus_after_attend"] = node.focus_num
        attend_done.set()

    attend_thread = threading.Thread(target=attend)
    attend_thread.start()
    assert attend_started.wait(2), "attendance thread did not start"
    attend_completed_before_decay_write = attend_done.wait(1)
    resume_decay.set()
    _join(decay_thread, attend_thread)

    if (
        attend_completed_before_decay_write
        and result.get("node") is not None
        and node.focus_num < result["focus_after_attend"]
    ):
        pytest.xfail(
            "reproduced: stale decay write overwrites a concurrent attention increment"
        )

    assert node.focus_num >= result.get("focus_after_attend", 0.0), (
        "decay must not overwrite a newer successful attendance"
    )

def test_e_to_f_prune_interleaving_is_logged_without_attendance_success():
    """Characterize the current E/F hand-off; this is not a policy verdict.

    Step E reads the branch. While the pipeline is paused before Step F, a
    concurrent consolidation-style prune removes it. Step F then receives the
    stale branch ID: attend() returns None, but the current implementation
    still appends and logs the processed sensory event and calls the hook.
    """
    from unittest.mock import patch

    from theory_x.stage2_dynamic import pipeline
    from theory_x.stage2_dynamic.consolidation import consolidation_pass
    from theory_x.stage3_world_model.pipeline_hooks import PipelineHooks

    class QuietSenseReader:
        def read_one(self, sql, params=()):
            return {"payload": '{"seconds_since_last_user_message": 301}'}

    tree = BonsaiTree()
    tree.init_tree()
    node = tree.get("ai_research")
    node.is_seed = False
    node.focus_num = 0.0
    node.prune_counter = 5

    membrane = Membrane()
    membrane._aperture = 1.0  # isolate Stage-3's 0.6 magnitude threshold from the default Step-D half-scale
    step_e_done = threading.Event()
    resume_step_f = threading.Event()
    pipeline_result = {}
    attendance_results = []
    hook_events = []
    stage3_reads = []

    class FixedBeliefsReader:
        def read(self, sql, params=()):
            stage3_reads.append(sql)
            return [{"id": 73, "content": "test prune research"}]

    class RecordingPromoter:
        def __init__(self):
            self.corroborated = []

        def corroborate(self, belief_id):
            self.corroborated.append(belief_id)

    promoter = RecordingPromoter()
    stage3_hook = PipelineHooks(promoter, FixedBeliefsReader())

    def deliver_to_stage3(event):
        hook_events.append(event)
        stage3_hook.on_pipeline_event(event)

    class RecordingWriter:
        def __init__(self):
            self.writes = []

        def write(self, sql, params):
            self.writes.append((sql, params))

    writer = RecordingWriter()
    original_step_e = pipeline.step_E
    original_attend = tree.attend

    def pause_after_step_e(*args, **kwargs):
        valenced = original_step_e(*args, **kwargs)
        step_e_done.set()
        if not resume_step_f.wait(3):
            raise TimeoutError("test did not resume Step F")
        return valenced

    def record_attend(branch_id, magnitude):
        result = original_attend(branch_id, magnitude)
        attendance_results.append(result)
        return result

    tree.attend = record_attend

    row = {
        "id": 1,
        "stream": "ai_research.arxiv",
        "payload": '{"title":"neural model benchmark"}',
        "provenance": "test://e-f-prune",
    }

    def run():
        pipeline_result["hits"] = pipeline.run_pipeline(
            row, tree, membrane, writer, hook=deliver_to_stage3
        )

    with patch(
        "theory_x.stage2_dynamic.pipeline.step_E",
        side_effect=pause_after_step_e,
    ):
        worker = threading.Thread(target=run, name="pipeline-e-f-probe")
        worker.start()
        assert step_e_done.wait(2), "pipeline did not complete Step E"
        consolidation_ran = consolidation_pass(tree, QuietSenseReader())
        assert consolidation_ran, "probe did not enter the quiet consolidation path"
        assert tree.get("ai_research") is None, "quiet consolidation did not prune the E-selected branch"
        resume_step_f.set()
        _join(worker)

    assert attendance_results == [None]
    assert pipeline_result["hits"] == 1
    assert tree.get("ai_research") is None
    assert [entry["branch_id"] for entry in membrane._accumulator] == ["ai_research"]

    f_rows = [
        params for sql, params in writer.writes
        if "INSERT INTO pipeline_events" in sql and params[1] == "F"
    ]
    assert len(f_rows) == 1
    assert f_rows[0][3] == "ai_research"

    assert len(hook_events) == 1
    assert hook_events[0]["branch_id"] == "ai_research"
    assert hook_events[0]["sensation_source"] == row["provenance"]
    assert hook_events[0]["magnitude"] >= 0.6
    assert set(hook_events[0]) == {
        "sensation_source", "branch_id", "magnitude", "valence"
    }, "the callback carries source/branch metadata, not payload or stream"
    assert "neural" not in repr(hook_events[0]), "original payload content must not leak into this hook event"
    assert "attendance_succeeded" not in hook_events[0]
    assert stage3_reads, "the real Stage-3 hook did not receive the F event"
    assert promoter.corroborated == [73], (
        "the downstream Stage-3 hook should consume the processed F event "
        "even though Bonsai attendance returned None"
    )

def test_one_sense_event_can_corroborate_same_belief_via_multiple_branches():
    """Characterize per-branch Stage-3 callback fan-out for one source row."""
    from theory_x.stage2_dynamic import pipeline
    from theory_x.stage3_world_model.pipeline_hooks import PipelineHooks

    tree = BonsaiTree()
    tree.init_tree()
    membrane = Membrane()
    membrane._aperture = 1.0  # allow the two designed branch hits through Step D

    class FixedBeliefsReader:
        def read(self, sql, params=()):
            return [{
                "id": 73,
                "content": "test multi event research emerging tech cognition science",
            }]

    class RecordingPromoter:
        def __init__(self):
            self.corroborated = []

        def corroborate(self, belief_id):
            self.corroborated.append(belief_id)

    class RecordingWriter:
        def __init__(self):
            self.writes = []

        def write(self, sql, params):
            self.writes.append((sql, params))

    promoter = RecordingPromoter()
    stage3_hook = PipelineHooks(promoter, FixedBeliefsReader())
    callbacks = []
    writer = RecordingWriter()

    row = {
        "id": 991,
        "stream": "ai_research.arxiv",
        "payload": (
            '{"title":"neural model research robotics hardware chip hacker ieee '
            'breakthrough emerging tech neuroscience brain mind philosophy '
            'cognition perception awareness"}'
        ),
        "provenance": "test://multi-event",
    }

    hits = pipeline.run_pipeline(
        row, tree, membrane, writer,
        hook=lambda event: (callbacks.append(event), stage3_hook.on_pipeline_event(event)),
    )

    high_callbacks = [event for event in callbacks if event["magnitude"] >= 0.6]
    high_branches = {event["branch_id"] for event in high_callbacks}

    assert hits >= 2
    assert {"ai_research", "emerging_tech", "cognition_science"}.issubset(high_branches)
    assert all(event["sensation_source"] == row["provenance"] for event in high_callbacks)
    assert promoter.corroborated == [73] * len(high_callbacks)
    assert len(promoter.corroborated) >= 3, (
        "one source row can invoke corroborate() multiple times for the same belief "
        "through distinct qualifying branch callbacks"
    )
    assert all("event_id" not in event for event in high_callbacks)

def test_world_consolidator_recorroborates_unchanged_cluster_on_each_pass():
    """A repeated scheduled pass reuses the same Tier-7 cases without new input."""
    from unittest.mock import patch

    from theory_x.stage3_world_model.world_consolidation import WorldConsolidator

    rows = [
        {
            "id": 101,
            "content": "Neural learning research shows a pattern across many papers and experiments.",
        },
        {
            "id": 102,
            "content": "Research papers describe neural learning patterns across several experiments.",
        },
        {
            "id": 103,
            "content": "Many experiments document recurring neural learning research patterns.",
        },
        {
            "id": 104,
            "content": "Neural research across papers repeatedly describes learning in experiments.",
        },
        {
            "id": 105,
            "content": "Research experiments repeatedly identify patterns in neural learning papers.",
        },
    ]

    class FixedReader:
        def __init__(self):
            self.queries = []

        def read(self, sql, params=()):
            self.queries.append(sql)
            if "SELECT id, content FROM beliefs" in sql:
                return list(rows)
            if "SELECT 1 FROM beliefs WHERE content = ?" in sql:
                return []
            raise AssertionError(f"unexpected WorldConsolidator query: {sql}")

    class RecordingPromoter:
        def __init__(self):
            self.calls = []

        def corroborate(self, belief_id):
            self.calls.append(belief_id)
            return False  # no successful promotion; exercise the full candidate pass

    reader = FixedReader()
    promoter = RecordingPromoter()
    consolidator = WorldConsolidator(reader, promoter)

    with (
        patch("theory_x.diversity.embeddings.embed", side_effect=lambda text: [1.0]),
        patch("theory_x.diversity.embeddings.cosine", return_value=1.0),
    ):
        first = consolidator._run(armed=True)
        second = consolidator._run(armed=True)

    assert first["clusters_found"] == second["clusters_found"] == 1
    assert first["promoted"] == second["promoted"] == 0
    assert promoter.calls == [101, 102, 103, 104, 105, 101, 102, 103, 104, 105]
    candidate_queries = [
        sql for sql in reader.queries
        if "SELECT id, content FROM beliefs" in sql
    ]
    assert len(candidate_queries) == 2
    assert candidate_queries[0] == candidate_queries[1]
    assert all("created_at >" not in sql for sql in candidate_queries)
    assert all("last_corroborated" not in sql for sql in candidate_queries)
