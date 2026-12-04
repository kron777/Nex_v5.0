"""WorldBridge selection logging uses AppState database handles."""
from __future__ import annotations

import json
import os
import tempfile
import time
import unittest
from unittest.mock import patch

from tests import _bootstrap  # noqa: F401


class TestWorldBridgeOnePen(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="nex5_world_bridge_")
        os.environ["NEX5_DATA_DIR"] = self.tmp.name
        from substrate.init_db import init_all
        init_all()
        from substrate import Reader, Writer, db_paths
        paths = db_paths()
        self.paths = paths
        self.writers = {name: Writer(path, name=name) for name, path in paths.items()}
        self.readers = {name: Reader(path) for name, path in paths.items()}

    def tearDown(self):
        for writer in self.writers.values():
            writer.close()
        os.environ.pop("NEX5_DATA_DIR", None)
        self.tmp.cleanup()

    def test_selection_uses_shared_sense_reader_and_beliefs_writer(self):
        from theory_x.world_bridge import selector as wb

        now = time.time()
        payload = json.dumps({
            "title": "A new world event",
            "summary": "A substantive report about a new scientific observation.",
        })
        self.writers["sense"].write(
            "INSERT INTO sense_events (stream, payload, provenance, timestamp) "
            "VALUES (?, ?, ?, ?)",
            ("news.test", payload, "test://world-bridge", now - 5),
        )
        selector = wb.WorldBridgeSelector(
            sense_db_path=str(self.paths["sense"]),
            beliefs_db_path=str(self.paths["beliefs"]),
            sense_reader=self.readers["sense"],
            beliefs_writer=self.writers["beliefs"],
        )

        with patch.object(
            wb, "Reader",
            side_effect=AssertionError("WorldBridge opened a second sense Reader"),
        ), patch.object(
            wb, "Writer",
            side_effect=AssertionError("WorldBridge opened a second beliefs Writer"),
        ):
            selected = selector.select_and_log(fountain_event_id=7)

        self.assertIsNotNone(selected)
        self.assertEqual(len(selected), 1)
        self.assertIn("A new world event", selected[0]["formatted_text"])
        row = self.readers["beliefs"].read_one(
            "SELECT fountain_event_id, selection_count, injected, notes "
            "FROM world_bridge_log ORDER BY id DESC LIMIT 1"
        )
        self.assertEqual(row["fountain_event_id"], 7)
        self.assertEqual(row["selection_count"], 1)
        self.assertEqual(row["injected"], 0)
        self.assertEqual(row["notes"], "ok")


    def test_future_event_neither_extends_cadence_nor_masks_current_event(self):
        from theory_x.world_bridge import selector as wb
        now = int(time.time())
        for stream, ts, title in (
            ("news.test", now - 120, "Earlier sensor report"),
            ("news.test", now - 60, "Current eligible sensor report"),
            ("news.test", now + 600, "Future sensor report"),
            ("news.future", now + 20, "Future only stream"),
        ):
            self.writers["sense"].write(
                "INSERT INTO sense_events (stream,payload,provenance,timestamp) VALUES (?,?,?,?)",
                (stream, json.dumps({"title": title}), "fixture", ts),
            )
        selector = wb.WorldBridgeSelector(
            str(self.paths["sense"]), str(self.paths["beliefs"]),
            sense_reader=self.readers["sense"], beliefs_writer=self.writers["beliefs"],
        )
        with patch.object(wb.time, "time", return_value=now):
            self.assertEqual(selector._compute_stream_cadences(now), {"news.test": 60.0})
            active = selector._identify_active_streams()
            self.assertEqual([(r["stream"], r["last_ts"]) for r in active], [("news.test", now - 60)])
            rows = selector.select_and_log()
            self.assertEqual(len(rows), 1)
            self.assertIn("Current eligible sensor report", rows[0]["formatted_text"])
            self.assertEqual(rows[0]["timestamp"], now - 60)
        with patch.object(wb.time, "time", return_value=now + 600):
            rows = selector.select_and_log()
            self.assertIn("Future sensor report", " ".join(r["formatted_text"] for r in rows))


    def test_staged_world_input_is_retryable_until_acknowledged(self):
        from theory_x.world_bridge.selector import WorldBridgeSelector
        now = int(time.time())
        self.writers["sense"].write(
            "INSERT INTO sense_events (stream,payload,provenance,timestamp) VALUES (?,?,?,?)",
            ("news.test", json.dumps({"title": "Observed tactile encoder"}), "fixture", now),
        )
        selector = WorldBridgeSelector(
            str(self.paths["sense"]), str(self.paths["beliefs"]),
            sense_reader=self.readers["sense"], beliefs_writer=self.writers["beliefs"],
        )
        first = selector.stage_for_prompt()
        second = selector.stage_for_prompt()
        self.assertEqual(first.events, second.events)
        self.assertEqual(len(first.events), 1)
        self.assertFalse(selector.acknowledge_delivery(first, "Unrelated prompt"))
        prompt = "  - " + second.events[0]["formatted_text"]
        self.assertTrue(selector.acknowledge_delivery(second, prompt))
        self.assertFalse(selector.acknowledge_delivery(second, prompt))
        r = self.readers["beliefs"]
        self.assertEqual(r.read_one("SELECT injected FROM world_bridge_log WHERE id=?", (first.log_id,))["injected"], 0)
        self.assertEqual(r.read_one("SELECT injected FROM world_bridge_log WHERE id=?", (second.log_id,))["injected"], 1)
        self.assertEqual(selector.stage_for_prompt().events, [])


if __name__ == "__main__":
    unittest.main()
