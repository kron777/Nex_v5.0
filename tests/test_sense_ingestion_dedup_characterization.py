"""Characterize repeated Stage-1 feed ingestion without content deduplication.

The test uses a deterministic Atom response and an isolated in-memory database.
It does not access external feeds or production NEX data.
"""
import sqlite3
from unittest.mock import patch

from theory_x.stage1_sense.feeds.arxiv_ai import ArxivAI
from theory_x.stage2_dynamic.bonsai import BonsaiTree
from theory_x.stage2_dynamic.membrane import Membrane
from theory_x.stage2_dynamic.pipeline import run_pipeline
from theory_x.stage3_world_model.pipeline_hooks import PipelineHooks
from theory_x.stage3_world_model.promotion import BeliefPromoter


_ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <id>https://export.arxiv.org/api/query</id>
  <title>arXiv Query Results</title>
  <entry>
    <id>https://arxiv.org/abs/2611.12345v1</id>
    <title>Neural Model Research</title>
    <link href="https://arxiv.org/abs/2611.12345v1" rel="alternate"/>
    <summary>We study adaptive neural models for research workflows.</summary>
    <published>2026-11-28T12:00:00Z</published>
    <author><name>Example Researcher</name></author>
    <category term="cs.AI"/>
  </entry>
</feed>
"""


class MemoryWriter:
    def __init__(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            """
            CREATE TABLE sense_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stream TEXT NOT NULL,
                payload TEXT NOT NULL,
                provenance TEXT,
                timestamp INTEGER NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE beliefs (
                id INTEGER PRIMARY KEY,
                content TEXT NOT NULL,
                tier INTEGER NOT NULL,
                corroboration_count INTEGER NOT NULL DEFAULT 0,
                locked INTEGER NOT NULL DEFAULT 0,
                paused INTEGER NOT NULL DEFAULT 0,
                erosion_stage TEXT NOT NULL DEFAULT 'active',
                created_at INTEGER NOT NULL DEFAULT 1,
                confidence REAL NOT NULL DEFAULT 0.15,
                last_promoted_at INTEGER,
                last_referenced_at INTEGER,
                promotion_log TEXT NOT NULL DEFAULT '[]'
            )
            """
        )
        self.conn.commit()

    def write(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur.lastrowid

    def transaction(self, operation):
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            result = operation(self.conn)
            self.conn.execute("COMMIT")
            return result
        except BaseException:
            self.conn.execute("ROLLBACK")
            raise


def test_repeated_identical_arxiv_poll_creates_distinct_sense_rows():
    writer = MemoryWriter()
    adapter = ArxivAI(
        writer,
        request_fn=lambda url, params: _ATOM,
    )

    # Model two hourly polls that return the same article at different ingest times.
    with patch(
        "theory_x.stage1_sense.feeds._helpers.time.time",
        side_effect=[1_800_000_000, 1_800_003_600],
    ):
        first_poll = adapter.poll()
        second_poll = adapter.poll()

    assert len(first_poll) == len(second_poll) == 1
    assert first_poll[0].stream == second_poll[0].stream
    assert first_poll[0].payload == second_poll[0].payload
    assert first_poll[0].provenance == second_poll[0].provenance
    assert first_poll[0].timestamp != second_poll[0].timestamp
    assert adapter.poll_interval_seconds == 3600

    first_inserted = adapter.submit(first_poll)
    second_inserted = adapter.submit(second_poll)
    assert first_inserted == second_inserted == 1

    rows = writer.conn.execute(
        "SELECT id, stream, payload, provenance, timestamp "
        "FROM sense_events ORDER BY id"
    ).fetchall()

    assert len(rows) == 2
    assert rows[0][0] != rows[1][0]
    assert rows[0][1:4] == rows[1][1:4]
    assert rows[0][1] == "ai_research.arxiv"
    assert rows[0][2].find("2611.12345v1") >= 0
    assert rows[0][3] == "https://export.arxiv.org/api/query"
    assert rows[0][4] == 1_800_000_000
    assert rows[1][4] == 1_800_003_600

    # Feed-row IDs differ, but the source/branch callback has no origin ID.
    class PipelineWriter:
        def write(self, sql, params=()):
            return 1

    writer.conn.execute(
        "INSERT INTO beliefs (id, content, tier, corroboration_count) "
        "VALUES (?, ?, 7, 0)",
        (71, "arxiv export api query research"),
    )
    writer.conn.commit()

    class MemoryBeliefsReader:
        def read(self, sql, params=()):
            return writer.conn.execute(sql, params).fetchall()

    class RecordingRealPromoter(BeliefPromoter):
        def __init__(self, beliefs_writer, beliefs_reader):
            super().__init__(beliefs_writer, beliefs_reader)
            self.calls = []

        def corroborate(self, belief_id):
            self.calls.append(belief_id)
            return super().corroborate(belief_id)

    tree = BonsaiTree()
    tree.init_tree()
    membrane = Membrane()
    membrane._aperture = 1.0
    callbacks = []
    promoter = RecordingRealPromoter(writer, MemoryBeliefsReader())
    hook = PipelineHooks(promoter, MemoryBeliefsReader())

    for row in rows:
        event_row = {
            "id": row[0],
            "stream": row[1],
            "payload": row[2],
            "provenance": row[3],
            "timestamp": row[4],
        }
        hits = run_pipeline(
            event_row,
            tree,
            membrane,
            PipelineWriter(),
            hook=lambda event: (callbacks.append(dict(event)), hook.on_pipeline_event(event)),
        )
        assert hits >= 1

    high = [event for event in callbacks if event["magnitude"] >= 0.6]
    assert len(high) == 2
    assert all(event["branch_id"] == "ai_research" for event in high)
    assert all(event["sensation_source"] == adapter.provenance for event in high)
    assert promoter.calls == [71, 71], (
        "the same feed item returned on a later poll can corroborate the same belief again"
    )
    belief = writer.conn.execute(
        "SELECT tier, corroboration_count FROM beliefs WHERE id = 71"
    ).fetchone()
    assert tuple(belief) == (7, 2), (
        "the two poll-created rows should produce two real promoter counter updates"
    )
    assert all("event_id" not in event for event in high)



def test_distinct_arxiv_articles_share_provenance_match_not_payload_match():
    """Different items from one endpoint must not look like article-specific evidence to the hook."""
    atom = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <id>https://export.arxiv.org/api/query</id>
  <title>arXiv Query Results</title>
  <entry>
    <id>https://arxiv.org/abs/2611.11111v1</id>
    <title>Quantum Lattice Entanglement in Photonic Systems</title>
    <link href="https://arxiv.org/abs/2611.11111v1" rel="alternate"/>
    <summary>We measure quasar lattice photonic entanglement under controlled conditions.</summary>
    <published>2026-11-28T12:00:00Z</published>
    <author><name>Researcher One</name></author>
  </entry>
  <entry>
    <id>https://arxiv.org/abs/2611.22222v1</id>
    <title>Neural Robotics Planning with Sparse Feedback</title>
    <link href="https://arxiv.org/abs/2611.22222v1" rel="alternate"/>
    <summary>We evaluate tactile locomotion policies using sparse feedback.</summary>
    <published>2026-11-28T13:00:00Z</published>
    <author><name>Researcher Two</name></author>
  </entry>
</feed>
"""
    writer = MemoryWriter()
    adapter = ArxivAI(writer, request_fn=lambda url, params: atom)
    events = adapter.poll()
    assert len(events) == 2
    assert events[0].provenance == events[1].provenance
    assert events[0].payload != events[1].payload
    assert events[0].payload != events[1].payload

    assert adapter.submit(events) == 2
    rows = writer.conn.execute(
        "SELECT id, stream, payload, provenance, timestamp FROM sense_events ORDER BY id"
    ).fetchall()
    assert len(rows) == 2
    assert rows[0][0] != rows[1][0]
    assert rows[0][2] != rows[1][2]
    assert rows[0][3] == rows[1][3] == "https://export.arxiv.org/api/query"

    # One belief matches only the fixed endpoint/branch token set. The other
    # matches only item-specific payload words and is a negative control.
    writer.conn.executemany(
        "INSERT INTO beliefs (id, content, tier, corroboration_count) VALUES (?, ?, 7, 0)",
        [
            (81, "arxiv export api query research",),
            (82, "quasar lattice photonic entanglement tactile locomotion",),
        ],
    )
    writer.conn.commit()

    class PipelineWriter:
        def write(self, sql, params=()):
            return 1

    class MemoryBeliefsReader:
        def read(self, sql, params=()):
            return writer.conn.execute(sql, params).fetchall()

    class RecordingRealPromoter(BeliefPromoter):
        def __init__(self, beliefs_writer, beliefs_reader):
            super().__init__(beliefs_writer, beliefs_reader)
            self.calls = []

        def corroborate(self, belief_id):
            self.calls.append(belief_id)
            return super().corroborate(belief_id)

    tree = BonsaiTree()
    tree.init_tree()
    membrane = Membrane()
    membrane._aperture = 1.0
    promoter = RecordingRealPromoter(writer, MemoryBeliefsReader())
    hook = PipelineHooks(promoter, MemoryBeliefsReader())
    callbacks = []

    for row in rows:
        event_row = {
            "id": row[0],
            "stream": row[1],
            "payload": row[2],
            "provenance": row[3],
            "timestamp": row[4],
        }
        hits = run_pipeline(
            event_row,
            tree,
            membrane,
            PipelineWriter(),
            hook=lambda event: (callbacks.append(dict(event)), hook.on_pipeline_event(event)),
        )
        assert hits >= 1

    high = [event for event in callbacks if event["magnitude"] >= 0.6]
    assert len(high) == 2
    assert all(event["branch_id"] == "ai_research" for event in high)
    assert promoter.calls == [81, 81]
    counts = dict(writer.conn.execute(
        "SELECT id, corroboration_count FROM beliefs WHERE id IN (81, 82)"
    ).fetchall())
    assert counts == {81: 2, 82: 0}
