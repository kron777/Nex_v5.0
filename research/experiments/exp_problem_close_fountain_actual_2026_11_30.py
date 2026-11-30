"""Actual PM close/resume with original Fountain prompt and normal matching.

Three direct prompt builds around one original close and one explicit resume.
Real canonical stores, tags, classifier, WorldBridge, context construction and
Writer workers. No model call, generator fire, clock/random patch or policy.
Named I/O/environment/model guards are declared containment substitutions.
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
import logging
import os
from pathlib import Path
import platform
import socket
import stat
import sys
import threading
import time
import weakref
from types import SimpleNamespace

HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
HELPER_SHA = "1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7"
PROTOCOL_SHA = "8fd9b525b1ed71f39382b4ef00fc93fd94dc18489656e60669f3f2c3294aa132"
COHORT = [("Quartz orbit 17", "Why does quartz orbit 17 recur?"),
          ("Cobalt river 29", "Why does cobalt river 29 drift?"),
          ("Velvet signal 43", "Why does velvet signal 43 repeat?")]
RESUME_COLUMNS = ["id", "title", "description", "state", "created_at",
                  "last_touched_at", "plan", "observations", "resolved_at"]
SELECT_SQL = ("SELECT id, title, description, observations FROM open_problems "
              "WHERE created_at > ?")
RETRIEVAL_LOG = "/tmp/nex5_retrieval_history.log"
PINS = {'alpha.py': '6c959b36694a3c5e00a62931df7e729a3037e9a25e779df78667a59ef1132eee', 'errors.py': '86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf', 'influence_trace.py': '6e89404d180c9206cb86dcee4715a396d1c7861768d7d1045bce796ebc989cac', 'keystone.py': '6c8698439c96685a4ffccc928b55f464416dfac53d8ddeaec9e547436e5f3ebd', 'nex_config.py': '60113f2e62d5141c40887d7d03da15df52a78aff2ab3b895e555054a0b30c0ab', 'run.py': 'babd60deb63a806605e0dcc18ca30f350c945b1bb282cfef0744d48e1ab8d555', 'substrate/__init__.py': '4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690', 'substrate/blacklist_seeds.py': '766c82355c09725d11aa1435ceaf9d9ccfa1f1a1ce7011779965cd8b20974ba0', 'substrate/db.py': '711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9', 'substrate/init_db.py': '6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d', 'substrate/koan_seeds.py': '2ca0b4fb99a66b1ffb887c6d23c31b1367052fe48a988b021bc92951c6115458', 'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b', 'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824', 'substrate/schema/beliefs.sql': 'aa19c2d6db070c2e78b86c8ddadfe6bd561382e093e5e4ef1388e96a4b541441', 'substrate/schema/conversations.sql': 'e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b', 'substrate/schema/dynamic.sql': 'bbe2b6e6f879f62043cf3220b2dd7d8e10161fff2c9634a7976371babbdb4c0a', 'substrate/schema/intel.sql': '1bf8f08896b1ef42545816e636eafbae67371a286f12310180dee95542c7435b', 'substrate/schema/probes.sql': 'b346c263bdef5838422837263dd60b6b1294a888450ad4c60b5810e7b76d4e63', 'substrate/schema/sense.sql': '0ec7741c6aa01105476abdf374c933f3f846dbfb3560154bc289d7a46772c126', 'substrate/source_kind.py': 'a77d79aeb6bb0e7e93ee24d1fce68c6890a54836f6aefcc708d3189a2235bd2c', 'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0', 'theory_x/__init__.py': 'b6edf9936a6d2027dc8e48ad7a8086c3bbf84374aa64d026c55b3d0f45d18e1c', 'theory_x/diversity/embeddings.py': '9d29a8d1ddfd34e101d220cc746b1d24a1567360dd299f94cb3d04807dd1ab4d', 'theory_x/diversity/residue.py': '038a63466c6123bfa456b806351d9d2d9bfeae108604afe535e413fe8612b8a4', 'theory_x/stage2_dynamic/__init__.py': 'b6209f7bd69e68079e49fa3ac01c6bbcc6cb5eae7429ec06d077edeb495d8909', 'theory_x/stage2_dynamic/bonsai.py': '9c84e3be7c0431a5ad7e8e7b4c8dd6894b6ed307600975aefd9a05898f5d0eb4', 'theory_x/stage2_dynamic/membrane.py': 'f28f7d21015012cbc3abdfd524cc06c021121ade91106060e3ccb64334fdce51', 'theory_x/stage6_fountain/__init__.py': 'b86f2944150ea79283de092c8c0ac5a7571d3ea8c53abc498262923d4fa08971', 'theory_x/stage6_fountain/crystallizer.py': '588b7a9ae3145a0fafe94d18f6672202ca7489eb741f3005b52f47ca6787850a', 'theory_x/stage6_fountain/generator.py': '56037fac0031ab394aebfa5712c3a488851b75845969ac4d37baeaa206b0f028', 'theory_x/stage6_fountain/readiness.py': 'f29c020f1c57a7f83a133057266f4afaefca9f48f20609fb75b34bce9efdb433', 'theory_x/stage7_sustained/__init__.py': 'c8bb8b9f45640563597a9910786dd9fa52cd3df5267b19fecc161605fa723c46', 'theory_x/stage7_sustained/problem_classify.py': '0364ec82c3a8971e1d41ab2f8fc3401a6a941569eb73c9ddae5b8ba55dfb3f45', 'theory_x/stage7_sustained/problem_memory.py': '63016aa3dfc0e57eb6463311d8944ab1c7502b69561c32d48168b77abb6f9cb3', 'theory_x/stage_affect/compositional_emotion.py': '32f5d74148dc06bf249841c9ea20ebce1c6a2b7868826d9ccea86fc00ad51149', 'theory_x/stage_self_narrative/__init__.py': '8d8f0cbb1698fbd2db64d8522e92fa80cd19dcfea3c108e4e63a666834a2fbf7', 'theory_x/stage_self_narrative/self_narrative.py': '7dfe3adbc9e98627a1ddc8dfa8c7b97a06c13ee5f171633bc28fe4e2a4c155f2', 'theory_x/stage_tom/global_workspace.py': '99f90319babb2bfb5389604a541f780eb6dffc2717ae640dc01253ef2123e2ba', 'theory_x/stage_tom/raga_detector.py': '83c95315c435e407d06058fb91d7fcf5f564d7eb36ea816c826a29cbe99c7aa4', 'theory_x/stage_tom/recursive_self.py': '449354d970abd22b8fd9e77cee27f5536177a75152e6e7b7c2c9ee801acf5483', 'theory_x/stage_tom/self_binding.py': '1412d35ce9528e68b099faea9ee9ad991a0fec00163af4170057a1b73a1fa65b', 'theory_x/substrate/activation.py': '90ccc4c9584e8b2436230709406142cabfacf9e131d13c0bee8ec1fbe6fcbb2a', 'theory_x/tag_protocol/__init__.py': 'dc0f0935f9598d0d1f388a3e232d0324b6361f53e485109b288a940141d63b46', 'theory_x/tag_protocol/tag_ops.py': '65a2ecea39de0da45fd3cd27860e20de67e2fb914f4274fe2aa1c54a36d2fead', 'theory_x/tag_protocol/writer_wrapper.py': 'd922c511fa4357629525944b71bd6bada5ee7a5f1b127aa695f36c88269f3986', 'theory_x/world_bridge/selector.py': '1273710b2d007115eaaa3f3bb80890083965ef67a11faa2bd7c932d81b3b45e0', 'voice/llm.py': 'ac22efa7595580040e0fc432103bcb3b792f16f1c2c7ecb4b729a48e022afb92', 'voice/registers.py': '9b0bafa1d06e4684e30bf61c960aacfee9282a4231b2789079badd444a33ac09'}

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

def named_external_paths(code):
    result = {RETRIEVAL_LOG}
    # Named paths are declared scope, not universal host monitoring.
    for path in sorted(code.rglob("*.py")):
        if ".git" in path.parts:
            continue
        try:
            nodes = ast.walk(ast.parse(path.read_text()))
        except (SyntaxError, UnicodeError):
            continue
        for node in nodes:
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value
                if value.startswith("/tmp/nex5") and "\n" not in value:
                    result.add(value)
    return sorted(result)


def schema_store(readers):
    return {db: serialize(reader.read("SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY type, name"))
            for db, reader in readers.items()}


def problem_block(selected):
    return ("A question you posed yourself is still open — attend to "
            "this instead of drifting:\n"
            f"  {selected['title']}\n"
            f"  {(selected['description'] or '')[:400]}\n"
            "One step forward. One observation, hypothesis, or question.")


def selected_rows(store, table):
    return sorted(store["conversations"][table], key=lambda r: r["id"])

def run(code, workdir, helper):
    import pytest
    phase = {"name": "imports"}
    calls, all_io, statements, connection_events, logs, cases = [], [], [], [], [], []
    network_attempts, embedding_attempts, model_attempts, open_calls = [], [], [], []
    observer_failures, restore_errors, bindings, unexpected_writes = [], [], [], []
    canonical_writers, writers, readers, owner_labels = {}, {}, {}, {}
    connection_registry, connection_objects, profile_counts = {}, [], Counter()
    connection_lock = threading.Lock()
    env_before, cwd_before = dict(os.environ), Path.cwd()
    original_time = time.time
    prior_profile, prior_thread_profile = sys.getprofile(), threading.getprofile()
    threads_before = {t.ident for t in threading.enumerate()}
    stderr = io_module.StringIO()
    final_store = initial_store = constructed_store = produced_store = None
    close_receipts, connection_cleanup = [], []
    final_schema = identity = methods = None
    original_open = builtins.open
    missing = object()

    def encode(value):
        if id(value) in owner_labels:
            return {"canonical_owner": owner_labels[id(value)]}
        if isinstance(value, Path):
            return str(value)
        if isinstance(value, dict):
            return {str(k): encode(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [encode(v) for v in value]
        return serialize(value)

    def bind(owner, name, wrapper):
        original = getattr(owner, name, missing)
        bindings.append((owner, name, name in vars(owner), vars(owner).get(name), original))
        setattr(owner, name, wrapper)

    def caller():
        frame = inspect.currentframe().f_back.f_back
        result = {"caller_name": frame.f_code.co_name,
                  "caller_file": str(Path(frame.f_code.co_filename).resolve()),
                  "caller_line": frame.f_lineno}
        del frame
        return result

    def failure(exc):
        return {"type": type(exc).__name__, "message": str(exc)}

    def observe(owner, name, label):
        original = getattr(owner, name)

        def observed(*args, **kwargs):
            entry = {"phase": phase["name"], "method": label, **caller(),
                     "started_real_time": time.time(), "returned": False, "exception": None}
            calls.append(entry)
            try:
                entry.update({"args": encode(args), "kwargs": encode(kwargs)})
            except BaseException as exc:
                observer_failures.append({"stage": "arguments", "method": label, **failure(exc)})
                raise
            try:
                result = original(*args, **kwargs)
            except BaseException as exc:
                entry["exception"] = failure(exc)
                raise
            try:
                entry["result"] = copy.deepcopy(encode(result))
                entry["returned_real_time"], entry["returned"] = time.time(), True
            except BaseException as exc:
                observer_failures.append({"stage": "result", "method": label, **failure(exc)})
                raise
            return result

        bind(owner, name, observed)

    def observed_io(cls, name):
        original = getattr(cls, name)

        def io_call(owner, *args, **kwargs):
            entry = {"phase": phase["name"], "db": Path(owner.db_path).stem,
                     "db_path": str(owner.db_path), "method": name, **caller(),
                     "returned": False, "exception": None}
            all_io.append(entry)
            try:
                entry.update({"args": serialize(args), "kwargs": serialize(kwargs)})
                if name != "write_many":
                    entry["sql"] = args[0] if args else kwargs["sql"]
                    entry["params"] = serialize(args[1] if len(args) > 1 else kwargs.get("params", ()))
            except BaseException as exc:
                observer_failures.append({"stage": "io_arguments", "method": name, **failure(exc)})
                raise
            try:
                result = original(owner, *args, **kwargs)
            except BaseException as exc:
                entry["exception"] = failure(exc)
                raise
            try:
                entry["result"], entry["returned"] = serialize(result), True
            except BaseException as exc:
                observer_failures.append({"stage": "io_result", "method": name, **failure(exc)})
                raise
            return result

        bind(cls, name, io_call)

    class CaptureLogs(logging.Handler):
        def emit(self, record):
            try:
                logs.append({"phase": phase["name"], "name": record.name,
                             "level": record.levelname, "message": record.getMessage(),
                             "created": record.created, "pathname": record.pathname,
                             "line": record.lineno, "function": record.funcName,
                             "exception": logging.Formatter().formatException(record.exc_info) if record.exc_info else None})
            except BaseException as exc:
                observer_failures.append({"stage": "logging_capture", **failure(exc)})
                raise

    root_logger = logging.getLogger()
    old_handlers = list(root_logger.handlers)
    capture_handler = CaptureLogs()
    root_logger.addHandler(capture_handler)
    try:
        with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stderr(stderr):
            removed_environment_keys = sorted(k for k in os.environ if k.startswith(("NEX5_", "NEX_")))
            for key in removed_environment_keys:
                patch.delenv(key, raising=False)
            data = workdir / "data"
            data.mkdir()
            settings = {"NEX5_DATA_DIR": str(data), "NEX5_SCHEMA_TRIPWIRE": "1"}
            for key, value in settings.items():
                patch.setenv(key, value)
            patch.chdir(workdir)

            def forbidden_network(*args, **kwargs):
                network_attempts.append({"phase": phase["name"], "arguments": repr(args[1:]), "kwargs": repr(kwargs)})
                raise AssertionError("Unexpected Python socket connection")

            patch.setattr(socket.socket, "connect", forbidden_network)
            patch.setattr(socket.socket, "connect_ex", forbidden_network)
            patch.setattr(socket, "create_connection", forbidden_network)
            import errors as channel
            with helper.IsolatedErrorChannel(channel, workdir) as error_scope:
                import substrate
                import substrate.db as db_module
                from substrate import Reader, Writer, db_paths
                from substrate.init_db import init_all
                from voice.llm import VoiceClient
                import theory_x
                import theory_x.stage7_sustained.problem_memory as pm_module
                import theory_x.stage7_sustained.problem_classify as classify_module
                import theory_x.stage_self_narrative.self_narrative as sn_module
                import theory_x.stage6_fountain.generator as gen_module
                import theory_x.stage6_fountain.crystallizer as crystal_module
                import theory_x.stage6_fountain as fountain_module
                import theory_x.world_bridge.selector as wb_module
                import theory_x.tag_protocol as tag_module
                from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter
                import theory_x.stage2_dynamic as dynamic_module
                from theory_x.stage2_dynamic.bonsai import BonsaiTree
                from theory_x.stage2_dynamic.membrane import Membrane
                from theory_x.stage2_dynamic import DynamicState
                import theory_x.stage_tom.recursive_self as recursive_module
                import theory_x.stage_tom.self_binding as binding_module
                import theory_x.stage_tom.global_workspace as workspace_module
                import theory_x.stage_affect.compositional_emotion as emotion_module
                import theory_x.stage_tom.raga_detector as raga_module
                import theory_x.substrate.activation as activation_module
                import theory_x.diversity.residue as residue_module
                import theory_x.diversity.reanimate as reanimate_module
                import theory_x.diversity.embeddings as embeddings
                original_embedding = embeddings.get_model

                def forbidden_embedding(*args, **kwargs):
                    embedding_attempts.append({"phase": phase["name"], "args": repr(args), "kwargs": repr(kwargs)})
                    raise AssertionError("Unexpected embedding model entry")

                patch.setattr(embeddings, "get_model", forbidden_embedding)

                def contained_open(file, mode="r", *args, **kwargs):
                    original_path = os.fspath(file)
                    target = workdir / Path(original_path).name if original_path == RETRIEVAL_LOG else file
                    entry = {"phase": phase["name"], "original": original_path, "target": str(target), "mode": mode}
                    open_calls.append(entry)
                    if any(m in mode for m in "wax+") and not Path(target).resolve().is_relative_to(workdir):
                        unexpected_writes.append(entry)
                        raise AssertionError("Unexpected Fountain write outside the evidence directory")
                    return original_open(target, mode, *args, **kwargs)

                bind(gen_module, "open", contained_open)
                original_connect = db_module.connect

                def connection_info(connection, path=None):
                    key = id(connection)
                    with connection_lock:
                        existing = connection_registry.get(key)
                        if existing is not None and existing["reference"]() is connection:
                            return existing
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
                        existing = connection_registry.get(key)
                        if existing is not None and existing["reference"]() is connection:
                            return existing
                        item = {"connection_index": len(connection_events) + 1,
                                "db_path": str(path), "created_phase": phase["name"],
                                "reference": weakref.ref(connection)}
                        connection_registry[key] = item
                        connection_objects.append(item)
                        connection_events.append({k: v for k, v in item.items() if k != "reference"})
                    return item

                def observed_connect(*args, **kwargs):
                    path = str(args[0] if args else kwargs["db_path"])
                    if path.startswith("file:"):
                        path_check = path[5:].split("?", 1)[0]
                    else:
                        path_check = path
                    if not Path(path_check).resolve().is_relative_to(data):
                        unexpected_writes.append({"phase": phase["name"], "kind": "unexpected_database", "path": path})
                        raise AssertionError("Canonical connection escaped the temporary data root")
                    connection = original_connect(*args, **kwargs)
                    connection_info(connection, path)
                    return connection

                # Patch aliases, not connections/cursors: every returned object
                # and original query remains the actual canonical object/code.
                connect_aliases = []
                for module_name, module in list(sys.modules.items()):
                    filename = getattr(module, "__file__", None)
                    if filename and Path(filename).resolve().is_relative_to(code):
                        for name, value in list(vars(module).items()):
                            if value is original_connect:
                                connect_aliases.append(module_name + "." + name)
                                bind(module, name, observed_connect)

                def observe_statement(cls, name):
                    original = getattr(cls, name)

                    def statement_call(owner, *args, **kwargs):
                        connection = owner.connection if hasattr(owner, "connection") else owner
                        try:
                            info = connection_info(connection)
                            entry = {"phase": phase["name"], "connection_index": info["connection_index"],
                                     "db_path": info["db_path"], "api": cls.__name__ + "." + name,
                                     "args": encode(args), "kwargs": encode(kwargs), **caller(),
                                     "returned": False, "exception": None}
                            statements.append(entry)
                        except BaseException as exc:
                            observer_failures.append({"stage": "statement_capture", **failure(exc)})
                            raise
                        try:
                            result = original(owner, *args, **kwargs)
                        except BaseException as exc:
                            entry["exception"] = failure(exc)
                            raise
                        entry["returned"] = True
                        entry["return_type"] = type(result).__name__
                        # Do not fetch or replace the native returned cursor.
                        return result

                    bind(cls, name, statement_call)

                methods = {
                    "init_all": init_all, "Writer.__init__": Writer.__init__, "Writer._run": Writer._run,
                    "Writer.close": Writer.close, "Writer.submit": Writer.submit, "Writer.write": Writer.write,
                    "Writer.write_many": Writer.write_many, "Reader.read": Reader.read, "Reader.read_one": Reader.read_one,
                    "canonical.connect": original_connect,
                    "TaggingBeliefWriter.__init__": TaggingBeliefWriter.__init__,
                    "TaggingBeliefWriter.write": TaggingBeliefWriter.write,
                    "tag_protocol.generate": tag_module.generate,
                    "VoiceClient.__init__": VoiceClient.__init__, "VoiceClient.speak": VoiceClient.speak,
                    "FountainGenerator.__init__": gen_module.FountainGenerator.__init__,
                    "FountainGenerator._build_prompt": gen_module.FountainGenerator._build_prompt,
                    "FountainGenerator._retrieve_context_beliefs": gen_module.FountainGenerator._retrieve_context_beliefs,
                    "FountainGenerator.generate": gen_module.FountainGenerator.generate,
                    "FountainGenerator._generate": gen_module.FountainGenerator._generate,
                    "build_fountain": fountain_module.build_fountain, "build_dynamic": dynamic_module.build_dynamic,
                    "DynamicState.status": DynamicState.status, "BonsaiTree.init_tree": BonsaiTree.init_tree,
                    "BonsaiTree.snapshot": BonsaiTree.snapshot, "BonsaiTree.attend": BonsaiTree.attend,
                    "WorldBridgeSelector.__init__": wb_module.WorldBridgeSelector.__init__,
                    "WorldBridgeSelector.select_and_log": wb_module.WorldBridgeSelector.select_and_log,
                    "WorldBridgeSelector._identify_active_streams": wb_module.WorldBridgeSelector._identify_active_streams,
                    "WorldBridgeSelector._compute_stream_cadences": wb_module.WorldBridgeSelector._compute_stream_cadences,
                    "WorldBridgeSelector._log_selection": wb_module.WorldBridgeSelector._log_selection,
                    "WorldBridgeSelector._pick_events": wb_module.WorldBridgeSelector._pick_events,
                    "recursive_self.format_for_prompt": recursive_module.format_for_prompt,
                    "recursive_self.perturbation": recursive_module.perturbation,
                    "recursive_self._bound_state": recursive_module._bound_state,
                    "self_binding.bind": binding_module.bind,
                    "activation.bump_activation": activation_module.bump_activation,
                    "residue.pop_residue": residue_module.pop_residue,
                    "residue.save_residue": residue_module.save_residue,
                    "reanimate.pop_reanimated": reanimate_module.pop_reanimated,
                    "errors.record": channel.record, "errors._to_disk": channel._to_disk, "errors._disk_sink": channel._disk_sink,
                    "problem_classify.is_real_question": classify_module.is_real_question,
                    "problem_classify.is_template": classify_module.is_template,
                    "problem_classify.has_anchor": classify_module.has_anchor,
                    "crystallizer._has_anchor": crystal_module._has_anchor,
                    "ProblemMemory._clean_tokens": pm_module._clean_tokens,
                }
                for name in ("open", "close", "resume", "select_for_injection", "find_matching", "list_open",
                             "format_for_prompt", "observe", "touch", "update_plan", "tick", "decay"):
                    methods["ProblemMemory." + name] = getattr(pm_module.ProblemMemory, name)
                for name in ("write_narrative", "format_for_prompt", "tick", "decay"):
                    methods["SelfNarrative." + name] = getattr(sn_module.SelfNarrative, name)
                for name in ("_read_emotion", "_read_raga", "_read_dominant_drive", "_read_attention", "_read_substrate"):
                    methods["self_binding." + name] = getattr(binding_module, name)
                codes = {fn.__code__: name for name, fn in methods.items()}

                def profile(frame, event, arg):
                    if event == "call" and frame.f_code in codes:
                        profile_counts[(phase["name"], codes[frame.f_code], threading.current_thread().name)] += 1

                for cls, name in ((Reader, "read"), (Reader, "read_one"), (Writer, "write"), (Writer, "write_many")):
                    observed_io(cls, name)
                for cls in (db_module._TripwireConnection, db_module._TripwireCursor):
                    for name in ("execute", "executemany", "executescript"):
                        observe_statement(cls, name)
                for owner, names, prefix in (
                    (tag_module, ("generate",), "tag_protocol"),
                    (classify_module, ("is_real_question", "is_template", "has_anchor"), "problem_classify"),
                    (crystal_module, ("_has_anchor",), "crystallizer"),
                    (pm_module, ("_clean_tokens",), "ProblemMemory"),
                    (recursive_module, ("format_for_prompt", "perturbation", "_bound_state"), "recursive_self"),
                    (binding_module, ("bind", "_read_emotion", "_read_raga", "_read_dominant_drive", "_read_attention", "_read_substrate"), "self_binding"),
                    (activation_module, ("bump_activation",), "activation"),
                    (residue_module, ("pop_residue", "save_residue"), "residue"),
                ):
                    for name in names:
                        observe(owner, name, prefix + "." + name)
                sys.setprofile(profile)
                threading.setprofile(profile)
                try:
                    phase["name"] = "canonical_initialization"
                    init_all()
                    paths = db_paths()
                    assert len(paths) == 6 and all(Path(p).resolve().is_relative_to(data) for p in paths.values())
                    phase["name"] = "canonical_handles"
                    for name, path in paths.items():
                        canonical_writers[name] = Writer(path, name=name)
                    writers = dict(canonical_writers)
                    writers["beliefs"] = TaggingBeliefWriter(canonical_writers["beliefs"])
                    readers = {name: Reader(path) for name, path in paths.items()}
                    for name, owner in canonical_writers.items():
                        owner_labels[id(owner)] = "canonical_writer." + name
                    owner_labels[id(writers["beliefs"])] = "tagging_writer.beliefs"
                    for name, owner in readers.items():
                        owner_labels[id(owner)] = "canonical_reader." + name
                    phase["name"] = "observer_store_initialized"
                    initial_store, initial_schema = logical_store(readers), schema_store(readers)
                    initial_beliefs = sorted(initial_store["beliefs"]["beliefs"], key=lambda r: r["id"])
                    assert len(initial_beliefs) == 76
                    assert all(r["locked"] == 1 and r["paused"] == 0 and r["tier"] == 1 for r in initial_beliefs)
                    assert selected_rows(initial_store, "open_problems") == selected_rows(initial_store, "narrative_log") == []
                    assert initial_store["sense"]["sense_events"] == []
                    phase["name"] = "construct_components"
                    narrative = sn_module.SelfNarrative(writers["conversations"], readers["conversations"])
                    memory = pm_module.ProblemMemory(writers["conversations"], readers["conversations"], self_narrative=narrative)
                    bridge = wb_module.WorldBridgeSelector(str(paths["sense"]), str(paths["beliefs"]),
                                                          sense_reader=readers["sense"], beliefs_writer=writers["beliefs"])

                    def forbidden_model(url, payload):
                        model_attempts.append({"phase": phase["name"], "url": url, "payload": copy.deepcopy(payload)})
                        raise AssertionError("Unexpected model request; direct prompt composition only")

                    voice = VoiceClient(request_fn=forbidden_model)
                    generator = gen_module.FountainGenerator(
                        sense_writer=writers["sense"], dynamic_writer=writers["dynamic"], voice_client=voice,
                        dynamic_reader=readers["dynamic"], beliefs_writer=writers["beliefs"], beliefs_reader=readers["beliefs"],
                        problem_memory=memory, sense_reader=readers["sense"], world_bridge_selector=bridge,
                        conversations_reader=readers["conversations"])
                    tree = BonsaiTree(sense_reader=readers["sense"])
                    tree.init_tree()
                    membrane = Membrane()
                    dynamic = DynamicState(tree=tree, membrane=membrane, crystallizer=None, drive_detector=None,
                                           writers=writers, readers=readers)
                    identity = {
                        "memory_reader_is_shared": memory._reader is readers["conversations"],
                        "memory_writer_is_shared": memory._writer is writers["conversations"],
                        "memory_narrative_is_shared": memory._self_narrative is narrative,
                        "narrative_reader_is_shared": narrative._reader is readers["conversations"],
                        "narrative_writer_is_shared": narrative._writer is writers["conversations"],
                        "bridge_reader_is_shared": bridge._sense_reader is readers["sense"],
                        "bridge_writer_is_shared": bridge._beliefs_writer is writers["beliefs"],
                        "generator_problem_memory_is_shared": generator._problem_memory is memory,
                        "generator_bridge_is_shared": generator._world_bridge_selector is bridge,
                        "generator_dynamic_reader_is_shared": generator._dynamic_reader is readers["dynamic"],
                        "generator_dynamic_writer_is_shared": generator._dynamic_writer is writers["dynamic"],
                        "generator_beliefs_reader_is_shared": generator._beliefs_reader is readers["beliefs"],
                        "generator_beliefs_writer_is_shared": generator._beliefs_writer is writers["beliefs"],
                        "generator_sense_reader_is_shared": generator._sense_reader is readers["sense"],
                        "generator_sense_writer_is_shared": generator._sense_writer is writers["sense"],
                        "generator_conversations_reader_is_shared": generator._conversations_reader is readers["conversations"],
                        "dynamic_writer_mapping_is_shared": dynamic.writers is writers,
                        "dynamic_reader_mapping_is_shared": dynamic.readers is readers,
                        "tree_sense_reader_is_shared": tree._sense_reader is readers["sense"],
                        "dynamic_unused_services_absent": dynamic.crystallizer is None and dynamic.drive_detector is None,
                        "stage_tom_narrative_absent": generator._self_narrative is None,
                    }
                    assert all(identity.values()), identity
                    assert gen_module._WIDE_MODES_ON is False and wb_module.ENABLED is True
                    for name in ("open", "close", "resume", "select_for_injection", "find_matching", "list_open"):
                        observe(memory, name, "ProblemMemory." + name)
                    observe(narrative, "write_narrative", "SelfNarrative.write_narrative")
                    for name in ("select_and_log", "_identify_active_streams", "_compute_stream_cadences", "_log_selection"):
                        observe(bridge, name, "WorldBridgeSelector." + name)
                    for name in ("_build_prompt", "_retrieve_context_beliefs"):
                        observe(generator, name, "FountainGenerator." + name)
                    observe(dynamic, "status", "DynamicState.status")
                    phase["name"] = "observer_store_constructed"
                    constructed_store, constructed_schema = logical_store(readers), schema_store(readers)
                    phase["name"] = "problem_production"
                    problem_ids = [memory.open(title, description) for title, description in COHORT]
                    phase["name"] = "observer_store_produced"
                    produced_store = logical_store(readers)
                    produced_problems = selected_rows(produced_store, "open_problems")
                    produced_narratives = selected_rows(produced_store, "narrative_log")
                    assert len(set(problem_ids)) == 3 and [r["id"] for r in produced_problems] == problem_ids
                    assert len(produced_narratives) == 3
                    tag_calls = [c for c in calls if c["method"] == "tag_protocol.generate"]
                    assert len(tag_calls) == 3 and all(c["returned"] and not c["exception"] for c in tag_calls)
                    for row, note, tag_call, (title, description) in zip(produced_problems, produced_narratives, tag_calls, COHORT):
                        assert (row["title"], row["description"], row["state"]) == (title, description, "open")
                        assert row["created_at"] == row["last_touched_at"] and row["resolved_at"] is None
                        assert json.loads(row["observations"]) == [] and row["plan"] == ""
                        assert json.loads(row["tags"]) == tag_call["result"]
                        assert tag_call["args"] == [title + " " + description]
                        assert (note["content"], note["trigger"], note["source_id"]) == (
                            "Beginning to track open problem: '" + title + "'", "problem_opened", row["id"])
                        assert note["created_at"] >= row["created_at"]
                    previous_store, winner, close_observation, resume_observation = produced_store, None, None, None
                    def generator_state():
                        names = ("_last_problem_injection_ts", "_last_fire_ts", "_total_fires",
                                 "_pending_problem_injection", "_last_fountain_output", "_last_prompt_blocks",
                                 "_pending_nudge_active", "_last_fire_mode", "_last_focal_item", "_assoc_shown",
                                 "_consecutive_stillness", "_last_rut_notice_ts", "_stakes_active",
                                 "_advancements_breached", "_last_drive_probe_tick", "_pending_echo_anchor")
                        return {name: copy.deepcopy(serialize(getattr(generator, name)))
                                for name in names if hasattr(generator, name)}

                    def no_fires(value):
                        assert value["_last_problem_injection_ts"] == value["_last_fire_ts"] == 0.0
                        assert value["_total_fires"] == 0 and value["_last_fountain_output"] is None

                    def one(observed, method):
                        found = [row for row in observed if row["method"] == method]
                        assert len(found) == 1, (method, len(found))
                        assert found[0]["returned"] and found[0]["exception"] is None, found[0]
                        return found[0]

                    for index, label in enumerate(("open", "closed", "resumed")):
                        folder = workdir / (str(index + 1) + "_" + label)
                        folder.mkdir()
                        before_control = previous_store
                        if label == "closed":
                            phase["name"] = "control_close"
                            start_calls, start_io = len(calls), len(all_io)
                            result = memory.close(winner["id"])
                            control_calls, control_io = calls[start_calls:], all_io[start_io:]
                            assert result is None
                            phase["name"] = "observer_store_after_close"
                            previous_store = logical_store(readers)
                            old_rows = {r["id"]: r for r in selected_rows(before_control, "open_problems")}
                            new_rows = {r["id"]: r for r in selected_rows(previous_store, "open_problems")}
                            update = [r for r in control_io if r["method"] == "write" and r["sql"].startswith("UPDATE open_problems")]
                            assert len(update) == 1 and update[0]["returned"] and update[0]["exception"] is None
                            now, touched, pid = update[0]["params"]
                            assert now == touched and pid == winner["id"]
                            expected_row = dict(old_rows[pid], state="closed", resolved_at=now, last_touched_at=now)
                            assert new_rows[pid] == expected_row and now > old_rows[pid]["last_touched_at"]
                            assert all(new_rows[k] == old_rows[k] for k in old_rows if k != pid)
                            close_call = one(control_calls, "ProblemMemory.close")
                            assert close_call["started_real_time"] <= now <= close_call["returned_real_time"]
                            one(control_calls, "SelfNarrative.write_narrative")
                            notes = selected_rows(previous_store, "narrative_log")
                            assert len(notes) == 4 and notes[:3] == produced_narratives
                            closed_note = notes[3]
                            assert (closed_note["content"], closed_note["trigger"], closed_note["source_id"]) == (
                                "Problem resolved: '" + winner["title"] + "'", "problem_closed", pid)
                            assert closed_note["created_at"] >= now
                            allowed = {("conversations", "open_problems"), ("conversations", "narrative_log"),
                                       ("conversations", "sqlite_sequence")}
                            for db, tables in before_control.items():
                                for table, rows in tables.items():
                                    if (db, table) not in allowed:
                                        assert previous_store[db][table] == rows, (db, table)
                            close_observation = {"result": result, "calls": control_calls, "io": control_io,
                                                 "store_before": before_control, "store_after": previous_store}
                        elif label == "resumed":
                            phase["name"] = "control_resume"
                            start_calls, start_io = len(calls), len(all_io)
                            result = memory.resume(winner["id"])
                            control_calls, control_io = calls[start_calls:], all_io[start_io:]
                            phase["name"] = "observer_store_after_resume"
                            previous_store = logical_store(readers)
                            stored = next(r for r in selected_rows(previous_store, "open_problems") if r["id"] == winner["id"])
                            expected = {name: copy.deepcopy(stored[name]) for name in RESUME_COLUMNS}
                            expected["observations"] = json.loads(expected["observations"] or "[]")
                            assert result == expected and result["state"] == "closed" and "tags" not in result
                            assert previous_store == before_control
                            assert not [r for r in control_io if r["method"] in {"write", "write_many"}]
                            one(control_calls, "ProblemMemory.resume")
                            resume_observation = {"result": result, "calls": control_calls, "io": control_io,
                                                  "stored_full_row": stored, "store_before": before_control,
                                                  "store_after": previous_store}

                        before_build = previous_store
                        before_generator = generator_state()
                        no_fires(before_generator)
                        phase["name"] = "arguments_" + label
                        start_calls, start_io = len(calls), len(all_io)
                        dynamic_status = dynamic.status()
                        count_rows = readers["beliefs"].read("SELECT COUNT(*) as cnt FROM beliefs")
                        tier_rows = readers["beliefs"].read("SELECT tier, COUNT(*) as cnt FROM beliefs GROUP BY tier ORDER BY tier")
                        belief_count = count_rows[0]["cnt"] if count_rows else 0
                        tier_dist = {str(row["tier"]): row["cnt"] for row in tier_rows}
                        argument_calls, argument_io = calls[start_calls:], all_io[start_io:]
                        assert belief_count == 76 and tier_dist == {"1": 76}
                        assert dynamic_status["total_branches"] == 10 and dynamic_status["pipeline_runs"] == 0
                        phase["name"] = "build_" + label
                        start_calls, start_io, start_statements, start_logs = len(calls), len(all_io), len(statements), len(logs)
                        prompt, manifest = generator._build_prompt(dynamic_status, belief_count, tier_dist)
                        build_calls, build_io = calls[start_calls:], all_io[start_io:]
                        build_statements, build_logs = statements[start_statements:], logs[start_logs:]
                        after_generator = generator_state()
                        no_fires(after_generator)
                        selected = copy.deepcopy(generator._pending_problem_injection)
                        selection_call = one(build_calls, "ProblemMemory.select_for_injection")
                        assert selected is not None and selection_call["result"] == selected
                        assert set(selected) == {"id", "title", "description"}
                        if winner is None:
                            winner = copy.deepcopy(selected)
                        # Predictions are checked, not supplied to the source.
                        assert selected == winner, {"prediction": winner, "actual": selected}
                        selector_reads = [r for r in build_io if r.get("sql") == SELECT_SQL and r["method"] == "read"]
                        assert len(selector_reads) == 1
                        query = selector_reads[0]
                        assert query["returned"] and query["exception"] is None and len(query["result"]) == 3
                        assert set(r["id"] for r in query["result"]) == set(problem_ids)
                        cutoff = query["params"][0]
                        assert all(r["created_at"] > cutoff for r in selected_rows(before_build, "open_problems"))
                        assert all(json.loads(r["observations"] or "[]") == [] for r in query["result"])
                        assert selected["id"] == query["result"][0]["id"]
                        classifications = [c for c in build_calls if c["method"] == "problem_classify.is_real_question"]
                        assert len(classifications) == 3
                        assert all(c["returned"] and c["exception"] is None and c["result"] is True for c in classifications)
                        assert [c["args"] for c in classifications] == [[r["title"], r["description"]] for r in query["result"]]
                        for method, verdict in (("problem_classify.is_template", False), ("problem_classify.has_anchor", True),
                                                ("crystallizer._has_anchor", True)):
                            observed = [c for c in build_calls if c["method"] == method]
                            assert len(observed) == 3 and all(c["returned"] and c["exception"] is None and c["result"] is verdict for c in observed)
                        wb = one(build_calls, "WorldBridgeSelector.select_and_log")
                        assert wb["kwargs"] == {"mark_injected": True} and wb["result"] == []
                        wb_reads = [r for r in build_io if r["method"] == "read" and r["db"] == "sense"
                                    and r["caller_name"] in {"_compute_stream_cadences", "_identify_active_streams"}]
                        assert len(wb_reads) == 2 and all(r["returned"] and r["exception"] is None and r["result"] == [] for r in wb_reads)
                        assert one(build_calls, "WorldBridgeSelector._identify_active_streams")["result"] == []
                        assert one(build_calls, "WorldBridgeSelector._compute_stream_cadences")["result"] == {}
                        one(build_calls, "WorldBridgeSelector._log_selection")
                        block = problem_block(selected)
                        assert prompt.count(block) == 1
                        assert one(build_calls, "FountainGenerator._build_prompt")["result"] == [prompt, serialize(manifest)]
                        binds = [c for c in build_calls if c["method"] == "self_binding.bind"]
                        assert len(binds) == 2 and all(c["returned"] and c["exception"] is None for c in binds)
                        assert all(c["kwargs"] == {"dynamic_writer": {"canonical_owner": "canonical_writer.dynamic"}} for c in binds)

                        phase["name"] = "matcher_" + label
                        start_calls, start_io = len(calls), len(all_io)
                        matches = memory.find_matching(winner["title"])
                        matcher_calls, matcher_io = calls[start_calls:], all_io[start_io:]
                        matching_call = one(matcher_calls, "ProblemMemory.find_matching")
                        assert matching_call["result"] == serialize(matches)
                        assert [r["id"] for r in matches] == ([winner["id"]] if index == 0 else [])
                        list_call = one(matcher_calls, "ProblemMemory.list_open")
                        assert len(list_call["result"]) == (3 if index == 0 else 2)
                        assert all(r["state"] == "open" for r in list_call["result"])
                        open_reads = [r for r in matcher_io if r["method"] == "read"]
                        assert len(open_reads) == 1 and "WHERE state = 'open'" in open_reads[0]["sql"]
                        assert open_reads[0]["returned"] and open_reads[0]["exception"] is None
                        tokens = [c for c in matcher_calls if c["method"] == "ProblemMemory._clean_tokens"]
                        assert len(tokens) == (4 if index == 0 else 3) and all(c["returned"] and not c["exception"] for c in tokens)
                        assert tokens[0]["args"] == [winner["title"]] and len(tokens[0]["result"]) >= 2

                        phase["name"] = "observer_store_after_" + label
                        after_store, after_schema = logical_store(readers), schema_store(readers)
                        assert selected_rows(after_store, "open_problems") == selected_rows(before_build, "open_problems")
                        assert selected_rows(after_store, "narrative_log") == selected_rows(before_build, "narrative_log")
                        selected_row = next(r for r in selected_rows(after_store, "open_problems") if r["id"] == winner["id"])
                        assert selected_row["state"] == ("open" if index == 0 else "closed")
                        assert sorted(after_store["beliefs"]["beliefs"], key=lambda r: r["id"]) == initial_beliefs
                        assert after_store["sense"]["sense_events"] == [] and after_store["dynamic"]["fountain_events"] == []
                        old_wb_ids = {r["id"] for r in before_build["beliefs"]["world_bridge_log"]}
                        added_wb = [r for r in after_store["beliefs"]["world_bridge_log"] if r["id"] not in old_wb_ids]
                        assert len(added_wb) == 1
                        wb_row = added_wb[0]
                        assert (json.loads(wb_row["selected_events_json"]), wb_row["selection_count"], wb_row["streams_seen"],
                                wb_row["injected"], wb_row["notes"], wb_row["fountain_event_id"]) == ([], 0, "", 0, "no_active_streams", None)
                        wb_writes = [r for r in build_io if r["method"] == "write" and r["db"] == "beliefs"
                                     and " ".join(r.get("sql", "").split()).startswith("INSERT INTO world_bridge_log ")]
                        assert len(wb_writes) == 1 and wb_writes[0]["returned"] and wb_writes[0]["exception"] is None
                        assert wb_row["ts"] == wb_writes[0]["params"][0]
                        old_history_ids = {r["id"] for r in before_build["dynamic"].get("self_state_history", [])}
                        added_history = sorted([r for r in after_store["dynamic"]["self_state_history"] if r["id"] not in old_history_ids], key=lambda r: r["id"])
                        assert len(added_history) == 2
                        for item, source_call in zip(added_history, binds):
                            assert item["synthesis"] == source_call["result"]["synthesis"]
                            assert json.loads(item["components"]) == source_call["result"]["components"]
                            assert source_call["started_real_time"] <= item["bound_at"] <= source_call["returned_real_time"]
                        assert len(after_store["dynamic"]["self_state_history"]) == 2 * (index + 1)
                        actual_context = one(build_calls, "FountainGenerator._retrieve_context_beliefs")["result"]
                        activation_calls = [c for c in build_calls if c["method"] == "activation.bump_activation"]
                        assert [c["args"][1] for c in activation_calls] == [r["id"] for r in actual_context if r["id"]]
                        assert all(c["returned"] and c["exception"] is None for c in activation_calls)
                        assert not observer_failures and not network_attempts and not embedding_attempts and not model_attempts and not unexpected_writes
                        stage_result = {
                            "stage": label, "selected": selected, "selected_full_row": selected_row,
                            "prompt": prompt, "prompt_sha256": sha(prompt.encode()), "problem_block": block,
                            "problem_block_count": prompt.count(block), "retrieval_manifest": serialize(manifest),
                            "matcher_selected_ids": [r["id"] for r in matches], "matcher_result": serialize(matches),
                            "arguments": {"dynamic_status": dynamic_status, "belief_count": belief_count, "tier_dist": tier_dist,
                                          "calls": argument_calls, "io": argument_io},
                            "builder_calls": build_calls, "builder_io": build_io,
                            "builder_statement_outcomes": build_statements, "builder_logging": build_logs,
                            "matcher_calls": matcher_calls, "matcher_io": matcher_io,
                            "generator_before": before_generator, "generator_after": after_generator,
                            "store_before_build": before_build, "store_after": after_store, "schema_after": after_schema,
                            "world_bridge_added_row": wb_row, "self_state_history_added": added_history,
                            "error_channel_events_after": error_scope.events(),
                            "retrieval_log_after": (workdir / Path(RETRIEVAL_LOG).name).read_text(),
                        }
                        write_json(folder / "observation.json", stage_result)
                        cases.append(stage_result)
                        previous_store, final_schema = after_store, after_schema
                    final_store = previous_store
                    assert "open_problems tag gen failed" not in stderr.getvalue()
                    assert len(cases) == 3 and close_observation is not None and resume_observation is not None
                finally:
                    phase["name"] = "cleanup"
                    for name, writer in canonical_writers.items():
                        try:
                            writer.close()
                        except BaseException as exc:
                            restore_errors.append({"stage": "writer_close", "db": name, **failure(exc)})
                    close_receipts = [{"db": name, "queue_pending": writer._queue.qsize(),
                                       "worker_reference_cleared": writer._thread is None,
                                       "cleanup_owner": "original canonical inner Writer"}
                                      for name, writer in canonical_writers.items()]
                    # Weak references do not prolong source connection lifetime.
                    # Close any still-live native handles only after the Writers.
                    for item in list(connection_objects):
                        record = {k: v for k, v in item.items() if k != "reference"}
                        connection = item["reference"]()
                        if connection is None:
                            record["cleanup_status"] = "already_released"
                        else:
                            try:
                                unused = connection.in_transaction
                            except db_module.Error as exc:
                                if type(exc).__name__ == "ProgrammingError" and str(exc) == "Cannot operate on a closed database.":
                                    record["cleanup_status"] = "already_closed"
                                else:
                                    record["cleanup_status"] = "inspection_failed"
                                    record["exception"] = failure(exc)
                                    restore_errors.append({"stage": "connection_inspection", **failure(exc)})
                            else:
                                try:
                                    connection.close()
                                    record["cleanup_status"] = "remaining_native_handle_closed_by_fixture"
                                except BaseException as exc:
                                    record["cleanup_status"] = "close_failed"
                                    record["exception"] = failure(exc)
                                    restore_errors.append({"stage": "connection_cleanup", **failure(exc)})
                        connection_cleanup.append(record)
                        del connection
                    for owner, name, had_own, own_value, original in reversed(bindings):
                        try:
                            if had_own:
                                setattr(owner, name, own_value)
                            else:
                                delattr(owner, name)
                            assert (name in vars(owner)) == had_own
                            resolved = getattr(owner, name, missing)
                            assert getattr(resolved, "__func__", resolved) is getattr(original, "__func__", original)
                        except BaseException as exc:
                            restore_errors.append({"stage": "restore_binding", "name": name, **failure(exc)})
                    bindings.clear()
                    sys.setprofile(prior_profile)
                    threading.setprofile(prior_thread_profile)
                    write_json(workdir / "partial-observations.json", {
                        "complete_three_stage_body": final_store is not None, "completed_stages": len(cases),
                        "calls": calls, "canonical_api_io": all_io, "canonical_statement_outcomes": statements,
                        "logging": logs, "stderr": stderr.getvalue(), "observer_failures": observer_failures,
                        "close_receipts": close_receipts, "connection_cleanup": connection_cleanup,
                        "restore_errors": restore_errors, "profile_counts": [
                            {"phase": p, "method": m, "thread": t, "count": n}
                            for (p, m, t), n in sorted(profile_counts.items())]})

                assert len(close_receipts) == 6 and all(r["queue_pending"] == 0 and r["worker_reference_cleared"] for r in close_receipts)
                assert not restore_errors and not observer_failures
                assert all(t.ident in threads_before for t in threading.enumerate())
                assert all(c["returned"] and c["exception"] is None for c in calls)
                assert not network_attempts and not embedding_attempts and not model_attempts and not unexpected_writes
                assert time.time is original_time and pm_module.time is sn_module.time is gen_module.time is time
                totals = {name: sum(n for (p, m, t), n in profile_counts.items() if m == name) for name in methods}
                expected_counts = {"init_all": 1, "Writer.__init__": 12, "Writer._run": 12, "Writer.close": 12,
                                   "TaggingBeliefWriter.__init__": 1, "VoiceClient.__init__": 1,
                                   "FountainGenerator.__init__": 1, "FountainGenerator._build_prompt": 3,
                                   "FountainGenerator._retrieve_context_beliefs": 3,
                                   "ProblemMemory.open": 3, "ProblemMemory.close": 1, "ProblemMemory.resume": 1,
                                   "ProblemMemory.select_for_injection": 3, "ProblemMemory.find_matching": 3,
                                   "ProblemMemory.list_open": 3, "ProblemMemory._clean_tokens": 10,
                                   "tag_protocol.generate": 3, "SelfNarrative.write_narrative": 4,
                                   "WorldBridgeSelector.__init__": 1, "WorldBridgeSelector.select_and_log": 3,
                                   "WorldBridgeSelector._identify_active_streams": 3,
                                   "WorldBridgeSelector._compute_stream_cadences": 3, "WorldBridgeSelector._log_selection": 3,
                                   "problem_classify.is_real_question": 9, "problem_classify.is_template": 9,
                                   "problem_classify.has_anchor": 9, "crystallizer._has_anchor": 9,
                                   "DynamicState.status": 3, "BonsaiTree.init_tree": 1, "BonsaiTree.snapshot": 3,
                                   "recursive_self.format_for_prompt": 3, "recursive_self.perturbation": 6,
                                   "recursive_self._bound_state": 6, "self_binding.bind": 6}
                for name, expected in expected_counts.items():
                    assert totals[name] == expected, (name, totals[name], expected)
                zero_methods = ["VoiceClient.speak", "FountainGenerator.generate", "FountainGenerator._generate",
                                "build_dynamic", "build_fountain", "BonsaiTree.attend", "reanimate.pop_reanimated",
                                "ProblemMemory.observe", "ProblemMemory.touch", "ProblemMemory.update_plan",
                                "ProblemMemory.tick", "ProblemMemory.decay", "ProblemMemory.format_for_prompt",
                                "SelfNarrative.format_for_prompt", "SelfNarrative.tick", "SelfNarrative.decay",
                                "WorldBridgeSelector._pick_events"]
                assert all(totals[name] == 0 for name in zero_methods), {name: totals[name] for name in zero_methods}
                final_errors, final_disk = error_scope.events(), error_scope.observe_disk()
                debug_context = [e for e in final_errors if e["source"] == "stage6_fountain"
                                 and e["level"] == "DEBUG" and e["message"].startswith("Fountain context: ")]
                assert len(debug_context) == 3
                assert totals["errors.record"] >= 3 and totals["errors._to_disk"] >= 3
                assert final_disk["lazy_sink_failed"] is False
                phase["name"] = "closed_store_readback"
                closed_files_before = {name: {"bytes": Path(path).stat().st_size, "sha256": sha(Path(path).read_bytes())}
                                       for name, path in paths.items()}
                closed_store, closed_schema = logical_store(readers), schema_store(readers)
                closed_files_after = {name: {"bytes": Path(path).stat().st_size, "sha256": sha(Path(path).read_bytes())}
                                      for name, path in paths.items()}
                assert closed_store == final_store and closed_schema == final_schema and closed_files_before == closed_files_after
                imported_sources = {}
                for name, module in sorted(sys.modules.items()):
                    filename = getattr(module, "__file__", None)
                    if filename and Path(filename).suffix == ".py" and Path(filename).resolve().is_relative_to(code):
                        path = Path(filename).resolve()
                        imported_sources[str(path.relative_to(code))] = sha(path.read_bytes())
                source_inventory = {name: {"path": str(Path(fn.__code__.co_filename).relative_to(code)),
                                           "first_line": fn.__code__.co_firstlineno} for name, fn in methods.items()}
                db_files = {str(p.relative_to(workdir)): {"bytes": p.stat().st_size, "sha256": sha(p.read_bytes())}
                            for p in sorted(data.rglob("*")) if p.is_file()}
                retrieval_log = {"relative_path": Path(RETRIEVAL_LOG).name,
                                 "text": (workdir / Path(RETRIEVAL_LOG).name).read_text(),
                                 "sha256": sha((workdir / Path(RETRIEVAL_LOG).name).read_bytes())}
            error_receipt = copy.deepcopy(error_scope.receipt)
    finally:
        root_logger.removeHandler(capture_handler)
        capture_handler.close()

    restoration = {"environment": dict(os.environ) == env_before, "cwd": Path.cwd() == cwd_before,
                   "profile_main": sys.getprofile() is prior_profile, "profile_threads": threading.getprofile() is prior_thread_profile,
                   "observer_bindings": not bindings and not restore_errors, "time_function": time.time is original_time,
                   "logging_handlers": root_logger.handlers == old_handlers,
                   "generator_open_binding": getattr(gen_module, "open", builtins.open) is original_open and "open" not in vars(gen_module),
                   "embedding_guard": embeddings.get_model is original_embedding,
                   "canonical_connect_binding": db_module.connect is original_connect,
                   "new_threads_absent": all(t.ident in threads_before for t in threading.enumerate())}
    assert all(restoration.values()), restoration
    return {
        "cases": cases, "selected_winner": winner, "problem_ids": problem_ids,
        "close_control": close_observation, "resume_control": resume_observation,
        "source_profile_totals": totals, "source_profile_counts": [
            {"phase": p, "method": m, "thread": t, "count": n} for (p, m, t), n in sorted(profile_counts.items())],
        "source_call_inventory": source_inventory, "object_ownership": identity,
        "all_observed_calls": calls, "all_observed_canonical_api_io": all_io,
        "all_observed_canonical_statement_outcomes": statements, "canonical_connection_events": connection_events,
        "canonical_connect_aliases_observed": connect_aliases, "canonical_connection_cleanup": connection_cleanup,
        "ancillary_statement_exceptions": [r for r in statements if r["exception"] is not None],
        "canonical_api_exceptions": [r for r in all_io if r["exception"] is not None],
        "logical_store_initialized": initial_store, "schema_initialized": initial_schema,
        "logical_store_constructed": constructed_store, "schema_constructed": constructed_schema,
        "logical_store_after_production": produced_store, "logical_store_final": final_store, "schema_final": final_schema,
        "closed_store_readback": closed_store, "closed_schema_readback": closed_schema,
        "closed_database_files_before_readback": closed_files_before, "closed_database_files_after_readback": closed_files_after,
        "retained_database_and_sidecar_files": db_files, "close_receipts": close_receipts,
        "error_channel_events": final_errors, "error_channel_disk": final_disk, "error_isolation": error_receipt,
        "error_helper_legacy_flag_scope": "The helper's legacy execution flag means original bindings remain. Named profiles independently count actual original entries after runtime imports through cleanup.",
        "logging_records": logs, "stderr_text": stderr.getvalue(), "retrieval_log": retrieval_log,
        "generator_open_calls": open_calls, "network_guard_attempts": network_attempts,
        "embedding_guard_attempts": embedding_attempts, "model_guard_attempts": model_attempts,
        "unexpected_outside_writes": unexpected_writes, "observer_failures": observer_failures,
        "restore_errors": restore_errors, "restoration": restoration,
        "fixture_environment": settings, "removed_fixture_environment_key_names": removed_environment_keys,
        "imported_runtime_python_sources": imported_sources,
        "construction": {
            "source_graph": "Original PM/Stage SelfNarrative/WorldBridge/Fountain with shared canonical owners; real Bonsai/Membrane/DynamicState status arguments. Optional services absent, including two unused required DynamicState fields. No complete builder/boot claim.",
            "clocks_random": "Physical clocks, SQLite random draws and original Python random sampling are unchanged. No row/age fabrication or seed changes.",
            "model": "A real VoiceClient is constructed with a rejecting request callback; no model response is supplied and no speak/generate/fire executes.",
            "observers": "Reader/Writer API returns and original Tripwire execute/execute_many/script outcomes are retained. Native connections and cursors are never replaced or consumed by statement observers. Direct cursor fetch results are not universally observed; core rows and named component returns are captured separately.",
            "connections": "Original canonical connect aliases are pass-through observed. Weak references preserve source object lifetimes; any surviving handles are closed in fixture cleanup after original Writers. This does not measure production connection leaks.",
            "diagnostics": "Original schema tripwire is explicitly enabled; caught ancillary missing-schema errors and DEBUG context records are retained. Logger capture does not install a CentralHandler or assert equivalence to errors.record calls.",
            "scope": "Three direct builds, one original close and one explicit resume; only the real same-row matcher/render boundary is characterized. No cooldown floor/writeback, stuck producer, G80 or host policy conclusion."
        }
    }


def projection(result):
    counts = result["source_profile_totals"]
    return {"selected_relative_to_first": [c["selected"]["id"] == result["selected_winner"]["id"] for c in result["cases"]],
            "selected_states": [c["selected_full_row"]["state"] for c in result["cases"]],
            "matcher_target_counts": [len(c["matcher_selected_ids"]) for c in result["cases"]],
            "complete_problem_block_counts": [c["problem_block_count"] for c in result["cases"]],
            "world_bridge_results": [c["world_bridge_added_row"]["notes"] for c in result["cases"]],
            "central_original_counts": {name: counts[name] for name in (
                "ProblemMemory.open", "ProblemMemory.close", "ProblemMemory.resume", "ProblemMemory.select_for_injection",
                "ProblemMemory.find_matching", "SelfNarrative.write_narrative", "FountainGenerator._build_prompt",
                "WorldBridgeSelector.select_and_log", "self_binding.bind", "VoiceClient.speak", "FountainGenerator.generate")},
            "source_fire_counts": [c["generator_after"]["_total_fires"] for c in result["cases"]],
            "source_global_timestamps": [c["generator_after"]["_last_problem_injection_ts"] for c in result["cases"]],
            "ownership": result["object_ownership"], "restoration": result["restoration"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("code", "workdir", "output", "containment-helper"):
        parser.add_argument("--" + name, type=Path, required=True)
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
    helper = load(helper_path, "problem_close_fountain_containment")
    assert helper.git(code, "rev-parse", "HEAD") == HEAD
    if helper.git(code, "status", "--porcelain", "--untracked-files=all") != "":
        print(json.dumps({"exitcode": 3, "abort_reason": "dirty_runtime"}))
        return 3
    assert {p: sha((code / p).read_bytes()) for p in PINS} == PINS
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
    for path, value in result["imported_runtime_python_sources"].items():
        assert sha((code / path).read_bytes()) == value
        assert helper.git(code, "hash-object", str(code / path)) == helper.git(code, "rev-parse", HEAD + ":" + path)
    stable = projection(result)
    result.update({"runtime_head": HEAD, "runtime_path": str(code), "source_pins": PINS,
                   "script_sha256": script_sha, "protocol_sha256": PROTOCOL_SHA,
                   "python_version": platform.python_version(), "integrity": integrity,
                   "helper_dependency": {"path": str(helper_path), "sha256": HELPER_SHA,
                                         "used": ["git", "runtime_snapshot", "IsolatedErrorChannel"]},
                   "semantic_comparison": {"projection": stable, "sha256": sha(canonical(stable)),
                       "scope": "Only named same-row consumer outcomes, central counts and ownership/restoration. Full raw prompts, stores, clocks, random identities, context effects and diagnostics must be reviewed separately; matching this digest does not imply raw equality."},
                   "limits": ["One original closed-state transition and one resume read in a real isolated cohort; no general lifecycle contract.",
                              "Three direct prompt builds; no generate/fire/model call, full writeback, before/at cooldown boundary or G80 consumer.",
                              "Actual canonical context includes retained ancillary schema fallbacks; healthy core PM and WorldBridge queries are independently asserted.",
                              "No host setting, production data, code repair, policy, new defect classification, merge, deployment or Gate0 change."]})
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, result)
    print(json.dumps({"output": str(output), "stages": len(result["cases"]),
                      "selected_ids": [c["selected"]["id"] for c in result["cases"]],
                      "selected_states": stable["selected_states"], "matcher_target_counts": stable["matcher_target_counts"],
                      "complete_problem_block_counts": stable["complete_problem_block_counts"],
                      "semantic_sha256": result["semantic_comparison"]["sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
