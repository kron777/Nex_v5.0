"""Actual three-tick CounterfactualNode empty-retrieval selection characterization.

Original PM/SelfNarrative/TimeFetch/CN and canonical temporary data; no repair.
The source protocol is prospective until this driver successfully completes.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import contextlib
import copy
import hashlib
import importlib.util
import inspect
import io as io_module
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
PINS = {'errors.py': '86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf', 'alpha.py': '6c959b36694a3c5e00a62931df7e729a3037e9a25e779df78667a59ef1132eee', 'keystone.py': '6c8698439c96685a4ffccc928b55f464416dfac53d8ddeaec9e547436e5f3ebd', 'substrate/__init__.py': '4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690', 'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b', 'substrate/db.py': '711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9', 'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824', 'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0', 'substrate/init_db.py': '6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d', 'substrate/source_kind.py': 'a77d79aeb6bb0e7e93ee24d1fce68c6890a54836f6aefcc708d3189a2235bd2c', 'substrate/blacklist_seeds.py': '766c82355c09725d11aa1435ceaf9d9ccfa1f1a1ce7011779965cd8b20974ba0', 'substrate/koan_seeds.py': '2ca0b4fb99a66b1ffb887c6d23c31b1367052fe48a988b021bc92951c6115458', 'theory_x/__init__.py': 'b6edf9936a6d2027dc8e48ad7a8086c3bbf84374aa64d026c55b3d0f45d18e1c', 'theory_x/stage_counterfactual/__init__.py': '7305b18e5aa627da5f7a823606f7c85a82f13f273d2cad33e0456ae5ae3b2276', 'theory_x/stage_counterfactual/counterfactual_node.py': '5cbc770b3045346d1e78f7a3b18c0fc1ffbbc5a12d22561491237033ba2312e9', 'theory_x/stage7_sustained/__init__.py': 'c8bb8b9f45640563597a9910786dd9fa52cd3df5267b19fecc161605fa723c46', 'theory_x/stage7_sustained/problem_memory.py': '63016aa3dfc0e57eb6463311d8944ab1c7502b69561c32d48168b77abb6f9cb3', 'theory_x/stage_self_narrative/__init__.py': '8d8f0cbb1698fbd2db64d8522e92fa80cd19dcfea3c108e4e63a666834a2fbf7', 'theory_x/stage_self_narrative/self_narrative.py': '7dfe3adbc9e98627a1ddc8dfa8c7b97a06c13ee5f171633bc28fe4e2a4c155f2', 'theory_x/stage_throw_net/__init__.py': 'bab7fddc7c23afde489412ca616d9894aa149efc10eeec95a2431662dc6c05e5', 'theory_x/stage_throw_net/time_fetch.py': '32fb33742d3d9eeb24c5b8cf54f016a6529674f1bd7167e3661a4a69c0832919', 'theory_x/stage_throw_net/refinement_engine.py': '5257190accb297129501c7aa523623e91ec6a1583e0c139e331f13aadf4d222d', 'theory_x/stage_throw_net/trigger_detector.py': '5ecbbfcfa47c7cb280e52e79b52b0522d66c6a9dd366301ba88d9de81e9a302f', 'theory_x/stage_throw_net/throw_net_engine.py': 'e391f1508afcd70fccd9c58fc3c592fbef8fa65432bfd596504da333434f5139', 'theory_x/stage_throw_net/monitor.py': 'db87d1026b1cd81e462ffb4a37cf7c867cac631e269cff0e6a1a3f4cf030640e', 'theory_x/stage_throw_net/voice_engine.py': '0b8c2747ed2482e936530d5ecdc9a152aa9ee99de4acb2eb7e0eb1bf38ab4ecf', 'theory_x/stage_gate/coherence_gate.py': '5a019236138059d6189c16e2050ee9ac930491c1c66e819b02c81d6a662523e2', 'theory_x/tag_protocol/__init__.py': 'dc0f0935f9598d0d1f388a3e232d0324b6361f53e485109b288a940141d63b46', 'theory_x/tag_protocol/tag_ops.py': '65a2ecea39de0da45fd3cd27860e20de67e2fb914f4274fe2aa1c54a36d2fead', 'theory_x/tag_protocol/writer_wrapper.py': 'd922c511fa4357629525944b71bd6bada5ee7a5f1b127aa695f36c88269f3986', 'gui/server.py': '9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735', 'theory_x/stage1_sense/internal/interoception.py': '5b28cab0b6102145ad0cbb44e87136316de8049f4e1c85d561467ad1c0909029', 'substrate/schema/beliefs.sql': 'aa19c2d6db070c2e78b86c8ddadfe6bd561382e093e5e4ef1388e96a4b541441', 'substrate/schema/conversations.sql': 'e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b', 'substrate/schema/dynamic.sql': 'bbe2b6e6f879f62043cf3220b2dd7d8e10161fff2c9634a7976371babbdb4c0a', 'substrate/schema/intel.sql': '1bf8f08896b1ef42545816e636eafbae67371a286f12310180dee95542c7435b', 'substrate/schema/probes.sql': 'b346c263bdef5838422837263dd60b6b1294a888450ad4c60b5810e7b76d4e63', 'substrate/schema/sense.sql': '0ec7741c6aa01105476abdf374c933f3f846dbfb3560154bc289d7a46772c126'}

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


SELECTION_SQL = ("SELECT id, title, description, created_at, tags FROM open_problems "
                 "WHERE state = 'open' ORDER BY last_touched_at ASC LIMIT 1")


def run(code, workdir, helper):
    import pytest
    phase = {"name": "imports"}
    calls, measured_io, cases, network_attempts = [], [], [], []
    profile_counts = Counter()
    pending = {}
    bindings = []
    writers = {}
    original_time = time.time
    env_before = dict(os.environ)
    threads_before = {t.ident for t in threading.enumerate()}
    stderr = io_module.StringIO()
    prior_profile, prior_thread_profile = sys.getprofile(), threading.getprofile()
    profiles_restored = False

    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stderr(stderr):
        for key in list(os.environ):
            if key.startswith(("NEX5_", "NEX_")):
                patch.delenv(key, raising=False)
        data = workdir / "data"
        data.mkdir()
        patch.setenv("NEX5_DATA_DIR", str(data))

        def forbidden_network(*args, **kwargs):
            network_attempts.append({"phase": phase["name"], "args": repr(args[1:]), "kwargs": repr(kwargs)})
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
            import theory_x.stage7_sustained.problem_memory as pm_module
            import theory_x.stage_self_narrative.self_narrative as narrative_module
            import theory_x.stage_counterfactual.counterfactual_node as cn_module
            import theory_x.stage_throw_net.time_fetch as tf_module
            from theory_x.stage_throw_net.refinement_engine import RefinementEngine
            from theory_x.stage_gate.coherence_gate import CoherenceGate
            import theory_x.tag_protocol as tag_module
            from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter

            methods = {
                "init_all": init_all, "Writer.__init__": Writer.__init__,
                "Writer.close": Writer.close, "Writer.write": Writer.write,
                "Writer.write_many": Writer.write_many, "Writer.submit": Writer.submit,
                "Writer._run": Writer._run, "Reader.read": Reader.read,
                "Reader.read_one": Reader.read_one,
                "TaggingBeliefWriter.__init__": TaggingBeliefWriter.__init__,
                "TaggingBeliefWriter.write": TaggingBeliefWriter.write,
                "ProblemMemory.open": pm_module.ProblemMemory.open,
                "ProblemMemory.touch": pm_module.ProblemMemory.touch,
                "ProblemMemory.observe": pm_module.ProblemMemory.observe,
                "ProblemMemory.update_plan": pm_module.ProblemMemory.update_plan,
                "ProblemMemory.close": pm_module.ProblemMemory.close,
                "ProblemMemory.decay": pm_module.ProblemMemory.decay,
                "ProblemMemory.tick": pm_module.ProblemMemory.tick,
                "SelfNarrative.write_narrative": narrative_module.SelfNarrative.write_narrative,
                "SelfNarrative.tick": narrative_module.SelfNarrative.tick,
                "tag_protocol.generate": tag_module.generate,
                "CounterfactualNode.tick": cn_module.CounterfactualNode.tick,
                "CounterfactualNode._process_one": cn_module.CounterfactualNode._process_one,
                "CounterfactualNode.state": cn_module.CounterfactualNode.state,
                "CounterfactualNode._insert_belief": cn_module.CounterfactualNode._insert_belief,
                "CounterfactualNode._maybe_promote": cn_module.CounterfactualNode._maybe_promote,
                "CounterfactualNode.start_loop": cn_module.CounterfactualNode.start_loop,
                "_constraint_from_problem": cn_module._constraint_from_problem,
                "TimeFetch.fetch_from_beliefs": tf_module.TimeFetch.fetch_from_beliefs,
                "TimeFetch._extract_keywords": tf_module.TimeFetch._extract_keywords,
                "TimeFetch.fetch_from_problems": tf_module.TimeFetch.fetch_from_problems,
                "TimeFetch.run": tf_module.TimeFetch.run,
                "RefinementEngine.run": RefinementEngine.run,
                "RefinementEngine.score": RefinementEngine.score,
                "CoherenceGate.check": CoherenceGate.check,
                "errors.record": channel.record, "errors._to_disk": channel._to_disk,
                "errors._disk_sink": channel._disk_sink,
            }
            codes = {fn.__code__: name for name, fn in methods.items()}
            source_calls = {name: {"path": str(Path(fn.__code__.co_filename).relative_to(code)),
                                   "first_line": fn.__code__.co_firstlineno}
                            for name, fn in methods.items()}
            detailed = {name for name in methods if not name.startswith(("Writer.", "Reader."))}

            def profile(frame, event, arg):
                name = codes.get(frame.f_code)
                if name is None:
                    return
                if event == "call":
                    profile_counts[(phase["name"], name, threading.current_thread().name)] += 1
                    if name in detailed:
                        caller = frame.f_back
                        entry = {"phase": phase["name"], "method": name,
                                 "thread": threading.current_thread().name,
                                 "caller_name": caller.f_code.co_name if caller else None,
                                 "caller_file": str(Path(caller.f_code.co_filename).resolve()) if caller else None,
                                 "arguments": {k: serialize(frame.f_locals[k]) for k in
                                               ("title", "description", "problem_id", "constraint", "limit",
                                                "observation", "content", "trigger", "source_id", "problem")
                                               if k in frame.f_locals}, "returned": False}
                        calls.append(entry)
                        pending[id(frame)] = entry
                elif event == "return" and id(frame) in pending:
                    entry = pending.pop(id(frame))
                    entry["returned"] = True
                    entry["result"] = serialize(arg)

            def observe_io(owner, db_name, method_name):
                assert method_name not in vars(owner)
                original = getattr(owner, method_name)

                def observed(sql, params=()):
                    caller = inspect.currentframe().f_back
                    entry = {"phase": phase["name"], "db": db_name,
                             "method": method_name, "sql": sql, "params": serialize(params),
                             "caller_name": caller.f_code.co_name,
                             "caller_file": str(Path(caller.f_code.co_filename).resolve()),
                             "returned": False, "exception": None}
                    if not phase["name"].startswith("observer_store"):
                        measured_io.append(entry)
                    try:
                        result = original(sql, params)
                    except BaseException as exc:
                        entry["exception"] = {"type": type(exc).__name__, "message": str(exc)}
                        raise
                    entry["returned"] = True
                    entry["result"] = serialize(result)
                    return result

                setattr(owner, method_name, observed)
                bindings.append((owner, method_name, original.__func__))

            def problem_rows():
                return serialize(readers["conversations"].read("SELECT * FROM open_problems ORDER BY id"))

            threading.setprofile(profile)
            sys.setprofile(profile)
            try:
                phase["name"] = "canonical_initialization"
                init_all()
                paths = db_paths()
                assert all(Path(p).resolve().is_relative_to(data) for p in paths.values())
                phase["name"] = "canonical_handles"
                writers = {name: Writer(path, name=name) for name, path in paths.items()}
                canonical_writers = dict(writers)
                raw_beliefs_writer = writers["beliefs"]
                writers["beliefs"] = TaggingBeliefWriter(raw_beliefs_writer)
                readers = {name: Reader(path) for name, path in paths.items()}
                phase["name"] = "observer_store_initial"
                initial_store = logical_store(readers)
                assert initial_store["conversations"]["open_problems"] == []
                assert initial_store["conversations"]["narrative_log"] == []
                assert len(initial_store["beliefs"]["beliefs"]) == 76
                phase["name"] = "construct_direct_components"
                narrative = narrative_module.SelfNarrative(writers["conversations"], readers["conversations"])
                memory = pm_module.ProblemMemory(writers["conversations"], readers["conversations"], self_narrative=narrative)
                fetch = tf_module.TimeFetch(readers["beliefs"], memory)
                refinement = RefinementEngine(readers["beliefs"])
                node = cn_module.CounterfactualNode(readers["beliefs"], writers["beliefs"],
                                                   readers["conversations"], writers["conversations"],
                                                   None, fetch, refinement)
                identity = {
                    "memory_writer_is_shared": memory._writer is writers["conversations"],
                    "memory_reader_is_shared": memory._reader is readers["conversations"],
                    "narrative_writer_is_shared": narrative._writer is writers["conversations"],
                    "narrative_reader_is_shared": narrative._reader is readers["conversations"],
                    "memory_narrative_is_actual": memory._self_narrative is narrative,
                    "fetch_memory_is_actual": fetch._problem_memory is memory,
                    "fetch_beliefs_reader_is_shared": fetch._reader is readers["beliefs"],
                    "refinement_beliefs_reader_is_shared": refinement._reader is readers["beliefs"],
                    "node_fetch_is_actual": node._time_fetch is fetch,
                    "node_refinement_is_actual": node._refinement_engine is refinement,
                    "node_conversations_reader_is_shared": node._conversations_reader is readers["conversations"],
                    "node_conversations_writer_is_shared": node._conversations_writer is writers["conversations"],
                    "node_beliefs_reader_is_shared": node._beliefs_reader is readers["beliefs"],
                    "node_beliefs_writer_is_shared": node._beliefs_writer is writers["beliefs"],
                    "beliefs_tag_wrapper_has_actual_canonical_inner": writers["beliefs"]._inner is raw_beliefs_writer,
                    "unused_gate_is_none": node._gate is None,
                }
                assert all(identity.values())
                for name, reader in readers.items():
                    observe_io(reader, name, "read")
                for name, writer in writers.items():
                    observe_io(writer, name, "write")
                phase["name"] = "open_A"
                a_id = memory.open("nexg51alphaz", "nexg51emptyaz")
                phase["name"] = "open_B"
                b_id = memory.open("nexg51betaz", "nexg51emptybz")
                assert isinstance(a_id, int) and isinstance(b_id, int) and a_id != b_id
                phase["name"] = "observer_after_open"
                opened = problem_rows()
                assert len(opened) == 2
                by_id = {r["id"]: r for r in opened}
                a, b = by_id[a_id], by_id[b_id]
                assert a["last_touched_at"] < b["last_touched_at"], "Nondiscriminating real timestamp ordering"
                assert all(r["state"] == "open" and r["created_at"] == r["last_touched_at"] for r in opened)
                assert a["title"] == "nexg51alphaz" and a["description"] == "nexg51emptyaz"
                assert b["title"] == "nexg51betaz" and b["description"] == "nexg51emptybz"
                for label, row in (("A", a), ("B", b)):
                    generated = [c for c in calls if c["phase"] == "open_"+label and c["method"] == "tag_protocol.generate"]
                    assert len(generated) == 1 and generated[0]["returned"]
                    assert generated[0]["result"] == json.loads(row["tags"])
                    assert generated[0]["result"] == [row["title"], row["description"]]
                narrative_rows = serialize(readers["conversations"].read("SELECT * FROM narrative_log ORDER BY id"))
                assert len(narrative_rows) == 2
                for n, row in zip(narrative_rows, opened):
                    assert n["trigger"] == "problem_opened" and n["source_id"] == row["id"]
                    assert n["content"] == "Beginning to track open problem: '"+row["title"]+"'"
                    assert n["created_at"] >= row["created_at"]
                assert "open_problems tag gen failed:" not in stderr.getvalue()
                phase["name"] = "observer_eligibility"
                eligibility = []
                for label, row in (("A", a), ("B", b)):
                    constraint = (row["title"]+" "+row["description"][:120]).strip()
                    keywords = fetch._extract_keywords(constraint, min_len=3)
                    assert keywords == [row["title"], row["description"]]
                    conditions = " OR ".join("LOWER(content) LIKE ?" for _ in keywords)
                    params = tuple("%"+word+"%" for word in keywords)
                    sql = "SELECT id, content, confidence FROM beliefs WHERE confidence > 0.4 AND LENGTH(content) > 30 AND ("+conditions+") ORDER BY id"
                    rows = serialize(readers["beliefs"].read(sql, params))
                    assert rows == []
                    eligibility.append({"label": label, "problem_id": row["id"], "constraint": constraint,
                                        "keywords": keywords, "sql": sql, "params": list(params), "rows": rows})
                phase["name"] = "observer_store_after_open"
                after_open_store = logical_store(readers)
                restored_initial = copy.deepcopy(after_open_store)
                restored_initial["conversations"]["open_problems"] = []
                restored_initial["conversations"]["narrative_log"] = []
                initial_sequence = initial_store["conversations"]["sqlite_sequence"]
                sequence = restored_initial["conversations"]["sqlite_sequence"]
                added_sequence = [row for row in sequence if row not in initial_sequence]
                assert sorted(added_sequence, key=lambda r: r["name"]) == [
                    {"name": "narrative_log", "seq": 2}, {"name": "open_problems", "seq": 2}]
                restored_initial["conversations"]["sqlite_sequence"] = initial_sequence
                assert restored_initial == initial_store

                def tick_case(label, expected_id, expected_number):
                    phase["name"] = "observer_before_"+label
                    before_rows = problem_rows()
                    io_start, call_start = len(measured_io), len(calls)
                    phase["name"] = label
                    actual_state = node.tick()
                    actual_io = copy.deepcopy(measured_io[io_start:])
                    actual_calls = copy.deepcopy(calls[call_start:])
                    phase["name"] = "observer_after_"+label
                    after_rows = problem_rows()
                    assert before_rows == after_rows
                    assert len(actual_io) == 2 and all(x["returned"] and x["exception"] is None for x in actual_io)
                    select, lookup = actual_io
                    assert select["method"] == "read" and select["db"] == "conversations"
                    assert select["sql"] == SELECTION_SQL and select["params"] == []
                    assert select["caller_name"] == "_process_one" and len(select["result"]) == 1
                    selected = select["result"][0]
                    assert selected["id"] == expected_id
                    assert lookup["method"] == "read" and lookup["db"] == "beliefs"
                    assert lookup["caller_name"] == "fetch_from_beliefs" and lookup["result"] == []
                    expected_constraint = (selected["title"]+" "+selected["description"][:120]).strip()
                    fetch_calls = [x for x in actual_calls if x["method"] == "TimeFetch.fetch_from_beliefs"]
                    assert len(fetch_calls) == 1 and fetch_calls[0]["returned"] and fetch_calls[0]["result"] == []
                    assert fetch_calls[0]["arguments"] == {"constraint": expected_constraint, "limit": 10}
                    assert lookup["sql"] == ("SELECT id, content, branch_id, confidence, reinforce_count FROM beliefs "
                        "WHERE confidence > 0.4 AND LENGTH(content) > 30 AND (LOWER(content) LIKE ? OR LOWER(content) LIKE ?) "
                        "ORDER BY confidence DESC, reinforce_count DESC LIMIT ?")
                    assert lookup["params"] == ["%"+selected["title"]+"%", "%"+selected["description"]+"%", 10]
                    assert actual_state == {"name": "counterfactual_node", "tick_count": expected_number,
                        "problems_processed": 0, "candidates_accepted": 0, "promotions_total": 0, "interval_seconds": 300.0}
                    assert node._thread is None and node._stop is None
                    assert error_scope.events() == []
                    record = {"case": label, "rows_before": before_rows, "rows_after": after_rows,
                              "selected_problem_id": expected_id, "returned_node_state": actual_state,
                              "production_io": actual_io, "production_calls": actual_calls,
                              "error_ring_after": error_scope.events()}
                    cases.append(record)
                    return record

                tick_case("first_tick", a_id, 1)
                tick_case("repeated_tick", a_id, 2)
                phase["name"] = "observer_before_touch"
                before_touch = problem_rows()
                io_start = len(measured_io)
                phase["name"] = "external_touch_control"
                touch_return = memory.touch(a_id)
                touch_io = copy.deepcopy(measured_io[io_start:])
                phase["name"] = "observer_after_touch"
                after_touch = problem_rows()
                changed_a = next(row for row in after_touch if row["id"] == a_id)
                unchanged_b = next(row for row in after_touch if row["id"] == b_id)
                assert unchanged_b == b
                assert changed_a["last_touched_at"] > b["last_touched_at"], "Nondiscriminating actual touch timestamp"
                expected_a = {**a, "last_touched_at": changed_a["last_touched_at"]}
                assert changed_a == expected_a and touch_return is None
                assert len(touch_io) == 1 and touch_io[0]["method"] == "write" and touch_io[0]["db"] == "conversations"
                assert touch_io[0]["sql"] == "UPDATE open_problems SET last_touched_at = ? WHERE id = ?"
                assert touch_io[0]["params"] == [changed_a["last_touched_at"], a_id]
                assert touch_io[0]["returned"] and touch_io[0]["exception"] is None
                tick_case("after_touch_tick", b_id, 3)
                touch = {"problem_id": a_id, "returned": touch_return, "rows_before": before_touch,
                         "rows_after": after_touch, "production_io": touch_io,
                         "initial_a_lt_b": a["last_touched_at"] < b["last_touched_at"],
                         "touched_a_gt_b": changed_a["last_touched_at"] > b["last_touched_at"]}
                phase["name"] = "observer_store_final"
                final_store = logical_store(readers)
                expected_final = copy.deepcopy(after_open_store)
                expected_final["conversations"]["open_problems"] = sorted(after_touch, key=canonical)
                assert final_store == expected_final
                assert all(x["returned"] and x["exception"] is None for x in measured_io)
                assert theory_x._registered_nodes == registry_before
            finally:
                phase["name"] = "close"
                close_receipts = []
                close_errors = []
                try:
                    for owner, name, original_function in bindings:
                        try:
                            delattr(owner, name)
                            assert getattr(owner, name).__func__ is original_function
                        except BaseException as exc:
                            close_errors.append({"operation": "restore_"+name, "type": type(exc).__name__, "message": str(exc)})
                    bindings.clear()
                    for name, writer in writers.items():
                        started = time.monotonic()
                        try:
                            writer.close()
                            canonical_writer = canonical_writers[name]
                            close_receipts.append({"db": name, "elapsed_seconds": time.monotonic()-started,
                                                   "worker_reference_cleared": canonical_writer._thread is None,
                                                   "pending_requests": canonical_writer._queue.qsize()})
                        except BaseException as exc:
                            close_errors.append({"db": name, "type": type(exc).__name__, "message": str(exc)})
                    events, disk = error_scope.events(), error_scope.observe_disk()
                finally:
                    sys.setprofile(prior_profile)
                    threading.setprofile(prior_thread_profile)
                    profiles_restored = sys.getprofile() is prior_profile and threading.getprofile() is prior_thread_profile
            assert profiles_restored and not pending
            assert close_errors == [], close_errors
            assert all(x["worker_reference_cleared"] and x["pending_requests"] == 0 for x in close_receipts)
            assert not network_attempts and events == [] and not disk["exists"] and disk["handler_count"] == 0
            assert "open_problems tag gen failed:" not in stderr.getvalue()
            assert time.time is original_time and pm_module.time is narrative_module.time is cn_module.time is tf_module.time is time
            totals = {name: sum(n for (p, m, t), n in profile_counts.items() if m == name) for name in methods}
            for name, count in {"init_all": 1, "ProblemMemory.open": 2, "ProblemMemory.touch": 1,
                                "SelfNarrative.write_narrative": 2, "tag_protocol.generate": 2,
                                "CounterfactualNode.tick": 3, "CounterfactualNode._process_one": 3,
                                "CounterfactualNode.state": 3, "_constraint_from_problem": 3,
                                "TimeFetch.fetch_from_beliefs": 3, "TimeFetch._extract_keywords": 5}.items():
                assert totals[name] == count, (name, totals[name], count)
            assert totals["TaggingBeliefWriter.__init__"] == 1 and totals["TaggingBeliefWriter.write"] == 0
            assert totals["Writer.__init__"] == totals["Writer.close"] == totals["Writer._run"] == 12
            zero_calls = ("ProblemMemory.observe", "ProblemMemory.update_plan", "ProblemMemory.close",
                          "ProblemMemory.decay", "ProblemMemory.tick", "SelfNarrative.tick",
                          "CounterfactualNode._insert_belief", "CounterfactualNode._maybe_promote",
                          "CounterfactualNode.start_loop", "TimeFetch.fetch_from_problems", "TimeFetch.run",
                          "RefinementEngine.run", "RefinementEngine.score", "CoherenceGate.check",
                          "errors.record", "errors._to_disk", "errors._disk_sink")
            assert all(totals[name] == 0 for name in zero_calls)
            write_io = [x for x in measured_io if x["method"] == "write"]
            assert len(write_io) == 5 and all(x["db"] == "conversations" for x in write_io)
            assert [x["phase"] for x in write_io] == ["open_A", "open_A", "open_B", "open_B", "external_touch_control"]
            assert all(t.ident in threads_before for t in threading.enumerate())
            phase["name"] = "closed_store_readback"
            closed_files_before = {name: {"bytes": Path(path).stat().st_size, "sha256": sha(Path(path).read_bytes())} for name, path in paths.items()}
            closed_store = logical_store(readers)
            closed_files_after = {name: {"bytes": Path(path).stat().st_size, "sha256": sha(Path(path).read_bytes())} for name, path in paths.items()}
            assert closed_store == final_store and closed_files_before == closed_files_after
            imported_sources = {}
            for name, module in sorted(sys.modules.items()):
                filename = getattr(module, "__file__", None)
                if filename and Path(filename).resolve().is_relative_to(code) and Path(filename).suffix == ".py":
                    path = Path(filename).resolve()
                    imported_sources[str(path.relative_to(code))] = sha(path.read_bytes())
        error_receipt = copy.deepcopy(error_scope.receipt)
    assert dict(os.environ) == env_before
    return {"cases": cases, "problem_ids": {"A": a_id, "B": b_id}, "open_rows": opened,
            "open_narrative_rows": narrative_rows, "initial_eligibility_observations": eligibility,
            "touch_control": touch, "source_call_inventory": source_calls,
            "source_profile_totals": totals, "source_profile_counts": [
                {"phase": p, "method": m, "thread": t, "count": n} for (p,m,t),n in sorted(profile_counts.items())],
            "all_source_call_records": calls, "all_measured_io": measured_io,
            "object_ownership": identity, "canonical_logical_store_initial": initial_store,
            "canonical_logical_store_after_open": after_open_store,
            "canonical_logical_store_final": final_store, "closed_store_readback": closed_store,
            "closed_database_files_before_readback": closed_files_before,
            "closed_database_files_after_readback": closed_files_after,
            "close_receipts": close_receipts, "network_attempts": network_attempts,
            "stderr_text": stderr.getvalue(), "error_ring_after_close": events,
            "contained_error_disk": disk, "error_scope": error_receipt,
            "legacy_error_helper_claim_scope": "Inherited original-code label means preserved bindings. Named actual Python profiling separately observes zero record/_to_disk/_disk_sink calls in this run.",
            "restoration": {"instance_io_wrappers_removed": not bindings, "profile_hooks": profiles_restored,
                            "shared_time_function": time.time is original_time, "environment": dict(os.environ) == env_before,
                            "new_python_threads_absent": all(t.ident in threads_before for t in threading.enumerate())},
            "imported_runtime_python_sources": imported_sources,
            "construction": {"canonical_initialization": "Original init_all with 76 seed beliefs retained; six initializer Writers and six actual experiment Writers drain and close.",
                             "objects": "Real PM, SelfNarrative, TimeFetch, RefinementEngine and CounterfactualNode over shared canonical owners. Actual boot-like TaggingBeliefWriter wraps the beliefs Writer and receives zero writes. Gate=None is explicitly unused by healthy-empty retrieval.",
                             "schedule": "Two original opens, two actual narrative hooks, three manual original ticks and one original PM.touch after tick2 completes. No time patch, loop startup, direct problem-row insert or fabricated candidate result.",
                             "observers": "Full logical-store reads before/after opens, final and closed; independent eligibility Reader reads; complete row reads around actions. Those phases are separate from six actual tick Reader calls and five actual producer writes.",
                             "profile_scope": "Named original Python code entries on main thread/new Python threads, canonical initialization through close; not universal native I/O monitoring.",
                             "network_guard_scope": "Named Python socket connect/connect_ex/create_connection entries only.",
                             "not_executed": "Fountain, HTTP/model/native GUI, background scheduler/faculty loops, refinement/Gate/candidate insertion/promotion branches, PM lifecycle alternatives."}}


def projection(result):
    return {"selected_problem_ids": [c["selected_problem_id"] for c in result["cases"]],
            "problem_ids": result["problem_ids"],
            "tick_states": [c["returned_node_state"] for c in result["cases"]],
            "all_ticks_preserve_rows": all(c["rows_before"] == c["rows_after"] for c in result["cases"]),
            "healthy_empty_tick_reads": all(c["production_io"][1]["result"] == [] and c["production_io"][1]["exception"] is None for c in result["cases"]),
            "initial_a_lt_b": result["touch_control"]["initial_a_lt_b"],
            "touched_a_gt_b": result["touch_control"]["touched_a_gt_b"],
            "source_profile_totals": result["source_profile_totals"],
            "object_ownership": result["object_ownership"], "restoration": result["restoration"],
            "narrative_identities": [{k:r[k] for k in ("id", "trigger", "source_id", "content")} for r in result["open_narrative_rows"]],
            "post_close_store_equal": result["canonical_logical_store_final"] == result["closed_store_readback"],
            "error_ring_empty": result["error_ring_after_close"] == []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("code", "workdir", "output", "containment-helper"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    code, workdir, output = args.code.resolve(), args.workdir.resolve(), args.output.resolve()
    problem = None
    for label, original, path in (("output",args.output,output),("workdir",args.workdir,workdir)):
        if path == code or path.is_relative_to(code):
            problem = label+"_inside_runtime"
            break
        if original.exists() or original.is_symlink() or path.exists():
            problem = label+"_already_exists_or_symlink"
            break
    if problem is None and (workdir == output or workdir.is_relative_to(output)):
        problem = "output_would_be_evidence_directory"
    if problem:
        print(json.dumps({"exitcode":3,"abort_reason":"unsafe_output_or_workdir","detail":problem}))
        return 3
    sys.dont_write_bytecode = True
    helper_path = args.containment_helper.resolve()
    assert sha(helper_path.read_bytes()) == HELPER_SHA
    helper = load(helper_path, "counterfactual_selection_containment")
    assert helper.git(code,"rev-parse","HEAD") == HEAD
    assert helper.git(code,"status","--porcelain","--untracked-files=all") == ""
    assert {p:sha((code/p).read_bytes()) for p in PINS} == PINS
    script = Path(__file__).resolve()
    script_sha = sha(script.read_bytes())
    outside = named_external_paths(code)
    before, external_before = helper.runtime_snapshot(code), path_snapshot(outside)
    sys.path.insert(0,str(code))
    workdir.mkdir(parents=True,exist_ok=False)
    try:
        result = run(code,workdir,helper)
    finally:
        after, external_after = helper.runtime_snapshot(code), path_snapshot(outside)
        integrity = {"runtime_entry_count_including_ignored":len(before),"runtime_unchanged":before==after,
                     "runtime_before_sha256":sha(canonical(before)),"runtime_after_sha256":sha(canonical(after)),
                     "known_external_paths":outside,"external_before":external_before,"external_after":external_after,
                     "known_external_paths_unchanged":external_before==external_after}
        write_json(workdir/"integrity.json",integrity)
        assert before == after and external_before == external_after
    assert {p:sha((code/p).read_bytes()) for p in PINS} == PINS
    assert sha(script.read_bytes()) == script_sha and sha(helper_path.read_bytes()) == HELPER_SHA
    assert helper.git(code,"status","--porcelain","--untracked-files=all") == ""
    selected = projection(result)
    result.update({"runtime_head":HEAD,"runtime_path":str(code),"source_pins":PINS,
                   "script_sha256":script_sha,"python_version":platform.python_version(),"integrity":integrity,
                   "helper_dependency":{"path":str(helper_path),"sha256":HELPER_SHA,"used":["git","runtime_snapshot","IsolatedErrorChannel"]},
                   "semantic_comparison":{"projection":selected,"sha256":sha(canonical(selected)),
                       "scope":"Named selection/ordering/count/ownership projection only. All original real times, complete rows/calls/stores, DB hashes, paths and close timings remain raw for independent full comparison; no raw byte-identity claim."},
                   "limits":["Three manual actual ticks measure healthy-empty retrieval, not host cadence or starvation frequency.",
                             "The sole touch is an explicit fixture call to the original PM method, not a Fountain execution or a CounterfactualNode repair.",
                             "Repeated focus versus rotation policy remains unresolved; no behavior, specification or Gate0 change.",
                             "No refinement/Gate/candidate-insertion/promotion branch, HTTP/model or native GUI is exercised."]})
    output.parent.mkdir(parents=True,exist_ok=True)
    write_json(output,result)
    print(json.dumps({"output":str(output),"cases":len(result["cases"]),
                      "selected_problem_ids":selected["selected_problem_ids"],
                      "open_calls":result["source_profile_totals"]["ProblemMemory.open"],
                      "touch_calls":result["source_profile_totals"]["ProblemMemory.touch"],
                      "tick_calls":result["source_profile_totals"]["CounterfactualNode.tick"],
                      "semantic_sha256":result["semantic_comparison"]["sha256"]},sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
