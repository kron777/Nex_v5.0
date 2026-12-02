"""Actual original ProblemMemory producer and parallel chat-context consumers.

Three fresh-session requests on one unchanged real problem/narrative: exact
query, prefix-only query, restored exact query. Real canonical storage,
Flask route and VoiceClient payload construction; the model transport alone
is fixed at that boundary. Containment and the session secret are declared.
No production edits, query/row fabrication, clock patches or policy claim.
"""
from __future__ import annotations
import argparse
import ast
import builtins
from collections import Counter
import contextlib
import copy
import dataclasses
from enum import Enum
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
from types import SimpleNamespace

HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
HELPER_SHA = "1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7"
PROTOCOL_SHA = "3b5b7cada8aeaabef62f27d991a3fbc380e332e371881bc6670909787895d30a"
TITLE = "your attention continuity"
DESCRIPTION = "Track attention continuity across successive exchanges."
PREFIXED = "Tell me about your attention continuity"
REPLY = "Observation recorded."
MARKER = "Beginning to track open problem: '" + TITLE + "'"
NARRATIVE_SQL = ("SELECT content, created_at FROM narrative_log "
                 "WHERE LOWER(content) LIKE LOWER(?) ORDER BY created_at DESC LIMIT ?")
PINS = {'alpha.py': '6c959b36694a3c5e00a62931df7e729a3037e9a25e779df78667a59ef1132eee', 'errors.py': '86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf', 'gui/server.py': '9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735', 'influence_trace.py': '6e89404d180c9206cb86dcee4715a396d1c7861768d7d1045bce796ebc989cac', 'keystone.py': '6c8698439c96685a4ffccc928b55f464416dfac53d8ddeaec9e547436e5f3ebd', 'nex_config.py': '60113f2e62d5141c40887d7d03da15df52a78aff2ab3b895e555054a0b30c0ab', 'run.py': 'babd60deb63a806605e0dcc18ca30f350c945b1bb282cfef0744d48e1ab8d555', 'substrate/__init__.py': '4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690', 'substrate/blacklist_seeds.py': '766c82355c09725d11aa1435ceaf9d9ccfa1f1a1ce7011779965cd8b20974ba0', 'substrate/db.py': '711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9', 'substrate/init_db.py': '6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d', 'substrate/koan_seeds.py': '2ca0b4fb99a66b1ffb887c6d23c31b1367052fe48a988b021bc92951c6115458', 'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b', 'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824', 'substrate/schema/beliefs.sql': 'aa19c2d6db070c2e78b86c8ddadfe6bd561382e093e5e4ef1388e96a4b541441', 'substrate/schema/conversations.sql': 'e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b', 'substrate/schema/dynamic.sql': 'bbe2b6e6f879f62043cf3220b2dd7d8e10161fff2c9634a7976371babbdb4c0a', 'substrate/schema/intel.sql': '1bf8f08896b1ef42545816e636eafbae67371a286f12310180dee95542c7435b', 'substrate/schema/probes.sql': 'b346c263bdef5838422837263dd60b6b1294a888450ad4c60b5810e7b76d4e63', 'substrate/schema/sense.sql': '0ec7741c6aa01105476abdf374c933f3f846dbfb3560154bc289d7a46772c126', 'substrate/source_kind.py': 'a77d79aeb6bb0e7e93ee24d1fce68c6890a54836f6aefcc708d3189a2235bd2c', 'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0', 'theory_x/__init__.py': 'b6edf9936a6d2027dc8e48ad7a8086c3bbf84374aa64d026c55b3d0f45d18e1c', 'theory_x/diversity/embeddings.py': '9d29a8d1ddfd34e101d220cc746b1d24a1567360dd299f94cb3d04807dd1ab4d', 'theory_x/focal_set.py': 'ccf2183a93850d383a33c3f4730b008265a50de2ff884d1e1a4621311b69953b', 'theory_x/stage1_sense/base.py': '84085b01c410eea8e641a59fcacc9afcbd20a9b8b5f50ebae5a932d284786754', 'theory_x/stage1_sense/internal/interoception.py': '5b28cab0b6102145ad0cbb44e87136316de8049f4e1c85d561467ad1c0909029', 'theory_x/stage3_world_model/__init__.py': 'c111f7cd6f7a07117fd62a1ba45da6f3395548cb54a4a335b0c77ed9e2cae535', 'theory_x/stage3_world_model/activation.py': '9c36d2babe4974efcc8ec864681589836cd17cf78c198f7ae86c1bca05dd8c20', 'theory_x/stage3_world_model/erosion.py': '173119083fe1c3302902d5c12fdf2330928c7aacb2cf76ec168e3c8ef3616a39', 'theory_x/stage3_world_model/harmonizer.py': '4d1e512c7e1f4369a8cdec20878a4e38f0c65f10bc69d9451facf563c618f813', 'theory_x/stage3_world_model/promotion.py': '8aac6dfe0e9f26b389145323c0871ce429a341d7e06fb287884e25401d0209da', 'theory_x/stage3_world_model/retrieval.py': '335f7ebcc5df73aaa7e90cfc022304957b1bb1cf554b83587028e8f3f4859af9', 'theory_x/stage4_membrane/__init__.py': 'cb78ad779502f2efd65ca693477127d1ecf85ac45d6f6b016900b32b547c4f77', 'theory_x/stage4_membrane/behavioural_self_model.py': '294304763e83ae432a76226dd09413609f127c8fecea729abd646436e5b18289', 'theory_x/stage4_membrane/classifier.py': 'b22e10d29a532e91242d34f2fa0e9bcc971a2d608a38f82e1f2128563c8b3053', 'theory_x/stage4_membrane/router.py': 'be8352b874c057dd557aa1e7478216ee68c6760c7e03968edcc264cbba8421e4', 'theory_x/stage4_membrane/self_model.py': '73633c194b4c072cf2cf2a769c377996936cb3eada43a1ae69d67704064d283e', 'theory_x/stage7_sustained/__init__.py': 'c8bb8b9f45640563597a9910786dd9fa52cd3df5267b19fecc161605fa723c46', 'theory_x/stage7_sustained/problem_memory.py': '63016aa3dfc0e57eb6463311d8944ab1c7502b69561c32d48168b77abb6f9cb3', 'theory_x/stage_capability/tool_caller.py': '2e39956c939381ef1dcc09d1eb7f8ba9f3a7215d8c2105936c029f3570102bd8', 'theory_x/stage_capability/tools.py': 'b163c276e4d10a5f65a47156ecd698f92dfd370e4086f711a9aedaee84948c90', 'theory_x/stage_counterfactual/__init__.py': '7305b18e5aa627da5f7a823606f7c85a82f13f273d2cad33e0456ae5ae3b2276', 'theory_x/stage_counterfactual/counterfactual_node.py': '5cbc770b3045346d1e78f7a3b18c0fc1ffbbc5a12d22561491237033ba2312e9', 'theory_x/stage_gate/coherence_gate.py': '5a019236138059d6189c16e2050ee9ac930491c1c66e819b02c81d6a662523e2', 'theory_x/stage_self_narrative/__init__.py': '8d8f0cbb1698fbd2db64d8522e92fa80cd19dcfea3c108e4e63a666834a2fbf7', 'theory_x/stage_self_narrative/self_narrative.py': '7dfe3adbc9e98627a1ddc8dfa8c7b97a06c13ee5f171633bc28fe4e2a4c155f2', 'theory_x/stage_throw_net/__init__.py': 'bab7fddc7c23afde489412ca616d9894aa149efc10eeec95a2431662dc6c05e5', 'theory_x/stage_throw_net/monitor.py': 'db87d1026b1cd81e462ffb4a37cf7c867cac631e269cff0e6a1a3f4cf030640e', 'theory_x/stage_throw_net/refinement_engine.py': '5257190accb297129501c7aa523623e91ec6a1583e0c139e331f13aadf4d222d', 'theory_x/stage_throw_net/throw_net_engine.py': 'e391f1508afcd70fccd9c58fc3c592fbef8fa65432bfd596504da333434f5139', 'theory_x/stage_throw_net/time_fetch.py': '32fb33742d3d9eeb24c5b8cf54f016a6529674f1bd7167e3661a4a69c0832919', 'theory_x/stage_throw_net/trigger_detector.py': '5ecbbfcfa47c7cb280e52e79b52b0522d66c6a9dd366301ba88d9de81e9a302f', 'theory_x/stage_throw_net/voice_engine.py': '0b8c2747ed2482e936530d5ecdc9a152aa9ee99de4acb2eb7e0eb1bf38ab4ecf', 'theory_x/tag_protocol/__init__.py': 'dc0f0935f9598d0d1f388a3e232d0324b6361f53e485109b288a940141d63b46', 'theory_x/tag_protocol/tag_ops.py': '65a2ecea39de0da45fd3cd27860e20de67e2fb914f4274fe2aa1c54a36d2fead', 'theory_x/tag_protocol/writer_wrapper.py': 'd922c511fa4357629525944b71bd6bada5ee7a5f1b127aa695f36c88269f3986', 'theory_x/working_memory.py': '2ff6cecf4b1f16ed2357f38057bea48f8bd520901c647a359f6a1ec729fffdc9', 'voice/llm.py': 'ac22efa7595580040e0fc432103bcb3b792f16f1c2c7ecb4b729a48e022afb92', 'voice/registers.py': '9b0bafa1d06e4684e30bf61c960aacfee9282a4231b2789079badd444a33ac09'}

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
    # Named known destinations, not universal filesystem monitoring.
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

