"""Tests for fountain retrieval: own thoughts dominate context over seeds."""
import tempfile
import os
import time
import unittest


def _make_env():
    tmp = tempfile.mkdtemp()
    os.environ["NEX5_DATA_DIR"] = tmp
    from substrate.init_db import init_all
    init_all()
    from substrate import Reader, Writer, db_paths
    paths = db_paths()
    writers = {n: Writer(p, name=n) for n, p in paths.items()}
    readers = {n: Reader(p) for n, p in paths.items()}
    return writers, readers, tmp


def _cleanup(writers, tmp):
    for w in writers.values():
        try:
            w.close()
        except Exception:
            pass
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    os.environ.pop("NEX5_DATA_DIR", None)


def _make_generator(writers, readers):
    from theory_x.stage6_fountain.generator import FountainGenerator
    from voice.llm import VoiceClient
    return FountainGenerator(
        sense_writer=writers["sense"],
        dynamic_writer=writers["dynamic"],
        voice_client=VoiceClient.__new__(VoiceClient),
        dynamic_reader=readers["dynamic"],
        beliefs_writer=writers.get("beliefs"),
        beliefs_reader=readers.get("beliefs"),
        sense_reader=readers.get("sense"),
    )


class TestFountainRetrieval(unittest.TestCase):

    def setUp(self):
        self.writers, self.readers, self.tmp = _make_env()
        self.gen = _make_generator(self.writers, self.readers)

    def tearDown(self):
        _cleanup(self.writers, self.tmp)

    def _insert_belief(self, content, source, tier=6, confidence=0.70, offset_secs=0):
        ts = time.time() - offset_secs
        self.writers["beliefs"].write(
            "INSERT INTO beliefs (content, tier, confidence, created_at, source, branch_id, locked) "
            "VALUES (?, ?, ?, ?, ?, 'systems', 0)",
            (content, tier, confidence, ts, source),
        )

    def test_own_content_dominates_retrieval(self):
        # Insert 20 fountain_insight beliefs and 40 seeds
        for i in range(20):
            self._insert_belief(f"My own thought number {i}", "fountain_insight")
        for i in range(40):
            self._insert_belief(f"Seed content item {i}", "koan", tier=1, confidence=0.95)

        time.sleep(0.1)
        from theory_x.stage6_fountain.generator import _OWN_CONTENT_SOURCES, _SEED_SOURCES
        rows = self.gen._retrieve_context_beliefs(own_n=7, seed_n=2)
        own = [r for r in rows if r["source"] in _OWN_CONTENT_SOURCES]
        seeds = [r for r in rows if r["source"] in _SEED_SOURCES]

        self.assertEqual(len(own), 7)
        self.assertEqual(len(seeds), 2)

    def test_cold_start_with_no_own_content(self):
        # DB only has seed material (from init_all keystone seeds)
        rows = self.gen._retrieve_context_beliefs(own_n=7, seed_n=2)
        own = [r for r in rows if r["source"] in ("fountain_insight", "synergized")]
        # No own content — should return 0 own rows without error
        self.assertEqual(len(own), 0)
        # Seeds still retrieved
        self.assertGreater(len(rows), 0)

    def test_own_content_ordered_by_recency(self):
        # Insert beliefs with different ages
        for i in range(5):
            self._insert_belief(f"Thought {i}", "fountain_insight", offset_secs=i * 60)

        time.sleep(0.1)
        rows = self.gen._retrieve_context_beliefs(own_n=5, seed_n=0)
        own = [r for r in rows if r["source"] == "fountain_insight"]

        # Should be newest first
        for i in range(len(own) - 1):
            self.assertGreaterEqual(own[i]["created_at"], own[i + 1]["created_at"])

    def test_resumption_restores_context_without_fabricating_recent_evidence(self):
        import json
        from pathlib import Path
        from unittest.mock import patch
        from substrate import db_paths
        from theory_x.memory.resumption import ResumptionSeeder
        from theory_x.signals.detectors import CoOccurrenceDetector

        writer = self.writers["beliefs"]
        reader = self.readers["beliefs"]
        now = int(time.time())
        old = now - 7200

        def insert(text, branch, ts):
            return writer.write(
                "INSERT INTO beliefs (content, tier, confidence, created_at, source, branch_id, locked) "
                "VALUES (?, 6, 0.7, ?, 'fountain_insight', ?, 0)",
                (text, ts, branch),
            )

        first = insert("Orion calibration remembered", "robotics", old)
        second = insert("Orion observation remembered", "physics", old)
        decoy = insert("unrelated recent context", "systems", now - 60)
        detector = CoOccurrenceDetector(reader)
        def orion_signals():
            return [s for s in detector.detect() if "Orion" in s.entities]

        self.assertEqual(orion_signals(), [])
        before = reader.read(
            "SELECT id, created_at FROM beliefs WHERE id IN (?, ?, ?) ORDER BY created_at DESC",
            (first, second, decoy),
        )
        self.assertEqual(before[0]["id"], decoy)

        snapshot = Path(self.tmp) / "state_snapshot.json"
        snapshot.write_text(json.dumps({
            "snapshot_ts": now, "recent_belief_ids": [first, second],
        }))
        paths = db_paths()
        result = ResumptionSeeder(
            str(paths["beliefs"]), str(paths["probes"]), str(snapshot),
            beliefs_writer=writer, probes_writer=self.writers["probes"],
        ).run()
        self.assertEqual(result["promoted_count"], 2)
        self.assertTrue(result["executed"])
        with patch.dict(os.environ, {
            "NEX5_ASSOC_RECALL": "0", "NEX5_EDGE_WEIGHTED_FOUNTAIN": "0",
            "NEX5_GOVERNOR_OFF": "1",
        }):
            rows = self.gen._retrieve_context_beliefs(own_n=2, seed_n=0)
        chosen = [r for r in rows if r["id"] in (first, second, decoy)]
        self.assertEqual({r["id"] for r in chosen}, {first, second})
        self.assertTrue(all(r["created_at"] == old for r in chosen))
        for bid in (first, second):
            stored = reader.read_one(
                "SELECT created_at, last_resumed_at, last_referenced_at FROM beliefs WHERE id=?",
                (bid,),
            )
            self.assertEqual(stored["created_at"], old)
            self.assertGreaterEqual(stored["last_resumed_at"], now)
            self.assertIsNone(stored["last_referenced_at"])
        self.assertEqual(orion_signals(), [])

        # A genuine newly acquired pair can still trigger the existing detector.
        insert("Orion detected again", "robotics", now)
        insert("Orion measured again", "physics", now)
        self.assertEqual(len(orion_signals()), 1)

    def test_tier_ignored_retrieves_t7(self):
        # T7 beliefs should still be retrieved
        self._insert_belief("A T7 thought I had a while ago", "fountain_insight", tier=7)
        time.sleep(0.1)
        rows = self.gen._retrieve_context_beliefs(own_n=7, seed_n=0)
        own = [r for r in rows if r["source"] == "fountain_insight"]
        self.assertEqual(len(own), 1)
        self.assertEqual(own[0]["tier"], 7)

    def test_retired_hot_observation_stays_out_of_retrieval_and_use(self):
        from unittest.mock import patch
        from theory_x.stage3_world_model.erosion import ProvenanceErosion
        from theory_x.stage6_fountain.generator import _HOT_OBSERVER_LOOKBACK_SECS
        writer, reader = self.writers["beliefs"], self.readers["beliefs"]
        self.gen._erosion = ProvenanceErosion(writer, reader)
        active = writer.write(
            "INSERT INTO beliefs (content,tier,confidence,created_at,source,branch_id,locked) "
            "VALUES (?,7,0.6,?,'hot_observer','systems',0)",
            ("Active HOT observation about encoder accuracy", int(time.time())),
        )
        retired = writer.write(
            "INSERT INTO beliefs (content,tier,confidence,created_at,source,branch_id,locked) "
            "VALUES (?,8,0.6,?,'hot_observer','systems',0)",
            ("Retired HOT observation must not be recalled", int(time.time())),
        )
        aged = writer.write(
            "INSERT INTO beliefs (content,tier,confidence,created_at,source,branch_id,locked) "
            "VALUES (?,3,0.6,?,'hot_observer','systems',0)",
            ("Aged HOT observation outside the lookback", int(time.time()) - _HOT_OBSERVER_LOOKBACK_SECS - 100),
        )
        def selected():
            return [r["id"] for r in self.gen._retrieve_context_beliefs(own_n=1, seed_n=0)
                    if r["source"] == "hot_observer"]
        def uses():
            return [reader.read_one("SELECT use_count FROM beliefs WHERE id=?", (bid,))["use_count"]
                    for bid in (active, retired, aged)]
        with patch.dict(os.environ, {"NEX5_ASSOC_RECALL": "0", "NEX5_GOVERNOR_OFF": "1"}):
            self.assertEqual(selected(), [active])
            self.assertEqual(uses(), [1, 0, 0])
            writer.write("UPDATE beliefs SET tier=8 WHERE id=?", (active,))
            self.assertEqual(selected(), [])
            self.assertEqual(uses(), [1, 0, 0])
        self.assertEqual(reader.read_one("SELECT tier FROM beliefs WHERE id=?", (active,))["tier"], 8)

    def test_dormant_retirement_excluded_at_selection_and_receiving_boundary(self):
        from unittest.mock import patch
        from theory_x.diversity import reanimate
        from theory_x.diversity.dormancy import DormancyScanner
        from theory_x.stage3_world_model.erosion import ProvenanceErosion
        writer, reader = self.writers["beliefs"], self.readers["beliefs"]
        self.gen._erosion = ProvenanceErosion(writer, reader)
        now = int(time.time())

        def dormant(content, tier, score):
            bid = writer.write(
                "INSERT INTO beliefs (content,tier,confidence,created_at,source,branch_id,locked) "
                "VALUES (?,?,0.7,?,'fountain_insight','systems',0)",
                (content, tier, now - 100000),
            )
            writer.write(
                "INSERT INTO dormant_beliefs (belief_id,last_active_at,dormancy_score,flagged_at) "
                "VALUES (?,?,?,?)", (bid, now - 100000, score, now),
            )
            return bid

        retired = dormant("Retired dormant memory", 8, 1.0)
        pending = dormant("Pending dormant memory", 7, 0.9)
        eligible = dormant("Eligible dormant memory", 7, 0.8)
        self._insert_belief("New ordinary context decoy", "fountain_insight")
        self.gen._beliefs_writer = None  # isolate the reanimation receiver from residue
        self.gen._total_fires = 20

        def used(bid):
            return reader.read_one("SELECT use_count FROM beliefs WHERE id=?", (bid,))["use_count"]

        with patch.object(reanimate, "_pending_reanimation", None), patch.dict(os.environ, {
            "NEX5_ASSOC_RECALL": "0", "NEX5_GOVERNOR_OFF": "1",
            "NEX5_EDGE_WEIGHTED_FOUNTAIN": "0",
        }):
            scanner = DormancyScanner(writer, reader)
            self.assertNotIn(retired, [r["belief_id"] for r in scanner.pick_dormant()])
            self.assertEqual(reanimate.wake_one(writer, reader)["belief_id"], pending)
            # Retirement after selection must be checked again on the receiving side.
            writer.write("UPDATE beliefs SET tier=8 WHERE id=?", (pending,))
            ids = {r["id"] for r in self.gen._retrieve_context_beliefs(own_n=1, seed_n=0)}
            self.assertNotIn(pending, ids)
            self.assertNotIn(retired, ids)
            self.assertEqual((used(pending), used(retired)), (0, 0))
            self.assertEqual(reanimate.wake_one(writer, reader)["belief_id"], eligible)
            ids = {r["id"] for r in self.gen._retrieve_context_beliefs(own_n=1, seed_n=0)}
            self.assertIn(eligible, ids)
            self.assertEqual(used(eligible), 1)
            self.assertIsNone(reanimate.wake_one(writer, reader))

    def test_build_prompt_includes_own_content_section(self):
        # The distilled own-content render is gated behind NEX5_OWN_CONTENT_RENDER
        # (default OFF). With it ON, her distilled thinking reaches the prompt as
        # text. _build_prompt returns (prompt_text, retrieval_manifest).
        self._insert_belief("I notice bitcoin feels quiet today.", "fountain_insight")
        time.sleep(0.1)
        os.environ["NEX5_OWN_CONTENT_RENDER"] = "1"
        try:
            prompt, _ = self.gen._build_prompt({}, 10, {})
        finally:
            os.environ.pop("NEX5_OWN_CONTENT_RENDER", None)
        self.assertIn("Some of what you've been thinking recently:", prompt)
        self.assertIn("bitcoin", prompt)

    def test_build_prompt_no_own_content_skips_section(self):
        # Render enabled but no distilled own content → section is skipped.
        os.environ["NEX5_OWN_CONTENT_RENDER"] = "1"
        try:
            prompt, _ = self.gen._build_prompt({}, 10, {})
        finally:
            os.environ.pop("NEX5_OWN_CONTENT_RENDER", None)
        self.assertNotIn("Some of what you've been thinking recently:", prompt)

    def test_build_prompt_default_off_skips_own_content(self):
        # Default (flag unset): distilled own content does NOT render, even when
        # present — live prompt composition is unchanged by this feature.
        self._insert_belief("I notice bitcoin feels quiet today.", "fountain_insight")
        time.sleep(0.1)
        prompt, _ = self.gen._build_prompt({}, 10, {})
        self.assertNotIn("Some of what you've been thinking recently:", prompt)

    def test_build_prompt_includes_beliefs_held(self):
        prompt, _ = self.gen._build_prompt({}, 42, {})
        self.assertIn("Beliefs held: 42", prompt)


if __name__ == "__main__":
    unittest.main()
