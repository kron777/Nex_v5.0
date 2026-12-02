#!/usr/bin/env python3
"""Real Interoception sample -> retained age -> INSIDE model-input experiment.

  python exp_interoception_sample_age_2026_11_30.py --code /tmp/exact505 \
    --workdir /tmp/new-age-evidence --output /tmp/new-age.results.json \
    --containment-helper /path/to/exp_chat_recent_query_failure_2026_11_30.py

Three actual chat requests use one canonical disposable fixture. Original
Interoception.poll/Adapter.submit measure and persist a sample at T. The same
row is consumed at assembly T and T+3600. A canonical paused Tier-7 insertion
then changes the actual count; original poll/submit provide the new sample.
Only base.time and self_model.time MODULE BINDINGS receive named providers;
the shared time module/function and all other source clocks remain intact.
The real INSIDE Membrane/QueryRouter/SelfModel, ordinary retrieval, Harmo-
nizer, BehaviouralSelfModel, FocalSet and VoiceClient run without stage
builders, scheduler or faculty background workers. Canonical Writer workers
remain real and are drained by AppState.close. The model reply is fixed.
This measures the named SelfModel contribution, not model adoption, every
sensor consumer, host staleness, an expiry policy or native GUI behavior.
"""
from __future__ import annotations

import argparse
import ast
import builtins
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
import time
from types import SimpleNamespace


HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
HELPER_SHA = "1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7"
PINS = {
    "gui/server.py": "9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735",
    "influence_trace.py": "6e89404d180c9206cb86dcee4715a396d1c7861768d7d1045bce796ebc989cac",
    "errors.py": "86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf",
    "substrate/reader.py": "e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824",
    "substrate/writer.py": "20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0",
    "substrate/init_db.py": "6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d",
    "substrate/schema/beliefs.sql": "aa19c2d6db070c2e78b86c8ddadfe6bd561382e093e5e4ef1388e96a4b541441",
    "substrate/schema/sense.sql": "0ec7741c6aa01105476abdf374c933f3f846dbfb3560154bc289d7a46772c126",
    "theory_x/__init__.py": "b6edf9936a6d2027dc8e48ad7a8086c3bbf84374aa64d026c55b3d0f45d18e1c",
    "theory_x/stage1_sense/base.py": "84085b01c410eea8e641a59fcacc9afcbd20a9b8b5f50ebae5a932d284786754",
    "theory_x/stage1_sense/internal/interoception.py": "5b28cab0b6102145ad0cbb44e87136316de8049f4e1c85d561467ad1c0909029",
    "theory_x/stage4_membrane/__init__.py": "cb78ad779502f2efd65ca693477127d1ecf85ac45d6f6b016900b32b547c4f77",
    "theory_x/stage4_membrane/self_model.py": "73633c194b4c072cf2cf2a769c377996936cb3eada43a1ae69d67704064d283e",
    "theory_x/stage4_membrane/router.py": "be8352b874c057dd557aa1e7478216ee68c6760c7e03968edcc264cbba8421e4",
    "theory_x/stage4_membrane/classifier.py": "b22e10d29a532e91242d34f2fa0e9bcc971a2d608a38f82e1f2128563c8b3053",
    "theory_x/stage4_membrane/behavioural_self_model.py": "294304763e83ae432a76226dd09413609f127c8fecea729abd646436e5b18289",
    "theory_x/stage3_world_model/__init__.py": "c111f7cd6f7a07117fd62a1ba45da6f3395548cb54a4a335b0c77ed9e2cae535",
    "theory_x/stage3_world_model/retrieval.py": "335f7ebcc5df73aaa7e90cfc022304957b1bb1cf554b83587028e8f3f4859af9",
    "theory_x/stage3_world_model/erosion.py": "173119083fe1c3302902d5c12fdf2330928c7aacb2cf76ec168e3c8ef3616a39",
    "theory_x/stage3_world_model/activation.py": "9c36d2babe4974efcc8ec864681589836cd17cf78c198f7ae86c1bca05dd8c20",
    "theory_x/stage3_world_model/promotion.py": "8aac6dfe0e9f26b389145323c0871ce429a341d7e06fb287884e25401d0209da",
    "theory_x/stage3_world_model/harmonizer.py": "4d1e512c7e1f4369a8cdec20878a4e38f0c65f10bc69d9451facf563c618f813",
    "theory_x/stage_capability/tools.py": "b163c276e4d10a5f65a47156ecd698f92dfd370e4086f711a9aedaee84948c90",
    "theory_x/stage_capability/tool_caller.py": "2e39956c939381ef1dcc09d1eb7f8ba9f3a7215d8c2105936c029f3570102bd8",
    "theory_x/diversity/embeddings.py": "9d29a8d1ddfd34e101d220cc746b1d24a1567360dd299f94cb3d04807dd1ab4d",
    "theory_x/focal_set.py": "ccf2183a93850d383a33c3f4730b008265a50de2ff884d1e1a4621311b69953b",
    "theory_x/working_memory.py": "2ff6cecf4b1f16ed2357f38057bea48f8bd520901c647a359f6a1ec729fffdc9",
    "voice/llm.py": "ac22efa7595580040e0fc432103bcb3b792f16f1c2c7ecb4b729a48e022afb92",
    "tests/test_chat_turn_lineage_characterization.py": "59ccb267e28dc885d814faaff94f39a91277492b24761449130ca67566258a8f",
}
T = 1_700_000_000
QUERY = "Describe your current inner state."
REPLY = "Fixture response recorded."
CONTROL_CONTENT = "Fixture count control, paused at Tier 7 and excluded from retrieval."
PAYLOAD_SQL = "SELECT payload FROM sense_events WHERE stream = ? ORDER BY id DESC LIMIT 1"
STREAM = "internal.interoception"
ELIGIBLE_SQL = ("SELECT id, content, tier, confidence, branch_id, source, locked "
                "FROM beliefs WHERE tier <= 6 AND paused = 0 AND (locked = 1 OR confidence >= 0.15) "
                "ORDER BY confidence DESC LIMIT 20000")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def serialize(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (list, tuple)):
        return [serialize(v) for v in value]
    if hasattr(value, "keys"):
        return {k: serialize(value[k]) for k in value.keys()}
    raise TypeError(type(value).__name__)


