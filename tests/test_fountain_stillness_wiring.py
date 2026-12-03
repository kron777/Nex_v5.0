"""Regression controls for the shared Fountain restraint slot contract."""
import sqlite3

import pytest

from theory_x.stage6_fountain.stillness import (
    has_tracked_world_input,
    own_signature,
    recent_own_overlap,
    should_compare,
)


class SQLiteReader:
    def __init__(self, connection):
        self.connection = connection

    def read(self, sql, params=()):
        return self.connection.execute(sql, params).fetchall()


@pytest.fixture
def history():
    with sqlite3.connect(":memory:") as conn:
        conn.row_factory = sqlite3.Row
        conn.executescript("""
            CREATE TABLE fountain_events (id INTEGER PRIMARY KEY, thought TEXT);
            CREATE TABLE fountain_retrieval_log (fire_id INTEGER, belief_id INTEGER, slot TEXT);
        """)
        yield conn
    conn.close()


def add_fire(conn, fire_id, thought, entries):
    conn.execute("INSERT INTO fountain_events VALUES (?, ?)", (fire_id, thought))
    conn.executemany(
        "INSERT INTO fountain_retrieval_log VALUES (?, ?, ?)",
        [(fire_id, belief_id, slot) for belief_id, slot in entries],
    )


def test_signature_matches_rendered_content_and_legacy_own():
    assert own_signature([
        (77, "own_sense", 1, None), (78, "own_render", 1, None),
        (78, "own", 2, None), (1, "seed", 1, None),
        (2, "spectrum", 1, None), (3, "disturbance_a", 1, None),
        (0, "own_sense", 1, None),
    ]) == frozenset({77, 78})


@pytest.mark.parametrize("slots", [("own_sense", "own_render"), ("own", "own")])
def test_repeated_content_crosses_existing_threshold(history, slots):
    add_fire(history, 1, "real thought", [(77, slots[0]), (78, slots[1]), (100, "seed")])
    ids = own_signature([(77, "own_sense"), (78, "own_render")])
    assert recent_own_overlap(SQLiteReader(history), ids) == 1.0


def test_changed_content_below_threshold(history):
    add_fire(history, 1, "real thought", [(77, "own_sense"), (78, "own_render")])
    ids = own_signature([(77, "own_sense"), (78, "own_render"), (79, "own_sense")])
    overlap = recent_own_overlap(SQLiteReader(history), ids)
    assert overlap == pytest.approx(2 / 3)
    assert overlap < 0.7


def test_empty_holds_and_old_fires_do_not_expand_history(history):
    add_fire(history, 1, "old matching thought", [(77, "own_render")])
    for i in range(2, 5):
        add_fire(history, i, "new nonmatching thought", [(i, "own_sense")])
    add_fire(history, 5, "", [(77, "own_render")])
    assert recent_own_overlap(SQLiteReader(history), frozenset({77})) == 0.0


def test_uses_maximum_of_three_not_only_last(history):
    add_fire(history, 1, "match", [(77, "own_render")])
    add_fire(history, 2, "other", [(78, "own_render")])
    add_fire(history, 3, "latest", [(79, "own_render")])
    assert recent_own_overlap(SQLiteReader(history), frozenset({77})) == 1.0


def test_empty_or_unavailable_history_allows_generation(history):
    assert recent_own_overlap(SQLiteReader(history), frozenset({77})) == 0.0
    assert recent_own_overlap(None, frozenset({77})) == 0.0
    assert recent_own_overlap(SQLiteReader(history), frozenset()) == 0.0
    history.execute("DROP TABLE fountain_retrieval_log")
    assert recent_own_overlap(SQLiteReader(history), frozenset({77})) == 0.0


@pytest.mark.parametrize("events,expected", [
    (None, False),
    ([], False),
    ([{"stream": "internal.temporal", "formatted_text": "new time"}], False),
    ([{"stream": "external.news", "formatted_text": ""}], False),
    ([{"stream": "external.news", "formatted_text": "new article"}], True),
    ([{"stream": "internal.temporal", "formatted_text": "time"},
      {"stream": "external.news", "formatted_text": "new article"}], True),
])
def test_new_tracked_world_input_not_dedup_exempt(events, expected):
    excluded = {"internal.temporal", "internal.meta_awareness", "emerging_tech.hn"}
    assert has_tracked_world_input(events, excluded) is expected


@pytest.mark.parametrize("ids,readiness,tracked,expected", [
    ({77}, 0.75, False, True),
    ({77}, 0.85, False, False),
    ({77}, 0.95, False, False),
    (set(), 0.75, False, False),
    ({77}, 0.75, True, False),
])
def test_comparison_eligibility(ids, readiness, tracked, expected):
    assert should_compare(ids, readiness, 0.85, tracked) is expected
