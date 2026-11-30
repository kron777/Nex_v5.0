#!/usr/bin/env python3
"""Actual canonical RememberLoop -> ancestry/Warrant, with labelled controls.

One original remember_tick uses a fixture Voice object, original VoiceRequest
and _compose_link, original TaggingBeliefWriter and canonical storage. Two
later original record_reference calls are input-sensitivity controls, not a
selected lineage policy. Default clocks are never replaced. The exact three
Fountain retrieval-log DDL literals are schema-only prerequisites; no Fountain
constructor/fire executes. Four observations retain full rows, raw SQL,
source returns, score clocks, diagnostics and canonical lifecycle evidence.

Required fresh destinations:
  python exp_remember_lineage_actual_2026_11_30.py --code /path/exact505 \
    --workdir /path/new-evidence --output /path/new-result.json \
    --containment-helper /path/exp_chat_recent_query_failure_2026_11_30.py
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from dataclasses import asdict
import functools
import hashlib
import importlib.util
import json
import logging
import math
import os
from pathlib import Path
import platform
import socket
import stat
import subprocess
import sys
import threading
import time
import traceback

HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
HELPER_SHA = "1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7"
PINS = {'alpha.py': '6c959b36694a3c5e00a62931df7e729a3037e9a25e779df78667a59ef1132eee', 'errors.py': '86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf', 'keystone.py': '6c8698439c96685a4ffccc928b55f464416dfac53d8ddeaec9e547436e5f3ebd', 'run.py': 'babd60deb63a806605e0dcc18ca30f350c945b1bb282cfef0744d48e1ab8d555', 'substrate/__init__.py': '4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690', 'substrate/blacklist_seeds.py': '766c82355c09725d11aa1435ceaf9d9ccfa1f1a1ce7011779965cd8b20974ba0', 'substrate/db.py': '711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9', 'substrate/init_db.py': '6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d', 'substrate/koan_seeds.py': '2ca0b4fb99a66b1ffb887c6d23c31b1367052fe48a988b021bc92951c6115458', 'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b', 'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824', 'substrate/schema/beliefs.sql': 'aa19c2d6db070c2e78b86c8ddadfe6bd561382e093e5e4ef1388e96a4b541441', 'substrate/schema/conversations.sql': 'e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b', 'substrate/schema/dynamic.sql': 'bbe2b6e6f879f62043cf3220b2dd7d8e10161fff2c9634a7976371babbdb4c0a', 'substrate/schema/intel.sql': '1bf8f08896b1ef42545816e636eafbae67371a286f12310180dee95542c7435b', 'substrate/schema/probes.sql': 'b346c263bdef5838422837263dd60b6b1294a888450ad4c60b5810e7b76d4e63', 'substrate/schema/sense.sql': '0ec7741c6aa01105476abdf374c933f3f846dbfb3560154bc289d7a46772c126', 'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0', 'tests/test_diversity.py': '15b5177efb97e051b305024403bfe5388f953cda5a66344d333a6ee781ff883a', 'tests/test_remember_loop.py': '044b27009e0158126e68c1046682ac572e27611edc12267ed1e94c90df7749d6', 'tests/test_tag_protocol.py': 'f62ceb1c7deb6b181936fefea3b357fcc31bca09e6ca0a4174e6e5f866eb7118', 'tests/test_warrant.py': '758719ee4e63a542ddba6521a32e8374731a7a11fc61ea90bdb028c4608dfff7', 'theory_x/diversity/evolver.py': '5f03c205823ca1577c9c9bfa7ffd28434680e25bbfbb8d807a36eb660bf621f6', 'theory_x/diversity/lineage.py': 'a1b7150a16cd3300de10d441c9ef3521efbb4ac03f99ceac9866140c55c815ad', 'theory_x/life/remember_loop.py': '70e935c7f011d230b1640f372074e569102be7b06683e862278d3985d3b5eb01', 'theory_x/stage2_dynamic/__init__.py': 'b6209f7bd69e68079e49fa3ac01c6bbcc6cb5eae7429ec06d077edeb495d8909', 'theory_x/stage3_world_model/synergizer.py': '6c287303fe962ab1c13cc2159577086f976d3c96cddba02237f73717d3279697', 'theory_x/stage6_fountain/generator.py': '56037fac0031ab394aebfa5712c3a488851b75845969ac4d37baeaa206b0f028', 'theory_x/stage_throw_net/trigger_detector.py': '5ecbbfcfa47c7cb280e52e79b52b0522d66c6a9dd366301ba88d9de81e9a302f', 'theory_x/stage_warrant/recorder.py': 'f7777a7aef6f1cf841e3c5944920469d28462c1eb9548e373d013a527a1eaf2d', 'theory_x/stage_warrant/warrant.py': '12a7bd685bf6eae5060f45fdb88809775c1cc1d542596338efe9a5b1e344fc2b', 'theory_x/stage_world/frozen_at_made.py': 'c81b00f0a0de422dd7b01843fa08fd648f67cd2b280ea6221bc65b04998e2377', 'theory_x/tag_protocol/tag_ops.py': '65a2ecea39de0da45fd3cd27860e20de67e2fb914f4274fe2aa1c54a36d2fead', 'theory_x/tag_protocol/writer_wrapper.py': 'd922c511fa4357629525944b71bd6bada5ee7a5f1b127aa695f36c88269f3986', 'voice/llm.py': 'ac22efa7595580040e0fc432103bcb3b792f16f1c2c7ecb4b729a48e022afb92', 'voice/registers.py': '9b0bafa1d06e4684e30bf61c960aacfee9282a4231b2789079badd444a33ac09'}
OLD_TEXT = "G55 canonical fixture: yesterday's system model remembers its earlier structure."
RECENT_TEXT = "G55 canonical fixture: current cognition compares patterns across memory."
LINK_TEXT = "I notice a shared pattern between my earlier structure and current comparison."


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def serialize(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, bytes):
        return {"bytes_hex": value.hex()}
    if isinstance(value, (list, tuple)):
        return [serialize(item) for item in value]
    if hasattr(value, "keys"):
        return {str(key): serialize(value[key]) for key in value.keys()}
    raise TypeError("Unrecorded type: " + type(value).__qualname__)


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def git(code, *args):
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def path_snapshot(paths):
    result = {}
    for name in paths:
        path = Path(name)
        try:
            info = path.lstat()
        except FileNotFoundError:
            result[name] = {"kind": "absent"}
            continue
        if stat.S_ISLNK(info.st_mode):
            result[name] = {"kind": "symlink", "target": os.readlink(path)}
        elif stat.S_ISREG(info.st_mode):
            result[name] = {"kind": "file", "bytes": info.st_size, "sha256": sha(path.read_bytes())}
        else:
            result[name] = {"kind": "other", "mode": info.st_mode}
    return result


def named_external_paths(code):
    result = set()
    for relative in ("gui/server.py", "theory_x/stage1_sense/internal/interoception.py"):
        for node in ast.walk(ast.parse((code / relative).read_text())):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith("/tmp/nex5"):
                result.add(node.value)
    return sorted(result)


def logical_store(readers):
    result = {}
    for name, reader in readers.items():
        schema = serialize(reader.read("SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"))
        tables = {}
        for entry in schema:
            if entry["type"] == "table":
                escaped = entry["name"].replace('"', '""')
                rows = serialize(reader.read('SELECT * FROM "' + escaped + '"'))
                tables[entry["name"]] = sorted(rows, key=canonical)
        result[name] = {"schema": schema, "tables": tables}
    return result


def exact_retrieval_schema(code):
    path = code / "theory_x/stage6_fountain/generator.py"
    source = path.read_text()
    tree = ast.parse(source)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "FountainGenerator")
    init = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "__init__")
    selected = []
    for node in ast.walk(init):
        if not isinstance(node, ast.Call) or not node.args or not isinstance(node.args[0], ast.Constant):
            continue
        value = node.args[0].value
        if not isinstance(value, str) or not value.startswith(("CREATE TABLE IF NOT EXISTS fountain_retrieval_log", "CREATE INDEX IF NOT EXISTS idx_fountain_retrieval_log_")):
            continue
        assert ast.unparse(node.func) == "self._dynamic_writer.write"
        selected.append({"line": node.lineno, "end_line": node.end_lineno,
                         "owner": "FountainGenerator.__init__", "path": str(path.relative_to(code)),
                         "exact_source": ast.get_source_segment(source, node), "sql": value,
                         "sql_sha256": sha(value.encode())})
    selected.sort(key=lambda item: item["line"])
    assert len(selected) == 3
    return selected


def verify_scores(store, scores, now):
    """Independent fixture oracle for this event-free cohort, not scorer reuse."""
    beliefs = store["beliefs"]["tables"]["beliefs"]
    lineages = store["beliefs"]["tables"]["belief_lineage"]
    assert store["beliefs"]["tables"]["belief_edges"] == []
    assert store["beliefs"]["tables"]["synergizer_log"] == []
    assert store["beliefs"]["tables"]["arc_members"] == []
    for table in ("fountain_events", "substrate_snapshots", "fountain_retrieval_log", "harmonizer_events"):
        assert store["dynamic"]["tables"][table] == []
    branches = {row["id"]: row["branch_id"] for row in beliefs}
    expected = {}
    for row in beliefs:
        if row["paused"] != 0 or row["tier"] > 7:
            continue
        assert json.loads(row["promotion_log"] or "[]") == []
        if row["locked"] and row["tier"] <= 2:
            survival = 1.0
        elif row["tier"] in (5, 6):
            survival = 1.0 - math.exp(-(max(0.0, now - float(row["created_at"] or now)) / 86400.0) / 7.0)
        else:
            survival = 0.0
        uses = {int(item["created_at"] // 86400.0) for item in lineages if item["parent_id"] == row["id"] and item["created_at"]}
        grounds = {item["parent_id"] for item in lineages if item["child_id"] == row["id"]}
        other = {branches.get(item) for item in grounds} - {row["branch_id"], None}
        sustain = min(1.0, math.log1p(max(0, len(uses) - 1)) / math.log1p(6))
        indep = min(1.0, len(other) / 3)
        expected[str(row["id"])] = {"survival": survival, "sustain": sustain, "indep": indep, "xsynth": 0.0,
            # Preserve the source's Python built-in sum semantics; chained
            # float addition is not an exact oracle on Python 3.12+.
            "warrant": sum([0.35 * survival, 0.35 * sustain, 0.20 * indep, 0.10 * 0.0]) / sum([0.35, 0.35, 0.20, 0.10]),
            "sustain_days": len(uses), "indep_n": len(other), "xsynth_n": 0}
    assert scores == expected
    return {"all_ids": len(expected), "exact_source_formula_values_agree": True, "now": now}


def run(code, workdir, helper):
    import pytest
    phase = {"name": "imports"}
    calls, sql_trace, connections, profiles, logs, voice_calls = [], [], [], [], [], []
    writer_lifecycle, tracked_writers, network_attempts, binding_checks, connect_observers = [], [], [], [], []
    profile_counts = Counter()
    frame_calls = {}
    writers = {}
    observations = []
    original_time = time.time
    env_before = dict(os.environ)
    threads_before = {item.ident for item in threading.enumerate()}
    prior_profile, prior_thread_profile = sys.getprofile(), threading.getprofile()

    with pytest.MonkeyPatch.context() as patch:
        for key in list(os.environ):
            if key.startswith(("NEX5_", "NEX_")):
                patch.delenv(key, raising=False)
        data = workdir / "data"
        data.mkdir()
        patch.setenv("NEX5_DATA_DIR", str(data))

        def forbid_network(*args, **kwargs):
            network_attempts.append({"phase": phase["name"], "args": repr(args[1:]), "kwargs": repr(kwargs)})
            raise AssertionError("Unexpected Python socket connection")

        for owner, name in ((socket.socket, "connect"), (socket.socket, "connect_ex"), (socket, "create_connection")):
            binding_checks.append((owner, name, getattr(owner, name)))
            patch.setattr(owner, name, forbid_network)

        import errors as channel
        with helper.IsolatedErrorChannel(channel, workdir) as error_scope:
            import substrate
            import substrate.db as db_module
            import substrate.reader as reader_module
            import substrate.writer as writer_module
            import substrate.init_db as init_module
            from substrate import Reader, Writer, db_paths
            from theory_x.life import remember_loop
            from theory_x.diversity import lineage
            from theory_x.stage_warrant import warrant
            from theory_x.tag_protocol import writer_wrapper
            from voice.llm import VoiceRequest, VoiceResponse

            class LogCapture(logging.Handler):
                def emit(self, record):
                    logs.append({"phase": phase["name"], "created": record.created,
                                 "name": record.name, "level": record.levelname, "message": record.getMessage(),
                                 "exception": logging.Formatter().formatException(record.exc_info) if record.exc_info else None})

            log_handler = LogCapture()
            root_logger = logging.getLogger()
            root_logger.addHandler(log_handler)
            old_remember_level = remember_loop.log.level
            remember_loop.log.setLevel(logging.INFO)

            methods = {
                "remember_tick": remember_loop.remember_tick, "_compose_link": remember_loop._compose_link,
                "_pick_old_belief": remember_loop._pick_old_belief,
                "_pick_recent_belief": remember_loop._pick_recent_belief, "_daily_count": remember_loop._daily_count,
                "record_reference": lineage.record_reference, "ancestors_of": lineage.ancestors_of,
                "compute_all": warrant.compute_all, "TaggingBeliefWriter.write": writer_wrapper.TaggingBeliefWriter.write,
                "tag_generate": writer_wrapper.generate, "init_all": init_module.init_all,
                "errors.record": channel.record, "errors._to_disk": channel._to_disk,
                "errors._disk_sink": channel._disk_sink,
            }
            codes = {function.__code__: name for name, function in methods.items()}
            detailed = set(methods) - {"init_all", "tag_generate", "errors._to_disk", "errors._disk_sink"}

            def profile(frame, event, value):
                if event not in ("call", "return"):
                    return
                filename = frame.f_code.co_filename
                if filename.startswith(str(code) + os.sep) and event == "call":
                    profile_counts[(phase["name"], str(Path(filename).relative_to(code)), frame.f_code.co_qualname)] += 1
                name = codes.get(frame.f_code)
                if name not in detailed:
                    return
                if event == "call":
                    entry = {"phase": phase["name"], "name": name, "source": str(Path(filename).relative_to(code)),
                             "line": frame.f_code.co_firstlineno, "thread": threading.current_thread().name,
                             "caller": frame.f_back.f_code.co_qualname if frame.f_back else None}
                    if name == "TaggingBeliefWriter.write":
                        entry.update(sql=frame.f_locals["sql"], params=serialize(frame.f_locals.get("params", ())))
                    if name == "record_reference":
                        entry.update(child_id=frame.f_locals["child_id"], parent_id=frame.f_locals["parent_id"])
                    frame_calls[id(frame)] = entry
                    profiles.append(entry)
                else:
                    entry = frame_calls.pop(id(frame), None)
                    if entry is not None:
                        entry["return"] = serialize(value)
                        if name == "compute_all":
                            entry["actual_now"] = frame.f_locals["now"]
                        if name in ("_pick_old_belief", "_pick_recent_belief", "_daily_count"):
                            entry["actual_cutoff"] = frame.f_locals["cutoff"]
                        if name == "_compose_link":
                            entry["original_prompt"] = frame.f_locals["prompt"]
                            entry["days_old"] = frame.f_locals["days_old"]
                            entry["mins_recent"] = frame.f_locals["mins_recent"]

            def observe_connect(original, owner_name):
                @functools.wraps(original)
                def wrapped(*args, **kwargs):
                    target = Path(os.fspath(args[0])).resolve()
                    assert target.is_relative_to(data.resolve()), target
                    entry = {"phase": phase["name"], "owner": owner_name, "db_path": str(target),
                             "args_after_path": serialize(args[1:]),
                             "kwargs": {k: (getattr(v, "__name__", str(v)) if callable(v) else v) for k, v in kwargs.items()},
                             "connection_number": len(connections) + 1}
                    connections.append(entry)
                    try:
                        conn = original(*args, **kwargs)
                    except BaseException as error:
                        entry["exception"] = {"type": type(error).__name__, "message": str(error)}
                        raise
                    entry["returned"] = True
                    conn.set_trace_callback(lambda sql: sql_trace.append({"phase": phase["name"], "connection_number": entry["connection_number"],
                                                                          "db_path": str(target), "sql": sql}))
                    return conn
                connect_observers.append(wrapped)
                return wrapped

            # These are the aliases used by the bounded imported substrate paths.
            for module in (substrate, db_module, reader_module, writer_module, init_module):
                original = module.connect
                binding_checks.append((module, "connect", original))
                patch.setattr(module, "connect", observe_connect(original, module.__name__))

            def observe_api(cls, name):
                original = getattr(cls, name)
                binding_checks.append((cls, name, original))
                @functools.wraps(original)
                def wrapped(self, *args, **kwargs):
                    entry = {"phase": phase["name"], "api": cls.__name__ + "." + name,
                             "db_path": str(self.db_path), "args": serialize(args), "kwargs": serialize(kwargs)}
                    calls.append(entry)
                    try:
                        result = original(self, *args, **kwargs)
                    except BaseException as error:
                        entry["exception"] = {"type": type(error).__name__, "message": str(error)}
                        raise
                    entry["result"] = serialize(result)
                    return result
                patch.setattr(cls, name, wrapped)

            for name in ("read", "read_one"):
                observe_api(Reader, name)
            for name in ("write", "write_many", "write_many_with_counts"):
                observe_api(Writer, name)
            original_init, original_close = Writer.__init__, Writer.close
            binding_checks.extend(((Writer, "__init__", original_init), (Writer, "close", original_close)))

            def writer_init(self, *args, **kwargs):
                original_init(self, *args, **kwargs)
                tracked_writers.append((self, self._thread))
                writer_lifecycle.append({"phase": phase["name"], "event": "constructed", "db_path": self.db_path,
                                         "name": self.name, "thread_name": self._thread.name, "thread_alive": self._thread.is_alive()})

            def writer_close(self, *args, **kwargs):
                start = time.perf_counter()
                thread = self._thread
                try:
                    return original_close(self, *args, **kwargs)
                finally:
                    writer_lifecycle.append({"phase": phase["name"], "event": "close_completed", "db_path": self.db_path,
                        "elapsed_seconds": time.perf_counter() - start, "thread_alive": thread.is_alive() if thread else False,
                        "thread_reference_cleared": self._thread is None, "accepting": self._accepting})

            patch.setattr(Writer, "__init__", writer_init)
            patch.setattr(Writer, "close", writer_close)
            sys.setprofile(profile)
            threading.setprofile(profile)
            try:
                phase["name"] = "canonical_initialization"
                init_module.init_all()
                paths = db_paths()
                phase["name"] = "shared_canonical_handles"
                for name, path in paths.items():
                    writers[name] = Writer(path, name=name)
                readers = {name: Reader(path) for name, path in paths.items()}
                wrapped_beliefs = writer_wrapper.TaggingBeliefWriter(writers["beliefs"])
                assert wrapped_beliefs._inner is writers["beliefs"]
                phase["name"] = "observer_initialized"
                initialized = logical_store(readers)
                seed_rows = initialized["beliefs"]["tables"]["beliefs"]
                assert len(seed_rows) == 76 and all(row["locked"] == 1 for row in seed_rows)
                assert "fountain_retrieval_log" not in initialized["dynamic"]["tables"]
                schema_prerequisite = exact_retrieval_schema(code)
                phase["name"] = "fixture_schema_prerequisite"
                for item in schema_prerequisite:
                    item["actual_writer_lastrowid"] = writers["dynamic"].write(item["sql"])
                phase["name"] = "fixture_parent_rows"
                anchor = time.time()
                parent_sql = ("INSERT INTO beliefs (content,tier,confidence,created_at,source,branch_id,tags) "
                              "VALUES (?,6,0.7,?,'g55_fixture',?,'[]')")
                old_id = wrapped_beliefs.write(parent_sql, (OLD_TEXT, anchor - 8 * 86400, "systems"))
                recent_id = wrapped_beliefs.write(parent_sql, (RECENT_TEXT, anchor - 120, "cognition"))
                parents = {"old": old_id, "recent": recent_id}
                assert old_id != recent_id
                child_id = None

                def observe(name):
                    phase["name"] = name + ":observer_before"
                    before = logical_store(readers)
                    phase["name"] = name + ":original_consumers"
                    ancestry = lineage.ancestors_of(readers["beliefs"], child_id) if child_id is not None else None
                    scores = serialize(warrant.compute_all())
                    score_call = next(item for item in reversed(profiles) if item["name"] == "compute_all")
                    assert score_call["return"] == scores
                    phase["name"] = name + ":observer_after"
                    after = logical_store(readers)
                    assert before == after
                    item = {"name": name, "child_id": child_id, "ancestry": ancestry, "scores": scores,
                            "actual_compute_now": score_call["actual_now"], "store_before": before, "store_after": after,
                            "read_only_store_equality": True, "score_formula_check": verify_scores(before, scores, score_call["actual_now"]),
                            "wrapper_state": {"probe_tried": wrapped_beliefs._probe_tried, "intake_probe_is_none": wrapped_beliefs._intake_probe is None},
                            "error_ring": error_scope.events(), "error_disk": error_scope.observe_disk()}
                    observations.append(item)
                    return item

                baseline = observe("baseline")

                class FixtureVoice:
                    def speak(self, request):
                        assert type(request) is VoiceRequest
                        response = VoiceResponse(text="  " + LINK_TEXT + "  ", register=request.register,
                                                 raw={"fixture": "explicit in-process Voice response; no model call"})
                        voice_calls.append({"phase": phase["name"], "request": asdict(request), "response": asdict(response),
                                            "request_type": type(request).__module__ + "." + type(request).__qualname__,
                                            "response_type": type(response).__module__ + "." + type(response).__qualname__})
                        return response

                phase["name"] = "original_remember_tick"
                tick_return = remember_loop.remember_tick(FixtureVoice(), beliefs_reader=readers["beliefs"], beliefs_writer=wrapped_beliefs)
                phase["name"] = "confirm_original_tick_commit"
                child_rows = readers["beliefs"].read("SELECT * FROM beliefs WHERE source='remember_loop'")
                assert len(child_rows) == 1
                child = dict(child_rows[0])
                child_id = child["id"]
                assert tick_return == {"linked": True, "old_id": old_id, "recent_id": recent_id, "text": LINK_TEXT[:120]}
                assert child["content"] == LINK_TEXT and child["tags"] == "[]" and child["branch_id"] == "cognition"
                assert child["tier"] == 6 and child["confidence"] == 0.7
                assert child_id not in parents.values()
                old_pick = next(item for item in profiles if item["name"] == "_pick_old_belief")
                recent_pick = next(item for item in profiles if item["name"] == "_pick_recent_belief")
                baseline_beliefs = baseline["store_before"]["beliefs"]["tables"]["beliefs"]
                eligible_old_ids = sorted(row["id"] for row in baseline_beliefs if row["tier"] >= 6 and row["source"] is not None and row["source"] not in ("remember_loop", "spectrum") and row["created_at"] < old_pick["actual_cutoff"])
                eligible_recent_ids = sorted(row["id"] for row in baseline_beliefs if row["tier"] >= 6 and row["source"] is not None and row["source"] not in ("remember_loop", "spectrum") and row["created_at"] > recent_pick["actual_cutoff"])
                assert eligible_old_ids == [old_id] and eligible_recent_ids == [recent_id]
                eligible_pool_check = {"old_ids": eligible_old_ids, "recent_ids": eligible_recent_ids,
                    "old_actual_cutoff": old_pick["actual_cutoff"], "recent_actual_cutoff": recent_pick["actual_cutoff"],
                    "scope": "Exact original predicates projected over complete baseline rows; no paused filter; no extra selector invocation."}
                inner_tick_writes = [item for item in calls if item["phase"] == "original_remember_tick" and item["api"] == "Writer.write"]
                wrapper_tick_writes = [item for item in profiles if item["phase"] == "original_remember_tick" and item["name"] == "TaggingBeliefWriter.write"]
                assert len(inner_tick_writes) == len(wrapper_tick_writes) == 1
                assert inner_tick_writes[0]["result"] == wrapper_tick_writes[0]["return"] == child_id
                assert inner_tick_writes[0]["args"] == [wrapper_tick_writes[0]["sql"], wrapper_tick_writes[0]["params"]]
                post = observe("post_tick")
                assert post["ancestry"] == [] and post["store_before"]["beliefs"]["tables"]["belief_lineage"] == []
                phase["name"] = "original_reference_positive_control"
                reference_commits = []
                for parent_id in (old_id, recent_id):
                    lineage.record_reference(wrapped_beliefs, child_id, parent_id)
                    row = readers["beliefs"].read_one("SELECT * FROM belief_lineage WHERE child_id=? AND parent_id=? AND relationship='reference'", (child_id, parent_id))
                    assert row is not None and row["weight"] == 0.5
                    reference_commits.append(dict(row))
                positive = observe("reference_control")
                assert {row["parent_id"] for row in positive["ancestry"]} == set(parents.values())
                phase["name"] = "remove_only_fixture_control_rows"
                delete_statements = [("DELETE FROM belief_lineage WHERE child_id=? AND parent_id=? AND relationship=?", (row["child_id"], row["parent_id"], row["relationship"])) for row in reference_commits]
                delete_result = wrapped_beliefs.write_many_with_counts(delete_statements)
                assert [item[1] for item in delete_result] == [1, 1]
                restored = observe("reference_control_removed")
                # belief_lineage uses the actual composite primary key, not AUTOINCREMENT.
                logical_restore = restored["store_before"] == post["store_before"]
                assert logical_restore
                assert restored["ancestry"] == []
                for obs, count in ((post, 0), (positive, 1), (restored, 0)):
                    assert obs["scores"][str(child_id)]["indep_n"] == count
                    assert obs["scores"][str(child_id)]["indep"] == count / 3
                    for parent_id in parents.values():
                        assert obs["scores"][str(parent_id)]["sustain_days"] == count
                        assert obs["scores"][str(parent_id)]["sustain"] == 0.0
                assert all(not item["wrapper_state"]["probe_tried"] and item["wrapper_state"]["intake_probe_is_none"] for item in observations)
                assert all(next(row for row in restored["store_before"]["beliefs"]["tables"]["beliefs"] if row["id"] == seed["id"]) == seed for seed in seed_rows)
                assert len(voice_calls) == 1 and network_attempts == []
                assert all("exception" not in item for item in calls + connections)
                assert not any("intake_resonance" in path or (path == "theory_x/tag_protocol/tag_ops.py" and name == "generate") for (_, path, name), count in profile_counts.items() if count)
                consumer_selects = [item for item in sql_trace if item["phase"].endswith(":original_consumers") and item["sql"].lstrip().upper().startswith("SELECT ")]
                assert len(consumer_selects) == 43
                source_counts = Counter(item["name"] for item in profiles)
                required_counts = {"remember_tick": 1, "_compose_link": 1, "record_reference": 2, "compute_all": 4,
                    "ancestors_of": 3, "_pick_old_belief": 1, "_pick_recent_belief": 1, "_daily_count": 1}
                assert {name: source_counts[name] for name in required_counts} == required_counts
            finally:
                phase["name"] = "close_shared_writers"
                close_errors = []
                for name, writer in writers.items():
                    try:
                        writer.close()
                    except BaseException as error:
                        close_errors.append({"db": name, "type": type(error).__name__, "message": str(error)})
                sys.setprofile(prior_profile)
                threading.setprofile(prior_thread_profile)
                root_logger.removeHandler(log_handler)
                remember_loop.log.setLevel(old_remember_level)
                log_handler.close()
                write_json(workdir / "partial_observer_records.json", {"calls": calls, "connections": connections, "sql_trace": sql_trace,
                    "profiles": profiles, "logs": logs, "voice_calls": voice_calls, "writer_lifecycle": writer_lifecycle,
                    "close_errors": close_errors, "observations": observations})
                assert close_errors == []
                assert len(tracked_writers) == 12
                assert all(not thread.is_alive() and writer._thread is None for writer, thread in tracked_writers)
            phase["name"] = "closed_database_canonical_audit"
            closed_paths = sorted(str(path) for path in paths.values())
            closed_before = path_snapshot(closed_paths)
            data_inventory_before_audit = helper.runtime_snapshot(data)
            closed_audit = logical_store(readers)
            closed_after = path_snapshot(closed_paths)
            data_inventory_after_audit = helper.runtime_snapshot(data)
            assert closed_before == closed_after
            assert closed_audit == observations[-1]["store_after"]
            final_error_ring = error_scope.events()
            final_error_disk = error_scope.observe_disk()
            sqlite_version = db_module.sqlite3.sqlite_version
        error_containment = error_scope.receipt
    restored_bindings = [{"owner": getattr(owner, "__name__", str(owner)), "name": name,
                          "restored_by_identity": getattr(owner, name) is original} for owner, name, original in binding_checks]
    assert all(item["restored_by_identity"] for item in restored_bindings)
    remaining_connect_observer_aliases = []
    for module_name, module in list(sys.modules.items()):
        filename = getattr(module, "__file__", None)
        if filename and Path(filename).resolve().is_relative_to(code):
            for attribute, value in vars(module).copy().items():
                if any(value is observer for observer in connect_observers):
                    remaining_connect_observer_aliases.append({"module": module_name, "attribute": attribute})
    assert remaining_connect_observer_aliases == []
    assert time.time is original_time and env_before == dict(os.environ)
    assert sys.getprofile() is prior_profile and threading.getprofile() is prior_thread_profile
    assert not [item.name for item in threading.enumerate() if item.ident not in threads_before]
    imported = {}
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename and Path(filename).resolve().is_relative_to(code):
            path = Path(filename).resolve()
            if path.is_file():
                relative = str(path.relative_to(code))
                local_raw = path.read_bytes()
                head_raw = subprocess.check_output(["git", "-C", str(code), "show", HEAD + ":" + relative])
                assert local_raw == head_raw
                imported[relative] = {"sha256": sha(local_raw), "exact_head_bytes_equal": True,
                                      "git_blob": git(code, "rev-parse", HEAD + ":" + relative)}
    error_function_calls = {name: sum(count for (_, path, function), count in profile_counts.items()
                                     if path == "errors.py" and function == name)
                            for name in ("record", "_to_disk", "_disk_sink")}
    return {"fixture_anchor_actual_time": anchor, "parents": parents, "child_id": child_id, "tick_return": tick_return,
            "schema_only_prerequisite": schema_prerequisite, "initialized_store": initialized, "observations": observations,
            "eligible_pool_check": eligible_pool_check,
            "reference_control_commits": reference_commits, "control_delete_result_lastrowids_and_counts": serialize(delete_result),
            "complete_logical_store_restored_to_post_tick": logical_restore,
            "calls": calls, "connections": connections, "sql_trace": sql_trace, "profiles": profiles,
            "profile_counts": [{"phase": phase_name, "path": path, "function": name, "calls": count} for (phase_name, path, name), count in sorted(profile_counts.items())],
            "voice_calls": voice_calls, "logs": logs, "writer_lifecycle": writer_lifecycle,
            "closed_database_before": closed_before, "closed_database_after": closed_after, "closed_database_audit": closed_audit,
            "temporary_data_inventory_before_canonical_audit": data_inventory_before_audit,
            "temporary_data_inventory_after_canonical_audit": data_inventory_after_audit,
            "temporary_data_inventory_equal": data_inventory_before_audit == data_inventory_after_audit,
            "error_ring_final": final_error_ring, "error_disk_final": final_error_disk, "error_containment": error_containment,
            "actual_error_function_profile_counts": error_function_calls,
            "error_helper_execution_label_qualification": "Historical helper label is binding preservation; actual execution is established only by the separately retained original-code counts.",
            "network_attempts": network_attempts, "restored_bindings": restored_bindings,
            "remaining_runtime_module_connect_observer_aliases": remaining_connect_observer_aliases,
            "original_clock_identity_preserved": time.time is original_time, "environment_restored": env_before == dict(os.environ),
            "profiles_restored": sys.getprofile() is prior_profile and threading.getprofile() is prior_thread_profile,
            "all_12_real_writer_threads_closed": True, "imported_runtime_sources": imported, "sqlite_version": sqlite_version}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("code", "workdir", "output", "containment-helper"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    code, workdir, output = args.code.resolve(), args.workdir.resolve(), args.output.resolve()
    for label, original, path in (("output", args.output, output), ("workdir", args.workdir, workdir)):
        if path == code or path.is_relative_to(code) or original.exists() or original.is_symlink() or path.exists():
            print(json.dumps({"exitcode": 3, "abort_reason": "unsafe_output_or_workdir", "destination": label}))
            return 3
    if output == workdir or workdir.is_relative_to(output):
        print(json.dumps({"exitcode": 3, "abort_reason": "output_would_be_evidence_directory"}))
        return 3
    sys.dont_write_bytecode = True
    helper_path = args.containment_helper.resolve()
    assert sha(helper_path.read_bytes()) == HELPER_SHA
    helper = load(helper_path, "g55_exact_containment_dependency")
    assert git(code, "rev-parse", "HEAD") == HEAD
    assert git(code, "status", "--porcelain", "--untracked-files=all") == ""
    assert PINS and {path: sha((code / path).read_bytes()) for path in PINS} == PINS
    script = Path(__file__).resolve()
    script_sha = sha(script.read_bytes())
    outside = named_external_paths(code)
    before, outside_before = helper.runtime_snapshot(code), path_snapshot(outside)
    sys.path.insert(0, str(code))
    workdir.mkdir(parents=True, exist_ok=False)
    result = None
    try:
        result = run(code, workdir, helper)
    except BaseException as error:
        write_json(workdir / "failure.json", {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()})
        raise
    finally:
        after, outside_after = helper.runtime_snapshot(code), path_snapshot(outside)
        integrity = {"runtime_entry_count": len(before), "runtime_before": before, "runtime_after": after,
                     "runtime_unchanged": before == after, "outside_before": outside_before, "outside_after": outside_after,
                     "known_outside_paths_unchanged": outside_before == outside_after}
        write_json(workdir / "integrity.json", integrity)
        assert before == after and outside_before == outside_after
    assert git(code, "status", "--porcelain", "--untracked-files=all") == ""
    assert sha(script.read_bytes()) == script_sha and sha(helper_path.read_bytes()) == HELPER_SHA
    result.update({"runtime_head": HEAD, "runtime_path": str(code), "python_version": platform.python_version(),
                   "script_sha256": script_sha, "source_pins": PINS, "integrity": integrity,
                   "helper_dependency": {"path": str(helper_path), "sha256": HELPER_SHA, "used": ["runtime_snapshot", "IsolatedErrorChannel"]},
                   "execution_boundary": "Actual canonical storage and original direct producer/consumers; explicit fixture Voice response; original clocks; no Fountain constructor, model, HTTP, scheduler, native browser or host execution.",
                   "limits": ["Reference rows are explicit later input-sensitivity controls, not selected producer policy.",
                              "DDL literals bootstrap a fresh-store prerequisite only; Fountain does not execute.",
                              "Physical times, UUIDs, complete rows, diagnostics and score values are retained; no raw equality claim across runs.",
                              "No runtime repair, automatic defect closure, approval or Gate0 advance."]})
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, result)
    print(json.dumps({"output": str(output), "observations": len(result["observations"]), "parents": result["parents"],
                      "child_id": result["child_id"], "reference_rows": len(result["reference_control_commits"]),
                      "source_sha256": script_sha, "result_sha256": sha(output.read_bytes())}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
