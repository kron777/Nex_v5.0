#!/usr/bin/env python3
"""G73 actual raw-owner reference producer -> scanner/picker characterization.

One temporary canonical state, three original scans/picks, one low-count use,
one original low-count corroborate and one real locked-T1 excluded control.
Original clocks, real transaction callbacks and Writer workers remain intact.
The direct raw Writer is explicit: no boot-equivalent wrapper/G77 claim.
No scheduler, wake, model, HTTP, clock patch, schema/policy/production change.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import functools
import hashlib
import importlib.util
import json
import logging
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
import types

HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
HELPER_SHA = "1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7"
PROTOCOL_SHA = "4748f34628da9192fca7cc705c075fbef3f7c539dde656c12761b1651646ad56"
PINS = {'errors.py': '86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf', 'gui/server.py': '9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735', 'keystone.py': '6c8698439c96685a4ffccc928b55f464416dfac53d8ddeaec9e547436e5f3ebd', 'run.py': 'babd60deb63a806605e0dcc18ca30f350c945b1bb282cfef0744d48e1ab8d555', 'substrate/__init__.py': '4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690', 'substrate/blacklist_seeds.py': '766c82355c09725d11aa1435ceaf9d9ccfa1f1a1ce7011779965cd8b20974ba0', 'substrate/db.py': '711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9', 'substrate/init_db.py': '6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d', 'substrate/koan_seeds.py': '2ca0b4fb99a66b1ffb887c6d23c31b1367052fe48a988b021bc92951c6115458', 'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b', 'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824', 'substrate/schema/beliefs.sql': 'aa19c2d6db070c2e78b86c8ddadfe6bd561382e093e5e4ef1388e96a4b541441', 'substrate/schema/conversations.sql': 'e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b', 'substrate/schema/dynamic.sql': 'bbe2b6e6f879f62043cf3220b2dd7d8e10161fff2c9634a7976371babbdb4c0a', 'substrate/schema/intel.sql': '1bf8f08896b1ef42545816e636eafbae67371a286f12310180dee95542c7435b', 'substrate/schema/probes.sql': 'b346c263bdef5838422837263dd60b6b1294a888450ad4c60b5810e7b76d4e63', 'substrate/schema/sense.sql': '0ec7741c6aa01105476abdf374c933f3f846dbfb3560154bc289d7a46772c126', 'substrate/source_kind.py': 'a77d79aeb6bb0e7e93ee24d1fce68c6890a54836f6aefcc708d3189a2235bd2c', 'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0', 'tests/test_diversity.py': '15b5177efb97e051b305024403bfe5388f953cda5a66344d333a6ee781ff883a', 'tests/test_promotion_atomicity.py': '939b21093b478f67284cffaf29ebed420dc75df0c39f4ff9d149432803af7a00', 'tests/test_world_model.py': 'b8a2b02b9ff8882b4ab23259bcb66e6d5f007b674a246596ac71d89e7ea1c5e3', 'theory_x/__init__.py': 'b6edf9936a6d2027dc8e48ad7a8086c3bbf84374aa64d026c55b3d0f45d18e1c', 'theory_x/diversity/consolidation.py': 'b388209d2aab610dd5d597966b0dcb88d368a9bb2bef8edeeda81c150175c436', 'theory_x/diversity/dormancy.py': 'eb60850479d6a803d922491e240b3659bb097322510d8efb3f8427f8f5fc08d3', 'theory_x/diversity/loop.py': '4e0be28bb364a0ca3138d476a866e1031d53d2b3f52edc6eda9a41954d274d1f', 'theory_x/diversity/reanimate.py': '27ce6f6742eeb8b03b1c4ea25c380e99ed8f2c99c07dc8dd40181946ff443f67', 'theory_x/stage1_sense/internal/interoception.py': '5b28cab0b6102145ad0cbb44e87136316de8049f4e1c85d561467ad1c0909029', 'theory_x/stage3_world_model/__init__.py': 'c111f7cd6f7a07117fd62a1ba45da6f3395548cb54a4a335b0c77ed9e2cae535', 'theory_x/stage3_world_model/erosion.py': '173119083fe1c3302902d5c12fdf2330928c7aacb2cf76ec168e3c8ef3616a39', 'theory_x/stage3_world_model/pipeline_hooks.py': 'e41c96c2b06dbe9a53fe46a5b3ee212c05b4b88808cf869f6d591e257fd5f789', 'theory_x/stage3_world_model/promotion.py': '8aac6dfe0e9f26b389145323c0871ce429a341d7e06fb287884e25401d0209da', 'theory_x/stage3_world_model/retrieval.py': '335f7ebcc5df73aaa7e90cfc022304957b1bb1cf554b83587028e8f3f4859af9', 'theory_x/stage3_world_model/undo_log.py': '7b46a93499d1089f3ec6d745339dcd770d2a1212b85ba8a5775ad0cf2d243159', 'theory_x/stage3_world_model/world_consolidation.py': 'aed55693d5ee80b7f1811f6bdd4b993bfc4186228a2f57834c79b0ff3b279691', 'theory_x/stage6_fountain/generator.py': '56037fac0031ab394aebfa5712c3a488851b75845969ac4d37baeaa206b0f028', 'theory_x/stage_world/frozen_at_made.py': 'c81b00f0a0de422dd7b01843fa08fd648f67cd2b280ea6221bc65b04998e2377', 'theory_x/tag_protocol/writer_wrapper.py': 'd922c511fa4357629525944b71bd6bada5ee7a5f1b127aa695f36c88269f3986'}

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


def run(code, workdir, helper):
    import pytest
    phase = {"name": "imports"}
    calls, sql_trace, connections, profiles, logs = [], [], [], [], []
    writer_lifecycle, tracked_writers, network_attempts, binding_checks, connect_observers = [], [], [], [], []
    observer_failures, measurements, phase_snapshots = [], [], []
    profile_counts = Counter()
    frame_calls = {}
    writers = {}
    original_time = time.time
    env_before = dict(os.environ)
    threads_before = {item.ident for item in threading.enumerate()}
    prior_profile, prior_thread_profile = sys.getprofile(), threading.getprofile()
    completed_central_observations = False
    with pytest.MonkeyPatch.context() as patch:
        # Preserve inherited activation/configuration variables. This direct
        # component protocol changes only the disposable substrate location.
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
            from theory_x.diversity import dormancy
            from theory_x.stage3_world_model import erosion as erosion_module
            from theory_x.stage3_world_model import promotion as promotion_module

            class LogCapture(logging.Handler):
                def emit(self, record):
                    logs.append({"phase": phase["name"], "created": record.created, "name": record.name,
                                 "level": record.levelname, "message": record.getMessage(),
                                 "exception": logging.Formatter().formatException(record.exc_info) if record.exc_info else None})

            log_handler = LogCapture()
            root_logger = logging.getLogger()
            root_logger.addHandler(log_handler)
            old_scanner_level = dormancy.log.level
            dormancy.log.setLevel(logging.INFO)

            methods = {
                "scan_incremental": dormancy.DormancyScanner.scan_incremental,
                "average_gap": dormancy.DormancyScanner._average_gap,
                "pick_dormant": dormancy.DormancyScanner.pick_dormant,
                "record_use": erosion_module.ProvenanceErosion.record_use,
                "erosion_check": erosion_module.ProvenanceErosion._erosion_check,
                "record_reinforce": erosion_module.ProvenanceErosion.record_reinforce,
                "corroborate": promotion_module.BeliefPromoter.corroborate,
                "corroboration_edge": promotion_module.BeliefPromoter._write_corroboration_edge,
                "init_all": init_module.init_all,
                "errors.record": channel.record,
            }
            apply_code = next(item for item in methods["corroborate"].__code__.co_consts
                              if isinstance(item, types.CodeType) and item.co_name == "_apply")
            codes = {function.__code__: name for name, function in methods.items()}
            codes[apply_code] = "original_corroborate_transaction_callback"

            def profile_inner(frame, event, value):
                if event not in ("call", "return"):
                    return
                filename = frame.f_code.co_filename
                if filename.startswith(str(code) + os.sep) and event == "call":
                    profile_counts[(phase["name"], str(Path(filename).relative_to(code)), frame.f_code.co_qualname)] += 1
                name = codes.get(frame.f_code)
                if name is None:
                    return
                if event == "call":
                    entry = {"phase": phase["name"], "name": name, "source": str(Path(filename).relative_to(code)),
                             "line": frame.f_code.co_firstlineno, "thread": threading.current_thread().name,
                             "caller": frame.f_back.f_code.co_qualname if frame.f_back else None,
                             "call_observed_at": time.time()}
                    if "belief_id" in frame.f_locals:
                        entry["belief_id"] = frame.f_locals["belief_id"]
                    if name == "original_corroborate_transaction_callback":
                        entry["connection_type"] = type(frame.f_locals["conn"]).__module__ + "." + type(frame.f_locals["conn"]).__qualname__
                    frame_calls[id(frame)] = entry
                    profiles.append(entry)
                else:
                    entry = frame_calls.pop(id(frame), None)
                    if entry is None:
                        return
                    entry["return"] = serialize(value)
                    entry["return_observed_at"] = time.time()
                    wanted = {"scan_incremental": ("rows", "avg_gap", "threshold", "now", "updated"),
                              "average_gap": ("rows",),
                              "erosion_check": ("row", "stage", "threshold"),
                              "corroborate": ("now", "promotion"),
                              "original_corroborate_transaction_callback": ("row", "now", "belief_id", "content", "tier", "count", "locked", "new_count", "threshold")}
                    entry["locals_at_return"] = {key: serialize(frame.f_locals[key]) for key in wanted.get(name, ()) if key in frame.f_locals}

            def profile(frame, event, value):
                try:
                    profile_inner(frame, event, value)
                except BaseException as error:
                    # Do not let a recording error be swallowed by production.
                    # Preserve it and fail outside all production calls instead.
                    observer_failures.append({"phase": phase["name"], "observer": "profile", "type": type(error).__name__,
                                              "message": str(error), "traceback": traceback.format_exc()})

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
                                                                          "db_path": str(target), "thread": threading.current_thread().name, "sql": sql}))
                    return conn
                connect_observers.append(wrapped)
                return wrapped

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
                             "db_path": str(self.db_path), "thread": threading.current_thread().name,
                             "args": serialize(args), "kwargs": serialize(kwargs)}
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
            original_transaction = Writer.transaction
            binding_checks.append((Writer, "transaction", original_transaction))

            def observed_transaction(self, callback):
                entry = {"phase": phase["name"], "api": "Writer.transaction", "db_path": self.db_path,
                         "thread": threading.current_thread().name,
                         "callback": {"source": str(Path(callback.__code__.co_filename).relative_to(code)),
                                      "name": callback.__qualname__, "line": callback.__code__.co_firstlineno,
                                      "original_code_identity": callback.__code__ is apply_code},
                         "trace_start_index": len(sql_trace), "call_observed_at": time.time()}
                calls.append(entry)
                try:
                    result = original_transaction(self, callback)
                except BaseException as error:
                    entry["exception"] = {"type": type(error).__name__, "message": str(error)}
                    raise
                entry.update(result=serialize(result), trace_end_index=len(sql_trace), return_observed_at=time.time())
                return result

            patch.setattr(Writer, "transaction", observed_transaction)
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
                phase["name"] = "shared_raw_canonical_handles"
                for name, path in paths.items():
                    writers[name] = Writer(path, name=name)
                readers = {name: Reader(path) for name, path in paths.items()}
                raw_writer, reader = writers["beliefs"], readers["beliefs"]
                scanner = dormancy.DormancyScanner(raw_writer, reader)
                erosion = erosion_module.ProvenanceErosion(raw_writer, reader)
                promoter = promotion_module.BeliefPromoter(raw_writer, reader, erosion=erosion)
                owner_identity = {"all_three_share_same_raw_writer": scanner._writer is erosion._writer is promoter._writer is raw_writer,
                                  "all_three_share_same_reader": scanner._reader is erosion._reader is promoter._reader is reader,
                                  "promoter_has_same_erosion": promoter._erosion is erosion,
                                  "writer_exact_type": type(raw_writer) is Writer, "reader_exact_type": type(reader) is Reader}
                assert all(owner_identity.values())

                def snapshot(label):
                    phase["name"] = label + ":observer"
                    store = logical_store(readers)
                    phase_snapshots.append({"label": label, "store": store, "error_ring": error_scope.events(), "error_disk": error_scope.observe_disk()})
                    return store

                initialized = snapshot("initialized")
                seeds = initialized["beliefs"]["tables"]["beliefs"]
                assert len(seeds) == 76
                phase["name"] = "observer_original_pool_preconditions"
                empty_pool = reader.read("SELECT id FROM beliefs WHERE source IN ('fountain_insight', 'synergized', 'behavioural_observation') ORDER BY created_at ASC LIMIT 50")
                empty_gap_pool = reader.read("SELECT id FROM beliefs WHERE source IN ('fountain_insight', 'synergized')")
                assert empty_pool == [] and empty_gap_pool == []
                locked = reader.read_one("SELECT * FROM beliefs WHERE tier=1 AND locked=1 ORDER BY id LIMIT 1")
                assert locked is not None
                locked = dict(locked)
                phase["name"] = "fixture_cohort_setup"
                setup_time = time.time()
                target_created = int(setup_time) - 30 * 86400
                fixture_sql = ("INSERT INTO beliefs (content,tier,confidence,created_at,source,branch_id,locked,paused,last_referenced_at,"
                               "use_count,reinforce_count,corroboration_count,erosion_stage,tags) VALUES (?,6,0.70,?,?, 'systems',0,0,NULL,0,0,0,'external','[]')")
                target_id = raw_writer.write(fixture_sql, ("G73 canonical fixture old reference target A", target_created, "fountain_insight"))
                support_ids = []
                for index in range(1, 10):
                    support_ids.append(raw_writer.write(fixture_sql, (f"G73 canonical fixture recent support C{index}", int(setup_time) - index, "behavioural_observation")))
                cohort = {"target_A": target_id, "locked_L": locked["id"], "support_C": support_ids}
                setup = snapshot("cohort_committed")
                setup_beliefs = {row["id"]: row for row in setup["beliefs"]["tables"]["beliefs"]}
                target_initial = setup_beliefs[target_id]
                assert len(setup_beliefs) == 86 and target_initial["created_at"] == target_created
                assert setup["beliefs"]["tables"]["dormant_beliefs"] == []
                assert all(setup_beliefs[seed["id"]] == seed for seed in seeds)

                def scan_and_pick(label):
                    phase["name"] = label + ":scan"
                    scan_result = scanner.scan_incremental()
                    assert not observer_failures
                    scan_profile = next(item for item in reversed(profiles) if item["name"] == "scan_incremental")
                    average_profile = next(item for item in reversed(profiles) if item["name"] == "average_gap")
                    source_state = scan_profile["locals_at_return"]
                    assert len(source_state["rows"]) == 10
                    assert {row["id"] for row in source_state["rows"]} == {target_id, *support_ids}
                    assert source_state["avg_gap"] == average_profile["return"] == 86400.0
                    assert average_profile["locals_at_return"]["rows"][0]["n"] == 1
                    assert source_state["threshold"] == 345600.0
                    assert source_state["updated"] == scan_result
                    per_row = []
                    for row in source_state["rows"]:
                        last_active = row["last_referenced_at"] or row["created_at"]
                        silence = source_state["now"] - last_active
                        eligible = silence >= source_state["threshold"]
                        per_row.append({"id": row["id"], "last_active": last_active, "silence": silence,
                                        "threshold": source_state["threshold"], "selected_for_upsert": eligible,
                                        "score_if_selected": min(1.0, silence / (source_state["threshold"] * 5.0)) if eligible else None})
                    assert sum(row["selected_for_upsert"] for row in per_row) == scan_result
                    phase["name"] = label + ":pick"
                    picks = scanner.pick_dormant()
                    assert not observer_failures
                    store = snapshot(label + "_after_scan_and_pick")
                    result = {"label": label, "scan_result": scan_result, "picks": picks,
                              "original_scan_return_profile": scan_profile, "original_average_return_profile": average_profile,
                              "per_row_source_formula_check": per_row, "store": store,
                              "error_ring": error_scope.events(), "error_disk": error_scope.observe_disk()}
                    measurements.append(result)
                    assert [row["belief_id"] for row in picks] == [target_id]
                    assert picks[0]["dormancy_score"] == 1.0
                    return result

                baseline = scan_and_pick("baseline")
                assert baseline["scan_result"] == 1
                dormant_baseline = baseline["store"]["beliefs"]["tables"]["dormant_beliefs"]
                assert len(dormant_baseline) == 1
                assert dormant_baseline[0]["last_active_at"] == target_created
                assert dormant_baseline[0]["reanimated_at"] is None
                assert dormant_baseline[0]["flagged_at"] == baseline["original_scan_return_profile"]["locals_at_return"]["now"]

                phase["name"] = "original_use_only"
                use_return = erosion.record_use(target_id)
                assert use_return is None and not observer_failures
                checker_profile = next(item for item in reversed(profiles) if item["name"] == "erosion_check")
                assert checker_profile["phase"] == "original_use_only" and checker_profile["return"] is None
                assert checker_profile["locals_at_return"]["row"] == {"id": target_id, "source": "fountain_insight",
                    "erosion_stage": "external", "reinforce_count": 0, "locked": 0}
                assert checker_profile["locals_at_return"]["stage"] == "external"
                assert checker_profile["locals_at_return"]["threshold"] == 10
                after_use = snapshot("after_original_use")
                after_use_target = next(row for row in after_use["beliefs"]["tables"]["beliefs"] if row["id"] == target_id)
                expected_use_target = dict(target_initial, use_count=1)
                assert after_use_target == expected_use_target
                use_measurement = scan_and_pick("use_only")
                assert use_measurement["scan_result"] == 1
                dormant_after_use = use_measurement["store"]["beliefs"]["tables"]["dormant_beliefs"]
                assert len(dormant_after_use) == 1
                assert dormant_after_use[0]["flagged_at"] == use_measurement["original_scan_return_profile"]["locals_at_return"]["now"]
                assert {k: v for k, v in dormant_after_use[0].items() if k != "flagged_at"} == {k: v for k, v in dormant_baseline[0].items() if k != "flagged_at"}

                phase["name"] = "original_target_corroboration"
                target_before_time = time.time()
                target_return = promoter.corroborate(target_id)
                target_after_time = time.time()
                assert target_return is False and not observer_failures
                phase["name"] = "original_locked_corroboration"
                locked_before_time = time.time()
                locked_return = promoter.corroborate(locked["id"])
                locked_after_time = time.time()
                assert locked_return is False and not observer_failures
                after_corroborations = snapshot("after_original_corroborations")
                after_corroboration_rows = {row["id"]: row for row in after_corroborations["beliefs"]["tables"]["beliefs"]}
                after_target = after_corroboration_rows[target_id]
                assert type(after_target["last_referenced_at"]) is int
                assert int(target_before_time) <= after_target["last_referenced_at"] <= int(target_after_time)
                assert after_target == dict(expected_use_target, corroboration_count=1, last_referenced_at=after_target["last_referenced_at"])
                assert after_corroboration_rows[locked["id"]] == locked
                assert after_corroborations["beliefs"]["tables"]["dormant_beliefs"] == dormant_after_use
                final = scan_and_pick("after_corroboration")
                assert final["scan_result"] == 0
                assert final["store"] == after_corroborations
                assert final["store"]["beliefs"]["tables"]["dormant_beliefs"] == dormant_after_use
                target_final_check = next(row for row in final["per_row_source_formula_check"] if row["id"] == target_id)
                assert 0 <= target_final_check["silence"] < target_final_check["threshold"]
                assert final["store"]["beliefs"]["tables"]["belief_edges"] == []
                assert final["store"]["beliefs"]["tables"]["undo_events"] == []
                final_beliefs = {row["id"]: row for row in final["store"]["beliefs"]["tables"]["beliefs"]}
                assert all(final_beliefs[seed["id"]] == seed for seed in seeds)
                assert all(final_beliefs[bid] == setup_beliefs[bid] for bid in support_ids)

                transaction_entries = [item for item in calls if item["api"] == "Writer.transaction"]
                callback_entries = [item for item in profiles if item["name"] == "original_corroborate_transaction_callback"]
                assert len(transaction_entries) == len(callback_entries) == 2
                transaction_witnesses = []
                for item, callback, bid, expected_update_count in zip(transaction_entries, callback_entries, (target_id, locked["id"]), (1, 0)):
                    assert item["callback"]["original_code_identity"] and item["result"] is None
                    assert callback["return"] is None and callback["belief_id"] == bid
                    assert callback["thread"] == "Writer(beliefs)"
                    trace = sql_trace[item["trace_start_index"]:item["trace_end_index"]]
                    assert trace[0]["sql"] == "BEGIN IMMEDIATE" and trace[-1]["sql"] == "COMMIT"
                    assert all(entry["thread"] == "Writer(beliefs)" and entry["db_path"] == raw_writer.db_path for entry in trace)
                    assert len({entry["connection_number"] for entry in trace}) == 1
                    updates = [entry for entry in trace if entry["sql"].startswith("UPDATE beliefs SET corroboration_count")]
                    assert len(updates) == expected_update_count
                    assert len([entry for entry in trace if entry["sql"].startswith("SELECT content, tier, corroboration_count, locked FROM beliefs")]) == 1
                    transaction_witnesses.append({"belief_id": bid, "transaction_api": item, "original_callback_profile": callback,
                                                  "complete_transaction_trace": trace, "successful_commit_observed": True,
                                                  "corroboration_update_statements": len(updates)})
                source_counts = Counter(item["name"] for item in profiles)
                required_counts = {"scan_incremental": 3, "average_gap": 3, "pick_dormant": 3, "record_use": 1,
                                   "erosion_check": 1, "corroborate": 2, "original_corroborate_transaction_callback": 2,
                                   "record_reinforce": 0, "corroboration_edge": 0}
                assert {name: source_counts[name] for name in required_counts} == required_counts
                central_api = [item for item in calls if item["phase"].startswith(("baseline:", "use_only:", "after_corroboration:", "original_"))]
                assert all("exception" not in item for item in central_api)
                central_error_calls = [item for item in profiles if item["name"] == "errors.record" and item["phase"].startswith(("baseline:", "use_only:", "after_corroboration:", "original_"))]
                assert central_error_calls == []
                assert network_attempts == [] and observer_failures == []
                completed_central_observations = True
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
                dormancy.log.setLevel(old_scanner_level)
                log_handler.close()
                write_json(workdir / "partial_observer_records.json", {"calls": calls, "connections": connections, "sql_trace": sql_trace,
                    "profiles": profiles, "logs": logs, "writer_lifecycle": writer_lifecycle, "phase_snapshots": phase_snapshots,
                    "close_errors": close_errors, "observer_failures": observer_failures, "measurements": measurements})
                assert close_errors == []
                assert all(not thread.is_alive() and writer._thread is None for writer, thread in tracked_writers)
                if completed_central_observations:
                    assert len(tracked_writers) == 12
            phase["name"] = "closed_database_canonical_audit"
            closed_paths = sorted(str(path) for path in paths.values())
            closed_before = path_snapshot(closed_paths)
            data_inventory_before_audit = helper.runtime_snapshot(data)
            closed_audit = logical_store(readers)
            closed_after = path_snapshot(closed_paths)
            data_inventory_after_audit = helper.runtime_snapshot(data)
            assert closed_before == closed_after and closed_audit == measurements[-1]["store"]
            final_error_ring, final_error_disk = error_scope.events(), error_scope.observe_disk()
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
    return {"cohort": cohort, "fixture_setup_actual_time": setup_time, "declared_target_created_at": target_created,
            "owner_identity": owner_identity, "locked_initial_row": locked, "initialized_store": initialized,
            "phase_snapshots": phase_snapshots, "measurements": measurements,
            "use_public_return": use_return, "corroboration_public_returns": {"target": target_return, "locked": locked_return},
            "corroboration_observer_intervals": {"target": [target_before_time, target_after_time], "locked": [locked_before_time, locked_after_time]},
            "transaction_witnesses": transaction_witnesses,
            "calls": calls, "connections": connections, "sql_trace": sql_trace, "profiles": profiles,
            "profile_counts": [{"phase": phase_name, "path": path, "function": name, "calls": count} for (phase_name, path, name), count in sorted(profile_counts.items())],
            "observer_failures": observer_failures, "logs": logs, "writer_lifecycle": writer_lifecycle,
            "closed_database_before": closed_before, "closed_database_after": closed_after, "closed_database_audit": closed_audit,
            "temporary_data_inventory_before_canonical_audit": data_inventory_before_audit,
            "temporary_data_inventory_after_canonical_audit": data_inventory_after_audit,
            "temporary_data_inventory_equal": data_inventory_before_audit == data_inventory_after_audit,
            "error_ring_final": final_error_ring, "error_disk_final": final_error_disk, "error_containment": error_containment,
            "actual_error_function_profile_counts": error_function_calls,
            "error_helper_execution_label_qualification": "Historical helper label is binding preservation; actual execution is established only by separately retained original-code counts during installed profile interval.",
            "network_attempts": network_attempts, "restored_bindings": restored_bindings,
            "remaining_runtime_module_connect_observer_aliases": remaining_connect_observer_aliases,
            "original_time_time_identity_preserved": time.time is original_time, "environment_restored": env_before == dict(os.environ),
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
    helper = load(helper_path, "g73_exact_containment_dependency")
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
                   "script_sha256": script_sha, "source_pins": PINS, "integrity": integrity, "accepted_protocol_sha256": PROTOCOL_SHA,
                   "helper_dependency": {"path": str(helper_path), "sha256": HELPER_SHA, "used": ["runtime_snapshot", "IsolatedErrorChannel"]},
                   "execution_boundary": "Actual direct DormancyScanner, ProvenanceErosion and BeliefPromoter with shared raw canonical owners. Normal boot wrapper is excluded under known G77; no boot-equivalent corroboration claim.",
                   "limits": ["Declared historical cohort ages are derived from measured setup time, not actual elapsed thirty-day observation.",
                              "No scheduler, retrieval method, wake/reanimation, real model, HTTP/native browser or host execution.",
                              "Original physical times, full rows, commits and diagnostics are retained; no full cross-run identity is assumed.",
                              "No freshness/reference policy, wrapper repair, production change or Gate0 advancement follows."]})
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, result)
    print(json.dumps({"output": str(output), "observations": len(result["measurements"]), "cohort": result["cohort"],
                      "scan_results": [item["scan_result"] for item in result["measurements"]],
                      "picked_ids": [[row["belief_id"] for row in item["picks"]] for item in result["measurements"]],
                      "corroboration_returns": result["corroboration_public_returns"],
                      "source_sha256": script_sha, "result_sha256": sha(output.read_bytes())}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