def external_paths(code):
    found = set()
    for relative in ("gui/server.py", "theory_x/stage1_sense/internal/interoception.py"):
        tree = ast.parse((code / relative).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith("/tmp/nex5"):
                found.add(node.value)
    return sorted(found)


def external_snapshot(paths):
    result = {}
    for value in paths:
        path = Path(value)
        try:
            info = path.lstat()
        except FileNotFoundError:
            result[value] = {"kind": "absent"}
            continue
        if stat.S_ISLNK(info.st_mode):
            result[value] = {"kind": "symlink", "target": os.readlink(path)}
        elif stat.S_ISREG(info.st_mode):
            result[value] = {"kind": "file", "bytes": info.st_size, "sha256": sha(path.read_bytes())}
        else:
            result[value] = {"kind": "other", "mode": info.st_mode}
    return result


def run(code, workdir, helper, lineage):
    import pytest
    import errors as channel
    current = {"phase": None, "inside_route": False, "snapshot_objects": []}
    clocks = {"sample": T, "assembly": T}
    clock_calls, io, calls, server_opens = [], [], [], []
    network_attempts, embedding_attempts, unexpected_writes = [], [], []
    model_requests, cases, measurements, secret_calls = [], [], [], []
    shared_time = time
    real_time_function = time.time
    writers, state, close_report = {}, None, None

    with pytest.MonkeyPatch.context() as patch:
        for key in list(os.environ):
            if key.startswith(("NEX5_", "NEX_")):
                patch.delenv(key, raising=False)
        data = workdir / "data"
        data.mkdir()
        for key, value in {"NEX5_DATA_DIR": str(data), "NEX5_ADMIN_HASH_FILE": str(data / "admin.argon2"),
                           "NEX5_SPEECH_ENABLED": "false", "NEX5_TRACE_OVERLAY": "1",
                           "NEX5_TRACE_OVERLAY_CONTEXT": "fixture", "NEX5_SEMANTIC_RETRIEVAL": "0",
                           "NEX5_CHAT_MEMORY": "0", "NEX5_PROVENANCE": "0", "NEX_TAG_FEEDBACK_ON": "0"}.items():
            patch.setenv(key, value)

        def forbidden_network(*args, **kwargs):
            network_attempts.append({"phase": current["phase"], "args": repr(args[1:]), "kwargs": repr(kwargs)})
            raise AssertionError("Unexpected Python socket connection in isolated experiment")

        patch.setattr(socket.socket, "connect", forbidden_network)
        patch.setattr(socket.socket, "connect_ex", forbidden_network)
        patch.setattr(socket, "create_connection", forbidden_network)

        with helper.IsolatedErrorChannel(channel, workdir) as error_scope:
            import theory_x
            original_registry = theory_x._registered_nodes
            patch.setattr(theory_x, "_registered_nodes", [])
            import gui.server as server
            from substrate import Reader, Writer, db_paths
            from substrate.init_db import init_all
            from voice.llm import VoiceClient
            import theory_x.stage1_sense.base as adapter_base
            import theory_x.stage1_sense.internal.interoception as interoception_module
            import theory_x.stage4_membrane.self_model as self_model_module
            import theory_x.stage4_membrane.router as router_module
            from theory_x.stage4_membrane import MembraneState
            from theory_x.stage4_membrane.classifier import CLASSIFIER
            from theory_x.stage4_membrane.behavioural_self_model import BehaviouralSelfModel
            from theory_x.stage3_world_model import WorldModelState
            from theory_x.stage3_world_model.retrieval import BeliefRetriever
            from theory_x.stage3_world_model.erosion import ProvenanceErosion
            from theory_x.stage3_world_model.activation import ActivationEngine
            from theory_x.stage3_world_model.promotion import BeliefPromoter
            from theory_x.stage3_world_model.harmonizer import Harmonizer
            from theory_x.stage_capability.tools import ToolRegistry
            from theory_x.stage_capability.tool_caller import ToolCaller
            from theory_x.diversity import embeddings

            original_base_time, original_self_time = adapter_base.time, self_model_module.time
            assert original_base_time is original_self_time is shared_time

            def clock(kind):
                value = clocks[kind]
                clock_calls.append({"phase": current["phase"], "provider": kind, "returned": value})
                return value

            sample_clock = SimpleNamespace(time=lambda: clock("sample"))
            assembly_clock = SimpleNamespace(time=lambda: clock("assembly"))
            patch.setattr(adapter_base, "time", sample_clock)
            patch.setattr(self_model_module, "time", assembly_clock)
            assert interoception_module.time is server.time is shared_time and shared_time.time is real_time_function

            def forbidden_model():
                embedding_attempts.append({"phase": current["phase"], "entry": "embeddings.get_model"})
                raise AssertionError("Unexpected embedding model load/use")

            patch.setattr(embeddings, "get_model", forbidden_model)
            original_secret = server._ensure_secret

            def secret_provider():
                secret_calls.append("create_app")
                return b"research-interoception-age-fixture-session-secret"

            patch.setattr(server, "_ensure_secret", secret_provider)
            original_focal = server._focal_set
            assert original_focal is not None
            patch.setattr(server, "_focal_set", server._FocalSet(K=original_focal.K))
            patch.setattr(server, "_working_memory_by_session", {})
            log_destinations = {}
            for name, value in list(vars(server).items()):
                if name.endswith("_LOG") and isinstance(value, str):
                    destination = str(workdir / (name.lower() + ".jsonl"))
                    log_destinations[name] = {"original": value, "isolated": destination}
                    patch.setattr(server, name, destination)
            original_interoception_log = interoception_module._INTEROCEPTION_LOG
            interoception_log = workdir / "interoception-poll.jsonl"
            patch.setattr(interoception_module, "_INTEROCEPTION_LOG", str(interoception_log))
            original_open = getattr(server, "open", builtins.open)
            had_open = "open" in vars(server)

            def contained_open(file, mode="r", *args, **kwargs):
                path = os.fspath(file)
                target = workdir / Path(path).name if path in {
                    "/tmp/nex5_last_chat_prompt.log", "/tmp/nex5_deflection.log"} else file
                record = {"phase": current["phase"], "original": path, "target": str(target), "mode": mode}
                server_opens.append(record)
                if any(m in mode for m in "wax+") and not Path(target).resolve().is_relative_to(workdir):
                    unexpected_writes.append(record)
                    raise AssertionError("Unexpected server write outside isolated evidence")
                return original_open(target, mode, *args, **kwargs)

            patch.setattr(server, "open", contained_open, raising=False)
            init_all()
            paths = db_paths()
            assert all(Path(p).resolve().is_relative_to(data) for p in paths.values())
            try:
                writers = {name: Writer(path, name=name) for name, path in paths.items()}
                readers = {name: Reader(path) for name, path in paths.items()}

                def observe_io(db, method, original):
                    def wrapped(sql, params=()):
                        record = {"phase": current["phase"], "db": db, "method": method,
                                  "sql": sql, "params": list(params)}
                        io.append(record)
                        result = original(sql, params)
                        record["result"] = serialize(result)
                        return result
                    return wrapped

                for db in readers:
                    for method in ("read", "read_one"):
                        patch.setattr(readers[db], method, observe_io(db, method, getattr(readers[db], method)))
                    patch.setattr(writers[db], "write", observe_io(db, "write", writers[db].write))
                current["phase"] = "prepare"
                initial_beliefs = readers["beliefs"].count("beliefs")
                writers["beliefs"].write("UPDATE beliefs SET paused = 1, created_at = ?", (T - 60,))
                assert readers["beliefs"].read(ELIGIBLE_SQL) == []
                assert readers["beliefs"].count("belief_edges") == 0
                assert readers["sense"].count("sense_events") == 0
                baseline_locked = readers["beliefs"].read_one("SELECT COUNT(*) AS n FROM beliefs WHERE locked = 1")["n"]
                current["phase"] = None
                erosion = ProvenanceErosion(writers["beliefs"], readers["beliefs"])
                promoter = BeliefPromoter(writers["beliefs"], readers["beliefs"], erosion=erosion)
                harmonizer = Harmonizer(writers["beliefs"], readers["beliefs"], writers["dynamic"], promoter,
                                        dynamic_reader=readers["dynamic"])
                ordinary = BeliefRetriever(readers["beliefs"], erosion=erosion, edges_writer=writers["beliefs"])
                world = WorldModelState(retriever=ordinary, promoter=promoter, harmonizer=harmonizer,
                                       activation=ActivationEngine(readers["beliefs"]), erosion=erosion,
                                       hooks=None, writers=writers, readers=readers)
                self_model = self_model_module.SelfModel(readers["sense"], readers["beliefs"], dynamic_state=None)
                behavioural = BehaviouralSelfModel(readers["conversations"])
                router = router_module.QueryRouter(CLASSIFIER)
                membrane = MembraneState(CLASSIFIER, self_model, router, behavioural,
                                         _writers=writers, _readers=readers)
                adapter = interoception_module.Interoception(writers["sense"], beliefs_reader=readers["beliefs"])
                registry = ToolRegistry(beliefs_reader=readers["beliefs"])
                caller = ToolCaller(registry)

                def model(url, payload):
                    model_requests.append({"phase": current["phase"], "url": url, "payload": copy.deepcopy(payload)})
                    return {"choices": [{"message": {"content": REPLY}}]}

                def conversation_clock():
                    value = clocks["assembly"]
                    clock_calls.append({"phase": current["phase"], "provider": "AppState.now_fn", "returned": value})
                    return value

                state = server.AppState(writers=writers, readers=readers, world_model=world, membrane=membrane,
                                        voice=VoiceClient(request_fn=model), now_fn=conversation_clock)
                state.tool_registry, state.tool_caller = registry, caller
                assert adapter._beliefs_reader is self_model._beliefs is ordinary._reader is registry._beliefs_reader is readers["beliefs"]
                assert self_model._sense is readers["sense"] and adapter._writer is writers["sense"]
                assert CLASSIFIER.classify_query(QUERY).value == "INSIDE"

                def observe_method(obj, name, label):
                    original = getattr(obj, name)
                    def wrapper(*args, **kwargs):
                        entry = {"phase": current["phase"], "method": label, "args": serialize(args), "kwargs": serialize(kwargs)}
                        calls.append(entry)
                        result = original(*args, **kwargs)
                        entry["result"] = copy.deepcopy(serialize(result))
                        return result
                    patch.setattr(obj, name, wrapper)

                for obj, name, label in (
                    (ordinary, "retrieve", "ordinary.retrieve"), (harmonizer, "tick", "harmonizer.tick"),
                    (harmonizer, "format_for_prompt", "harmonizer.format_for_prompt"),
                    (behavioural, "tick", "behavioural.tick"), (behavioural, "observe", "behavioural.observe"),
                    (behavioural, "format_for_prompt", "behavioural.format_for_prompt"),
                    (world, "get_disturbance", "world.get_disturbance"),
                    (self_model, "tick", "self_model.tick"), (self_model, "state", "self_model.state"),
                    (caller, "should_use_tool", "tool.should_use_tool"),
                ):
                    observe_method(obj, name, label)
                original_execute = registry.execute
                def observed_execute(*args, **kwargs):
                    entry = {"phase": current["phase"], "method": "registry.execute", "args": serialize(args), "kwargs": serialize(kwargs)}
                    calls.append(entry)
                    result = original_execute(*args, **kwargs)
                    entry["result"] = asdict(result)
                    return result
                patch.setattr(registry, "execute", observed_execute)
                original_snapshot = self_model.snapshot
                def observed_snapshot():
                    entry = {"phase": current["phase"], "method": "self_model.snapshot"}
                    calls.append(entry)
                    result = original_snapshot()
                    current["snapshot_objects"].append(result)
                    entry["result"] = copy.deepcopy(result)
                    return result
                patch.setattr(self_model, "snapshot", observed_snapshot)
                original_format = self_model_module.format_self_state
                assert router_module.format_self_state is original_format
                def observed_format(snapshot):
                    entry = {"phase": current["phase"], "method": "format_self_state",
                             "owner": "inside_router" if current["inside_route"] else "server_observability_log",
                             "same_snapshot_object": snapshot is current["snapshot_objects"][-1]}
                    calls.append(entry)
                    result = original_format(snapshot)
                    entry["result"] = result
                    return result
                patch.setattr(self_model_module, "format_self_state", observed_format)
                patch.setattr(router_module, "format_self_state", observed_format)
                original_route = membrane.route
                def observed_route(*args, **kwargs):
                    entry = {"phase": current["phase"], "method": "membrane.route", "query": kwargs.get("query"),
                             "same_retriever": kwargs.get("belief_retriever") is ordinary,
                             "dynamic_is_none": kwargs.get("dynamic_state") is None,
                             "trace_supplied": kwargs.get("trace") is not None}
                    calls.append(entry)
                    current["inside_route"] = True
                    try:
                        result = original_route(*args, **kwargs)
                    finally:
                        current["inside_route"] = False
                    entry["result"] = copy.deepcopy(result)
                    entry["returned_same_snapshot"] = result["self_model_snap"] is current["snapshot_objects"][-1]
                    return result
                patch.setattr(membrane, "route", observed_route)
                app = server.create_app(state)
                assert channel.recent_errors(500) == []

                def poll_and_submit(label):
                    current["phase"] = label
                    count_before = readers["sense"].count("sense_events")
                    events = adapter.poll()
                    calls.append({"phase": label, "method": "adapter.poll", "result": [asdict(e) for e in events]})
                    assert len(events) == 1
                    submitted = adapter.submit(events)
                    calls.append({"phase": label, "method": "adapter.submit", "input": [asdict(e) for e in events], "result": submitted})
                    assert submitted == 1
                    rows = [dict(r) for r in readers["sense"].read("SELECT * FROM sense_events ORDER BY id")]
                    assert len(rows) == count_before + 1
                    latest = rows[-1]
                    event = asdict(events[0])
                    assert all(latest[k] == v for k, v in event.items())
                    assert latest["stream"] == STREAM and latest["timestamp"] == clocks["sample"]
                    payload = json.loads(latest["payload"])
                    actual_count = readers["beliefs"].count("beliefs")
                    assert payload["total_beliefs"] == actual_count
                    assert sum(payload["tier_counts"].values()) == actual_count
                    assert payload["locked_beliefs"] == baseline_locked
                    measurement = {"label": label, "event": event, "submitted": submitted, "persisted_row": latest,
                                   "all_sense_rows": rows, "payload": payload, "payload_sha256": sha(latest["payload"].encode()),
                                   "actual_belief_count": actual_count, "producer_log_raw": interoception_log.read_text(),
                                   "producer_log_sha256": sha(interoception_log.read_bytes()),
                                   "io": [r for r in io if r["phase"] == label]}
                    measurements.append(measurement)
                    current["phase"] = None
                    return measurement

                sample = poll_and_submit("initial_measurement")
                assert sample["payload"]["beliefs_since_last_poll"] is None
                assert sample["payload"]["last_created_at"] == T - 60
                control_id = None
                for case_name, assembly_time in (("recent_sample", T), ("retained_older_sample", T + 3600), ("new_count_sample", T + 3600)):
                    if case_name == "new_count_sample":
                        current["phase"] = "count_control"
                        control_id = writers["beliefs"].write(
                            "INSERT INTO beliefs (content, tier, confidence, created_at, source, paused, locked) VALUES (?, ?, ?, ?, ?, ?, ?)",
                            (CONTROL_CONTENT, 7, 0.7, T + 3600, "fixture", 1, 0))
                        assert readers["beliefs"].count("beliefs") == initial_beliefs + 1
                        assert readers["beliefs"].read(ELIGIBLE_SQL) == []
                        current["phase"] = None
                        clocks["sample"] = T + 3600
                        sample = poll_and_submit("updated_measurement")
                        assert sample["payload"]["beliefs_since_last_poll"] == 1
                        assert sample["payload"]["last_created_at"] == T + 3600
                    clocks["assembly"] = assembly_time
                    folder = workdir / case_name
                    folder.mkdir()
                    trace_path = folder / "chat-trace.jsonl"
                    patch.setenv("NEX5_TRACE_OVERLAY_PATH", str(trace_path))
                    selected_before = dict(readers["sense"].read_one("SELECT * FROM sense_events WHERE stream = ? ORDER BY id DESC LIMIT 1", (STREAM,)))
                    assert selected_before == sample["persisted_row"]
                    beliefs_before = [dict(r) for r in readers["beliefs"].read("SELECT * FROM beliefs ORDER BY id")]
                    error_start = len(error_scope.events())
                    session_id = "interoception-age-" + case_name
                    writers["conversations"].write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)", (session_id, assembly_time, 0))
                    client = app.test_client()
                    with client.session_transaction() as session:
                        session["chat_session_id"] = session_id
                    current["snapshot_objects"] = []
                    current["phase"] = case_name
                    assert shared_time.time is real_time_function
                    try:
                        response = client.post("/api/chat", json={"prompt": QUERY})
                    finally:
                        current["phase"] = None
                    assert response.status_code == 200, response.get_data(as_text=True)
                    observed_calls = [c for c in calls if c["phase"] == case_name]
                    route_calls = [c for c in observed_calls if c["method"] == "membrane.route"]
                    snapshots = [c for c in observed_calls if c["method"] == "self_model.snapshot"]
                    formats = [c for c in observed_calls if c["method"] == "format_self_state"]
                    retrieves = [c for c in observed_calls if c["method"] == "ordinary.retrieve"]
                    models = [m for m in model_requests if m["phase"] == case_name]
                    assert len(route_calls) == len(snapshots) == len(models) == 1
                    assert route_calls[0]["same_retriever"] and route_calls[0]["returned_same_snapshot"]
                    assert route_calls[0]["result"]["side"] == "INSIDE"
                    snapshot = snapshots[0]["result"]
                    assert snapshot["timestamp"] == assembly_time
                    assert snapshot["interoception"] == {"belief_count": sample["payload"]["total_beliefs"],
                        "tier_distribution": sample["payload"]["tier_counts"], "locked_count": sample["payload"]["locked_beliefs"]}
                    assert snapshot["inside_beliefs"] == []
                    assert self_model._snapshot_cache is None and self_model._snapshot_ts == 0
                    assert not [c for c in observed_calls if c["method"] in {"self_model.tick", "self_model.state", "registry.execute"}]
                    assert [c["owner"] for c in formats] == ["inside_router", "server_observability_log"]
                    assert all(c["same_snapshot_object"] for c in formats)
                    assert formats[0]["result"] == formats[1]["result"] == route_calls[0]["result"]["belief_text"]
                    assert [r["kwargs"]["limit"] for r in retrieves] == [5, 10]
                    assert retrieves[0]["kwargs"]["side_filter"] == "INSIDE"
                    assert all(r["result"] == [] for r in retrieves)
                    assert [c["result"] for c in observed_calls if c["method"] == "tool.should_use_tool"] == [None]
                    assert len([c for c in observed_calls if c["method"] == "behavioural.tick"]) == 1
                    assert len([c for c in observed_calls if c["method"] == "harmonizer.tick"]) == 1
                    source_io = [r for r in io if r["phase"] == case_name]
                    payload_reads = [r for r in source_io if r["db"] == "sense" and r["method"] == "read_one" and r["sql"] == PAYLOAD_SQL]
                    assert [r["params"] for r in payload_reads] == [["internal.proprioception"], ["internal.temporal"], [STREAM], ["internal.meta_awareness"]]
                    assert payload_reads[2]["result"] == {"payload": selected_before["payload"]}
                    assert not [r for r in source_io if r["method"] == "write" and r["db"] != "conversations"]
                    selected_after = dict(readers["sense"].read_one("SELECT * FROM sense_events WHERE stream = ? ORDER BY id DESC LIMIT 1", (STREAM,)))
                    assert selected_after == selected_before
                    assert beliefs_before == [dict(r) for r in readers["beliefs"].read("SELECT * FROM beliefs ORDER BY id")]
                    user_prompt = next(m["content"] for m in models[0]["payload"]["messages"] if m["role"] == "user")
                    system_prompt = next(m["content"] for m in models[0]["payload"]["messages"] if m["role"] == "system")
                    block = formats[0]["result"]
                    assert user_prompt.count(block) == 1 and block not in system_prompt
                    assert CONTROL_CONTENT not in user_prompt and CONTROL_CONTENT not in system_prompt
                    body = response.get_json()
                    assert body["text"] == REPLY and body["voice_ok"] is True and body.get("tool_used") is None
                    messages = [dict(r) for r in readers["conversations"].read(
                        "SELECT id, session_id, role, content, register, timestamp, tool_used FROM messages WHERE session_id = ? ORDER BY id", (session_id,))]
                    assert [(m["role"], m["content"], m["tool_used"]) for m in messages] == [("user", QUERY, None), ("nex", REPLY, None)]
                    trace = lineage._read_events(trace_path)
                    assert lineage._one(trace, event="query_classified")["metadata"]["side"] == "INSIDE"
                    assert not [e for e in trace if e["event"] in {"tool_execution", "tool_prompt_injected"}]
                    candidates = [e for e in trace if e["event"] in {"voice_model_reply", "anti_repeat_retry_candidate", "provenance_retry_candidate"}]
                    assert [e["event"] for e in candidates] == ["voice_model_reply"]
                    output = lineage._one(trace, stage="output")
                    assert output["metadata"]["assistant_store_status"] == "committed"
                    by_id = {e["event_id"]: e for e in trace}
                    assert len(by_id) == len(trace) and all(p in by_id for e in trace for p in e["parent_ids"])
                    assert lineage._one(trace, event="chat_prompt_ready")["event_id"] in lineage._ancestors(trace, output)
                    delta_errors = error_scope.events()[error_start:]
                    assert delta_errors == [], delta_errors
                    log_paths = sorted({r["target"] for r in server_opens if r["phase"] == case_name})
                    raw = {"case": case_name, "sample_row_before": selected_before, "sample_row_after": selected_after,
                           "sample_payload": sample["payload"], "sample_payload_sha256": sha(selected_before["payload"].encode()),
                           "fixture_assembly_time": assembly_time, "observed_sample_age_seconds": assembly_time - selected_before["timestamp"],
                           "actual_snapshot": snapshot, "snapshot_cache_after": self_model._snapshot_cache,
                           "snapshot_cache_timestamp_after": self_model._snapshot_ts,
                           "self_model_text": block, "self_model_text_sha256": sha(block.encode()),
                           "self_model_text_user_occurrences": user_prompt.count(block), "self_model_text_in_system": block in system_prompt,
                           "calls": observed_calls, "io": source_io, "model_requests": models,
                           "model_requests_beyond_first": len(models) - 1, "model_candidate_events": candidates,
                           "clock_calls": [c for c in clock_calls if c["phase"] == case_name],
                           "behavioural_cache": {"metrics": copy.deepcopy(behavioural._cached_metrics), "timestamp_real": behavioural._cache_ts},
                           "harmonizer_cache": {"metrics": copy.deepcopy(harmonizer._cached), "timestamp_real": harmonizer._cache_ts},
                           "focal_state": server._focal_set.state(),
                           "response_status": response.status_code, "response_body": response.get_data(as_text=True), "response": body,
                           "stored_messages": messages, "trace_events": trace, "trace_raw_sha256": sha(trace_path.read_bytes()),
                           "error_delta": delta_errors,
                           "logs_after": {p: {"raw": Path(p).read_text(), "sha256": sha(Path(p).read_bytes())} for p in log_paths},
                           "server_open_calls": [r for r in server_opens if r["phase"] == case_name],
                           "control_belief": dict(readers["beliefs"].read_one("SELECT * FROM beliefs WHERE id = ?", (control_id,))) if control_id else None}
                    write_json(folder / "observation.json", raw)
                    cases.append(raw)
                assert cases[0]["sample_row_before"] == cases[1]["sample_row_before"]
                assert cases[0]["self_model_text"] == cases[1]["self_model_text"]
                assert cases[2]["self_model_text"] != cases[1]["self_model_text"]
                assert cases[2]["actual_snapshot"]["interoception"]["belief_count"] == initial_beliefs + 1
                assert cases[2]["control_belief"]["paused"] == 1 and cases[2]["control_belief"]["tier"] == 7
                assert cases[2]["control_belief"]["use_count"] == 0
                assert network_attempts == embedding_attempts == unexpected_writes == []
                assert len(secret_calls) == 1
                assert shared_time.time is real_time_function
                final_rows = {"sense": [dict(r) for r in readers["sense"].read("SELECT * FROM sense_events ORDER BY id")],
                              "belief_count": readers["beliefs"].count("beliefs"),
                              "eligible_beliefs": [dict(r) for r in readers["beliefs"].read(ELIGIBLE_SQL)],
                              "messages": [dict(r) for r in readers["conversations"].read("SELECT * FROM messages ORDER BY id")]}
                registered_names = [n.name for n in theory_x._registered_nodes]
            finally:
                current["phase"] = "cleanup"
                if state is not None:
                    close_report = state.close()
                    assert close_report["success"], close_report
                else:
                    for writer in writers.values():
                        writer.close()
                current["phase"] = None
            final_errors, final_disk = error_scope.events(), error_scope.observe_disk()
        isolation = error_scope.receipt
    assert adapter_base.time is original_base_time and self_model_module.time is original_self_time
    assert shared_time.time is real_time_function and interoception_module.time is shared_time and server.time is shared_time
    assert server._ensure_secret is original_secret and server._focal_set is original_focal
    assert theory_x._registered_nodes is original_registry
    assert interoception_module._INTEROCEPTION_LOG == original_interoception_log
    assert ("open" in vars(server)) == had_open and getattr(server, "open", builtins.open) is original_open
    assert all(getattr(server, n) == entry["original"] for n, entry in log_destinations.items())
    return {"cases": cases, "measurements": measurements, "all_observed_calls": calls,
            "all_observed_io": io, "clock_calls": clock_calls, "all_model_requests": model_requests,
            "baseline_belief_count": initial_beliefs, "baseline_locked_count": baseline_locked,
            "control_belief_id": control_id, "final_rows": final_rows, "close_report": close_report,
            "error_channel_events": final_errors, "error_channel_disk": final_disk, "error_isolation": isolation,
            "network_guard_attempts": network_attempts, "embedding_model_guard_attempts": embedding_attempts,
            "unexpected_server_writes": unexpected_writes, "server_open_calls": server_opens,
            "log_destinations": log_destinations, "interoception_log_raw": interoception_log.read_text(),
            "interoception_log_sha256": sha(interoception_log.read_bytes()), "registered_fixture_node_names": registered_names,
            "restoration": {"base_time_binding": adapter_base.time is original_base_time,
                            "self_model_time_binding": self_model_module.time is original_self_time,
                            "shared_time_function_identity": shared_time.time is real_time_function,
                            "interoception_and_server_real_time_identity": interoception_module.time is server.time is shared_time,
                            "session_secret_helper": server._ensure_secret is original_secret,
                            "focal_global": server._focal_set is original_focal,
                            "node_registry_identity": theory_x._registered_nodes is original_registry,
                            "server_open_binding": getattr(server, "open", builtins.open) is original_open,
                            "interoception_log_path": interoception_module._INTEROCEPTION_LOG == original_interoception_log,
                            "server_log_paths": all(getattr(server, n) == e["original"] for n, e in log_destinations.items())}}


