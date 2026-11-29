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
        self.conn.commit()

    def write(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur.lastrowid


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

    class FixedBeliefsReader:
        def read(self, sql, params=()):
            return [{"id": 71, "content": "arxiv research api query export"}]

    class RecordingPromoter:
        def __init__(self):
            self.calls = []

        def corroborate(self, belief_id):
            self.calls.append(belief_id)

    tree = BonsaiTree()
    tree.init_tree()
    membrane = Membrane()
    membrane._aperture = 1.0
    callbacks = []
    promoter = RecordingPromoter()
    hook = PipelineHooks(promoter, FixedBeliefsReader())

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
    assert all("event_id" not in event for event in high)
