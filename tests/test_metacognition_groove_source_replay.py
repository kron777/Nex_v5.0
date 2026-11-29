"""Phase 0 characterization of repeated GrooveSpotter alert consumption."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from tests.test_metacognition import (
    _build_mc,
    _cleanup,
    _make_env,
    _seed_groove_alert,
)


class TestMetacognitionGrooveSourceReplay(unittest.TestCase):
    """One still-unacknowledged alert can be materialized on successive ticks."""

    def setUp(self):
        self.writers, self.readers, self.tmp = _make_env()
        _seed_groove_alert(
            self.writers,
            alert_type="ngram_repetition",
            severity=0.7,
            pattern="same repeated phrase",
        )
        rows = self.readers["beliefs"].read(
            "SELECT id, acknowledged_at FROM groove_alerts "
            "WHERE pattern='same repeated phrase' ORDER BY id DESC LIMIT 1"
        )
        self.source_alert = rows[0]
        self.mc = _build_mc(self.writers, self.readers)

    def tearDown(self):
        _cleanup(self.writers, self.tmp)

    def test_same_unacknowledged_source_alert_is_written_twice(self):
        with patch.dict(os.environ, {
            "NEX5_METACOG_DIGEST": "0",
            "NEX5_METACOG_PATTERN": "0",
        }):
            self.mc.tick()
            self.mc.tick()

        rows = self.readers["conversations"].read(
            "SELECT event_type, description, source, created_at "
            "FROM meta_cognition_events "
            "WHERE source='groove_spotter/ngram_repetition' "
            "ORDER BY created_at ASC"
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["event_type"], "groove")
        self.assertEqual(rows[0]["description"], rows[1]["description"])
        self.assertNotEqual(rows[0]["created_at"], rows[1]["created_at"])

        # Metacognition is an observer here; this characterization does not
        # assume that another subsystem cannot acknowledge the row.
        source_after = self.readers["beliefs"].read_one(
            "SELECT acknowledged_at FROM groove_alerts WHERE id=?",
            (self.source_alert["id"],),
        )
        self.assertIsNone(source_after["acknowledged_at"])

        # The database retains the specific description, but the public
        # observation formatter intentionally maps all "groove" rows to one
        # generic sentence; it does not surface this source pattern verbatim.
        prompt_text = self.mc.format_for_prompt()
        self.assertEqual(
            prompt_text,
            "Self-observation: I notice repeated patterns in my recent thinking.",
        )
        self.assertNotIn("same repeated phrase", prompt_text)


if __name__ == "__main__":
    unittest.main()
