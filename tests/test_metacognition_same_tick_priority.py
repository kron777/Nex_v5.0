"""Phase 0 characterization of same-tick Metacognition observation priority."""

from __future__ import annotations

import os
import unittest
from unittest.mock import MagicMock, patch

from tests.test_metacognition_drift import (
    _cleanup,
    _engagement_rows,
    _make_env,
    _make_mc,
    _uncertainty_rows,
)


class TestSameTickMetacognitionPriority(unittest.TestCase):
    """Two distinct findings can be emitted with one tick timestamp."""

    def setUp(self):
        self.writers, self.readers, self.tmp = _make_env()

        smv = MagicMock()

        def aspect_history(aspect, **kwargs):
            if aspect == "uncertainty":
                return _uncertainty_rows([3, 3, 3, 3, 3])
            return []

        smv.aspect_history.side_effect = aspect_history

        sp = MagicMock()
        sp.engagement_history.return_value = _engagement_rows(
            [1.0, 0.8, 0.6, 0.4, 0.2]
        )
        sp.voice_history.return_value = []

        self.mc = _make_mc(self.writers, self.readers, smv=smv, sp=sp)

    def tearDown(self):
        _cleanup(self.writers, self.tmp)

    def test_multiple_drift_findings_share_tick_timestamp_but_one_is_formatted(self):
        with patch.dict(os.environ, {
            "NEX5_METACOG_DIGEST": "0",
            "NEX5_METACOG_PATTERN": "0",
            "NEX5_SALIENT_SELF_OBS": "0",
        }):
            self.mc.tick()

        rows = self.readers["conversations"].read(
            "SELECT event_type, created_at FROM meta_cognition_events "
            "WHERE source='drift_detector' "
            "AND event_type IN ('topic_diversity_collapse', 'uncertainty_stagnation')",
        )

        self.assertEqual(
            {row["event_type"] for row in rows},
            {"topic_diversity_collapse", "uncertainty_stagnation"},
        )
        self.assertEqual(len({row["created_at"] for row in rows}), 1)

        # format_for_prompt() projects only recent[0]. Do not pin which tied
        # event wins: the source does not define a same-timestamp priority.
        self.assertIn(
            self.mc.format_for_prompt(),
            {
                "Self-observation: topic range has been narrowing recently.",
                "Self-observation: open problems are holding or growing — no resolution lately.",
            },
        )


if __name__ == "__main__":
    unittest.main()
