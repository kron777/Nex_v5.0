"""Phase 0 characterization: negative-polarity commitment/release interaction.

These tests intentionally record current source behavior; they do not endorse it
as the desired semantic contract. No production code is changed.
"""
from __future__ import annotations

from tests.test_commitments import _Store, C, T0


class TestNegativePolarityCollision(_Store):
    NEGATIVE = "I will not reflect on the threshold problem by tomorrow."

    def test_parser_does_not_represent_negative_polarity(self):
        parsed = C.parse(self.NEGATIVE, T0)
        self.assertEqual(len(parsed), 1)
        row = parsed[0]
        self.assertEqual(row["kind"], "commitment")
        self.assertEqual(row["discharge"]["kind"], "think")
        self.assertEqual(row["discharge"]["topic"], ["problem", "threshold"])
        self.assertTrue(row["deadline"])
        self.assertIn("not reflect", row["obligation"])

    def test_negative_commitment_is_released_by_its_own_utterance(self):
        self._fire(T0, self.NEGATIVE)
        stats = C.scan()
        rows = self._rows()
        self.assertEqual(stats, {"commitments": 1, "intentions": 0, "releases": 1})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["released_by"], "self")
        self.assertEqual(rows[0]["released_at"], T0)

    def test_negative_utterance_releases_prior_same_topic_and_its_own_row(self):
        self._fire(T0, "I will reflect on the threshold problem by tomorrow.")
        self._fire(T0 + 10, self.NEGATIVE)
        stats = C.scan()
        rows = self._rows()
        self.assertEqual(stats, {"commitments": 2, "intentions": 0, "releases": 2})
        self.assertEqual(len(rows), 2)
        self.assertEqual([r["released_by"] for r in rows], ["self", "self"])

    def test_negative_utterance_does_not_release_different_topic(self):
        self._fire(T0, "I will reflect on the margin question by tomorrow.")
        self._fire(T0 + 10, self.NEGATIVE)
        stats = C.scan()
        rows = self._rows()
        self.assertEqual(stats, {"commitments": 2, "intentions": 0, "releases": 1})
        self.assertIsNone(rows[0]["released_by"])
        self.assertEqual(rows[1]["released_by"], "self")

    def test_negative_phrase_without_deadline_still_releases_prior_topic(self):
        self._fire(T0, "I will reflect on the threshold problem by tomorrow.")
        self._fire(T0 + 10, "I will not reflect on the threshold problem.")
        stats = C.scan()
        rows = self._rows()
        self.assertEqual(stats, {"commitments": 1, "intentions": 1, "releases": 1})
        self.assertEqual(rows[0]["released_by"], "self")
        self.assertEqual(rows[1]["kind"], "intention")
        self.assertIsNone(rows[1]["resolve_at"])

    def test_second_scan_is_cursor_idempotent_after_collision(self):
        self._fire(T0, self.NEGATIVE)
        first = C.scan()
        second = C.scan()
        self.assertEqual(first, {"commitments": 1, "intentions": 0, "releases": 1})
        self.assertEqual(second, {"commitments": 0, "intentions": 0, "releases": 0})
