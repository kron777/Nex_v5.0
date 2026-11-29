"""Phase 0 characterization of repeated GrooveSpotter alert consumption."""

from __future__ import annotations

import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tests.test_metacognition import (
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

        # Mirror the normal run.py wiring: Metacognition receives the
        # SelfNarrative instance, which stores groove_id as narrative_log.source_id.
        from theory_x.stage9_metacognition.metacognition import Metacognition
        from theory_x.stage_self_narrative.self_narrative import SelfNarrative

        self.narrative = SelfNarrative(
            self.writers["conversations"],
            self.readers["conversations"],
        )
        self.mc = Metacognition(
            self.writers["conversations"],
            self.readers["conversations"],
            self.readers["beliefs"],
            narrative=self.narrative,
        )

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

        # Metacognition itself does not acknowledge the source row. This test
        # does not assume that no external subsystem can acknowledge it.
        source_after = self.readers["beliefs"].read_one(
            "SELECT acknowledged_at FROM groove_alerts WHERE id=?",
            (self.source_alert["id"],),
        )
        self.assertIsNone(source_after["acknowledged_at"])

        # The event-ledger INSERT does not include groove_id. The normal
        # run.py wiring also writes a parallel narrative row that preserves it.
        narrative_rows = self.readers["conversations"].read(
            "SELECT content, trigger, source_id FROM narrative_log "
            "WHERE trigger='groove' ORDER BY created_at ASC"
        )
        self.assertEqual(len(narrative_rows), 2)
        self.assertEqual(
            [row["source_id"] for row in narrative_rows],
            [self.source_alert["id"], self.source_alert["id"]],
        )
        self.assertTrue(
            all("same repeated phrase" in row["content"] for row in narrative_rows)
        )

        # Metacognition's own formatter is generic for event_type='groove',
        # while SelfNarrative's separate formatter surfaces the specific text.
        metacognition_text = self.mc.format_for_prompt()
        self.assertEqual(
            metacognition_text,
            "Self-observation: I notice repeated patterns in my recent thinking.",
        )
        unfiltered_narrative_text = self.narrative.format_for_prompt()
        self.assertEqual(unfiltered_narrative_text.count("same repeated phrase"), 2)

        # Mirror gui/server.py: current_topic is the raw prompt[:100], and
        # SelfNarrative filters by literal substring rather than semantic match.
        route_negative = self.narrative.format_for_prompt(
            SimpleNamespace(current_topic="What happened this week?")
        )
        self.assertEqual(route_negative, "")

        route_positive = self.narrative.format_for_prompt(
            SimpleNamespace(
                current_topic=(
                    "I noticed I am repeatedly returning to same repeated phrase"
                )
            )
        )
        self.assertEqual(route_positive.count("same repeated phrase"), 2)


if __name__ == "__main__":
    unittest.main()
