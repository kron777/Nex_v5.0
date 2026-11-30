#!/usr/bin/env python3
"""Three actual SelfModel observations around one real Bonsai attendance.

Run against clean exact #505, with fresh destinations outside that checkout:
  python exp_selfmodel_two_status_actual_2026_11_30.py --code /tmp/exact505 \
    --workdir /tmp/new-two-status-evidence --output /tmp/new-results.json \
    --containment-helper /path/to/exp_chat_recent_query_failure_2026_11_30.py

Real canonical initialization, Readers/Writers, Bonsai, DynamicState and
SelfModel execute. A pass-through instance wrapper schedules one original
attend after the first status return in the middle observation. Stable-before
and stable-after observations retain the same objects. No clock patch,
fabricated status, HTTP/model call or stage builder is used. Writer workers
remain real. The schedule is deliberate, not an observed host thread race.
All original times/SQL ordering are retained in raw evidence.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import copy
from dataclasses import asdict
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import socket
import stat
import sys
import threading
import time

HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
HELPER_SHA = "1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7"
PINS = {'errors.py': '86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf', 'alpha.py': '6c959b36694a3c5e00a62931df7e729a3037e9a25e779df78667a59ef1132eee', 'keystone.py': '6c8698439c96685a4ffccc928b55f464416dfac53d8ddeaec9e547436e5f3ebd', 'substrate/__init__.py': '4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690', 'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b', 'substrate/db.py': '711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9', 'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824', 'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0', 'substrate/init_db.py': '6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d', 'substrate/source_kind.py': 'a77d79aeb6bb0e7e93ee24d1fce68c6890a54836f6aefcc708d3189a2235bd2c', 'substrate/blacklist_seeds.py': '766c82355c09725d11aa1435ceaf9d9ccfa1f1a1ce7011779965cd8b20974ba0', 'substrate/koan_seeds.py': '2ca0b4fb99a66b1ffb887c6d23c31b1367052fe48a988b021bc92951c6115458', 'theory_x/__init__.py': 'b6edf9936a6d2027dc8e48ad7a8086c3bbf84374aa64d026c55b3d0f45d18e1c', 'theory_x/stage2_dynamic/__init__.py': 'b6209f7bd69e68079e49fa3ac01c6bbcc6cb5eae7429ec06d077edeb495d8909', 'theory_x/stage2_dynamic/bonsai.py': '9c84e3be7c0431a5ad7e8e7b4c8dd6894b6ed307600975aefd9a05898f5d0eb4', 'theory_x/stage2_dynamic/membrane.py': 'f28f7d21015012cbc3abdfd524cc06c021121ade91106060e3ccb64334fdce51', 'theory_x/stage2_dynamic/pipeline.py': 'b1fc232cf582e25553f0a5609236f9dd6038cce5ac82b1291f6062d579119095', 'theory_x/stage2_dynamic/attention.py': '9409c1a68e6dccd9afcd5299a826bf3eadb7166fd6153780980b316a5480ebf2', 'theory_x/stage2_dynamic/crystallization.py': '06f98c1de3dc4fd099fc1dde253ab3759589fcac55597e032ac5939452b86e4c', 'theory_x/stage2_dynamic/consolidation.py': '639b8483395ae4130efbe2e911124ab70c747b0a1bc77f7cd0824e913f444bfa', 'theory_x/stage2_dynamic/emergent_drives.py': '1c91c6bc5a62bd68b68bdbc8655f77a22e07120b15ce84869887b93f1433b7ab', 'theory_x/stage4_membrane/__init__.py': 'cb78ad779502f2efd65ca693477127d1ecf85ac45d6f6b016900b32b547c4f77', 'theory_x/stage4_membrane/self_model.py': '73633c194b4c072cf2cf2a769c377996936cb3eada43a1ae69d67704064d283e', 'theory_x/stage4_membrane/classifier.py': 'b22e10d29a532e91242d34f2fa0e9bcc971a2d608a38f82e1f2128563c8b3053', 'theory_x/stage4_membrane/router.py': 'be8352b874c057dd557aa1e7478216ee68c6760c7e03968edcc264cbba8421e4', 'theory_x/stage4_membrane/behavioural_self_model.py': '294304763e83ae432a76226dd09413609f127c8fecea729abd646436e5b18289', 'theory_x/stage_world/__init__.py': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 'theory_x/stage_world/frozen_at_made.py': 'c81b00f0a0de422dd7b01843fa08fd648f67cd2b280ea6221bc65b04998e2377', 'gui/server.py': '9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735', 'theory_x/stage1_sense/internal/interoception.py': '5b28cab0b6102145ad0cbb44e87136316de8049f4e1c85d561467ad1c0909029', 'substrate/schema/beliefs.sql': 'aa19c2d6db070c2e78b86c8ddadfe6bd561382e093e5e4ef1388e96a4b541441', 'substrate/schema/conversations.sql': 'e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b', 'substrate/schema/dynamic.sql': 'bbe2b6e6f879f62043cf3220b2dd7d8e10161fff2c9634a7976371babbdb4c0a', 'substrate/schema/intel.sql': '1bf8f08896b1ef42545816e636eafbae67371a286f12310180dee95542c7435b', 'substrate/schema/probes.sql': 'b346c263bdef5838422837263dd60b6b1294a888450ad4c60b5810e7b76d4e63', 'substrate/schema/sense.sql': '0ec7741c6aa01105476abdf374c933f3f846dbfb3560154bc289d7a46772c126'}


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
    if isinstance(value, (list, tuple)):
        return [serialize(v) for v in value]
    if hasattr(value, "keys"):
        return {k: serialize(value[k]) for k in value.keys()}
    raise TypeError(type(value).__name__)


def path_snapshot(paths):
    output = {}
    for name in paths:
        p = Path(name)
        try:
            info = p.lstat()
        except FileNotFoundError:
            output[name] = {"kind": "absent"}
            continue
        if stat.S_ISLNK(info.st_mode):
            output[name] = {"kind": "symlink", "target": os.readlink(p)}
        elif stat.S_ISREG(info.st_mode):
            output[name] = {"kind": "file", "bytes": info.st_size, "sha256": sha(p.read_bytes())}
        else:
            output[name] = {"kind": "other", "mode": info.st_mode}
    return output


def named_external_paths(code):
    # Conservative named destinations from previously relevant app paths,
    # although this experiment imports neither server nor Interoception.
    result = set()
    for relative in ("gui/server.py", "theory_x/stage1_sense/internal/interoception.py"):
        for node in ast.walk(ast.parse((code / relative).read_text())):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith("/tmp/nex5"):
                result.add(node.value)
    return sorted(result)


def logical_store(readers):
    output = {}
    for db, reader in readers.items():
        tables = reader.read("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
        output[db] = {}
        for row in tables:
            name = row["name"]
            escaped = name.replace('"', '""')
            # Actual Reader calls. Sort row encodings only for a table's
            # logical content comparison; retain actual measured SQL returns.
            rows = serialize(reader.read('SELECT * FROM "' + escaped + '"'))
            output[db][name] = sorted(rows, key=lambda r: canonical(r))
    return output


def run(code, workdir, helper):
    import pytest
    current = {"phase": "imports", "case": None, "status_index": 0}
    io, calls, order, cases, network_attempts = [], [], [], [], []
    profile_counts = Counter()
    profiles_restored = False
    writers = {}
    bindings = []
    original_time = time.time
    env_before = dict(os.environ)
    threads_before = {t.ident: t for t in threading.enumerate()}

    with pytest.MonkeyPatch.context() as patch:
        for key in list(os.environ):
            if key.startswith(("NEX5_", "NEX_")):
                patch.delenv(key, raising=False)
        data = workdir / "data"
        data.mkdir()
        patch.setenv("NEX5_DATA_DIR", str(data))

        def forbidden_network(*args, **kwargs):
            network_attempts.append({"phase": current["phase"], "args": repr(args[1:]), "kwargs": repr(kwargs)})
            raise AssertionError("Unexpected Python socket connection")

        patch.setattr(socket.socket, "connect", forbidden_network)
        patch.setattr(socket.socket, "connect_ex", forbidden_network)
        patch.setattr(socket, "create_connection", forbidden_network)
        import errors as channel
        with helper.IsolatedErrorChannel(channel, workdir) as error_scope:
            import theory_x
            registry_before = list(theory_x._registered_nodes)
            from substrate import Reader, Writer, db_paths
            from substrate.init_db import init_all
            import theory_x.stage2_dynamic as dynamic_module
            import theory_x.stage2_dynamic.bonsai as bonsai_module
            import theory_x.stage2_dynamic.membrane as aperture_module
            import theory_x.stage2_dynamic.pipeline as pipeline_module
            import theory_x.stage4_membrane as membrane_module
            import theory_x.stage4_membrane.self_model as self_module
            from theory_x.stage4_membrane.classifier import _INSIDE_SOURCES

            methods = {
                "init_all": init_all,
                "Writer.__init__": Writer.__init__, "Writer.close": Writer.close,
                "Writer.write": Writer.write, "Writer.write_many": Writer.write_many,
                "Writer.submit": Writer.submit, "Writer._run": Writer._run,
                "BonsaiTree.init_tree": bonsai_module.BonsaiTree.init_tree,
                "BonsaiTree.snapshot": bonsai_module.BonsaiTree.snapshot,
                "BonsaiTree.attend": bonsai_module.BonsaiTree.attend,
                "DynamicState.status": dynamic_module.DynamicState.status,
                "SelfModel.snapshot": self_module.SelfModel.snapshot,
                "SelfModel.tick": self_module.SelfModel.tick,
                "SelfModel.state": self_module.SelfModel.state,
                "format_self_state": self_module.format_self_state,
                "build_dynamic": dynamic_module.build_dynamic,
                "build_membrane": membrane_module.build_membrane,
                "run_pipeline": pipeline_module.run_pipeline,
                "step_F": pipeline_module.step_F,
                "errors.record": channel.record,
                "errors._to_disk": channel._to_disk,
                "errors._disk_sink": channel._disk_sink,
            }
            codes = {method.__code__: name for name, method in methods.items()}
            source_calls = {name: {"path": str(Path(f.__code__.co_filename).relative_to(code)),
                                   "first_line": f.__code__.co_firstlineno} for name, f in methods.items()}
            detailed = {name for name in methods if not name.startswith("Writer.")}
            prior_profile, prior_thread_profile = sys.getprofile(), threading.getprofile()

            def profile(frame, event, arg):
                if event != "call" or frame.f_code not in codes:
                    return
                name = codes[frame.f_code]
                profile_counts[(current["phase"], name, threading.current_thread().name)] += 1
                if name in detailed:
                    caller = frame.f_back
                    calls.append({"phase": current["phase"], "method": name,
                                  "thread": threading.current_thread().name,
                                  "caller_name": caller.f_code.co_name if caller else None,
                                  "caller_file": str(Path(caller.f_code.co_filename).resolve()) if caller else None})

            threading.setprofile(profile)
            sys.setprofile(profile)
            try:
                current["phase"] = "canonical_initialization"
                init_all()
                paths = db_paths()
                assert all(Path(p).resolve().is_relative_to(data) for p in paths.values())
                current["phase"] = "canonical_handles"
                writers = {name: Writer(path, name=name) for name, path in paths.items()}
                readers = {name: Reader(path) for name, path in paths.items()}
                current["phase"] = "observer_initial_store"
                stores_before = logical_store(readers)
                assert len(stores_before["beliefs"]["beliefs"]) == 76
                assert stores_before["sense"]["sense_events"] == []
                assert stores_before["dynamic"]["pipeline_events"] == []
                current["phase"] = "construct_direct_state"
                tree = bonsai_module.BonsaiTree(sense_reader=readers["sense"])
                tree.init_tree()
                aperture = aperture_module.Membrane()
                dynamic = dynamic_module.DynamicState(tree, aperture, None, None, writers, readers)
                self_model = self_module.SelfModel(readers["sense"], readers["beliefs"], dynamic_state=dynamic)
                original_status = dynamic.status
                original_attend = tree.attend
                had_status = "status" in vars(dynamic)
                original_status_attribute = vars(dynamic).get("status")
                assert not had_status
                status_records, mutation_records = [], []
                identity = {
                    "self_model_dynamic_is_actual_dynamic": self_model._dynamic is dynamic,
                    "dynamic_tree_is_actual_tree": dynamic.tree is tree,
                    "tree_sense_is_self_model_sense": tree._sense_reader is self_model._sense is readers["sense"],
                    "self_model_beliefs_is_canonical": self_model._beliefs is readers["beliefs"],
                    "dynamic_readers_are_same_mapping": dynamic.readers is readers,
                    "dynamic_writers_are_same_mapping": dynamic.writers is writers,
                    "original_status_owner": original_status.__self__ is dynamic,
                    "original_attend_owner": original_attend.__self__ is tree,
                    "original_status_code": original_status.__func__ is dynamic_module.DynamicState.status,
                    "original_attend_code": original_attend.__func__ is bonsai_module.BonsaiTree.attend,
                }
                assert all(identity.values())

                def observed_io(db, method, original):
                    def wrapped(sql, params=()):
                        row = {"phase": current["phase"], "db": db, "method": method,
                               "sql": sql, "params": list(params)}
                        io.append(row)
                        result = original(sql, params)
                        row["result"] = serialize(result)
                        return result
                    return wrapped

                for db, reader in readers.items():
                    for method in ("read", "read_one"):
                        assert method not in vars(reader)
                        original = getattr(reader, method)
                        bindings.append((reader, method, original.__func__))
                        setattr(reader, method, observed_io(db, method, original))

                def observed_status():
                    caller = sys._getframe(1)
                    current["status_index"] += 1
                    index = current["status_index"]
                    order.append({"case": current["case"], "event": "status_enter", "index": index})
                    value = original_status()
                    record = {"case": current["case"], "index": index,
                              "caller_is_original_SelfModel_snapshot": caller.f_code is self_module.SelfModel.snapshot.__code__,
                              "returned": copy.deepcopy(value)}
                    status_records.append(record)
                    order.append({"case": current["case"], "event": "status_return", "index": index})
                    if current["case"] == "between_call_attendance" and index == 1:
                        node = tree.get("ai_research")
                        before = {**asdict(node), "focus_increment": node.focus_increment, "texture_increment": node.texture_increment}
                        order.append({"case": current["case"], "event": "attend_enter"})
                        returned = original_attend("ai_research", 1.0)
                        mutation_records.append({"case": current["case"], "branch_id": "ai_research", "magnitude": 1.0,
                                                 "before": before, "after": {**asdict(returned), "focus_increment": returned.focus_increment, "texture_increment": returned.texture_increment},
                                                 "same_node_object": returned is node,
                                                 "first_status_copy_retained": copy.deepcopy(record["returned"])})
                        order.append({"case": current["case"], "event": "attend_return"})
                    return value

                dynamic.status = observed_status
                try:
                    for label, expected in (("stable_before", (0, 0)), ("between_call_attendance", (0, 1)), ("stable_after", (1, 1))):
                        current.update(phase=label, case=label, status_index=0)
                        status_start, io_start, call_start = len(status_records), len(io), len(calls)
                        snapshot = self_model.snapshot()
                        text = self_module.format_self_state(snapshot)
                        captured = status_records[status_start:]
                        # These checks execute after snapshot returns, outside
                        # its separate broad exception handlers.
                        assert len(captured) == current["status_index"] == 2
                        assert all(r["caller_is_original_SelfModel_snapshot"] for r in captured)
                        assert [r["index"] for r in captured] == [1, 2]
                        for record in captured:
                            status = record["returned"]
                            assert status["total_branches"] == len(status["branches"]) == 10
                            assert status["active_branch_count"] == sum(b["focus_num"] > 0.05 for b in status["branches"])
                        assert snapshot["meta_awareness"] == {"pipeline_runs": captured[0]["returned"]["pipeline_runs"],
                            "active_branches": captured[0]["returned"]["active_branch_count"],
                            "consolidation_active": captured[0]["returned"]["consolidation_active"]}
                        second = captured[1]["returned"]
                        active = [b for b in second["branches"] if b["focus_num"] > 0.05]
                        hottest = max(active, key=lambda b: b["focus_num"]) if active else None
                        assert snapshot["attention"] == {"hottest_branch": hottest["branch_id"] if hottest else None,
                            "hottest_focus": hottest["focus_num"] if hottest else None,
                            "active_branch_count": len(active), "aggregate_texture": second["aggregate_texture"]}
                        assert (snapshot["meta_awareness"]["active_branches"], snapshot["attention"]["active_branch_count"]) == expected
                        case = {"case": label, "actual_status_returns": captured, "actual_snapshot": snapshot,
                                "formatted_text": text, "io": copy.deepcopy(io[io_start:]),
                                "source_calls": copy.deepcopy(calls[call_start:]), "error_ring": error_scope.events()}
                        assert len(case["io"]) == 5
                        assert [x["db"] for x in case["io"]] == ["sense"] * 4 + ["beliefs"]
                        assert all(x["result"] is None for x in case["io"][:4])
                        assert len(case["io"][4]["params"]) == len(set(case["io"][4]["params"])) == len(_INSIDE_SOURCES) == 13
                        assert set(case["io"][4]["params"]) == _INSIDE_SOURCES
                        assert case["error_ring"] == []
                        cases.append(case)
                finally:
                    if had_status:
                        dynamic.status = original_status_attribute
                    else:
                        delattr(dynamic, "status")
                status_restored = ("status" not in vars(dynamic) and dynamic.status.__func__ is original_status.__func__
                                   and dynamic.status.__self__ is original_status.__self__)
                assert status_restored
                assert len(mutation_records) == 1
                mutation = mutation_records[0]
                assert mutation["same_node_object"]
                assert mutation["before"]["focus_num"] == mutation["before"]["texture_num"] == 0.0
                assert mutation["after"]["focus_num"] == 0.1 and mutation["after"]["texture_num"] == 0.03
                assert mutation["before"]["focus_increment"] == "a" and mutation["after"]["focus_increment"] == "b"
                assert mutation["after"]["last_attended_at"] >= mutation["before"]["last_attended_at"]
                assert mutation["first_status_copy_retained"] == cases[1]["actual_status_returns"][0]["returned"]
                assert cases[1]["formatted_text"] == cases[2]["formatted_text"]
                assert "- Attention:" not in cases[0]["formatted_text"]
                assert "- Attention: hottest branch is ai_research (focus 0.10), 1 branches active" in cases[1]["formatted_text"]
                current["phase"] = "observer_final_state"
                final_tree = tree.snapshot()
                final_aperture = aperture.status()
                dynamic_started_at = dynamic._started_at
                cache_state = {"cache_is_none": self_model._snapshot_cache is None, "snapshot_ts": self_model._snapshot_ts}
                assert cache_state == {"cache_is_none": True, "snapshot_ts": 0.0}
                for reader, method, original_function in bindings:
                    delattr(reader, method)
                    assert getattr(reader, method).__func__ is original_function
                bindings.clear()
                current["phase"] = "observer_final_store"
                stores_after = logical_store(readers)
                assert stores_before == stores_after
                assert theory_x._registered_nodes == registry_before
            finally:
                current["phase"] = "close"
                close_receipts = []
                try:
                    for name, writer in writers.items():
                        start = time.monotonic()
                        writer.close()
                        close_receipts.append({"db": name, "elapsed_seconds": time.monotonic() - start,
                                               "worker_reference_cleared": writer._thread is None,
                                               "pending_requests": writer._queue.qsize()})
                    for reader, method, original_function in bindings:
                        delattr(reader, method)
                        assert getattr(reader, method).__func__ is original_function
                    bindings.clear()
                    events, disk = error_scope.events(), error_scope.observe_disk()
                finally:
                    sys.setprofile(prior_profile)
                    threading.setprofile(prior_thread_profile)
                    profiles_restored = sys.getprofile() is prior_profile and threading.getprofile() is prior_thread_profile
            assert all(r["worker_reference_cleared"] and r["pending_requests"] == 0 for r in close_receipts)
            assert profiles_restored
            assert not network_attempts
            assert events == [] and not disk["exists"] and disk["handler_count"] == 0
            assert time.time is original_time
            assert dynamic_module.time is bonsai_module.time is self_module.time is time
            totals = {name: sum(n for (phase, method, thread), n in profile_counts.items() if method == name) for name in methods}
            assert totals["init_all"] == 1
            assert totals["BonsaiTree.init_tree"] == totals["BonsaiTree.attend"] == 1
            assert totals["DynamicState.status"] == 6
            assert totals["BonsaiTree.snapshot"] == 7  # six in status; one explicit final observer
            assert totals["SelfModel.snapshot"] == totals["format_self_state"] == 3
            assert totals["Writer.__init__"] == totals["Writer.close"] == totals["Writer._run"] == 12
            assert all(totals[name] == 0 for name in ("SelfModel.tick", "SelfModel.state", "build_dynamic", "build_membrane", "run_pipeline", "step_F", "errors.record", "errors._to_disk", "errors._disk_sink"))
            assert all(phase == "canonical_initialization" for (phase, method, thread), n in profile_counts.items() if method in ("Writer.write", "Writer.write_many", "Writer.submit") and n)
            assert all(t.ident in threads_before for t in threading.enumerate())
            current["phase"] = "closed_store_readback"
            closed_stores = logical_store(readers)
            assert closed_stores == stores_before
            closed_files = {name: {"bytes": Path(path).stat().st_size, "sha256": sha(Path(path).read_bytes())} for name, path in paths.items()}
            imported_sources = {}
            for name, module in sorted(sys.modules.items()):
                filename = getattr(module, "__file__", None)
                if filename and Path(filename).resolve().is_relative_to(code) and Path(filename).suffix == ".py":
                    p = Path(filename).resolve()
                    imported_sources[str(p.relative_to(code))] = sha(p.read_bytes())
        error_receipt = copy.deepcopy(error_scope.receipt)
    assert dict(os.environ) == env_before
    return {"cases": cases, "mutation": mutation_records, "order": order,
            "source_call_inventory": source_calls, "source_profile_totals": totals,
            "source_profile_counts": [{"phase": p, "method": m, "thread": t, "count": n} for (p, m, t), n in sorted(profile_counts.items())],
            "all_source_call_records": calls, "all_measured_reader_calls": io,
            "object_ownership": identity, "dynamic_started_at": dynamic_started_at,
            "final_tree": final_tree, "final_aperture": final_aperture, "SelfModel_cache": cache_state,
            "canonical_logical_store_before": stores_before, "canonical_logical_store_after": stores_after,
            "closed_store_readback": closed_stores, "closed_database_files": closed_files,
            "close_receipts": close_receipts, "network_attempts": network_attempts,
            "error_ring_after_close": events, "contained_error_disk": disk, "error_scope": error_receipt,
            "legacy_error_helper_claim_scope": "The inherited execution label describes preserved original bindings. Separately, actual main/new-worker-thread code profiling observes zero calls to record/_to_disk/_disk_sink in this fixture.",
            "restoration": {"status_class_method_resolution": status_restored, "reader_instance_wrappers_removed": not bindings,
                            "profile_hooks": profiles_restored, "shared_time_function": time.time is original_time,
                            "environment": dict(os.environ) == env_before, "new_python_threads_absent": all(t.ident in threads_before for t in threading.enumerate())},
            "imported_runtime_python_sources": imported_sources,
            "construction": {"canonical_initialization": "Original init_all with all seed rows retained unchanged; six initializer Writers close, then six new canonical handles close after observations.",
                             "state": "Real BonsaiTree, Stage-2 Membrane, DynamicState and SelfModel; crystallizer/drive_detector/coherence_gate None because unused by status. Same actual canonical mappings throughout.",
                             "schedule": "One original BonsaiTree.attend('ai_research',1.0) after first original status return of middle snapshot, before the second. Original returned status is passed through unchanged; deep evidence copies precede mutation.",
                             "clock": "No clock substitutions. Seed/attend/snapshot timestamps, DynamicState start and integer uptime remain real and raw.",
                             "observer_scope": "15 measured SelfModel Reader calls, plus separate full logical store reads before/after/after close and one final explicit tree.snapshot. Canonical initializer operations are not part of the six status calls.",
                             "profile_scope": "Named original Python code entries on main thread and threads created after profiling starts, from canonical initialization through Writer cleanup. Not a universal I/O or native-thread audit.",
                             "network_guard_scope": "Named Python socket connect/connect_ex/create_connection entries only.",
                             "not_executed": "Stage builders, faculty/scheduler loops, pipeline selection/logging/increment, GUI, HTTP, model, SelfModel TTL tick/state."}}


def projection(result):
    cases = []
    for case in result["cases"]:
        statuses = []
        for record in case["actual_status_returns"]:
            value = copy.deepcopy(record["returned"])
            value.pop("uptime_seconds")
            for branch in value["branches"]:
                branch.pop("last_attended_at")
            statuses.append(value)
        snapshot = copy.deepcopy(case["actual_snapshot"])
        snapshot.pop("timestamp")
        cases.append({"case": case["case"], "statuses_without_clock_fields": statuses,
                      "snapshot_without_timestamp": snapshot, "formatted_text": case["formatted_text"]})
    return {"cases": cases, "source_profile_totals": result["source_profile_totals"],
            "same_middle_after_text": cases[1]["formatted_text"] == cases[2]["formatted_text"],
            "logical_stores_unchanged": result["canonical_logical_store_before"] == result["canonical_logical_store_after"] == result["closed_store_readback"],
            "object_ownership": result["object_ownership"], "restoration": result["restoration"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("code", "workdir", "output", "containment-helper"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    code, workdir, output = args.code.resolve(), args.workdir.resolve(), args.output.resolve()
    problem = None
    for label, original, path in (("output", args.output, output), ("workdir", args.workdir, workdir)):
        if path == code or path.is_relative_to(code):
            problem = label + "_inside_runtime"
            break
        if original.exists() or original.is_symlink() or path.exists():
            problem = label + "_already_exists_or_symlink"
            break
    if problem is None and (workdir == output or workdir.is_relative_to(output)):
        problem = "output_would_be_evidence_directory"
    if problem:
        print(json.dumps({"exitcode": 3, "abort_reason": "unsafe_output_or_workdir", "detail": problem}))
        return 3
    sys.dont_write_bytecode = True
    helper_path = args.containment_helper.resolve()
    assert sha(helper_path.read_bytes()) == HELPER_SHA
    helper = load(helper_path, "selfmodel_two_status_containment")
    assert helper.git(code, "rev-parse", "HEAD") == HEAD
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    assert PINS and {p: sha((code / p).read_bytes()) for p in PINS} == PINS
    script = Path(__file__).resolve()
    script_sha = sha(script.read_bytes())
    outside = named_external_paths(code)
    before, external_before = helper.runtime_snapshot(code), path_snapshot(outside)
    sys.path.insert(0, str(code))
    workdir.mkdir(parents=True, exist_ok=False)
    try:
        result = run(code, workdir, helper)
    finally:
        after, external_after = helper.runtime_snapshot(code), path_snapshot(outside)
        integrity = {"runtime_entry_count_including_ignored": len(before), "runtime_unchanged": before == after,
                     "runtime_before_sha256": sha(canonical(before)), "runtime_after_sha256": sha(canonical(after)),
                     "known_external_paths": outside, "external_before": external_before, "external_after": external_after,
                     "known_external_paths_unchanged": external_before == external_after}
        write_json(workdir / "integrity.json", integrity)
        assert before == after and external_before == external_after
    assert {p: sha((code / p).read_bytes()) for p in PINS} == PINS
    assert sha(script.read_bytes()) == script_sha and sha(helper_path.read_bytes()) == HELPER_SHA
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    selected = projection(result)
    result.update({"runtime_head": HEAD, "runtime_path": str(code), "source_pins": PINS,
                   "script_sha256": script_sha, "python_version": platform.python_version(), "integrity": integrity,
                   "helper_dependency": {"path": str(helper_path), "sha256": HELPER_SHA, "used": ["git", "runtime_snapshot", "IsolatedErrorChannel"]},
                   "semantic_comparison": {"projection": selected, "sha256": sha(canonical(selected)),
                       "scope": "Explicit projection only. Original timestamps, integer uptime, source-IN SQL ordering, full stores, file hashes, cleanup times and paths remain in raw evidence for separate validation; no full-receipt identity claim."},
                   "limits": ["Three deliberately scheduled observations on one initialized temporary state, not a measured host race or frequency.",
                              "Two individually consistent count projections can belong to different moments; no cross-field atomicity contract or remedy is assumed.",
                              "Direct actual SelfModel/formatter only. No HTTP/model uptake, native GUI or pipeline/background execution.",
                              "The formatter omits meta-awareness; a mixed structured result does not establish contradictory expressed text.",
                              "No production change, new defect designation, authority change or Gate0 conclusion."]})
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, result)
    print(json.dumps({"output": str(output), "cases": len(result["cases"]),
                      "counts": [[c["actual_snapshot"]["meta_awareness"]["active_branches"], c["actual_snapshot"]["attention"]["active_branch_count"]] for c in result["cases"]],
                      "status_calls": result["source_profile_totals"]["DynamicState.status"],
                      "attend_calls": result["source_profile_totals"]["BonsaiTree.attend"],
                      "semantic_sha256": result["semantic_comparison"]["sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
