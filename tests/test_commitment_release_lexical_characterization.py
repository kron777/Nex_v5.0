"""Characterize lexical commitment release on the real scanner and reconciler.

theory_x/stage_world/commitments.py releases an open commitment when an
utterance matches a release phrase and shares >= min(2, |topic|) of the
commitment's frozen topic tokens (_release_matching):
- NEX utterances: _RELEASE, which includes bare "I won't" / "I will not";
- admin-session user utterances: _CP_RELEASE ("don't worry about", ...),
  for commitments owed to the operator.
scan() records an utterance's commitments first and then runs release
matching on the same text inside the same transaction.

Pinned here, each with a negative control (including one that shares a
single topic token, which pins the two-token threshold):
1. One utterance can create and immediately release its own commitment;
   the reconciler then resolves it as `released`.
2. A rhetorical negation in a later thought releases the commitment.
3. An admin operator's aside that repeats the topic releases an
   operator-owed commitment; a non-admin user cannot.

This records current behaviour only. Whether these utterances should release
is a founder-owned semantic decision (UNKNOWN). No runtime code is changed.
"""
from __future__ import annotations

from tests.test_commitments import _Store, C, X, T0, HOUR


class TestLexicalRelease(_Store):

    def _only(self):
        rows = self._rows()
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_same_utterance_creates_and_releases_its_own_commitment(self):
        self._fire(T0, "I will reflect on the threshold problem by tomorrow, "
                       "and I won't rush it.")
        self.assertEqual(C.scan(), {"commitments": 1, "intentions": 0, "releases": 1})
        commitment = self._only()
        self.assertEqual(commitment["released_by"], "self")
        X.reconcile(now=float(commitment["resolve_at"]) + 1)
        self.assertEqual(self._only()["state"], "released")

    def test_control_same_utterance_without_release_phrase_stays_open(self):
        self._fire(T0, "I will reflect on the threshold problem by tomorrow, carefully.")
        self.assertEqual(C.scan(), {"commitments": 1, "intentions": 0, "releases": 0})
        self.assertIsNone(self._only()["released_by"])

    def test_rhetorical_negation_in_a_later_thought_releases(self):
        self._fire(T0, "I will reflect on the threshold problem by tomorrow.")
        C.scan()
        self._fire(T0 + HOUR, "I won't stop thinking about the threshold problem.")
        self.assertEqual(C.scan()["releases"], 1)
        self.assertEqual(self._only()["released_by"], "self")

    def test_control_negation_without_topic_overlap_does_not_release(self):
        self._fire(T0, "I will reflect on the threshold problem by tomorrow.")
        C.scan()
        self._fire(T0 + HOUR, "I won't stop thinking about patience.")
        self.assertEqual(C.scan()["releases"], 0)
        self.assertIsNone(self._only()["released_by"])

    def test_control_negation_sharing_one_topic_token_does_not_release(self):
        # Pins the two-token threshold: "problem" alone is not enough.
        self._fire(T0, "I will reflect on the threshold problem by tomorrow.")
        C.scan()
        self._fire(T0 + HOUR, "I won't stop thinking about the problem.")
        self.assertEqual(C.scan()["releases"], 0)
        self.assertIsNone(self._only()["released_by"])

    def _operator_commitment(self):
        self._chat(T0, "user", "hello", admin=1)
        self._chat(T0 + 1, "nex",
                   "I will tell you about the threshold problem by tomorrow.", admin=1)
        self.assertEqual(C.scan()["commitments"], 1)
        self.assertEqual(self._only()["counterparty"], "operator")

    def test_operator_aside_that_repeats_the_topic_releases(self):
        self._operator_commitment()
        self._chat(T0 + HOUR, "user",
                   "Don't worry about lunch; the threshold problem still matters to me.",
                   admin=1)
        self.assertEqual(C.scan()["releases"], 1)
        self.assertEqual(self._only()["released_by"], "counterparty")

    def test_control_non_admin_user_cannot_release(self):
        self._operator_commitment()
        self._chat(T0 + HOUR, "user", "Don't worry about the threshold problem.",
                   admin=0, session="guest")
        self.assertEqual(C.scan()["releases"], 0)
        self.assertIsNone(self._only()["released_by"])