def semantic(result):
    rows = []
    for case in result["cases"]:
        methods = [c["method"] for c in case["calls"]]
        rows.append({"case": case["case"], "sample_id": case["sample_row_before"]["id"],
                     "sample_timestamp": case["sample_row_before"]["timestamp"], "sample_payload": case["sample_payload"],
                     "assembly_timestamp": case["actual_snapshot"]["timestamp"], "sample_age_seconds": case["observed_sample_age_seconds"],
                     "interoception_projection": case["actual_snapshot"]["interoception"],
                     "inside_beliefs": case["actual_snapshot"]["inside_beliefs"], "self_model_text": case["self_model_text"],
                     "self_model_calls": {m: methods.count(m) for m in ("self_model.snapshot", "self_model.tick", "self_model.state", "format_self_state")},
                     "ordinary_retrievals": [{"kwargs": c["kwargs"], "result": c["result"]} for c in case["calls"] if c["method"] == "ordinary.retrieve"],
                     "tool_selections": [c["result"] for c in case["calls"] if c["method"] == "tool.should_use_tool"],
                     "actual_tool_calls": methods.count("registry.execute"), "model_requests": len(case["model_requests"]),
                     "requests_beyond_first": case["model_requests_beyond_first"],
                     "harmonizer_ticks": methods.count("harmonizer.tick"), "behavioural_ticks": methods.count("behavioural.tick"),
                     "belief_writes_during_route": len([r for r in case["io"] if r["method"] == "write" and r["db"] == "beliefs"]),
                     "response_status": case["response_status"], "reply": case["response"]["text"],
                     "stored_roles": [m["role"] for m in case["stored_messages"]], "error_records": case["error_delta"]})
    return {"runtime_head": HEAD, "cases": rows,
            "retained_same_row": result["cases"][0]["sample_row_before"] == result["cases"][1]["sample_row_before"],
            "same_text_at_different_sample_ages": rows[0]["self_model_text"] == rows[1]["self_model_text"],
            "new_sample_changes_text": rows[1]["self_model_text"] != rows[2]["self_model_text"],
            "actual_poll_calls": sum(c["method"] == "adapter.poll" for c in result["all_observed_calls"]),
            "actual_submit_calls": sum(c["method"] == "adapter.submit" for c in result["all_observed_calls"]),
            "final_sense_rows": len(result["final_rows"]["sense"]), "final_belief_count": result["final_rows"]["belief_count"],
            "final_eligible_beliefs": result["final_rows"]["eligible_beliefs"], "final_message_rows": len(result["final_rows"]["messages"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--containment-helper", type=Path, required=True)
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
    helper = load(helper_path, "interoception_age_containment")
    assert helper.git(code, "rev-parse", "HEAD") == HEAD
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    actual_pins = {p: sha((code / p).read_bytes()) for p in PINS}
    assert actual_pins == PINS
    script = Path(__file__).resolve()
    script_sha = sha(script.read_bytes())
    outside_paths = external_paths(code)
    before, outside_before = helper.runtime_snapshot(code), external_snapshot(outside_paths)
    sys.path.insert(0, str(code))
    lineage = load(code / "tests/test_chat_turn_lineage_characterization.py", "interoception_age_lineage")
    workdir.mkdir(parents=True, exist_ok=False)
    try:
        result = run(code, workdir, helper, lineage)
    finally:
        after, outside_after = helper.runtime_snapshot(code), external_snapshot(outside_paths)
        integrity = {"runtime_entry_count_including_ignored": len(before), "runtime_unchanged": before == after,
                     "runtime_before_sha256": sha(canonical(before)), "runtime_after_sha256": sha(canonical(after)),
                     "known_external_paths": outside_paths, "external_before": outside_before, "external_after": outside_after,
                     "known_external_paths_unchanged": outside_before == outside_after}
        write_json(workdir / "integrity.json", integrity)
        assert before == after and outside_before == outside_after, "Runtime or named external paths changed"
    assert actual_pins == {p: sha((code / p).read_bytes()) for p in PINS}
    assert sha(script.read_bytes()) == script_sha and sha(helper_path.read_bytes()) == HELPER_SHA
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    projection = semantic(result)
    result.update({"runtime_head": HEAD, "runtime_path": str(code), "source_pins": actual_pins,
                   "script_sha256": script_sha, "python_version": platform.python_version(), "integrity": integrity,
                   "helper_dependencies": {"query_containment": {"path": str(helper_path), "sha256": HELPER_SHA,
                       "used": ["IsolatedErrorChannel", "runtime_snapshot", "git"]},
                       "lineage": {"path": "tests/test_chat_turn_lineage_characterization.py", "sha256": PINS["tests/test_chat_turn_lineage_characterization.py"], "used": ["_read_events", "_one", "_ancestors"]}},
                   "fixture_construction": {
                       "data": "Canonical init_all seeds retained, paused, and created_at normalized to T-60. Count control is one new paused Tier7 fixture row; no seed deletion.",
                       "ownership": "One canonical Reader/Writer per database; sensor, SelfModel, ordinary WorldModel retrieval and ToolRegistry share their respective handles throughout.",
                       "state": "Real WorldModelState, retriever/erosion/activation/promoter/harmonizer; real MembraneState, classifier/router/SelfModel/BehaviouralSelfModel. dynamic=None and unused hooks=None; no stage builders, scheduler or faculty background workers. Canonical Writer workers remain real and are drained by AppState.close.",
                       "clock_substitutions": "Only adapter base.time and self_model.time bindings receive independent provider objects; AppState.now_fn separately follows the assembly clock for conversation timestamps. Shared time module/function identities stay intact.",
                       "real_clocks_retained": "Interoception diagnostic log, server/trace logs, nex_config/model wall-clock text, BehaviouralSelfModel/Harmonizer/FocalSet clocks and cleanup timing remain real. Advancing assembly time does not advance those caches.",
                       "ordinary_consumers": "Real inside retrieval, FocalSet retrieval, Harmonizer tick, BehaviouralSelfModel tick/format and tool selection observed; no output substitutes for these consumers.",
                       "model": "Real VoiceClient with deterministic request_fn. Complete payloads retained; no live model adoption.",
                       "guards": "Named socket connection and embeddings.get_model guards; not a universal network audit."},
                   "semantic_comparison": {"projection": projection, "sha256": sha(canonical(projection)),
                       "scope": "Only the explicit projection is compared. Full raw prompts, trace IDs/times, real cache clocks, logs, paths, runtime-inventory digests and cleanup timing are retained separately; no whole-prompt or whole-receipt equality claim."},
                   "limits": ["SelfModel-derived text only; other timestamp-aware sensor consumers were not executed.",
                       "The 3600-second interval is a fixture clock difference, not an approved expiry threshold or scheduler outage.",
                       "No host stale-data occurrence, factual model reply, native GUI, policy/remedy or Gate0 conclusion."]})
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, result)
    print(json.dumps({"output": str(output), "cases": len(result["cases"]),
                      "poll_calls": projection["actual_poll_calls"], "submit_calls": projection["actual_submit_calls"],
                      "model_requests": len(result["all_model_requests"]),
                      "sample_ages": [c["observed_sample_age_seconds"] for c in result["cases"]],
                      "counts": [c["actual_snapshot"]["interoception"]["belief_count"] for c in result["cases"]],
                      "semantic_sha256": result["semantic_comparison"]["sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