def serialize(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Enum):
        return value.value
    if dataclasses.is_dataclass(value):
        return {f.name: serialize(getattr(value, f.name)) for f in dataclasses.fields(value)}
    if isinstance(value, SimpleNamespace):
        return {k: serialize(v) for k,v in vars(value).items()}
    if isinstance(value, (list, tuple)):
        return [serialize(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted((serialize(v) for v in value), key=canonical)
    if hasattr(value, "keys"):
        return {str(k): serialize(value[k]) for k in value.keys()}
    raise TypeError("unhandled observed value: " + type(value).__name__)


def read_trace(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def one_event(events, name):
    found = [r for r in events if r["event"] == name]
    assert len(found) == 1, (name, len(found))
    return found[0]


def run(code, workdir, helper):
    import pytest
    phase = {"name": "imports"}
    calls, all_io, models, cases = [], [], [], []
    network_attempts, embedding_attempts, unexpected_writes = [], [], []
    profile_counts = Counter()
    bindings, observer_failures, restore_errors, server_opens = [], [], [], []
    writers, canonical_writers, readers, state = {}, {}, {}, None
    close_report, close_receipts = None, []
    env_before = dict(os.environ)
    original_time = time.time
    prior_profile, prior_thread_profile = sys.getprofile(), threading.getprofile()
    threads_before = {t.ident for t in threading.enumerate()}
    stderr = io_module.StringIO()

    def bind(owner, name, wrapper):
        had_own = name in vars(owner)
        own_value = vars(owner).get(name)
        original = getattr(owner, name)
        setattr(owner, name, wrapper)
        bindings.append((owner, name, had_own, own_value, original))

    def observe(owner, name, label, args_encoder=None, result_encoder=serialize):
        original = getattr(owner, name)

        def observed(*args, **kwargs):
            caller_frame = inspect.currentframe().f_back
            entry = {"phase": phase["name"], "method": label,
                     "caller_name": caller_frame.f_code.co_name,
                     "caller_file": str(Path(caller_frame.f_code.co_filename).resolve()),
                     "started_real_time": time.time(), "returned": False, "exception": None}
            calls.append(entry)
            try:
                if args_encoder is None:
                    entry.update({"args": serialize(args), "kwargs": serialize(kwargs)})
                else:
                    entry["arguments"] = args_encoder(args, kwargs)
            except BaseException as exc:
                observer_failures.append({"stage": "arguments", "method": label, "type": type(exc).__name__, "message": str(exc)})
                raise
            try:
                result = original(*args, **kwargs)
            except BaseException as exc:
                entry["exception"] = {"type": type(exc).__name__, "message": str(exc)}
                raise
            entry["returned_real_time"] = time.time()
            entry["returned"] = True
            try:
                entry["result"] = copy.deepcopy(result_encoder(result))
            except BaseException as exc:
                observer_failures.append({"stage": "result", "method": label, "type": type(exc).__name__, "message": str(exc)})
                raise
            return result

        bind(owner, name, observed)

    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stderr(stderr):
        for key in list(os.environ):
            if key.startswith(("NEX5_", "NEX_")):
                patch.delenv(key, raising=False)
        data = workdir / "data"
        data.mkdir()
        settings = {"NEX5_DATA_DIR": str(data), "NEX5_ADMIN_HASH_FILE": str(data / "admin.argon2"),
                    "NEX5_SPEECH_ENABLED": "false", "NEX5_TRACE_OVERLAY": "1",
                    "NEX5_TRACE_OVERLAY_CONTEXT": "fixture", "NEX5_SEMANTIC_RETRIEVAL": "0",
                    "NEX5_CHAT_MEMORY": "0", "NEX5_PROVENANCE": "0", "NEX_TAG_FEEDBACK_ON": "0"}
        for key, value in settings.items():
            patch.setenv(key, value)

        def forbidden_network(*args, **kwargs):
            network_attempts.append({"phase": phase["name"], "args": repr(args[1:]), "kwargs": repr(kwargs)})
            raise AssertionError("Unexpected Python socket connection")

        patch.setattr(socket.socket, "connect", forbidden_network)
        patch.setattr(socket.socket, "connect_ex", forbidden_network)
        patch.setattr(socket, "create_connection", forbidden_network)
        import errors as channel
        with helper.IsolatedErrorChannel(channel, workdir) as error_scope:
            import theory_x
            original_registry = theory_x._registered_nodes
            patch.setattr(theory_x, "_registered_nodes", [])
            import gui.server as server
            from substrate import Reader, Writer, db_paths
            from substrate.init_db import init_all
            from voice.llm import VoiceClient
            import theory_x.stage7_sustained.problem_memory as pm_module
            import theory_x.stage_self_narrative.self_narrative as sn_module
            import theory_x.tag_protocol as tag_module
            from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter
            from theory_x.stage3_world_model import WorldModelState
            from theory_x.stage3_world_model.retrieval import BeliefRetriever
            from theory_x.stage3_world_model.erosion import ProvenanceErosion
            from theory_x.stage3_world_model.activation import ActivationEngine
            from theory_x.stage3_world_model.promotion import BeliefPromoter
            from theory_x.stage3_world_model.harmonizer import Harmonizer
            from theory_x.stage4_membrane import MembraneState
            from theory_x.stage4_membrane.classifier import CLASSIFIER, MembraneClassifier
            from theory_x.stage4_membrane.router import QueryRouter
            from theory_x.stage4_membrane.self_model import SelfModel
            from theory_x.stage4_membrane.behavioural_self_model import BehaviouralSelfModel
            from theory_x.stage_capability.tools import ToolRegistry
            from theory_x.stage_capability.tool_caller import ToolCaller
            from theory_x.focal_set import FocalSet
            from theory_x.working_memory import WorkingMemory
            from theory_x.diversity import embeddings

            def forbidden_embedding():
                embedding_attempts.append({"phase": phase["name"], "entry": "embeddings.get_model"})
                raise AssertionError("Unexpected embedding model load/use")

            original_embedding = embeddings.get_model
            patch.setattr(embeddings, "get_model", forbidden_embedding)
            original_secret, secret_calls = server._ensure_secret, []

            def session_secret():
                secret_calls.append({"phase": phase["name"], "entry": "server._ensure_secret"})
                return b"research-problem-narrative-fixture-secret"

            patch.setattr(server, "_ensure_secret", session_secret)
            original_focal, original_working = server._focal_set, server._working_memory_by_session
            assert original_focal is not None
            patch.setattr(server, "_focal_set", FocalSet(K=original_focal.K))
            patch.setattr(server, "_working_memory_by_session", {})
            log_destinations = {}
            for name, value in list(vars(server).items()):
                if name.endswith("_LOG") and isinstance(value, str):
                    target = str(workdir / (name.lower() + ".jsonl"))
                    log_destinations[name] = {"original": value, "isolated": target}
                    patch.setattr(server, name, target)
            original_open = getattr(server, "open", builtins.open)
            had_open = "open" in vars(server)

            def contained_open(file, mode="r", *args, **kwargs):
                original_path = os.fspath(file)
                target = workdir / Path(original_path).name if original_path in {
                    "/tmp/nex5_last_chat_prompt.log", "/tmp/nex5_deflection.log"} else file
                entry = {"phase": phase["name"], "original": original_path,
                         "target": str(target), "mode": mode}
                server_opens.append(entry)
                if any(m in mode for m in "wax+") and not Path(target).resolve().is_relative_to(workdir):
                    unexpected_writes.append(entry)
                    raise AssertionError("Unexpected server write outside isolated workdir")
                return original_open(target, mode, *args, **kwargs)

            patch.setattr(server, "open", contained_open, raising=False)
            methods = {
                "init_all": init_all, "Writer.__init__": Writer.__init__, "Writer._run": Writer._run,
                "Writer.close": Writer.close, "Writer.submit": Writer.submit, "Writer.write": Writer.write,
                "Writer.write_many": Writer.write_many, "Reader.read": Reader.read, "Reader.read_one": Reader.read_one,
                "TaggingBeliefWriter.__init__": TaggingBeliefWriter.__init__, "TaggingBeliefWriter.write": TaggingBeliefWriter.write,
                "tag_protocol.generate": tag_module.generate, "SelfNarrative._age_str": sn_module._age_str,
                "AppState.close": server.AppState.close, "create_app": server.create_app,
                "VoiceClient.speak": VoiceClient.speak, "MembraneClassifier.classify_query": MembraneClassifier.classify_query,
                "MembraneState.route": MembraneState.route, "QueryRouter.route": QueryRouter.route,
                "QueryRouter._inside_route": QueryRouter._inside_route, "QueryRouter._outside_route": QueryRouter._outside_route,
                "BeliefRetriever.retrieve": BeliefRetriever.retrieve, "ProvenanceErosion.record_use": ProvenanceErosion.record_use,
                "ProvenanceErosion._erosion_check": ProvenanceErosion._erosion_check,
                "ActivationEngine.activate": ActivationEngine.activate, "ToolRegistry.execute": ToolRegistry.execute,
                "ToolCaller.should_use_tool": ToolCaller.should_use_tool,
                "SelfModel.snapshot": SelfModel.snapshot, "SelfModel.tick": SelfModel.tick,
                "BehaviouralSelfModel.tick": BehaviouralSelfModel.tick, "BehaviouralSelfModel.observe": BehaviouralSelfModel.observe,
                "BehaviouralSelfModel.format_for_prompt": BehaviouralSelfModel.format_for_prompt,
                "Harmonizer.tick": Harmonizer.tick, "Harmonizer.format_for_prompt": Harmonizer.format_for_prompt,
                "FocalSet.update": FocalSet.update, "WorkingMemory.add": WorkingMemory.add,
                "WorldModelState.get_disturbance": WorldModelState.get_disturbance,
                "errors.record": channel.record, "errors._to_disk": channel._to_disk, "errors._disk_sink": channel._disk_sink,
            }
            for name in ("open", "find_matching", "format_for_prompt", "list_open", "resume", "touch", "observe", "update_plan", "close", "tick", "decay"):
                methods["ProblemMemory."+name] = getattr(pm_module.ProblemMemory, name)
            for name in ("write_narrative", "format_for_prompt", "tick", "decay"):
                methods["SelfNarrative."+name] = getattr(sn_module.SelfNarrative, name)
            codes = {fn.__code__: name for name, fn in methods.items()}

            def profile(frame, event, arg):
                if event == "call" and frame.f_code in codes:
                    profile_counts[(phase["name"], codes[frame.f_code], threading.current_thread().name)] += 1

            def observe_io(cls, name):
                original = getattr(cls, name)

                def io_call(owner, *args, **kwargs):
                    caller_frame = inspect.currentframe().f_back
                    entry = {"phase": phase["name"], "db": Path(owner.db_path).stem,
                             "db_path": owner.db_path, "method": name,
                             "args": serialize(args), "kwargs": serialize(kwargs),
                             "caller_name": caller_frame.f_code.co_name,
                             "caller_file": str(Path(caller_frame.f_code.co_filename).resolve()),
                             "returned": False, "exception": None}
                    if name != "write_many":
                        entry["sql"] = args[0] if args else kwargs["sql"]
                        entry["params"] = serialize(args[1] if len(args) > 1 else kwargs.get("params", ()))
                    all_io.append(entry)
                    try:
                        result = original(owner, *args, **kwargs)
                    except BaseException as exc:
                        entry["exception"] = {"type": type(exc).__name__, "message": str(exc)}
                        raise
                    entry["result"] = serialize(result)
                    entry["returned"] = True
                    return result

                bind(cls, name, io_call)

            for cls, name in ((Reader,"read"),(Reader,"read_one"),(Writer,"write"),(Writer,"write_many")):
                observe_io(cls, name)
            observe(tag_module, "generate", "tag_protocol.generate")
            observe(sn_module, "_age_str", "SelfNarrative._age_str")
            sys.setprofile(profile)
            threading.setprofile(profile)
            try:
                phase["name"] = "canonical_initialization"
                init_all()
                paths = db_paths()
                assert all(Path(path).resolve().is_relative_to(data) for path in paths.values())
                phase["name"] = "canonical_handles"
                writers = {name: Writer(path, name=name) for name,path in paths.items()}
                canonical_writers = dict(writers)
                writers["beliefs"] = TaggingBeliefWriter(canonical_writers["beliefs"])
                readers = {name: Reader(path) for name,path in paths.items()}
                phase["name"] = "observer_store_initial"
                initial_store = logical_store(readers)
                initial_beliefs = sorted(initial_store["beliefs"]["beliefs"], key=lambda r:r["id"])
                assert len(initial_beliefs) == 76
                assert all(r["locked"] == 1 and r["paused"] == 0 and r["tier"] == 1 for r in initial_beliefs)
                assert initial_store["conversations"]["open_problems"] == initial_store["conversations"]["narrative_log"] == []
                phase["name"] = "construct_components"
                erosion = ProvenanceErosion(writers["beliefs"], readers["beliefs"])
                promoter = BeliefPromoter(writers["beliefs"], readers["beliefs"], erosion=erosion)
                harmonizer = Harmonizer(writers["beliefs"], readers["beliefs"], writers["dynamic"], promoter,
                                        dynamic_reader=readers["dynamic"])
                retriever = BeliefRetriever(readers["beliefs"], erosion=erosion, edges_writer=writers["beliefs"])
                world = WorldModelState(retriever=retriever, promoter=promoter, harmonizer=harmonizer,
                                       activation=ActivationEngine(readers["beliefs"]), erosion=erosion,
                                       hooks=None, writers=writers, readers=readers)
                self_model = SelfModel(readers["sense"], readers["beliefs"], dynamic_state=None)
                behavioural = BehaviouralSelfModel(readers["conversations"])
                router = QueryRouter(CLASSIFIER)
                membrane = MembraneState(CLASSIFIER, self_model, router, behavioural, _writers=writers, _readers=readers)
                registry = ToolRegistry(beliefs_reader=readers["beliefs"])
                caller = ToolCaller(registry)
                narrative = sn_module.SelfNarrative(writers["conversations"], readers["conversations"])
                memory = pm_module.ProblemMemory(writers["conversations"], readers["conversations"], self_narrative=narrative)

                def transport(url, payload):
                    models.append({"phase":phase["name"],"url":url,"payload":copy.deepcopy(payload)})
                    return {"choices":[{"message":{"content":REPLY}}]}

                voice = VoiceClient(request_fn=transport)
                state = server.AppState(writers=writers, readers=readers, world_model=world, membrane=membrane, voice=voice)
                state.problem_memory, state.self_narrative = memory, narrative
                state.tool_registry, state.tool_caller = registry, caller
                identity = {
                    "memory_reader_is_canonical":memory._reader is readers["conversations"],
                    "memory_writer_is_canonical":memory._writer is writers["conversations"],
                    "memory_narrative_is_shared":memory._self_narrative is narrative,
                    "narrative_reader_is_canonical":narrative._reader is readers["conversations"],
                    "narrative_writer_is_canonical":narrative._writer is writers["conversations"],
                    "state_memory_is_actual":state.problem_memory is memory,
                    "state_narrative_is_actual":state.self_narrative is narrative,
                    "state_voice_is_actual":state.voice is voice,
                    "beliefs_tag_wrapper_has_actual_inner":writers["beliefs"]._inner is canonical_writers["beliefs"],
                    "beliefs_reader_shared_by_ordinary_self_model_and_registry":retriever._reader is self_model._beliefs is registry._beliefs_reader is readers["beliefs"],
                    "erosion_reader_writer_are_shared":erosion._reader is readers["beliefs"] and erosion._writer is writers["beliefs"],
                    "state_world_is_actual":state.world_model is world,
                    "state_membrane_is_actual":state.membrane is membrane,
                    "default_voice_mode_retained":state.voice_mode == "use_substrate",
                    "voice_engine_absent":state.voice_engine is None,
                }
                assert all(identity.values())
                for obj,name,label in (
                    (memory,"open","ProblemMemory.open"),(memory,"find_matching","ProblemMemory.find_matching"),
                    (memory,"format_for_prompt","ProblemMemory.format_for_prompt"),
                    (narrative,"write_narrative","SelfNarrative.write_narrative"),
                    (narrative,"format_for_prompt","SelfNarrative.format_for_prompt"),
                    (retriever,"retrieve","BeliefRetriever.retrieve"),(erosion,"record_use","ProvenanceErosion.record_use"),
                    (CLASSIFIER,"classify_query","MembraneClassifier.classify_query"),
                    (voice,"speak","VoiceClient.speak"),(caller,"should_use_tool","ToolCaller.should_use_tool"),
                    (registry,"execute","ToolRegistry.execute"),(self_model,"snapshot","SelfModel.snapshot"),
                    (behavioural,"tick","BehaviouralSelfModel.tick"),(behavioural,"observe","BehaviouralSelfModel.observe"),
                    (behavioural,"format_for_prompt","BehaviouralSelfModel.format_for_prompt"),
                    (harmonizer,"tick","Harmonizer.tick"),(harmonizer,"format_for_prompt","Harmonizer.format_for_prompt"),
                    (world,"get_disturbance","WorldModelState.get_disturbance"),
                ):
                    observe(obj,name,label)

                def encode_route(args, kwargs):
                    return {"query":kwargs.get("query", args[0] if args else None),
                            "retriever_is_actual":kwargs.get("belief_retriever") is retriever,
                            "dynamic_is_none":kwargs.get("dynamic_state") is None,
                            "trace_supplied":kwargs.get("trace") is not None}

                observe(membrane,"route","MembraneState.route",args_encoder=encode_route)
                phase["name"] = "producer_open"
                problem_id = memory.open(TITLE, DESCRIPTION)
                phase["name"] = "observer_store_after_open"
                after_open_store = logical_store(readers)
                problem_rows = after_open_store["conversations"]["open_problems"]
                narrative_rows = after_open_store["conversations"]["narrative_log"]
                assert len(problem_rows) == len(narrative_rows) == 1
                problem, narrative_row = problem_rows[0], narrative_rows[0]
                assert problem["id"] == problem_id and problem["title"] == TITLE and problem["description"] == DESCRIPTION and problem["state"] == "open"
                assert narrative_row["content"] == MARKER and narrative_row["trigger"] == "problem_opened" and narrative_row["source_id"] == problem_id
                tag_calls = [c for c in calls if c["method"]=="tag_protocol.generate"]
                assert len(tag_calls) == 1 and tag_calls[0]["returned"] and tag_calls[0]["exception"] is None
                assert json.loads(problem["tags"]) == tag_calls[0]["result"]
                assert after_open_store["beliefs"] == initial_store["beliefs"]
                producer_io = [r for r in all_io if r["phase"]=="producer_open"]
                assert len(producer_io)==2 and all(r["db"]=="conversations" and r["method"]=="write" for r in producer_io)
                assert all(r["returned"] and r["exception"] is None for r in producer_io)
                phase["name"] = "create_app"
                app = server.create_app(state)
                methods["api_chat"] = app.view_functions["api_chat"]
                codes[methods["api_chat"].__code__] = "api_chat"
                assert channel.recent_errors(500) == []
                previous_store = after_open_store
                for label,query,expected in (("exact_title",TITLE,1),("prefixed",PREFIXED,0),("restored_title",TITLE,1)):
                    folder=workdir/label
                    folder.mkdir()
                    trace_path=folder/"trace.jsonl"
                    patch.setenv("NEX5_TRACE_OVERLAY_PATH",str(trace_path))
                    client=app.test_client()
                    with client.session_transaction() as session:
                        assert not session.get("admin") and not session.get("chat_session_id")
                    phase["name"] = label
                    response=client.post("/api/chat",json={"prompt":query,"register":"Philosophical"})
                    with client.session_transaction() as session:
                        session_id=session["chat_session_id"]
                        assert not session.get("admin")
                    phase["name"] = "observer_store_after_"+label
                    after_store=logical_store(readers)
                    assert after_store["conversations"]["open_problems"] == problem_rows
                    assert after_store["conversations"]["narrative_log"] == narrative_rows
                    source_calls=[c for c in calls if c["phase"]==label]
                    source_io=[r for r in all_io if r["phase"]==label]
                    request_models=[r for r in models if r["phase"]==label]

                    def only(method):
                        found=[r for r in source_calls if r["method"]==method]
                        assert len(found)==1,(label,method,len(found))
                        return found[0]

                    assert response.status_code==200,response.get_data(as_text=True)
                    body=response.get_json()
                    assert body["text"]==REPLY and body["voice_ok"] is True and body.get("tool_used") is None
                    assert len(request_models)==1
                    pm_match=only("ProblemMemory.find_matching")
                    pm_format=only("ProblemMemory.format_for_prompt")
                    sn_format=only("SelfNarrative.format_for_prompt")
                    assert pm_match["args"]==[query] and [r["id"] for r in pm_match["result"]]==[problem_id]
                    assert pm_format["args"]==[problem_id]
                    assert sn_format["args"]==[{"current_topic":query[:100]}]
                    sn_reads=[r for r in source_io if r["db"]=="conversations" and r.get("sql")==NARRATIVE_SQL]
                    assert len(sn_reads)==1 and sn_reads[0]["method"]=="read"
                    assert sn_reads[0]["params"]==["%"+query+"%",5]
                    assert sn_reads[0]["returned"] and sn_reads[0]["exception"] is None
                    expected_rows=[{"content":MARKER,"created_at":narrative_row["created_at"]}] if expected else []
                    assert sn_reads[0]["result"]==expected_rows
                    age_calls=[c for c in source_calls if c["method"]=="SelfNarrative._age_str"]
                    assert len(age_calls)==expected
                    if expected:
                        assert age_calls[0]["args"][0]==narrative_row["created_at"]
                        assert sn_format["result"]=="- "+MARKER+" ("+age_calls[0]["result"]+")"
                    else:
                        assert sn_format["result"]==""
                    assert only("MembraneClassifier.classify_query")["result"]=="INSIDE"
                    assert only("MembraneState.route")["result"]["side"]=="INSIDE"
                    assert only("ToolCaller.should_use_tool")["result"] is None
                    assert not [c for c in source_calls if c["method"]=="ToolRegistry.execute"]
                    speak=only("VoiceClient.speak")
                    payload=request_models[0]["payload"]
                    assert [m["role"] for m in payload["messages"]]==["system","user"]
                    system_text,user_text=[m["content"] for m in payload["messages"]]
                    assert speak["args"][0]["prompt"]==user_text
                    assert user_text.count(MARKER)==expected and system_text.count(MARKER)==0
                    assert user_text.count(pm_format["result"])==1 and pm_format["result"] not in system_text
                    assert pm_format["result"]==f"Open problem: {TITLE}\nDescription: {DESCRIPTION}\nPlan: none yet"
                    assert all(c["returned"] and c["exception"] is None for c in source_calls)
                    assert all(r["returned"] and r["exception"] is None for r in source_io)
                    trace=read_trace(trace_path)
                    assert one_event(trace,"query_classified")["metadata"]["side"]=="INSIDE"
                    # The original trace sanitizes text-bearing metadata into a
                    # UTF-8 digest/byte-length record; it does not retain text.
                    assert one_event(trace,"chat_prompt_ready")["metadata"]["prompt"]=={
                        "sha256":"sha256:"+sha(user_text.encode("utf-8")),
                        "length":len(user_text.encode("utf-8")),"value_type":"str"}
                    candidate_events=[r for r in trace if r["event"] in {"voice_model_reply","anti_repeat_retry_candidate","provenance_retry_candidate"}]
                    assert [r["event"] for r in candidate_events]==["voice_model_reply"]
                    assert not [r for r in trace if r["event"] in {"tool_execution","tool_prompt_injected"}]
                    event_ids={r["event_id"] for r in trace}
                    assert len(event_ids)==len(trace) and all(parent in event_ids for row in trace for parent in row["parent_ids"])
                    messages=sorted([r for r in after_store["conversations"]["messages"] if r["session_id"]==session_id],key=lambda r:r["id"])
                    assert [(r["role"],r["content"],r["tool_used"]) for r in messages]==[("user",query,None),("nex",REPLY,None)]
                    before_beliefs={r["id"]:r for r in previous_store["beliefs"]["beliefs"]}
                    after_beliefs={r["id"]:r for r in after_store["beliefs"]["beliefs"]}
                    uses=Counter(c["args"][0] for c in source_calls if c["method"]=="ProvenanceErosion.record_use")
                    assert before_beliefs.keys()==after_beliefs.keys()
                    for key,before_row in before_beliefs.items():
                        predicted=dict(before_row)
                        predicted["use_count"]+=uses[key]
                        assert after_beliefs[key]==predicted,(label,key)
                    errors_after=error_scope.events()
                    assert errors_after==[],errors_after
                    phase["name"]="observer_state_after_"+label
                    focal_state=serialize(server._focal_set.state())
                    working_state={str(k):serialize(v.state()) for k,v in server._working_memory_by_session.items()}
                    logs={str(p.relative_to(workdir)):{"text":p.read_text(),"sha256":sha(p.read_bytes())}
                          for p in sorted(workdir.rglob("*.jsonl")) if p.is_file()}
                    result={"case":label,"prompt":query,"session_id":session_id,"expected_narrative_presence":expected,
                            "problem_before":previous_store["conversations"]["open_problems"],"problem_after":after_store["conversations"]["open_problems"],
                            "narrative_before":previous_store["conversations"]["narrative_log"],"narrative_after":after_store["conversations"]["narrative_log"],
                            "pm_selected_ids":[r["id"] for r in pm_match["result"]],"pm_text":pm_format["result"],
                            "narrative_query":sn_reads[0],"narrative_text":sn_format["result"],
                            "narrative_sentence_user_count":user_text.count(MARKER),"narrative_sentence_system_count":system_text.count(MARKER),
                            "pm_block_user_count":user_text.count(pm_format["result"]),
                            "calls":source_calls,"io":source_io,"model_requests":request_models,
                            "response_status":response.status_code,"response_body":response.get_data(as_text=True),"response":body,
                            "stored_messages":messages,"trace_events":trace,"trace_sha256":sha(trace_path.read_bytes()),
                            "belief_use_increments":dict(sorted(uses.items())),"logical_store_after":after_store,
                            "self_model_cache":copy.deepcopy(self_model._snapshot_cache),"self_model_cache_ts":self_model._snapshot_ts,
                            "behavioural_cache":copy.deepcopy(behavioural._cached_metrics),"behavioural_cache_ts":behavioural._cache_ts,
                            "harmonizer_cache":copy.deepcopy(harmonizer._cached),"harmonizer_cache_ts":harmonizer._cache_ts,
                            "focal_state_observer":focal_state,"working_memory_observer":working_state,
                            "logs_after":logs,"error_ring_after":errors_after}
                    write_json(folder/"observation.json",result)
                    cases.append(result)
                    previous_store=after_store
                final_store=previous_store
                assert len({c["session_id"] for c in cases})==3
                assert not network_attempts and not embedding_attempts and not unexpected_writes and not observer_failures
                assert len(secret_calls)==1
            finally:
                phase["name"]="cleanup"
                try:
                    if state is not None:
                        close_report=state.close()
                    else:
                        for name,writer in writers.items():
                            try:
                                writer.close()
                            except BaseException as exc:
                                restore_errors.append({"stage":"writer_close","name":name,"type":type(exc).__name__,"message":str(exc)})
                    close_receipts=[{"db":name,"queue_pending":writer._queue.qsize(),"worker_reference_cleared":writer._thread is None}
                                    for name,writer in canonical_writers.items()]
                finally:
                    for owner,name,had_own,own_value,original in reversed(bindings):
                        try:
                            if had_own:
                                setattr(owner,name,own_value)
                            else:
                                delattr(owner,name)
                            assert (name in vars(owner))==had_own
                            resolved=getattr(owner,name)
                            assert getattr(resolved,"__func__",resolved) is getattr(original,"__func__",original)
                        except BaseException as exc:
                            restore_errors.append({"stage":"restore_binding","name":name,"type":type(exc).__name__,"message":str(exc)})
                    bindings.clear()
                    sys.setprofile(prior_profile)
                    threading.setprofile(prior_thread_profile)
            assert close_report is not None and close_report["success"],close_report
            assert len(close_receipts)==6 and all(r["queue_pending"]==0 and r["worker_reference_cleared"] for r in close_receipts)
            assert restore_errors==[] and observer_failures==[]
            assert all(t.ident in threads_before for t in threading.enumerate())
            assert all(r["returned"] and r["exception"] is None for r in all_io)
            assert all(c["returned"] and c["exception"] is None for c in calls)
            assert "open_problems tag gen failed" not in stderr.getvalue()
            assert time.time is original_time and pm_module.time is sn_module.time is server.time is time
            totals={name:sum(n for (p,m,t),n in profile_counts.items() if m==name) for name in methods}
            expected_counts={"init_all":1,"Writer.__init__":12,"Writer._run":12,"Writer.close":12,"AppState.close":1,
                             "create_app":1,"api_chat":3,"ProblemMemory.open":1,"tag_protocol.generate":1,
                             "SelfNarrative.write_narrative":1,"ProblemMemory.find_matching":3,
                             "ProblemMemory.format_for_prompt":3,"SelfNarrative.format_for_prompt":3,
                             "SelfNarrative._age_str":2,"VoiceClient.speak":3,"MembraneState.route":3,
                             "QueryRouter.route":3,"QueryRouter._inside_route":3,"ToolCaller.should_use_tool":3}
            for name,count in expected_counts.items():
                assert totals[name]==count,(name,totals[name],count)
            zero_methods=["ProblemMemory.touch","ProblemMemory.observe","ProblemMemory.update_plan","ProblemMemory.close",
                          "ProblemMemory.tick","ProblemMemory.decay","SelfNarrative.tick","SelfNarrative.decay",
                          "QueryRouter._outside_route","ToolRegistry.execute","errors.record","errors._to_disk","errors._disk_sink"]
            assert all(totals[name]==0 for name in zero_methods),{name:totals[name] for name in zero_methods}
            final_errors,final_disk=error_scope.events(),error_scope.observe_disk()
            assert final_errors==[] and not final_disk["exists"] and final_disk["handler_count"]==0
            phase["name"]="closed_store_readback"
            closed_files_before={name:{"bytes":Path(path).stat().st_size,"sha256":sha(Path(path).read_bytes())} for name,path in paths.items()}
            closed_store=logical_store(readers)
            closed_files_after={name:{"bytes":Path(path).stat().st_size,"sha256":sha(Path(path).read_bytes())} for name,path in paths.items()}
            assert closed_store==final_store and closed_files_before==closed_files_after
            source_inventory={name:{"path":str(Path(fn.__code__.co_filename).relative_to(code)),"first_line":fn.__code__.co_firstlineno}
                              for name,fn in methods.items()}
            imported_sources={}
            for name,module in sorted(sys.modules.items()):
                filename=getattr(module,"__file__",None)
                if filename and Path(filename).suffix==".py" and Path(filename).resolve().is_relative_to(code):
                    path=Path(filename).resolve()
                    imported_sources[str(path.relative_to(code))]=sha(path.read_bytes())
            registered_names=[getattr(n,"name",type(n).__name__) for n in theory_x._registered_nodes]
        error_receipt=copy.deepcopy(error_scope.receipt)
    restoration={"environment":dict(os.environ)==env_before,"profile_main":sys.getprofile() is prior_profile,
                 "profile_threads":threading.getprofile() is prior_thread_profile,"observer_bindings":not bindings and not restore_errors,
                 "shared_time_function":time.time is original_time,"secret_provider":server._ensure_secret is original_secret,
                 "focal_global":server._focal_set is original_focal,"working_global":server._working_memory_by_session is original_working,
                 "registry_identity":theory_x._registered_nodes is original_registry,"embedding_guard":embeddings.get_model is original_embedding,
                 "server_open_binding":("open" in vars(server))==had_open and getattr(server,"open",builtins.open) is original_open,
                 "server_log_paths":all(getattr(server,n)==entry["original"] for n,entry in log_destinations.items()),
                 "new_threads_absent":all(t.ident in threads_before for t in threading.enumerate())}
    assert all(restoration.values()),restoration
    return {"cases":cases,"problem_id":problem_id,"producer_problem":problem,"producer_narrative":narrative_row,
            "all_observed_calls":calls,"all_observed_canonical_io":all_io,"all_model_requests":models,
            "source_profile_totals":totals,"source_profile_counts":[{"phase":p,"method":m,"thread":t,"count":n} for (p,m,t),n in sorted(profile_counts.items())],
            "source_call_inventory":source_inventory,"object_ownership":identity,
            "canonical_logical_store_initial":initial_store,"canonical_logical_store_after_open":after_open_store,
            "canonical_logical_store_final":final_store,"closed_store_readback":closed_store,
            "closed_database_files_before_readback":closed_files_before,"closed_database_files_after_readback":closed_files_after,
            "close_report":close_report,"close_receipts":close_receipts,"restoration":restoration,
            "error_channel_events":final_errors,"error_channel_disk":final_disk,"error_isolation":error_receipt,
            "legacy_error_helper_claim_scope":"The inherited original-code flag describes binding preservation. Named profiling independently counts actual original error entries after runtime imports through cleanup; import-time or universal error/I/O absence is not claimed.",
            "network_guard_attempts":network_attempts,"embedding_model_guard_attempts":embedding_attempts,
            "unexpected_server_writes":unexpected_writes,"observer_failures":observer_failures,"restore_errors":restore_errors,
            "server_open_calls":server_opens,"log_destinations":log_destinations,"fixed_secret_calls":secret_calls,
            "fixture_environment":settings,"stderr_text":stderr.getvalue(),"registered_fixture_names":registered_names,
            "imported_runtime_python_sources":imported_sources,
            "construction":{"clock":"Original clocks and AppState.now_fn default; no clock substitution or seed retiming.",
              "owners":"Original PM and Stage-SelfNarrative share canonical conversations owners; actual boot-like TaggingBeliefWriter wraps the beliefs Writer and separate canonical inner handles are used for lifecycle inspection.",
              "graph":"Real WorldModelState/retriever/erosion/activation/promoter/harmonizer; Membrane/classifier/router/SelfModel/BehaviouralSelfModel; FocalSet/WorkingMemory; ToolCaller/Registry; Flask/AppState/VoiceClient. No stage builders or faculty loops. Dynamic and unused optional services, including VoiceEngine, are absent.",
              "model":"Only the VoiceClient request callback is fixed at the model boundary. The session secret, named log paths, error sink, isolated environment and connection/model-entry guards are separate declared containment substitutions.",
              "profile":"Named original Python method entries on the main thread and subsequently started Python threads, after imports through AppState.close; closed-store reads occur afterward and are separately retained.",
              "io":"Original Reader.read/read_one and Writer.write/write_many pass-through observations, including initializer calls to those APIs. Direct canonical connect/Reader.connection SQL internals are not universal observed I/O. Full logical-store observer phases are explicitly labelled.",
              "scope":"Three actual requests with fresh non-admin sessions on one unchanged producer row/hook. Source predicts the full narrative sentence 1/0/1 and PM block 3/3; no provider/model-use, general forgetting, new defect or policy claim."}}


def projection(result):
    central=("ProblemMemory.open","ProblemMemory.find_matching","ProblemMemory.format_for_prompt",
             "SelfNarrative.write_narrative","SelfNarrative.format_for_prompt","SelfNarrative._age_str",
             "VoiceClient.speak","api_chat","ToolRegistry.execute","errors.record","errors._to_disk","errors._disk_sink")
    return {"prompts":[c["prompt"] for c in result["cases"]],
            "problem_id":result["problem_id"],
            "narrative_identity":{k:result["producer_narrative"][k] for k in ("id","content","trigger","source_id")},
            "pm_selected_ids":[c["pm_selected_ids"] for c in result["cases"]],
            "pm_texts":[c["pm_text"] for c in result["cases"]],
            "narrative_patterns":[c["narrative_query"]["params"] for c in result["cases"]],
            "narrative_row_counts":[len(c["narrative_query"]["result"]) for c in result["cases"]],
            "narrative_sentence_user_counts":[c["narrative_sentence_user_count"] for c in result["cases"]],
            "narrative_sentence_system_counts":[c["narrative_sentence_system_count"] for c in result["cases"]],
            "pm_block_user_counts":[c["pm_block_user_count"] for c in result["cases"]],
            "source_rows_unchanged":all(c["problem_before"]==c["problem_after"] and c["narrative_before"]==c["narrative_after"] for c in result["cases"]),
            "healthy_queries":all(c["narrative_query"]["returned"] and c["narrative_query"]["exception"] is None for c in result["cases"]),
            "central_original_call_counts":{k:result["source_profile_totals"][k] for k in central},
            "object_ownership":result["object_ownership"],"restoration":result["restoration"],
            "post_close_store_equal":result["canonical_logical_store_final"]==result["closed_store_readback"],
            "error_ring_empty":result["error_channel_events"]==[]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("code","workdir","output","containment-helper"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    code,workdir,output=args.code.resolve(),args.workdir.resolve(),args.output.resolve()
    problem=None
    for label,original,path in (("output",args.output,output),("workdir",args.workdir,workdir)):
        if path==code or path.is_relative_to(code):
            problem=label+"_inside_runtime"
            break
        if original.exists() or original.is_symlink() or path.exists():
            problem=label+"_already_exists_or_symlink"
            break
    if problem is None and (workdir==output or workdir.is_relative_to(output)):
        problem="output_would_be_evidence_directory"
    if problem:
        print(json.dumps({"exitcode":3,"abort_reason":"unsafe_output_or_workdir","detail":problem}))
        return 3
    sys.dont_write_bytecode=True
    helper_path=args.containment_helper.resolve()
    assert sha(helper_path.read_bytes())==HELPER_SHA
    helper=load(helper_path,"problem_narrative_containment")
    assert helper.git(code,"rev-parse","HEAD")==HEAD
    assert helper.git(code,"status","--porcelain","--untracked-files=all")==""
    assert {p:sha((code/p).read_bytes()) for p in PINS}==PINS
    script=Path(__file__).resolve()
    script_sha=sha(script.read_bytes())
    outside=named_external_paths(code)
    before,external_before=helper.runtime_snapshot(code),path_snapshot(outside)
    sys.path.insert(0,str(code))
    workdir.mkdir(parents=True,exist_ok=False)
    try:
        result=run(code,workdir,helper)
    finally:
        after,external_after=helper.runtime_snapshot(code),path_snapshot(outside)
        integrity={"runtime_entry_count_including_ignored":len(before),"runtime_unchanged":before==after,
                   "runtime_before_sha256":sha(canonical(before)),"runtime_after_sha256":sha(canonical(after)),
                   "known_external_paths":outside,"external_before":external_before,"external_after":external_after,
                   "known_external_paths_unchanged":external_before==external_after}
        write_json(workdir/"integrity.json",integrity)
        assert before==after and external_before==external_after
    assert {p:sha((code/p).read_bytes()) for p in PINS}==PINS
    assert sha(script.read_bytes())==script_sha and sha(helper_path.read_bytes())==HELPER_SHA
    assert helper.git(code,"status","--porcelain","--untracked-files=all")==""
    # Pin every actually imported runtime Python source, in addition to the
    # named preflight list. The sets need not be identical.
    for path,value in result["imported_runtime_python_sources"].items():
        assert sha((code/path).read_bytes())==value
        assert helper.git(code,"hash-object",str(code/path))==helper.git(code,"rev-parse",HEAD+":"+path)
    chosen=projection(result)
    result.update({"runtime_head":HEAD,"runtime_path":str(code),"source_pins":PINS,
                   "protocol_sha256":PROTOCOL_SHA,"script_sha256":script_sha,"python_version":platform.python_version(),
                   "integrity":integrity,"helper_dependency":{"path":str(helper_path),"sha256":HELPER_SHA,
                       "used":["git","runtime_snapshot","IsolatedErrorChannel"]},
                   "semantic_comparison":{"projection":chosen,"sha256":sha(canonical(chosen)),
                       "scope":"Only named producer/parallel-consumer outcomes, central counts and ownership/restoration. Raw whole payloads, store images, actual clocks/ages, cache/retrieval effects, source order and diagnostics remain complete for independent full comparison. No full byte equality follows from this digest."},
                   "limits":["Three actual fresh-session requests on one retained real problem/narrative; no prevalence or all-paraphrase claim.",
                             "Actual controlled model request construction, not external provider acceptance, model use or memory benefit.",
                             "The plain chosen strings contain no SQL wildcard and stay below the topic-prefix cap; neither wildcard nor truncation behavior is measured.",
                             "ProblemMemory context remains an independently measured contribution; absence of the separate narrative sentence is not global problem loss.",
                             "No production, schema, host flag, relevance policy, new defect classification, merge or Gate0 change."]})
    output.parent.mkdir(parents=True,exist_ok=True)
    write_json(output,result)
    print(json.dumps({"output":str(output),"cases":len(result["cases"]),
                      "narrative_user_counts":chosen["narrative_sentence_user_counts"],
                      "pm_block_user_counts":chosen["pm_block_user_counts"],
                      "open_calls":result["source_profile_totals"]["ProblemMemory.open"],
                      "speak_calls":result["source_profile_totals"]["VoiceClient.speak"],
                      "semantic_sha256":result["semantic_comparison"]["sha256"]},sort_keys=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
