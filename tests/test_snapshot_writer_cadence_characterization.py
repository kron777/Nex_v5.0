"""Characterize the Fountain -> StateSnapshotWriter call contract.

This test uses a fake generator and a recording writer. It does not touch
production databases, files, model calls, host services or runtime flags.
"""
import threading
import unittest
from unittest.mock import patch


class _NeverReadyEvaluator:
    def score(self, dynamic_state, beliefs_reader, last_fire_ts=None):
        return 0.0

    def is_ready(self, score):
        return False


class _NoThoughtGenerator:
    def __init__(self, **kwargs):
        self._evaluator = _NeverReadyEvaluator()
        self._generated = 0

    def last_fire_ts(self):
        return 0.0

    def total_fires(self):
        return 0

    def last_thought(self):
        return None

    def generate(self, dynamic_state, beliefs_reader, stop_event=None):
        self._generated += 1
        return None

    def _maybe_spawn_drive_probe(self):
        return None


class _FailingSnapshotWriter:
    def __init__(self):
        self.calls = 0
        self.two_calls = threading.Event()
        self._lock = threading.Lock()

    def write_snapshot(self):
        with self._lock:
            self.calls += 1
            if self.calls >= 2:
                self.two_calls.set()
        return False


class TestFountainSnapshotCadence(unittest.TestCase):
    def test_snapshot_attempt_occurs_after_no_thought_tick_and_false_is_ignored(self):
        from theory_x import stage6_fountain

        writer = _FailingSnapshotWriter()
        with (
            patch.object(stage6_fountain, "FountainGenerator", _NoThoughtGenerator),
            patch.object(stage6_fountain, "FOUNTAIN_CHECK_INTERVAL_SECONDS", 0.01),
        ):
            state = stage6_fountain.build_fountain(
                writers={"sense": object(), "dynamic": object()},
                readers={"dynamic": object(), "beliefs": object()},
                voice_client=object(),
                dynamic_state=object(),
                snapshot_writer=writer,
            )
            try:
                self.assertTrue(
                    writer.two_calls.wait(timeout=2.0),
                    "the Fountain loop should attempt snapshots after repeated "
                    "generator.generate() calls that return None; a False write "
                    "result is not used to stop the loop",
                )
                self.assertGreaterEqual(writer.calls, 2)
            finally:
                state.stop()
                self.assertTrue(state.join(timeout=2.0), "Fountain worker should stop")
