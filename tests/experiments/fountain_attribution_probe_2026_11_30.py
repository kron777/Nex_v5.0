"""Phase 0 observer. Run from the root of the #511 checkout; no production changes."""
import ast
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
from types import SimpleNamespace as NS
from unittest import mock

MAIN = "b0b1171dce7757daa20ce1f417de2530b789b6cc"
HEAD = "c705ff79b61892326f886b489eee0797de9b2bf2"
SOURCE = "theory_x/stage6_fountain/generator.py"
FOCAL = "orchard irrigation forecast"


def isolated():
    source = subprocess.check_output(["git", "show", f"{MAIN}:{SOURCE}"], text=True)
    generator = next(n for n in ast.parse(source).body
                     if isinstance(n, ast.ClassDef) and n.name == "FountainGenerator")
    method = next(n for n in generator.body if getattr(n, "name", "") == "_record_rare_dwell_telemetry")
    errors = []
    now = 10_000
    env = dict(time=NS(time=lambda: now), json=json, _topic_gate_shadow_on=lambda: True,
               _stale_cluster_tokens=lambda: None, _dedup_tokens=lambda s: s.split(),
               error_channel=NS(record=lambda *args, **kwargs: errors.append(args)))
    exec(compile(ast.Module(body=[method], type_ignores=[]), SOURCE, "exec"), env)
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.executescript("""
        CREATE TABLE world_bridge_log(ts REAL, injected INTEGER, fountain_event_id INTEGER, selected_events_json TEXT);
        CREATE TABLE topic_gate_shadow_log(ts REAL, would_fire INTEGER, focal_item TEXT, focal_streak INTEGER,
          focal_repeat_rate_15 REAL, rotation_stale_tokens TEXT, rotation_would_trigger INTEGER,
          rare_dwell_streak_flag INTEGER, rare_dwell_rate_flag INTEGER,
          corroboration_channel_count INTEGER, rare_dwell_token_set TEXT);
        """)
        state = NS(_last_focal_item=FOCAL, _dynamic_reader=None,
                   _beliefs_reader=NS(read=lambda q, p: list(db.execute(q, p))),
                   _dynamic_writer=NS(write=lambda q, p: db.execute(q, p)),
                   _RARE_DWELL_STREAK_K=6, _RARE_DWELL_RATE_BACKSTOP=.7)

        def row(stream, ts=now-5, injected=1, fire=None, content=FOCAL):
            return (ts, injected, fire, json.dumps([dict(stream=stream, formatted_text=content)]))

        primary = row("news.primary")
        other = row("news.nearby", injected=0, fire=41)
        cases = [
            ("primary only", [primary], 1),
            ("matching non-injected, different fire", [primary, other], 2),
            ("stale match", [primary, row("news.nearby", now-601, 0, 41)], 1),
            ("nearby unrelated", [primary, row("news.nearby", injected=0, fire=41, content="library schedule")], 1),
            ("same stream", [primary, row("news.primary", injected=0, fire=41)], 1),
            ("non-injected match only", [other], 1),
        ]
        for label, rows, expected in cases:
            db.execute("DELETE FROM world_bridge_log")
            db.executemany("INSERT INTO world_bridge_log VALUES (?,?,?,?)", rows)
            env[method.name](state)
            assert not errors, errors
            actual = db.execute("SELECT corroboration_channel_count FROM topic_gate_shadow_log ORDER BY rowid DESC LIMIT 1").fetchone()[0]
            assert actual == expected, (label, actual, expected)
            print(f"{label}: {actual}")


