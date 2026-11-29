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
            '{"title":"neural model research robotics hardware chip hacker ieee mit '
            'invention tech breakthrough emerging technology neuroscience brain '
            'mind philosophy cognition perception awareness consciousness biorxiv '
            'frontiers philpapers"}'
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
    """Unchanged scheduled clusters can repeatedly advance real belief counters."""
    import json
    import sqlite3
    from unittest.mock import patch

    from theory_x.stage3_world_model.promotion import BeliefPromoter
    from theory_x.stage3_world_model.world_consolidation import WorldConsolidator

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE beliefs (
            id INTEGER PRIMARY KEY,
            content TEXT NOT NULL,
            tier INTEGER NOT NULL,
            corroboration_count INTEGER NOT NULL DEFAULT 0,
            locked INTEGER NOT NULL DEFAULT 0,
            paused INTEGER NOT NULL DEFAULT 0,
            erosion_stage TEXT NOT NULL,
            created_at INTEGER NOT NULL,
            confidence REAL NOT NULL DEFAULT 0.15,
            last_promoted_at INTEGER,
            last_referenced_at INTEGER,
            promotion_log TEXT NOT NULL DEFAULT '[]'
        );
        CREATE TABLE belief_edges (
            source_id INTEGER NOT NULL,
            target_id INTEGER NOT NULL,
            edge_type TEXT NOT NULL,
            weight REAL NOT NULL,
            created_at REAL NOT NULL,
            last_traversed_at REAL,
            UNIQUE(source_id, target_id, edge_type)
        );
        """
    )

    rows = [
        (101, "Neural learning research shows a pattern across many papers and experiments."),
        (102, "Research papers describe neural learning patterns across several experiments."),
        (103, "Many experiments document recurring neural learning research patterns."),
        (104, "Neural research across papers repeatedly describes learning in experiments."),
        (105, "Research experiments repeatedly identify patterns in neural learning papers."),
    ]
    for index, (belief_id, content) in enumerate(rows):
        conn.execute(
            "INSERT INTO beliefs (id, content, tier, erosion_stage, created_at) "
            "VALUES (?, ?, 7, 'active', ?)",
            (belief_id, content, 1000 + index),
        )
    conn.commit()

    class SQLiteReader:
        def __init__(self):
            self.queries = []

        def read(self, sql, params=()):
            self.queries.append(sql)
            return conn.execute(sql, params).fetchall()

    class SQLiteWriter:
        def write(self, sql, params=()):
            cursor = conn.execute(sql, params)
            conn.commit()
            return cursor.rowcount

        def transaction(self, operation):
            result = operation(conn)
            conn.commit()
            return result

    reader = SQLiteReader()
    writer = SQLiteWriter()
    call_log = []

    class RecordingRealPromoter(BeliefPromoter):
        def corroborate(self, belief_id):
            call_log.append(belief_id)
            return super().corroborate(belief_id)

    promoter = RecordingRealPromoter(writer, reader)
    consolidator = WorldConsolidator(reader, promoter)

    with (
        patch("theory_x.diversity.embeddings.embed", side_effect=lambda text: [1.0]),
        patch("theory_x.diversity.embeddings.cosine", return_value=1.0),
    ):
        first = consolidator._run(armed=True)
        second = consolidator._run(armed=True)
        third = consolidator._run(armed=True)

    assert first["clusters_found"] == second["clusters_found"] == third["clusters_found"] == 1
    assert first["promoted"] == second["promoted"] == 0
    assert third["promoted"] == 3
    assert len(call_log) == 13  # 5 + 5 repeated attempts, then stop after 3 successes
    assert set(call_log[:5]) == {101, 102, 103, 104, 105}
    assert set(call_log[5:10]) == {101, 102, 103, 104, 105}
    assert len(call_log[10:]) == 3

    state = reader.read(
        "SELECT id, tier, corroboration_count FROM beliefs ORDER BY id"
    )
    promoted = [row for row in state if row["tier"] == 6]
    pending = [row for row in state if row["tier"] == 7]
    assert len(promoted) == 3
    assert all(row["corroboration_count"] == 0 for row in promoted)
    assert len(pending) == 2
    assert all(row["corroboration_count"] == 2 for row in pending)

    promotion_rows = reader.read(
        "SELECT id, promotion_log FROM beliefs WHERE tier = 6 ORDER BY id"
    )
    assert len(promotion_rows) == 3
    for row in promotion_rows:
        entries = json.loads(row["promotion_log"])
        assert len(entries) == 1
        event = json.loads(entries[0]) if isinstance(entries[0], str) else entries[0]
        assert set(event) == {"event", "from", "to", "ts"}
        assert event["event"] == "corroboration"
        assert (event["from"], event["to"]) == (7, 6)

    candidate_queries = [
        sql for sql in reader.queries
        if "SELECT id, content FROM beliefs" in sql
    ]
    assert len(candidate_queries) == 3
    assert candidate_queries[0] == candidate_queries[1] == candidate_queries[2]
    assert all("created_at >" not in sql for sql in candidate_queries)
    assert all("last_corroborated" not in sql for sql in candidate_queries)

def test_sense_poll_replays_uncheckpointed_rows_after_abrupt_exit():
    """49 processed rows replay when a worker exits before its 50-row cursor save."""
    from unittest.mock import patch

    from theory_x.stage2_dynamic import _sense_poll_loop
    from theory_x.stage2_dynamic.pipeline import run_pipeline as real_run_pipeline

    cursor = {"value": 0}
    writes = []
    callbacks = []
    active_row = {"id": None}

    class DynamicReader:
        def read_one(self, sql, params=()):
            assert "SELECT value FROM dynamic_cursor" in sql
            return {"value": cursor["value"]}

    class SenseReader:
        def __init__(self, rows):
            self.rows = rows
            self.reads = []

        def read(self, sql, params=()):
            self.reads.append((sql, params))
            last_id = params[0]
            return [row for row in self.rows if row["id"] > last_id][:100]

    class DynamicWriter:
        def write(self, sql, params=()):
            writes.append((sql, params))
            if "INSERT OR REPLACE INTO dynamic_cursor" in sql:
                cursor["value"] = params[1]
            return 1

    class AbruptExit:
        def is_set(self):
            return False

        def wait(self, timeout=None):
            raise SystemExit("simulated process interruption before cursor checkpoint")

    class GracefulStopAfterPoll:
        def __init__(self):
            self.stopped = False

        def is_set(self):
            return self.stopped

        def wait(self, timeout=None):
            self.stopped = True
            return True

    rows = [
        {
            "id": index,
            "stream": "ai_research.arxiv",
            "payload": '{"title":"neural model research"}',
            "provenance": "test://cursor-replay",
            "timestamp": 1_800_000_000 + index,
        }
        for index in range(1, 50)
    ]
    sense_reader = SenseReader(rows)
    dynamic_writer = DynamicWriter()
    tree = BonsaiTree()
    tree.init_tree()
    membrane = Membrane()
    membrane._aperture = 1.0

    state = type("State", (), {})()
    state.readers = {"sense": sense_reader, "dynamic": DynamicReader()}
    state.writers = {"dynamic": dynamic_writer}
    state.tree = tree
    state.membrane = membrane
    state._pipeline_runs = 0
    state._pipeline_hook = lambda event: callbacks.append(
        (active_row["id"], dict(event))
    )

    def process(row, process_tree, process_membrane, writer, hook=None):
        active_row["id"] = row["id"]
        return real_run_pipeline(
            row, process_tree, process_membrane, writer, hook=hook
        )

    with patch("theory_x.stage2_dynamic.run_pipeline", side_effect=process):
        with pytest.raises(SystemExit, match="simulated process interruption"):
            _sense_poll_loop(state, AbruptExit())

    assert cursor["value"] == 0, "no 50-row checkpoint was written before abrupt exit"
    first_pass_callbacks = list(callbacks)
    first_f_rows = [
        params for sql, params in writes
        if "INSERT INTO pipeline_events" in sql and params[1] == "F"
    ]
    assert len(first_pass_callbacks) == 49
    assert len(first_f_rows) == 49
    assert [row_id for row_id, _ in first_pass_callbacks] == list(range(1, 50))

    # Keep the row-ID tracking wrapper active during replay as well.
    with patch("theory_x.stage2_dynamic.run_pipeline", side_effect=process):
        _sense_poll_loop(state, GracefulStopAfterPoll())

    replayed_callbacks = callbacks[49:]
    all_f_rows = [
        params for sql, params in writes
        if "INSERT INTO pipeline_events" in sql and params[1] == "F"
    ]
    assert len(replayed_callbacks) == 49
    assert [row_id for row_id, _ in replayed_callbacks] == list(range(1, 50))
    assert len(all_f_rows) == 98
    assert cursor["value"] == 49
    assert state._pipeline_runs == 98
    assert all("event_id" not in event for _, event in callbacks)

def test_sense_poll_advances_cursor_after_partial_f_step_writer_failure():
    """F Writer failure follows Bonsai/Membrane mutation, then cursor skips the row."""
    from theory_x.stage2_dynamic import _sense_poll_loop

    cursor = {"value": 0}
    failed_pipeline_writes = []
    successful_pipeline_writes = []
    hook_calls = []

    class DynamicReader:
        def read_one(self, sql, params=()):
            return {"value": cursor["value"]}

    class SenseReader:
        def __init__(self):
            self.calls = 0

        def read(self, sql, params=()):
            self.calls += 1
            if params[0] < 1:
                return [{
                    "id": 1,
                    "stream": "ai_research.arxiv",
                    "payload": '{"title":"neural model research"}',
                    "provenance": "test://cursor-failure",
                    "timestamp": 1_800_000_001,
                }]
            return []

    class Writer:
        def write(self, sql, params=()):
            if "INSERT INTO pipeline_events" in sql and params[1] == "F":
                failed_pipeline_writes.append((sql, params))
                raise RuntimeError("injected Step-F event Writer failure")
            if "INSERT INTO pipeline_events" in sql:
                successful_pipeline_writes.append((sql, params))
            if "INSERT OR REPLACE INTO dynamic_cursor" in sql:
                cursor["value"] = params[1]
            return 1

    class StopAfterPoll:
        def __init__(self):
            self.stopped = False

        def is_set(self):
            return self.stopped

        def wait(self, timeout=None):
            self.stopped = True
            return True

    tree = BonsaiTree()
    tree.init_tree()
    tree.get("ai_research").focus_num = 0.0
    membrane = Membrane()
    membrane._aperture = 1.0
    sense_reader = SenseReader()
    writer = Writer()

    def make_state():
        state = type("State", (), {})()
        state.readers = {"sense": sense_reader, "dynamic": DynamicReader()}
        state.writers = {"dynamic": writer}
        state.tree = tree
        state.membrane = membrane
        state._pipeline_runs = 0
        state._pipeline_hook = hook_calls.append
        return state

    first_state = make_state()
    _sense_poll_loop(first_state, StopAfterPoll())

    assert [params[1] for _, params in successful_pipeline_writes] == ["B", "D", "E"]
    assert len(failed_pipeline_writes) == 1
    assert failed_pipeline_writes[0][1][1] == "F"
    assert first_state._pipeline_runs == 1
    assert cursor["value"] == 1, (
        "the caller advances last_id even though run_pipeline caught the Step-F Writer error and returned 0"
    )
    assert len(membrane._accumulator) == 1, "Step F already mutated the Membrane before its Writer failed"
    assert tree.get("ai_research").focus_num > 0.0, "Bonsai focus changed before F logging"
    assert hook_calls == [], "the failure prevents the post-F hook from being called"

    second_state = make_state()
    _sense_poll_loop(second_state, StopAfterPoll())
    assert sense_reader.calls == 2
    assert second_state._pipeline_runs == 0
    assert len(failed_pipeline_writes) == 1, "the partially processed row is not retried after cursor advancement"
    assert len(membrane._accumulator) == 1, "the skipped row is not applied a second time"
    assert hook_calls == []

def test_failed_cursor_checkpoints_can_expand_replay_window_past_49_rows():
    """Failed save attempts reset the local 50-row counter without persistence."""
    from unittest.mock import patch

    from theory_x.stage2_dynamic import _sense_poll_loop

    cursor = {"value": 0}
    save_attempts = []
    processed = []

    rows = [
        {
            "id": index,
            "stream": "ai_research.arxiv",
            "payload": '{"title":"neural model research"}',
            "provenance": "test://cursor-checkpoint-failure",
            "timestamp": 1_800_000_000 + index,
        }
        for index in range(1, 101)
    ]

    class DynamicReader:
        def read_one(self, sql, params=()):
            return {"value": cursor["value"]}

    class SenseReader:
        def read(self, sql, params=()):
            return [row for row in rows if row["id"] > params[0]][:100]

    class FailingCheckpointWriter:
        def write(self, sql, params=()):
            if "INSERT OR REPLACE INTO dynamic_cursor" in sql:
                save_attempts.append(params[1])
                raise OSError("injected cursor checkpoint failure")
            return 1

    class ReliableCheckpointWriter:
        def write(self, sql, params=()):
            if "INSERT OR REPLACE INTO dynamic_cursor" in sql:
                cursor["value"] = params[1]
            return 1

    class AbruptExit:
        def is_set(self):
            return False

        def wait(self, timeout=None):
            raise SystemExit("simulated interruption after failed checkpoints")

    class StopAfterPoll:
        def __init__(self):
            self.stopped = False

        def is_set(self):
            return self.stopped

        def wait(self, timeout=None):
            self.stopped = True
            return True

    def make_state(writer):
        state = type("State", (), {})()
        state.readers = {"sense": SenseReader(), "dynamic": DynamicReader()}
        state.writers = {"dynamic": writer}
        state.tree = BonsaiTree()
        state.tree.init_tree()
        state.membrane = Membrane()
        state._pipeline_runs = 0
        return state

    def record_row(row, tree, membrane, writer, hook=None):
        processed.append(row["id"])
        return 1

    first_state = make_state(FailingCheckpointWriter())
    with patch("theory_x.stage2_dynamic.run_pipeline", side_effect=record_row):
        with pytest.raises(SystemExit, match="simulated interruption"):
            _sense_poll_loop(first_state, AbruptExit())

    assert processed == list(range(1, 101))
    assert save_attempts == [50, 100]
    assert cursor["value"] == 0, "both checkpoint writes failed and were swallowed"

    replay_start = len(processed)
    second_state = make_state(ReliableCheckpointWriter())
    with patch("theory_x.stage2_dynamic.run_pipeline", side_effect=record_row):
        _sense_poll_loop(second_state, StopAfterPoll())

    assert processed[replay_start:] == list(range(1, 101))
    assert cursor["value"] == 100
