"""Phase 0 characterization of read-calculate-write races in affect state.

The tests force two concurrent updates to read the same baseline, then order
writes high-signal first and neutral second. They characterize current
last-writer-wins behavior; they do not define the intended turn semantics.
No production code is changed.
"""
from __future__ import annotations

import os
import tempfile
import threading
import unittest
from unittest.mock import patch

from tests import _bootstrap  # noqa: F401


class _OrderedWriter:
    """Forward writes, but make the high-signal write precede the neutral one."""

    def __init__(self, inner, sql_fragment: str, value_index: int, high_threshold: float = 0.0):
        self.inner = inner
        self.sql_fragment = sql_fragment
        self.value_index = value_index
        self.high_threshold = high_threshold
        self.high_written = threading.Event()

    def write(self, sql, params=()):
        if self.sql_fragment in sql:
            value = float(params[self.value_index])
            if value > self.high_threshold:
                result = self.inner.write(sql, params)
                self.high_written.set()
                return result
            if not self.high_written.wait(timeout=10):
                raise AssertionError("high-signal write did not complete")
            return self.inner.write(sql, params)
        return self.inner.write(sql, params)

    def __getattr__(self, name):
        return getattr(self.inner, name)


class TestAffectStateConcurrentUpdates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="nex5_affect_race_")
        self._env = patch.dict(os.environ, {"NEX5_DATA_DIR": self.tmp.name})
        self._env.start()
        from substrate.init_db import init_all
        init_all()
        from substrate import Reader, Writer, db_paths
        self.paths = db_paths()
        self.writer = Writer(self.paths["conversations"], name="affect-race-test")
        self.reader = Reader(self.paths["conversations"])

    def tearDown(self):
        self.writer.close()
        self._env.stop()
        self.tmp.cleanup()

    @staticmethod
    def _run_pair(high_fn, low_fn):
        results = {}
        errors = []

        def run(key, fn):
            try:
                results[key] = fn()
            except BaseException as exc:
                errors.append(exc)

        high = threading.Thread(target=run, args=("high", high_fn))
        low = threading.Thread(target=run, args=("low", low_fn))
        high.start()
        low.start()
        high.join(timeout=15)
        low.join(timeout=15)
        if high.is_alive() or low.is_alive():
            raise AssertionError("concurrent update threads did not finish")
        if errors:
            raise errors[0]
        return results

    def test_compassion_read_calculate_write_can_lose_high_signal(self):
        from theory_x.stage_affect import compassion as k

        both_loaded = threading.Barrier(2)
        ordered = _OrderedWriter(
            self.writer, "INSERT OR REPLACE INTO compassion_state", 0, high_threshold=k._BASELINE
        )

        def same_baseline():
            both_loaded.wait(timeout=10)
            return k._BASELINE

        with patch.object(k, "_load_level", side_effect=same_baseline):
            results = self._run_pair(
                lambda: k._advance_level(0.8, conversations_writer=ordered),
                lambda: k._advance_level(0.0, conversations_writer=ordered),
            )

        self.assertGreater(results["high"], results["low"])
        row = self.reader.read_one(
            "SELECT compassion_level FROM compassion_state WHERE id=1"
        )
        self.assertAlmostEqual(row["compassion_level"], results["low"])
        self.assertLess(row["compassion_level"], results["high"])

    def test_affect_carry_read_calculate_write_can_lose_high_signal(self):
        from theory_x.stage_affect import affect_carry as ac

        both_loaded = threading.Barrier(2)
        ordered = _OrderedWriter(
            self.writer, "INSERT INTO affect_carry", 1
        )

        def same_baseline(*args, **kwargs):
            both_loaded.wait(timeout=10)
            return ac._BASELINE

        def signal_for(message):
            return 0.8 if message == "distress" else 0.0

        with patch.object(ac, "_load", side_effect=same_baseline), \
             patch.object(ac, "_this_turn_weight", side_effect=signal_for):
            results = self._run_pair(
                lambda: ac.update_and_carry(
                    "same-session", "distress",
                    conversations_writer=ordered,
                    conversations_reader=self.reader,
                ),
                lambda: ac.update_and_carry(
                    "same-session", "neutral",
                    conversations_writer=ordered,
                    conversations_reader=self.reader,
                ),
            )

        self.assertGreater(results["high"], results["low"])
        row = self.reader.read_one(
            "SELECT weight FROM affect_carry WHERE session_id=?",
            ("same-session",),
        )
        self.assertAlmostEqual(row["weight"], results["low"])
        self.assertLess(row["weight"], results["high"])


if __name__ == "__main__":
    unittest.main()
