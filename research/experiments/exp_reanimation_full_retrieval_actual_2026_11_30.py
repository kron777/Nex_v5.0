#!/usr/bin/env python3
"""Two original wakes followed by two complete original Fountain retrievals.

Canonical six-database initialization and Readers/Writers, synthetic two-row
dormancy eligibility and counters 20/40, original clocks/randomness. No model,
fire, prompt build, scanner, scheduler, production mutation or policy change.
All instrumentation is pass-through except explicitly rejecting transport and
embedding guards and named diagnostic destination/environment containment.
"""
from __future__ import annotations

import argparse
import ast
import builtins
from collections import Counter, deque
import contextlib
import copy
import dataclasses
from enum import Enum
import hashlib
import importlib.util
import inspect
import io
import json
import logging
import os
from pathlib import Path
import platform
import socket
import stat
import sys
import threading
import time
import traceback
import weakref

HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
TREE = "f5b12c89608784b851fdaff9294eb542c06cf972"
HELPER_SHA = "1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7"
PROTOCOL_SHA = "82eb42d5e7b99b8953c76dd7e47a2e188bedf7dca9ddc2f6faabb416b0ccad1a"
PINS_SHA = "f1dd498e4e1c5e0184024f651ad49d92013f4136e4a317635f02da3a21a4a0c8"
RETRIEVAL_LOG = "/tmp/nex5_retrieval_history.log"
COHORT = [("A", "Fixture amber memory 17 remains available for ordinary retrieval.", 0.9),
          ("B", "Fixture cobalt memory 29 remains available for ordinary retrieval.", 0.8)]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def write_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def serialize(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Path):
        return str(value)
    if dataclasses.is_dataclass(value):
        return {f.name: serialize(getattr(value, f.name)) for f in dataclasses.fields(value)}
    if isinstance(value, (list, tuple, deque)):
        return [serialize(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted((serialize(v) for v in value), key=canonical)
    if hasattr(value, "keys"):
        return {str(k): serialize(value[k]) for k in value.keys()}
    raise TypeError("unhandled observed value: " + type(value).__name__)


def native_types(value):
    out = {"type": type(value).__module__ + "." + type(value).__qualname__}
    if isinstance(value, (list, tuple)):
        out["members"] = [native_types(v) for v in value]
    if hasattr(value, "keys"):
        out["keys"] = list(value.keys())
    return out


def path_snapshot(paths):
    out = {}
    for name in paths:
        p = Path(name)
        try:
            info = p.lstat()
        except FileNotFoundError:
            out[name] = {"kind": "absent"}
            continue
        if stat.S_ISLNK(info.st_mode):
            out[name] = {"kind": "symlink", "target": os.readlink(p)}
        elif stat.S_ISREG(info.st_mode):
            out[name] = {"kind": "file", "bytes": info.st_size, "sha256": sha(p.read_bytes())}
        else:
            out[name] = {"kind": "other", "mode": info.st_mode}
    return out


def named_external_paths(code):
    result = {RETRIEVAL_LOG}
    for path in sorted(code.rglob("*.py")):
        try:
            nodes = ast.walk(ast.parse(path.read_text()))
        except (SyntaxError, UnicodeError):
            continue
        for node in nodes:
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if node.value.startswith("/tmp/nex5") and "\n" not in node.value:
                    result.add(node.value)
    return sorted(result)


def logical_store(readers):
    out = {}
    for db, reader in readers.items():
        out[db] = {}
        for row in reader.read("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"):
            name = row["name"]
            escaped = name.replace('"', '""')
            rows = serialize(reader.read('SELECT * FROM "' + escaped + '"'))
            out[db][name] = sorted(rows, key=canonical)
    return out


def schema_store(readers):
    return {db: serialize(reader.read("SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY type, name"))
            for db, reader in readers.items()}


def changes(a, b, path=()):
    if type(a) is not type(b):
        return [{"path": list(path), "before": a, "after": b}]
    if isinstance(a, dict):
        if set(a) != set(b):
            return [{"path": list(path), "before": a, "after": b}]
        return [item for k in sorted(a) for item in changes(a[k], b[k], path + (k,))]
    if isinstance(a, list):
        if len(a) != len(b):
            return [{"path": list(path), "before": a, "after": b}]
        return [item for n, (x, y) in enumerate(zip(a, b)) for item in changes(x, y, path + (n,))]
    return [] if a == b else [{"path": list(path), "before": a, "after": b}]


def run(code, workdir, helper):
    phase = {"name": "imports"}
    calls, all_io, statements, logs = [], [], [], []
    returned_objects, io_objects = {}, {}
    profile_counts, profile_targets = Counter(), {}
    attempts = {"network": [], "embedding": [], "model": [], "outside_write": []}
    observer_failures, restore_errors, closes, connection_cleanup = [], [], [], []
    bindings, wrappers, restoration_records, late_aliases = [], {}, [], []
    connection_registry, connection_refs, connection_events = {}, [], []
    connection_lock = threading.Lock()
    owners, writers, readers, snapshots, wakes, retrievals = {}, {}, {}, {}, [], []
    generator = None
    source_state = {}
    state_restoration, state_identity_receipts = {}, []
    missing = object()
    env_before, cwd_before = dict(os.environ), Path.cwd()
    time_before = time.time
    profile_before, thread_profile_before = sys.getprofile(), threading.getprofile()
    threads_before = {id(t): t for t in threading.enumerate()}
    root_logger = logging.getLogger()
    handlers_before = list(root_logger.handlers)
    stderr = io.StringIO()
    final_error_events, final_error_disk, error_receipt = [], {}, {}
    paths, imported_sources, namespace_census = {}, {}, []
    failure_record = None
    data = workdir / "data"
    data.mkdir()
    settings = {"NEX5_DATA_DIR": str(data), "NEX5_SCHEMA_TRIPWIRE": "1"}
    removed_keys = sorted(k for k in os.environ if k.startswith(("NEX5_", "NEX_")))

    def failure(exc):
        return {"type": type(exc).__name__, "message": str(exc)}

    def identity(value):
        if value is missing:
            return {"missing": True}
        return {"id": id(value), "type": type(value).__module__ + "." + type(value).__qualname__,
                "function_id": id(getattr(value, "__func__", value)),
                "receiver_id": id(value.__self__) if hasattr(value, "__self__") else None}

    def same_binding(a, b):
        if a is missing or b is missing:
            return a is b
        return (getattr(a, "__func__", a) is getattr(b, "__func__", b)
                and getattr(a, "__self__", None) is getattr(b, "__self__", None))

    def label(owner):
        return owners.get(id(owner), getattr(owner, "__name__", type(owner).__qualname__))

    def encode(value):
        if id(value) in owners:
            return {"owner": owners[id(value)], "identity": identity(value)}
        if isinstance(value, dict):
            return {str(k): encode(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [encode(v) for v in value]
        return serialize(value)

    def object_state(value, seen=None):
        seen = set() if seen is None else seen
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        if id(value) in owners:
            return {"owner": owners[id(value)], "identity": identity(value)}
        if isinstance(value, deque):
            return {"deque": [object_state(v, seen) for v in value], "maxlen": value.maxlen}
        if isinstance(value, (list, tuple)):
            return [object_state(v, seen) for v in value]
        if isinstance(value, dict):
            return {str(k): object_state(v, seen) for k, v in value.items()}
        if isinstance(value, (set, frozenset)):
            return sorted([object_state(v, seen) for v in value], key=canonical)
        if callable(value):
            return {"callable": getattr(value, "__qualname__", type(value).__qualname__), "identity": identity(value)}
        if id(value) in seen:
            return {"reference": identity(value)}
        seen.add(id(value))
        return {"identity": identity(value), "attributes": {k: object_state(v, seen) for k, v in vars(value).items()}} if hasattr(value, "__dict__") else {"identity": identity(value), "repr": repr(value)}

    def generator_state():
        return {k: object_state(v) for k, v in vars(generator).items()}

    def bind(owner, name, wrapper, alias_original=missing):
        original = getattr(owner, name, missing)
        had_own, own_value = name in vars(owner), vars(owner).get(name, missing)
        entry = {"owner": owner, "name": name, "had_own": had_own, "own_value": own_value,
                 "original": original, "wrapper": wrapper, "label": label(owner) + "." + name,
                 "before": identity(original), "own_before": identity(own_value), "wrapper_identity": identity(wrapper)}
        bindings.append(entry)
        original_for_alias = original if alias_original is missing else alias_original
        if id(wrapper) in wrappers:
            assert wrappers[id(wrapper)][0] is wrapper and same_binding(wrappers[id(wrapper)][1], original_for_alias)
        else:
            wrappers[id(wrapper)] = (wrapper, original_for_alias)
        setattr(owner, name, wrapper)

    def caller():
        frame = inspect.currentframe().f_back.f_back
        result = {"caller_file": str(Path(frame.f_code.co_filename).resolve()),
                  "caller_function": frame.f_code.co_name, "caller_line": frame.f_lineno}
        del frame
        return result

    def observe(owner, name, method):
        original = getattr(owner, name)
        def observed(*args, **kwargs):
            event = {"phase": phase["name"], "method": method, **caller(), "start": time.time(),
                     "returned": False, "exception": None}
            calls.append(event)
            try:
                event.update({"args": encode(args), "kwargs": encode(kwargs)})
            except BaseException as exc:
                observer_failures.append({"stage": "method_args", "method": method, **failure(exc)})
                raise
            try:
                result = original(*args, **kwargs)
            except BaseException as exc:
                event["exception"] = failure(exc)
                raise
            try:
                event.update({"result": serialize(result), "native_types": native_types(result),
                              "result_identity": identity(result), "end": time.time(), "returned": True})
                returned_objects[id(event)] = result
            except BaseException as exc:
                observer_failures.append({"stage": "method_result", "method": method, **failure(exc)})
                raise
            return result
        bind(owner, name, observed)

    def observe_io(cls, name):
        original = getattr(cls, name)
        def observed(owner, *args, **kwargs):
            event = {"phase": phase["name"], "method": name, "db": Path(owner.db_path).stem,
                     "owner_identity": identity(owner), "db_path": str(owner.db_path), **caller(),
                     "start": time.time(), "returned": False, "exception": None}
            all_io.append(event)
            try:
                event.update({"args": serialize(args), "kwargs": serialize(kwargs)})
                if name != "write_many":
                    event["sql"] = args[0] if args else kwargs["sql"]
                    event["params"] = serialize(args[1] if len(args) > 1 else kwargs.get("params", ()))
            except BaseException as exc:
                observer_failures.append({"stage": "io_args", **failure(exc)})
                raise
            try:
                result = original(owner, *args, **kwargs)
            except BaseException as exc:
                event["exception"] = failure(exc)
                raise
            try:
                event.update({"result": serialize(result), "native_types": native_types(result),
                              "result_identity": identity(result), "end": time.time(), "returned": True})
                io_objects[id(event)] = result
            except BaseException as exc:
                observer_failures.append({"stage": "io_result", **failure(exc)})
                raise
            return result
        bind(cls, name, observed)

    def forbidden(kind):
        def guard(*args, **kwargs):
            attempts[kind].append({"phase": phase["name"], "args": repr(args), "kwargs": repr(kwargs)})
            raise AssertionError("Unexpected " + kind + " entry")
        return guard

    class CaptureLogs(logging.Handler):
        def emit(self, record):
            try:
                logs.append({"phase": phase["name"], "name": record.name, "level": record.levelname,
                             "message": record.getMessage(), "created": record.created,
                             "pathname": record.pathname, "line": record.lineno,
                             "exception": logging.Formatter().formatException(record.exc_info) if record.exc_info else None})
            except BaseException as exc:
                observer_failures.append({"stage": "logging", **failure(exc)})
                raise

    capture = CaptureLogs()
    root_logger.addHandler(capture)
    try:
        for key in removed_keys:
            del os.environ[key]
        os.environ.update(settings)
        os.chdir(workdir)
        for owner, name in ((socket.socket, "connect"), (socket.socket, "connect_ex"), (socket, "create_connection")):
            bind(owner, name, forbidden("network"))
        with contextlib.redirect_stderr(stderr):
            import errors as channel
            with helper.IsolatedErrorChannel(channel, workdir) as error_scope:
                try:
                    import substrate
                    import substrate.db as db_module
                    from substrate import Reader, Writer, db_paths
                    from substrate.init_db import init_all
                    import voice.llm as llm
                    import theory_x.stage6_fountain.generator as gen_module
                    import theory_x.stage6_fountain as fountain_module
                    import theory_x.stage6_fountain.readiness as readiness
                    import theory_x.diversity.reanimate as reanimate
                    import theory_x.diversity.residue as residue
                    import theory_x.diversity.embeddings as embeddings
                    import theory_x.diversity.dormancy as dormancy
                    import theory_x.diversity.consolidation as consolidation
                    import theory_x.diversity.loop as diversity_loop
                    source_state.update({"pending": reanimate._pending_reanimation,
                                         "residue_last_reap": residue._last_reap,
                                         "fire_count_reference": diversity_loop._fire_count_ref,
                                         "fire_count_value": list(diversity_loop._fire_count_ref)})
                    assert source_state["pending"] is None
                    original_embedding_functions = {name: getattr(embeddings, name) for name in ("get_model", "embed", "embed_belief")}
                    for name in original_embedding_functions:
                        bind(embeddings, name, forbidden("embedding"))
                    bind(llm, "_default_request", forbidden("model"))
                    original_open = builtins.open
                    def contained_open(file, mode="r", *args, **kwargs):
                        original_path = os.fspath(file)
                        target = workdir / Path(original_path).name if original_path == RETRIEVAL_LOG else file
                        record = {"phase": phase["name"], "original": original_path, "target": str(target), "mode": mode}
                        open_calls.append(record)
                        if any(m in mode for m in "wax+") and not Path(target).resolve().is_relative_to(workdir):
                            attempts["outside_write"].append(record)
                            raise AssertionError("Unexpected generator write outside evidence directory")
                        return original_open(target, mode, *args, **kwargs)
                    open_calls = []
                    bind(gen_module, "open", contained_open, alias_original=original_open)
                    original_connect = db_module.connect
                    def connection_info(connection, path=None):
                        key = id(connection)
                        with connection_lock:
                            old = connection_registry.get(key)
                            if old is not None and old["ref"]() is connection:
                                return old
                        if path is None:
                            frame = inspect.currentframe().f_back
                            while frame is not None:
                                if frame.f_code is original_connect.__code__:
                                    path = str(frame.f_locals["db_path"])
                                    break
                                frame = frame.f_back
                            del frame
                        if path is None:
                            raise AssertionError("Unmapped canonical connection")
                        with connection_lock:
                            old = connection_registry.get(key)
                            if old is not None and old["ref"]() is connection:
                                return old
                            item = {"index": len(connection_events) + 1, "db_path": str(path),
                                    "phase": phase["name"], "ref": weakref.ref(connection)}
                            connection_registry[key] = item
                            connection_refs.append(item)
                            connection_events.append({k: v for k, v in item.items() if k != "ref"})
                            return item
                    def observed_connect(*args, **kwargs):
                        path = str(args[0] if args else kwargs["db_path"])
                        path_check = path[5:].split("?", 1)[0] if path.startswith("file:") else path
                        if not Path(path_check).resolve().is_relative_to(data):
                            attempts["outside_write"].append({"phase": phase["name"], "database_path": path})
                            raise AssertionError("Canonical connection outside fixture data")
                        result = original_connect(*args, **kwargs)
                        connection_info(result, path)
                        return result
                    for name, module in list(sys.modules.items()):
                        filename = getattr(module, "__file__", None)
                        if filename and Path(filename).resolve().is_relative_to(code):
                            for attr, value in list(vars(module).items()):
                                if value is original_connect:
                                    bind(module, attr, observed_connect)
                    def observe_statement(cls, name):
                        original = getattr(cls, name)
                        def observed(owner, *args, **kwargs):
                            try:
                                connection = owner.connection if hasattr(owner, "connection") else owner
                                info = connection_info(connection)
                                event = {"phase": phase["name"], "connection_index": info["index"],
                                         "db_path": info["db_path"], "api": cls.__name__ + "." + name,
                                         "args": serialize(args), "kwargs": serialize(kwargs), **caller(),
                                         "returned": False, "exception": None}
                                statements.append(event)
                            except BaseException as exc:
                                observer_failures.append({"stage": "statement", **failure(exc)})
                                raise
                            try:
                                result = original(owner, *args, **kwargs)
                            except BaseException as exc:
                                event["exception"] = failure(exc)
                                raise
                            event.update({"returned": True, "result_type": type(result).__name__})
                            return result
                        bind(cls, name, observed)
                    methods = {
                        "init_all": init_all, "canonical.connect": original_connect,
                        "Writer.__init__": Writer.__init__, "Writer._run": Writer._run,
                        "Writer.write": Writer.write, "Writer.write_many": Writer.write_many,
                        "Writer.submit": Writer.submit, "Writer.close": Writer.close,
                        "Reader.read": Reader.read, "Reader.read_one": Reader.read_one,
                        "VoiceClient.__init__": llm.VoiceClient.__init__, "VoiceClient.speak": llm.VoiceClient.speak,
                        "FountainGenerator.__init__": gen_module.FountainGenerator.__init__,
                        "FountainGenerator._retrieve_context_beliefs": gen_module.FountainGenerator._retrieve_context_beliefs,
                        "FountainGenerator._build_prompt": gen_module.FountainGenerator._build_prompt,
                        "FountainGenerator.generate": gen_module.FountainGenerator.generate,
                        "FountainGenerator._generate": gen_module.FountainGenerator._generate,
                        "FountainGenerator._associative_recall": gen_module.FountainGenerator._associative_recall,
                        "build_fountain": fountain_module.build_fountain,
                        "ReadinessEvaluator.score": readiness.ReadinessEvaluator.score,
                        "reanimate.wake_one": reanimate.wake_one, "reanimate.pop_reanimated": reanimate.pop_reanimated,
                        "residue.pop_residue": residue.pop_residue, "residue._reap": residue._reap,
                        "residue.fetch_residue_beliefs": residue.fetch_residue_beliefs, "residue.save_residue": residue.save_residue,
                        "DormancyScanner.scan_incremental": dormancy.DormancyScanner.scan_incremental,
                        "ClockRunner.tick": consolidation.ClockRunner.tick,
                        "ClockRunner.get_reanimated_belief": consolidation.ClockRunner.get_reanimated_belief,
                        "diversity.notify_fire": diversity_loop.notify_fire,
                        "DiversityLoop.__init__": diversity_loop.DiversityLoop.__init__,
                        "DiversityLoop.start": diversity_loop.DiversityLoop.start,
                        "DiversityLoop._run": diversity_loop.DiversityLoop._run,
                        "errors.record": channel.record, "errors._to_disk": channel._to_disk,
                        "errors._disk_sink": channel._disk_sink,
                    }
                    methods.update({"embedding." + name: fn for name, fn in original_embedding_functions.items()})
                    profile_targets.update(methods)
                    code_targets = {fn.__code__: name for name, fn in methods.items()}
                    def profile(frame, event, arg):
                        if event == "call" and frame.f_code in code_targets:
                            profile_counts[(phase["name"], code_targets[frame.f_code], threading.current_thread().name)] += 1
                    for cls, name in ((Reader, "read"), (Reader, "read_one"), (Writer, "write"), (Writer, "write_many")):
                        observe_io(cls, name)
                    for cls in (db_module._TripwireConnection, db_module._TripwireCursor):
                        for name in ("execute", "executemany", "executescript"):
                            observe_statement(cls, name)
                    for owner, names, prefix in ((reanimate, ("wake_one", "pop_reanimated"), "reanimate"),
                                                (residue, ("pop_residue", "fetch_residue_beliefs", "save_residue", "_reap"), "residue")):
                        for name in names:
                            observe(owner, name, prefix + "." + name)
                    observe(gen_module.FountainGenerator, "_retrieve_context_beliefs", "FountainGenerator._retrieve_context_beliefs")
                    sys.setprofile(profile)
                    threading.setprofile(profile)
                    phase["name"] = "canonical_initialization"
                    init_all()
                    paths = db_paths()
                    assert len(paths) == 6 and all(Path(p).resolve().is_relative_to(data) for p in paths.values())
                    phase["name"] = "canonical_owners"
                    for name, path in paths.items():
                        writers[name] = Writer(path, name=name)
                        readers[name] = Reader(path)
                        owners[id(writers[name])] = "canonical_writer." + name
                        owners[id(readers[name])] = "canonical_reader." + name
                    def snapshot(name):
                        phase["name"] = "observer_" + name
                        value = {"stores": logical_store(readers), "schema": schema_store(readers)}
                        snapshots[name] = value
                        return value
                    initialized = snapshot("initialized")
                    assert len(initialized["stores"]["beliefs"]["beliefs"]) == 76
                    phase["name"] = "construct_components"
                    voice = llm.VoiceClient()
                    owners[id(voice)] = "voice"
                    # Constructor resolves the module-level rejecting request guard.
                    # Save its installed own attribute so it can be restored to the
                    # pre-guard source binding before this object is discarded.
                    original_request = wrappers[id(llm._default_request)][1]
                    source_state["voice_request_original"] = original_request
                    voice_request_guard_identity = identity(voice._request_fn)
                    voice_request_original_identity = identity(original_request)
                    generator = gen_module.FountainGenerator(
                        sense_writer=writers["sense"], dynamic_writer=writers["dynamic"], voice_client=voice,
                        dynamic_reader=readers["dynamic"], beliefs_writer=writers["beliefs"],
                        beliefs_reader=readers["beliefs"], sense_reader=readers["sense"],
                        conversations_reader=readers["conversations"], erosion=None)
                    owners[id(generator)] = "generator"
                    source_state["counter"] = generator._total_fires
                    state_at_construction = generator_state()
                    constructed = snapshot("constructed")
                    assert constructed["stores"]["beliefs"]["beliefs"] == initialized["stores"]["beliefs"]["beliefs"]
                    phase["name"] = "observer_baseline_channels"
                    baseline_channels = {
                        "governor": serialize(readers["conversations"].read("SELECT class FROM genius_tags WHERE tagged_at >= ? ", (time.time() - 5400,))),
                        "residue": serialize(readers["beliefs"].read("SELECT id, belief_id FROM residue WHERE consumed_at IS NULL ORDER BY created_at DESC LIMIT ?", (2,))),
                        "hot": serialize(readers["beliefs"].read("SELECT id FROM beliefs WHERE source='hot_observer'")),
                    }
                    assert all(v == [] for v in baseline_channels.values())
                    assert all(not v for v in attempts.values()) and not observer_failures
                    phase["name"] = "fixture_setup"
                    fixture_rows = []
                    for name, content, score in COHORT:
                        created = time.time()
                        bid = writers["beliefs"].write(
                            "INSERT INTO beliefs (content, source, tier, confidence, branch_id, locked, paused, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (content, "fountain_insight", 6, 0.7, "fixture-g80", 0, 0, created))
                        flagged = time.time()
                        writers["beliefs"].write(
                            "INSERT INTO dormant_beliefs (belief_id, last_active_at, dormancy_score, flagged_at, reanimated_at) VALUES (?, ?, ?, ?, NULL)",
                            (bid, created, score, flagged))
                        fixture_rows.append({"name": name, "id": bid, "created_at": created, "flagged_at": flagged, "dormancy_score": score})
                    setup = snapshot("setup")
                    ids = {item["name"]: item["id"] for item in fixture_rows}
                    all_beliefs = setup["stores"]["beliefs"]["beliefs"]
                    assert {r["id"] for r in all_beliefs if r["source"] in gen_module._OWN_CONTENT_SOURCES} == set(ids.values())
                    assert len(all_beliefs) == 78
                    assert [r for r in all_beliefs if r["id"] not in ids.values()] == initialized["stores"]["beliefs"]["beliefs"]
                    assert {r["belief_id"] for r in setup["stores"]["beliefs"]["dormant_beliefs"]} == set(ids.values())
                    assert all(r["reanimated_at"] is None for r in setup["stores"]["beliefs"]["dormant_beliefs"])
                    owner_relations = {"generator_beliefs_reader_same": generator._beliefs_reader is readers["beliefs"],
                                       "generator_beliefs_writer_same": generator._beliefs_writer is writers["beliefs"],
                                       "generator_conversations_reader_same": generator._conversations_reader is readers["conversations"],
                                       "erosion_absent": generator._erosion is None,
                                       "canonical_beliefs_writer_exact_type": type(writers["beliefs"]) is Writer}
                    assert all(owner_relations.values())
                    previous = setup
                    wake_results = []
                    for name in ("A", "B"):
                        before_pending = reanimate._pending_reanimation
                        phase["name"] = "wake_" + name
                        call_start, io_start = len(calls), len(all_io)
                        started = time.time()
                        result = reanimate.wake_one(writers["beliefs"], readers["beliefs"])
                        ended = time.time()
                        wake_results.append(result)
                        relevant_io, relevant_calls = all_io[io_start:], calls[call_start:]
                        assert reanimate._pending_reanimation is result and result["belief_id"] == ids[name]
                        assert len(relevant_io) == 2 and [e["method"] for e in relevant_io] == ["read", "write"]
                        assert all(e["returned"] and e["exception"] is None for e in relevant_io)
                        assert relevant_io[0]["result"] == [result]
                        assert relevant_io[1]["params"][1] == ids[name]
                        mark = relevant_io[1]["params"][0]
                        assert started <= mark <= ended
                        after = snapshot("after_wake_" + name)
                        delta = changes(previous, after)
                        assert len(delta) == 1 and delta[0]["path"][:3] == ["stores", "beliefs", "dormant_beliefs"]
                        assert delta[0]["path"][-1] == "reanimated_at" and delta[0]["before"] is None and delta[0]["after"] == mark
                        marked = next(r for r in after["stores"]["beliefs"]["dormant_beliefs"] if r["belief_id"] == ids[name])
                        assert marked["reanimated_at"] == mark
                        wakes.append({"name": name, "start": started, "end": ended,
                                      "pending_before": serialize(before_pending), "pending_before_identity": identity(before_pending),
                                      "return": serialize(result), "return_identity": identity(result),
                                      "pending_after": serialize(reanimate._pending_reanimation),
                                      "pending_after_identity": identity(reanimate._pending_reanimation),
                                      "return_is_pending": result is reanimate._pending_reanimation,
                                      "canonical_io": relevant_io, "source_calls": relevant_calls, "logical_delta": delta,
                                      "writer_return_semantics": "Actual cursor.lastrowid is retained; the logical delta proves the changed row."})
                        previous = after
                    assert wakes[1]["pending_before"] == wakes[0]["return"] and wake_results[0] is not wake_results[1]
                    for index, counter in enumerate((20, 40)):
                        phase["name"] = "synthetic_counter_control_" + str(counter)
                        counter_before_control = generator._total_fires
                        generator._total_fires = counter
                        before_state = generator_state()
                        pending_before = reanimate._pending_reanimation
                        reap_before = residue._last_reap
                        phase["name"] = "retrieval_" + str(counter)
                        call_start, io_start = len(calls), len(all_io)
                        started = time.time()
                        result = generator._retrieve_context_beliefs()
                        ended = time.time()
                        relevant_calls, relevant_io = calls[call_start:], all_io[io_start:]
                        after_state = generator_state()
                        assert before_state == after_state
                        assert all(e["returned"] and e["exception"] is None for e in relevant_io + relevant_calls)
                        assert not observer_failures and all(not v for v in attempts.values())
                        reads = [e for e in relevant_io if e["method"] == "read"]
                        assert len(reads) == (6 if index == 0 else 5)
                        def one_read(fragment):
                            values = [e for e in reads if fragment in e["sql"]]
                            assert len(values) == 1, (fragment, values)
                            return values[0]
                        own = one_read("LEFT JOIN belief_boost")
                        seeds = one_read("FROM beliefs b WHERE b.source IN")
                        governor = one_read("FROM genius_tags")
                        residue_read = one_read("FROM residue WHERE consumed_at IS NULL")
                        hot = one_read("WHERE source='hot_observer'")
                        dedicated = [e for e in reads if e["sql"] == "SELECT id, content, source, tier, confidence, created_at FROM beliefs WHERE id=?"]
                        assert governor["result"] == residue_read["result"] == hot["result"] == []
                        assert len(own["result"]) == 2 and {r["id"] for r in own["result"]} == set(ids.values())
                        assert len(seeds["result"]) == 2 and all(r["source"] in gen_module._SEED_SOURCES for r in seeds["result"])
                        pops = [e for e in relevant_calls if e["method"] == "reanimate.pop_reanimated"]
                        assert len(pops) == 1 and returned_objects[id(pops[0])] is pending_before
                        assert reanimate._pending_reanimation is None
                        assert len(dedicated) == (1 if index == 0 else 0)
                        if index == 0:
                            assert pending_before is wake_results[1] and dedicated[0]["params"] == [ids["B"]]
                            assert len(dedicated[0]["result"]) == 1
                            expected = dedicated[0]["result"] + own["result"] + seeds["result"]
                            assert type(result[0]) is dict and list(result[0]) == ["id", "content", "source", "tier", "confidence", "created_at"]
                        else:
                            assert pending_before is None
                            expected = own["result"] + seeds["result"]
                        assert serialize(result) == expected
                        offset = 1 if index == 0 else 0
                        passthrough = [result[offset + n] is r for n, r in enumerate(io_objects[id(own)] + io_objects[id(seeds)])]
                        assert all(passthrough)
                        multiplicities = {name: sum(row["id"] == bid for row in result) for name, bid in ids.items()}
                        assert multiplicities == {"A": 1, "B": 2 if index == 0 else 1}
                        assert len(result) == (5 if index == 0 else 4)
                        write_events = [e for e in relevant_io if e["method"] in ("write", "write_many")]
                        expected_reap = started - reap_before >= residue._REAP_INTERVAL
                        assert len(write_events) == int(expected_reap)
                        if expected_reap:
                            assert write_events[0]["sql"] == "DELETE FROM residue WHERE consumed_at IS NOT NULL AND consumed_at < ?"
                            assert started <= residue._last_reap <= ended
                        after = snapshot("after_retrieval_" + str(counter))
                        assert after == previous
                        retrievals.append({"counter": counter, "counter_before_fixture_assignment": counter_before_control,
                                           "start": started, "end": ended,
                                           "pending_before": serialize(pending_before), "pending_before_identity": identity(pending_before),
                                           "pop_result_is_pending_before": returned_objects[id(pops[0])] is pending_before,
                                           "pending_after": serialize(reanimate._pending_reanimation),
                                           "return": serialize(result), "return_native_types": native_types(result),
                                           "return_identity": identity(result), "A_B_multiplicity": multiplicities,
                                           "dedicated_lookup_count": len(dedicated), "own_seed_objects_passed_through": passthrough,
                                           "generator_before": before_state, "generator_after": after_state,
                                           "residue_last_reap_before": reap_before, "residue_last_reap_after": residue._last_reap,
                                           "logical_delta": changes(previous, after),
                                           "source_calls": relevant_calls, "canonical_io": relevant_io,
                                           "error_events_after": error_scope.events(),
                                           "retrieval_log_after": (workdir / Path(RETRIEVAL_LOG).name).read_text()})
                        previous = after
                    final = snapshot("final")
                    assert final == previous
                    assert final["stores"]["beliefs"]["beliefs"] == setup["stores"]["beliefs"]["beliefs"]
                    assert all(r["reanimated_at"] is not None for r in final["stores"]["beliefs"]["dormant_beliefs"])
                    assert diversity_loop._fire_count_ref is source_state["fire_count_reference"]
                    assert diversity_loop._fire_count_ref == source_state["fire_count_value"]
                except BaseException as exc:
                    failure_record = {**failure(exc), "traceback": traceback.format_exc(), "phase": phase["name"]}
                finally:
                    phase["name"] = "cleanup"
                    for name, writer in writers.items():
                        started = time.monotonic()
                        try:
                            writer.close()
                            closes.append({"db": name, "queue_pending": writer._queue.qsize(),
                                           "worker_reference_cleared": writer._thread is None,
                                           "elapsed_seconds": time.monotonic() - started})
                        except BaseException as exc:
                            restore_errors.append({"stage": "writer_close", "db": name, **failure(exc)})
                    for item in connection_refs:
                        entry = {k: v for k, v in item.items() if k != "ref"}
                        conn = item["ref"]()
                        if conn is None:
                            entry["cleanup"] = "already_released"
                        else:
                            try:
                                conn.in_transaction
                            except Exception as exc:
                                if type(exc).__name__ == "ProgrammingError" and str(exc) == "Cannot operate on a closed database.":
                                    entry["cleanup"] = "already_closed"
                                else:
                                    entry["cleanup"] = "inspection_failed"
                                    restore_errors.append({"stage": "connection_inspection", **failure(exc)})
                            else:
                                try:
                                    conn.close()
                                    entry["cleanup"] = "remaining_native_handle_closed_by_fixture"
                                except BaseException as exc:
                                    entry["cleanup"] = "close_failed"
                                    restore_errors.append({"stage": "connection_close", **failure(exc)})
                        connection_cleanup.append(entry)
                        del conn
                    if len(readers) == 6 and "final" in snapshots:
                        try:
                            phase["name"] = "closed_store_readback"
                            closed_files_before = path_snapshot([str(p) for p in paths.values()])
                            closed = {"stores": logical_store(readers), "schema": schema_store(readers)}
                            closed_files_after = path_snapshot([str(p) for p in paths.values()])
                            snapshots["closed_readback"] = closed
                            assert closed == snapshots["final"] and closed_files_before == closed_files_after
                        except BaseException as exc:
                            restore_errors.append({"stage": "closed_store_audit", **failure(exc)})
                    phase["name"] = "restore"
                    if source_state:
                        for state_name, current, original in (
                            ("reanimate._pending_reanimation", reanimate._pending_reanimation, source_state["pending"]),
                            ("residue._last_reap", residue._last_reap, source_state["residue_last_reap"]),
                        ):
                            state_identity_receipts.append({"name": state_name, "original_identity": identity(original),
                                                            "original_value": serialize(original),
                                                            "before_restore_identity": identity(current), "before_restore_value": serialize(current)})
                        reanimate._pending_reanimation = source_state["pending"]
                        residue._last_reap = source_state["residue_last_reap"]
                        for entry, current in zip(state_identity_receipts, (reanimate._pending_reanimation, residue._last_reap)):
                            entry.update({"restored_identity": identity(current), "restored_value": serialize(current)})
                        state_restoration["pending_identity"] = reanimate._pending_reanimation is source_state["pending"]
                        state_restoration["residue_last_reap_identity"] = residue._last_reap is source_state["residue_last_reap"]
                        state_restoration["notification_slot_unchanged"] = (diversity_loop._fire_count_ref is source_state["fire_count_reference"] and diversity_loop._fire_count_ref == source_state["fire_count_value"])
                        if generator is not None:
                            state_identity_receipts.append({"name": "generator._total_fires", "original_value": source_state["counter"],
                                                            "before_restore_value": generator._total_fires})
                            generator._total_fires = source_state["counter"]
                            state_identity_receipts[-1]["restored_value"] = generator._total_fires
                            voice._request_fn = source_state["voice_request_original"]
                            state_identity_receipts.append({"name": "voice._request_fn", "own_attribute_created_by_original_constructor": True,
                                                            "installed_guard_identity": voice_request_guard_identity,
                                                            "source_transport_identity_before_module_guard": voice_request_original_identity,
                                                            "restored_transport_identity": identity(voice._request_fn),
                                                            "scope": "Constructor captured the explicitly installed module guard; cleanup replaces that constructed-instance alias with the original source transport binding."})
                            state_restoration["counter_restored"] = generator._total_fires == source_state["counter"]
                            state_restoration["complete_generator_state_restored"] = generator_state() == state_at_construction
                            state_restoration["voice_guard_removed"] = voice._request_fn is source_state["voice_request_original"]
                    # Restore declared bindings, then aliases captured by later imports.
                    for binding in reversed(bindings):
                        owner, name = binding["owner"], binding["name"]
                        try:
                            if binding["had_own"]:
                                setattr(owner, name, binding["own_value"])
                            else:
                                delattr(owner, name)
                            resolved = getattr(owner, name, missing)
                            record = {k: binding[k] for k in ("label", "had_own", "before", "own_before", "wrapper_identity")}
                            record.update({"after": identity(resolved), "own_presence_restored": (name in vars(owner)) == binding["had_own"],
                                           "function_and_receiver_restored": same_binding(resolved, binding["original"])})
                            restoration_records.append(record)
                            assert record["own_presence_restored"] and record["function_and_receiver_restored"]
                        except BaseException as exc:
                            restore_errors.append({"stage": "binding_restore", "label": binding["label"], **failure(exc)})
                    for module_name, module in list(sys.modules.items()):
                        filename = getattr(module, "__file__", None)
                        if not filename or not Path(filename).resolve().is_relative_to(code):
                            continue
                        for name, value in list(vars(module).items()):
                            match = wrappers.get(id(value))
                            if match is not None and match[0] is value:
                                wrapper, original = match
                                if original is missing:
                                    delattr(module, name)
                                    restored = not hasattr(module, name)
                                else:
                                    setattr(module, name, original)
                                    restored = same_binding(getattr(module, name), original)
                                late_aliases.append({"module": module_name, "name": name,
                                                     "wrapper": identity(wrapper), "restored_original": identity(original),
                                                     "restored": restored})
                                assert restored
                    for module_name, module in sorted(sys.modules.items()):
                        filename = getattr(module, "__file__", None)
                        if not filename or not Path(filename).resolve().is_relative_to(code):
                            continue
                        globals_record = [{"name": name, "id": id(value),
                                           "known_wrapper": id(value) in wrappers and wrappers[id(value)][0] is value}
                                          for name, value in sorted(vars(module).items())]
                        namespace_census.append({"module": module_name, "file": str(Path(filename).resolve()), "globals": globals_record})
                        assert not any(row["known_wrapper"] for row in globals_record)
                        if Path(filename).suffix == ".py":
                            imported_sources[str(Path(filename).resolve().relative_to(code))] = sha(Path(filename).read_bytes())
                    sys.setprofile(profile_before)
                    threading.setprofile(thread_profile_before)
                    final_error_events, final_error_disk = error_scope.events(), error_scope.observe_disk()
            error_receipt = copy.deepcopy(error_scope.receipt)
    finally:
        # Also covers an early import failure before the inner try existed.
        for binding in reversed(bindings):
            owner, name = binding["owner"], binding["name"]
            if getattr(owner, name, missing) is binding["wrapper"]:
                if binding["had_own"]:
                    setattr(owner, name, binding["own_value"])
                else:
                    delattr(owner, name)
        sys.setprofile(profile_before)
        threading.setprofile(thread_profile_before)
        os.environ.clear()
        os.environ.update(env_before)
        os.chdir(cwd_before)
        root_logger.removeHandler(capture)
        capture.close()
        partial = {"failure": failure_record, "wakes": wakes, "retrievals": retrievals,
                   "snapshots": snapshots, "all_canonical_io": all_io, "all_source_calls": calls,
                   "all_canonical_statements": statements, "logging": logs, "stderr": stderr.getvalue(),
                   "attempts": attempts, "observer_failures": observer_failures,
                   "restore_errors": restore_errors, "writer_closes": closes,
                   "binding_restoration": restoration_records, "source_state_restoration": state_restoration,
                   "source_state_identity_receipts": state_identity_receipts,
                   "late_alias_restoration": late_aliases, "final_runtime_namespace_census": namespace_census,
                   "profile_counts": [{"phase": p, "method": m, "thread": t, "count": n} for (p, m, t), n in sorted(profile_counts.items())]}
        write_json(workdir / "partial-observations.json", partial)
    if failure_record:
        raise AssertionError("Measured attempt failed: " + json.dumps(failure_record))
    assert not restore_errors and not observer_failures and all(not v for v in attempts.values())
    assert len(closes) == 6 and all(r["queue_pending"] == 0 and r["worker_reference_cleared"] for r in closes)
    assert all(state_restoration.values())
    assert len(wakes) == len(retrievals) == 2
    totals = {name: sum(n for (p, m, t), n in profile_counts.items() if m == name) for name in profile_targets}
    expected = {"init_all": 1, "Writer.__init__": 12, "Writer._run": 12, "Writer.close": 12,
                "VoiceClient.__init__": 1, "FountainGenerator.__init__": 1,
                "reanimate.wake_one": 2, "reanimate.pop_reanimated": 2,
                "FountainGenerator._retrieve_context_beliefs": 2, "residue.pop_residue": 2,
                "residue.fetch_residue_beliefs": 2, "residue._reap": 2}
    for name, count in expected.items():
        assert totals[name] == count, (name, totals[name], count)
    zero_methods = ["VoiceClient.speak", "FountainGenerator._build_prompt", "FountainGenerator.generate",
                    "FountainGenerator._generate", "FountainGenerator._associative_recall", "build_fountain",
                    "ReadinessEvaluator.score", "residue.save_residue", "DormancyScanner.scan_incremental",
                    "ClockRunner.tick", "ClockRunner.get_reanimated_belief", "diversity.notify_fire",
                    "DiversityLoop.__init__", "DiversityLoop.start", "DiversityLoop._run",
                    "embedding.get_model", "embedding.embed", "embedding.embed_belief"]
    assert all(totals[name] == 0 for name in zero_methods)
    restoration = {"environment": dict(os.environ) == env_before, "cwd": Path.cwd() == cwd_before,
                   "profile_main": sys.getprofile() is profile_before, "profile_threads": threading.getprofile() is thread_profile_before,
                   "time_function": time.time is time_before, "logging_handlers": root_logger.handlers == handlers_before,
                   "no_new_threads": all(id(t) in threads_before for t in threading.enumerate()),
                   "bindings": bool(restoration_records) and all(r["own_presence_restored"] and r["function_and_receiver_restored"] for r in restoration_records),
                   "late_aliases": all(r["restored"] for r in late_aliases), "error_scope": error_receipt["channel_globals_restored_by_identity"]}
    assert all(restoration.values()), restoration
    partial.update({"fixture_rows": fixture_rows, "owner_relations": owner_relations,
                    "owners": [{"label": name, "id": key} for key, name in sorted(owners.items(), key=lambda item: item[1])],
                    "baseline_healthy_empty_channels": baseline_channels,
                    "source_profile_totals": totals,
                    "source_profile_inventory": {name: {"file": str(Path(fn.__code__.co_filename).relative_to(code)),
                                                         "line": fn.__code__.co_firstlineno} for name, fn in profile_targets.items()},
                    "connection_events": connection_events, "connection_cleanup": connection_cleanup,
                    "generator_open_calls": open_calls,
                    "retrieval_log": (workdir / Path(RETRIEVAL_LOG).name).read_text(),
                    "error_channel_events": final_error_events, "error_channel_disk": final_error_disk,
                    "error_isolation": error_receipt,
                    "error_helper_legacy_flag_scope": "Binding preservation only; named original profiles measure actual entries after imports through cleanup.",
                    "closed_database_files_before_readback": closed_files_before,
                    "closed_database_files_after_readback": closed_files_after,
                    "retained_database_files_and_sidecars": {str(p.relative_to(workdir)): {"bytes": p.stat().st_size, "sha256": sha(p.read_bytes())} for p in sorted(data.rglob("*")) if p.is_file()},
                    "fixture_environment": settings, "removed_environment_key_names": removed_keys,
                    "imported_runtime_python_sources": imported_sources, "restoration": restoration,
                    "ancillary_api_exceptions": [e for e in all_io if e["exception"] is not None],
                    "ancillary_statement_exceptions": [e for e in statements if e["exception"] is not None],
                    "construction": {"canonical_owners": "Original six-store init_all, Reader and Writer; beliefs Writer directly, without boot-only tagging wrapper.",
                                     "eligibility": "Exactly two fixture beliefs and dormant scores; no scanner or naturally aged cohort.",
                                     "counters": "Explicit synthetic _total_fires 20 then 40; no corresponding fires or notifications.",
                                     "models": "Original VoiceClient constructor resolves a rejecting request guard; no fabricated result.",
                                     "containment": "Named canonical connections, model/embedding/socket guards and generator diagnostic path; not universal host monitoring.",
                                     "restoration_scope": "Touched attributes plus globals of every loaded runtime module, and explicit pending/reaper/counter states; not arbitrary closures or locals."}})
    return partial


def projection(result):
    return {"wake_names": [r["name"] for r in result["wakes"]],
            "wake_pending_identity": [r["return_is_pending"] for r in result["wakes"]],
            "multiplicities": [r["A_B_multiplicity"] for r in result["retrievals"]],
            "lengths": [len(r["return"]) for r in result["retrievals"]],
            "dedicated_lookups": [r["dedicated_lookup_count"] for r in result["retrievals"]],
            "pop_identity": [r["pop_result_is_pending_before"] for r in result["retrievals"]],
            "retrieval_store_unchanged": [r["logical_delta"] == [] for r in result["retrievals"]],
            "owner_relations": result["owner_relations"],
            "source_state_restoration": result["source_state_restoration"], "restoration": result["restoration"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("code", "workdir", "output", "containment-helper", "protocol", "source-pins"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    code, workdir, output = args.code.resolve(), args.workdir.resolve(), args.output.resolve()
    problem = None
    for label_name, original, path in (("output", args.output, output), ("workdir", args.workdir, workdir)):
        if path == code or path.is_relative_to(code):
            problem = label_name + "_inside_runtime"
            break
        if original.exists() or original.is_symlink() or path.exists():
            problem = label_name + "_already_exists_or_symlink"
            break
    if problem is None and (workdir == output or workdir.is_relative_to(output)):
        problem = "output_would_be_evidence_directory"
    if problem:
        print(json.dumps({"exitcode": 3, "abort_reason": "unsafe_output_or_workdir", "detail": problem}))
        return 3
    sys.dont_write_bytecode = True
    helper_path = args.containment_helper.resolve()
    assert sha(helper_path.read_bytes()) == HELPER_SHA
    assert sha(args.protocol.read_bytes()) == PROTOCOL_SHA
    assert sha(args.source_pins.read_bytes()) == PINS_SHA
    pins = json.loads(args.source_pins.read_text())["named_runtime_and_test_pins"]
    helper = load(helper_path, "g80_containment_helper")
    assert helper.git(code, "rev-parse", "HEAD") == HEAD
    assert helper.git(code, "rev-parse", "HEAD^{tree}") == TREE
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    for path, pin in pins.items():
        assert sha((code / path).read_bytes()) == pin["sha256"]
    script = Path(__file__).resolve()
    script_sha = sha(script.read_bytes())
    outside = named_external_paths(code)
    before, external_before = helper.runtime_snapshot(code), path_snapshot(outside)
    sys.path.insert(0, str(code))
    workdir.mkdir(parents=True, exist_ok=False)
    write_json(workdir / "execution-source.json", {"script_path": str(script), "sha256": script_sha,
                                                  "source": script.read_text(), "argv": sys.argv,
                                                  "protocol_sha256": PROTOCOL_SHA, "helper_sha256": HELPER_SHA})
    try:
        result = run(code, workdir, helper)
    finally:
        after, external_after = helper.runtime_snapshot(code), path_snapshot(outside)
        integrity = {"runtime_entry_count_including_ignored": len(before), "runtime_before": before, "runtime_after": after,
                     "runtime_unchanged": before == after, "known_external_paths": outside,
                     "external_before": external_before, "external_after": external_after,
                     "known_external_paths_unchanged": external_before == external_after}
        write_json(workdir / "integrity.json", integrity)
        assert before == after and external_before == external_after
    assert sha(script.read_bytes()) == script_sha and sha(helper_path.read_bytes()) == HELPER_SHA
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    for path, digest in result["imported_runtime_python_sources"].items():
        assert sha((code / path).read_bytes()) == digest
        assert helper.git(code, "hash-object", str(code / path)) == helper.git(code, "rev-parse", HEAD + ":" + path)
    semantic = projection(result)
    result.update({"runtime_head": HEAD, "runtime_tree": TREE, "runtime_path": str(code),
                   "script_sha256": script_sha, "protocol_sha256": PROTOCOL_SHA,
                   "source_pins": pins, "python_version": platform.python_version(),
                   "helper_dependency": {"path": str(helper_path), "sha256": HELPER_SHA,
                                         "used": ["git", "runtime_snapshot", "IsolatedErrorChannel"]},
                   "integrity": integrity,
                   "semantic_comparison": {"projection": semantic, "sha256": sha(canonical(semantic)),
                                           "scope": "Only explicit pending/lookup/cohort multiplicities, store invariance, owner and restoration relations. Complete raw receipts retain paths, actual clocks, random seed choice and process identities."},
                   "limits": ["Two wakes and two complete retrievals in a synthetic eligible two-belief cohort.",
                              "Returned candidate lists only; no prompt rendering, model delivery or uptake.",
                              "No scheduler/counter population, scanner eligibility, crash, post-pop failure, host frequency or general delivery guarantee.",
                              "No production change, remedy, feature activation, merge, deployment or Gate 0 advancement."]})
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, result)
    print(json.dumps({"output": str(output), "multiplicities": semantic["multiplicities"],
                      "lengths": semantic["lengths"], "semantic_sha256": result["semantic_comparison"]["sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