def full():
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == HEAD
    sys.path.insert(0, str(Path.cwd()))
    from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state
    from substrate import db_paths
    from theory_x.stage6_fountain import generator as g
    from theory_x.world_bridge.selector import WorldBridgeSelector
    from voice.llm import VoiceClient

    for add_nearby in (False, True):
        writers, readers, tmp = _make_env()
        try:
            now = time.time()
            src = writers["sense"].write(
                "INSERT INTO sense_events(stream,payload,provenance,timestamp) VALUES(?,?,?,?)",
                ("news.primary", json.dumps(dict(title=FOCAL+" PRIMARY_CONTROL",
                 summary="Seasonal drought estimates for a farm.")), "test://primary", now-5))
            assert src > 0 and readers["sense"].read_one(
                "SELECT stream FROM sense_events WHERE id=?", (src,))["stream"] == "news.primary"
            for i in range(21):
                writers["beliefs"].write(
                    "INSERT INTO beliefs(content,tier,confidence,created_at,source,locked) VALUES(?,?,?,?,?,0)",
                    (f"test belief {i}", 5, .5, int(now), "auto_growth"))
            if add_nearby:
                writers["beliefs"].write(
                    "INSERT INTO world_bridge_log(ts,fountain_event_id,selected_events_json,selection_count,injected) VALUES(?,?,?,?,?)",
                    (now-10, 999, json.dumps([dict(stream="news.nearby", formatted_text=FOCAL+" NEARBY_CONTROL")]), 1, 0))
            paths = db_paths()
            selector = WorldBridgeSelector(
                sense_db_path=str(paths["sense"]), beliefs_db_path=str(paths["beliefs"]),
                sense_reader=readers["sense"], beliefs_writer=writers["beliefs"])
            requests = []
            def transport(url, payload):
                requests.append(payload)
                return {"choices": [{"message": {"content": "a fresh generated observation"}}]}
            gen = g.FountainGenerator(
                sense_writer=writers["sense"], dynamic_writer=writers["dynamic"],
                voice_client=VoiceClient(request_fn=transport), dynamic_reader=readers["dynamic"],
                beliefs_writer=writers["beliefs"], beliefs_reader=readers["beliefs"],
                sense_reader=readers["sense"], world_bridge_selector=selector)
            with mock.patch.dict(os.environ, {"NEX5_RECONCILE": "1", "NEX5_TOPIC_GATE_SHADOW": "1",
                      "NEX5_TRACE_OVERLAY": "1", "NEX5_TRACE_OVERLAY_PATH": str(Path(tmp)/"trace.jsonl")}), \
                 mock.patch.object(g, "_WIDE_MODES_ON", True), \
                 mock.patch.object(g, "_select_wide_mode", return_value=(g._MODE_EXPLAIN, {"item": FOCAL})):
                result = gen.generate(_mock_dynamic_state(consolidation=True), readers["beliefs"])
            assert len(requests) == 1, requests
            messages = requests[0]["messages"]
            assert any(m["role"] == "user" and "PRIMARY_CONTROL" in m["content"] for m in messages)
            assert all("NEARBY_CONTROL" not in m["content"] for m in messages)
            fire = readers["dynamic"].read_one("SELECT id, thought, focal_item FROM fountain_events ORDER BY id DESC LIMIT 1")
            assert fire["id"] != 999 and fire["focal_item"] == FOCAL
            assert fire["thought"] == result == "a fresh generated observation"
            wb = readers["beliefs"].read_one("SELECT injected,fountain_event_id,selected_events_json FROM world_bridge_log ORDER BY id DESC LIMIT 1")
            selected = json.loads(wb["selected_events_json"])
            assert len(selected) == 1 and selected[0]["stream"] == "news.primary"
            assert not ({"id","sense_event_id"} & selected[0].keys()) and wb["injected"] == 1 and wb["fountain_event_id"] is None
            telemetry = readers["dynamic"].read_one(
                "SELECT corroboration_channel_count FROM topic_gate_shadow_log WHERE focal_item=? ORDER BY id DESC LIMIT 1", (FOCAL,))
            count = telemetry["corroboration_channel_count"]
            assert count == (2 if add_nearby else 1), count
            print(f"nearby log={add_nearby}: count={count}; primary sense ID={src}; saved fire ID={fire['id']}; "
                  "primary in prompt; nearby absent; saved output unchanged")
        finally:
            _cleanup(writers, tmp)


if __name__ == "__main__":
    {"isolated": isolated, "full": full}[sys.argv[1]]()
