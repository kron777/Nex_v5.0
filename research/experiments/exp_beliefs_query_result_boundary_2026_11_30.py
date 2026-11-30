#!/usr/bin/env python3
"""Four real chat observations: matched/empty/failed/restored belief lookup.

Requires clean exact #505 plus the SHA-pinned query-failure containment helper.
  python exp_beliefs_query_result_boundary_2026_11_30.py --code /tmp/fresh505 \
    --workdir /tmp/new-beliefs-evidence --output /tmp/new-beliefs.results.json \
    --containment-helper /path/to/exp_chat_recent_query_failure_2026_11_30.py

One canonical beliefs Reader is shared by ordinary chat retrieval and the
auxiliary capability retriever. A temporary wrapper raises only during the
actual registry call at the exact eligible-pool Reader.read boundary. It is
not a SQLite/host outage. The same Reader, data and state are restored before
the fourth observation. Real ordinary retrieval and its erosion use-count
writes remain enabled. A second fixture independently proves healthy empty
eligibility. All stores are disposable; production files are never edited.

The model request function returns a fixed reply. Semantic retrieval is off;
no ranking/embedding output is substituted. Named socket/model-load guards
fail outside source catches if invoked. Raw traces, timestamps, model payloads,
logs and rows are retained; the semantic comparison is explicitly narrower.
No model-adoption, native GUI, universal I/O or result.success contract claim.
"""
from __future__ import annotations

import argparse
import builtins
from dataclasses import asdict
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys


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
    "theory_x/stage3_world_model/retrieval.py": "335f7ebcc5df73aaa7e90cfc022304957b1bb1cf554b83587028e8f3f4859af9",
    "theory_x/stage3_world_model/activation.py": "9c36d2babe4974efcc8ec864681589836cd17cf78c198f7ae86c1bca05dd8c20",
    "theory_x/stage3_world_model/erosion.py": "173119083fe1c3302902d5c12fdf2330928c7aacb2cf76ec168e3c8ef3616a39",
    "theory_x/stage3_world_model/__init__.py": "c111f7cd6f7a07117fd62a1ba45da6f3395548cb54a4a335b0c77ed9e2cae535",
    "theory_x/stage_capability/tool_caller.py": "2e39956c939381ef1dcc09d1eb7f8ba9f3a7215d8c2105936c029f3570102bd8",
    "theory_x/stage_capability/tools.py": "b163c276e4d10a5f65a47156ecd698f92dfd370e4086f711a9aedaee84948c90",
    "voice/llm.py": "ac22efa7595580040e0fc432103bcb3b792f16f1c2c7ecb4b729a48e022afb92",
    "theory_x/diversity/embeddings.py": "9d29a8d1ddfd34e101d220cc746b1d24a1567360dd299f94cb3d04807dd1ab4d",
    "theory_x/focal_set.py": "ccf2183a93850d383a33c3f4730b008265a50de2ff884d1e1a4621311b69953b",
    "theory_x/working_memory.py": "2ff6cecf4b1f16ed2357f38057bea48f8bd520901c647a359f6a1ec729fffdc9",
    "tests/test_chat_turn_lineage_characterization.py": "59ccb267e28dc885d814faaff94f39a91277492b24761449130ca67566258a8f",
}
QUERY = "What do I believe about spectralquartz axialwindow?"
CONTENT = "Spectralquartz axialwindow records a bounded fixture observation."
REPLY = "Fixture response recorded."
EMPTY = "No relevant beliefs found."
FAULT = "fixture: auxiliary beliefs eligible-pool read fails before delegation"
SQL = ("SELECT id, content, tier, confidence, branch_id, source, locked "
       "FROM beliefs WHERE tier <= 6 AND paused = 0 AND (locked = 1 OR confidence >= 0.15) "
       "ORDER BY confidence DESC LIMIT 20000")
T = 1_700_000_000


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


def run(code, workdir, helper, lineage):
    import pytest
    import errors as channel
    fixtures, cases, close_reports = {}, [], {}
    current = {"case": None, "fixture": None, "tool": False, "route": False, "retrieval_number": None}
    network_attempts, embedding_attempts, secret_calls = [], [], []
    server_opens, unexpected_server_writes = [], []
    with pytest.MonkeyPatch.context() as patch:
        for key in list(os.environ):
            if key.startswith(("NEX5_", "NEX_")):
                patch.delenv(key, raising=False)
        patch.setenv("NEX5_DATA_DIR", str(workdir / "matching" / "data"))
        patch.setenv("NEX5_SPEECH_ENABLED", "false")
        patch.setenv("NEX5_TRACE_OVERLAY", "1")
        patch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
        patch.setenv("NEX5_SEMANTIC_RETRIEVAL", "0")
        patch.setenv("NEX5_CHAT_MEMORY", "0")
        patch.setenv("NEX5_PROVENANCE", "0")
        patch.setenv("NEX_TAG_FEEDBACK_ON", "0")

        def forbidden_network(*args, **kwargs):
            network_attempts.append({"address": repr(args[-1] if args else kwargs.get("address"))})
            raise AssertionError("Unexpected Python socket connection in isolated fixture")

        patch.setattr(socket.socket, "connect", forbidden_network)
        patch.setattr(socket.socket, "connect_ex", forbidden_network)
        patch.setattr(socket, "create_connection", forbidden_network)
        with helper.IsolatedErrorChannel(channel, workdir) as error_scope:
            import gui.server as server
            from substrate import Reader, Writer, db_paths
            from substrate.init_db import init_all
            from voice.llm import VoiceClient
            from theory_x.stage_capability.tools import ToolRegistry
            from theory_x.stage_capability.tool_caller import ToolCaller
            from theory_x.stage3_world_model import WorldModelState
            from theory_x.stage3_world_model.retrieval import BeliefRetriever, format_beliefs_for_prompt, _tokenize
            from theory_x.stage3_world_model.activation import ActivationEngine
            from theory_x.stage3_world_model.erosion import ProvenanceErosion
            from theory_x.diversity import embeddings

            def forbidden_embedding_model():
                embedding_attempts.append({"case": current["case"], "entry": "embeddings.get_model"})
                raise AssertionError("Unexpected embedding model load/use")

            patch.setattr(embeddings, "get_model", forbidden_embedding_model)
            original_secret = server._ensure_secret

            def secret_provider():
                secret_calls.append("create_app")
                return b"research-beliefs-query-fixture-session-secret"

            patch.setattr(server, "_ensure_secret", secret_provider)
            patch.setattr(server, "_working_memory_by_session", {})
            original_focal = server._focal_set
            assert original_focal is not None
            patch.setattr(server, "_focal_set", server._FocalSet(K=original_focal.K))
            server_had_open = "open" in vars(server)
            original_server_open = getattr(server, "open", builtins.open)

            def contained_server_open(file, mode="r", *args, **kwargs):
                original_path = os.fspath(file)
                target = file
                if original_path in {"/tmp/nex5_last_chat_prompt.log", "/tmp/nex5_deflection.log"}:
                    target = workdir / Path(original_path).name
                observed = {"case": current["case"], "original_path": original_path,
                            "opened_path": str(target), "mode": mode,
                            "redirected_hardcoded_path": target != file}
                server_opens.append(observed)
                if any(m in mode for m in "wax+") and not Path(target).resolve().is_relative_to(workdir):
                    unexpected_server_writes.append(observed)
                    raise AssertionError("Unexpected server log write outside evidence directory")
                return original_server_open(target, mode, *args, **kwargs)

            patch.setattr(server, "open", contained_server_open, raising=False)
            log_names = []
            for name, value in list(vars(server).items()):
                if name.endswith("_LOG") and isinstance(value, str):
                    patch.setattr(server, name, str(workdir / (name.lower() + ".jsonl")))
                    log_names.append(name)
            real_retrieve = BeliefRetriever.retrieve

            def observe_retrieve(self, *args, **kwargs):
                f = fixtures[current["fixture"]]
                owner = "auxiliary_tool" if current["tool"] else "ordinary_chat"
                assert current["route"]
                assert self._reader is f["reader"]
                assert (self is f["ordinary"]) == (owner == "ordinary_chat")
                call = {"owner": owner, "args": list(args), "kwargs": kwargs,
                        "same_shared_reader": self._reader is f["reader"],
                        "has_erosion": self._erosion is not None, "has_edges_writer": self._edges_writer is not None}
                current["retrievals"].append(call)
                call["retrieval_number"] = len(current["retrievals"])
                previous = current["retrieval_number"]
                current["retrieval_number"] = call["retrieval_number"]
                try:
                    result = real_retrieve(self, *args, **kwargs)
                    call["returned_beliefs"] = result
                    return result
                finally:
                    current["retrieval_number"] = previous

            patch.setattr(BeliefRetriever, "retrieve", observe_retrieve)

            def make_fixture(name, matched):
                folder = workdir / name
                data = folder / "data"
                data.mkdir(parents=True)
                patch.setenv("NEX5_DATA_DIR", str(data))
                patch.setenv("NEX5_ADMIN_HASH_FILE", str(data / "admin.argon2"))
                init_all()
                paths = db_paths()
                assert all(Path(p).resolve().is_relative_to(data.resolve()) for p in paths.values())
                writers = {n: Writer(p, name=n) for n, p in paths.items()}
                readers = {n: Reader(p) for n, p in paths.items()}
                reader, writer = readers["beliefs"], writers["beliefs"]
                writer.write("UPDATE beliefs SET paused = 1")
                target_id = None
                if matched:
                    target_id = writer.write(
                        "INSERT INTO beliefs (content, tier, confidence, created_at, branch_id, source, locked, paused) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (CONTENT, 3, 0.9, T, "fixture", "manual", 0, 0))
                assert reader.count("belief_edges") == 0
                eligible = [dict(row) for row in reader.read(SQL)]
                assert [row["id"] for row in eligible] == ([target_id] if matched else [])
                assert len(_tokenize(QUERY) & _tokenize(CONTENT)) >= 2
                erosion = ProvenanceErosion(writer, reader)
                ordinary = BeliefRetriever(reader, erosion=erosion, edges_writer=writer)
                world = WorldModelState(retriever=ordinary, promoter=None, harmonizer=None,
                                        activation=ActivationEngine(reader), erosion=erosion,
                                        hooks=None, writers=writers, readers=readers)

                def model(url, payload):
                    current["models"].append({"url": url, "payload": payload})
                    return {"choices": [{"message": {"content": REPLY}}]}

                state = server.AppState(writers=writers, readers=readers,
                                        voice=VoiceClient(request_fn=model), world_model=world,
                                        now_fn=lambda: T)
                registry = ToolRegistry(beliefs_reader=reader)
                state.tool_registry = registry
                state.tool_caller = ToolCaller(registry)
                original_execute = registry.execute

                def execute(tool_name, **kwargs):
                    assert not current["tool"]
                    assert registry._beliefs_reader is ordinary._reader is state.readers["beliefs"] is reader
                    capture = {"tool_name": tool_name, "kwargs": kwargs}
                    current["tools"].append(capture)
                    current["tool"] = True
                    try:
                        result = original_execute(tool_name, **kwargs)
                        capture["result"] = asdict(result)
                        return result
                    finally:
                        current["tool"] = False

                patch.setattr(registry, "execute", execute)
                original_read, original_write = reader.read, writer.write

                def observe_read(sql, params=()):
                    record = None
                    if current["route"]:
                        record = {"owner": "auxiliary_tool" if current["tool"] else "ordinary_chat",
                                  "retrieval_number": current["retrieval_number"],
                                  "sql": sql, "params": list(params), "exact_initial_query": sql == SQL and tuple(params) == (),
                                  "delegated_to_canonical_reader": True}
                        current["reads"].append(record)
                    rows = original_read(sql, params)
                    if record is not None:
                        record["returned_rows"] = [dict(r) for r in rows]
                    return rows

                def observe_write(sql, params=()):
                    record = None
                    if current["route"]:
                        record = {"owner": "auxiliary_tool" if current["tool"] else "ordinary_chat",
                                  "retrieval_number": current["retrieval_number"],
                                  "sql": sql, "params": list(params)}
                        current["belief_writes"].append(record)
                    value = original_write(sql, params)
                    if record is not None:
                        record["returned_value"] = value
                    return value

                patch.setattr(reader, "read", observe_read)
                patch.setattr(writer, "write", observe_write)
                app = server.create_app(state)
                f = {"state": state, "app": app, "reader": reader, "writer": writer,
                     "ordinary": ordinary, "registry": registry, "target_id": target_id,
                     "original_read": original_read, "observer_read": observe_read, "data": data,
                     "all_belief_count": reader.count("beliefs"), "initial_eligible": eligible}
                fixtures[name] = f
                return f

            try:
                make_fixture("matching", True)
                make_fixture("empty", False)
                assert channel.recent_errors(500) == []
                for case_name, fixture_name, inject in (
                    ("matching_belief", "matching", False),
                    ("healthy_empty", "empty", False),
                    ("failed_auxiliary_read", "matching", True),
                    ("restored_matching", "matching", False),
                ):
                    f = fixtures[fixture_name]
                    reader, state = f["reader"], f["state"]
                    folder = workdir / case_name
                    folder.mkdir()
                    sink = folder / "chat-trace.jsonl"
                    patch.setenv("NEX5_DATA_DIR", str(f["data"]))
                    patch.setenv("NEX5_TRACE_OVERLAY_PATH", str(sink))
                    assert os.environ["NEX5_SEMANTIC_RETRIEVAL"] == "0"
                    assert reader is state.readers["beliefs"] is f["ordinary"]._reader is f["registry"]._beliefs_reader
                    assert reader.read is f["observer_read"]
                    eligible_before = [dict(r) for r in reader.read(SQL)]
                    target_before = reader.read_one("SELECT * FROM beliefs WHERE id = ?", (f["target_id"],)) if f["target_id"] else None
                    error_start = len(error_scope.events())
                    current.update(case=case_name, fixture=fixture_name, reads=[], retrievals=[], models=[], tools=[], belief_writes=[], faults=[])

                    def fail_exact_auxiliary_read(sql, params=()):
                        if current["tool"] and sql == SQL and tuple(params) == ():
                            event = {"owner": "auxiliary_tool", "sql": sql, "params": list(params),
                                     "retrieval_number": current["retrieval_number"],
                                     "exact_initial_query": True, "delegated_to_canonical_reader": False,
                                     "injected_exception_type": "RuntimeError", "injected_exception_message": FAULT}
                            current["reads"].append(event)
                            current["faults"].append(event)
                            raise RuntimeError(FAULT)
                        return f["observer_read"](sql, params)

                    if inject:
                        reader.read = fail_exact_auxiliary_read
                    client = f["app"].test_client()
                    session_id = "beliefs-query-" + case_name
                    state.writers["conversations"].write("INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)", (session_id, T, 0))
                    with client.session_transaction() as session:
                        session["chat_session_id"] = session_id
                    current["route"] = True
                    try:
                        response = client.post("/api/chat", json={"prompt": QUERY})
                    finally:
                        current["route"] = False
                        reader.read = f["observer_read"]
                    assert reader.read is f["observer_read"]
                    assert response.status_code == 200, response.get_data(as_text=True)
                    events = lineage._read_events(sink)
                    writes = [dict(r) for r in state.readers["conversations"].read(
                        "SELECT id, session_id, role, content, register, timestamp, tool_used FROM messages WHERE session_id = ? ORDER BY id", (session_id,))]
                    eligible_after = [dict(r) for r in reader.read(SQL)]
                    target_after = reader.read_one("SELECT * FROM beliefs WHERE id = ?", (f["target_id"],)) if f["target_id"] else None
                    recent_errors = error_scope.events()[error_start:]
                    assert reader.count("beliefs") == f["all_belief_count"]
                    assert eligible_before == eligible_after
                    assert [r["owner"] for r in current["retrievals"]] == ["ordinary_chat", "auxiliary_tool", "ordinary_chat"]
                    assert [r["kwargs"]["limit"] for r in current["retrievals"]] == [3, 5, 10]
                    assert len(current["tools"]) == len(current["models"]) == 1
                    tool = current["tools"][0]
                    assert tool["tool_name"] == "beliefs_query" and tool["kwargs"] == {"query": QUERY}
                    result = tool["result"]
                    assert result["success"] is True and result["error"] == "" and result["input"] == QUERY
                    ordinary, auxiliary, focal = current["retrievals"]
                    matched = fixture_name == "matching"
                    assert [b["id"] for b in ordinary["returned_beliefs"]] == ([f["target_id"]] if matched else [])
                    assert [b["id"] for b in focal["returned_beliefs"]] == ([f["target_id"]] if matched else [])
                    assert ordinary["has_erosion"] and ordinary["has_edges_writer"]
                    assert focal["has_erosion"] and focal["has_edges_writer"]
                    assert not auxiliary["has_erosion"] and not auxiliary["has_edges_writer"]
                    assert [b["id"] for b in auxiliary["returned_beliefs"]] == ([f["target_id"]] if matched and not inject else [])
                    assert result["output"] == (format_beliefs_for_prompt(auxiliary["returned_beliefs"]) if auxiliary["returned_beliefs"] else EMPTY)
                    initial_reads = [r for r in current["reads"] if r["exact_initial_query"]]
                    assert [r["owner"] for r in initial_reads] == ["ordinary_chat", "auxiliary_tool", "ordinary_chat"]
                    assert [r["retrieval_number"] for r in initial_reads] == [1, 2, 3]
                    assert len(current["faults"]) == int(inject)
                    assert initial_reads[0]["delegated_to_canonical_reader"]
                    assert initial_reads[1]["delegated_to_canonical_reader"] == (not inject)
                    assert initial_reads[2]["delegated_to_canonical_reader"]
                    assert len(current["belief_writes"]) == 2 * int(matched)
                    if matched:
                        assert [w["retrieval_number"] for w in current["belief_writes"]] == [1, 3]
                        for write in current["belief_writes"]:
                            assert write["owner"] == "ordinary_chat" and write["sql"] == "UPDATE beliefs SET use_count = use_count + 1 WHERE id = ?"
                            assert write["params"] == [f["target_id"]]
                        assert target_after["use_count"] == target_before["use_count"] + 2
                        assert {k: v for k, v in dict(target_after).items() if k != "use_count"} == {k: v for k, v in dict(target_before).items() if k != "use_count"}
                    errors = [e for e in recent_errors if e["level"] in {"WARNING", "ERROR", "CRITICAL"}]
                    assert len(errors) == int(inject), errors
                    if inject:
                        assert errors[0]["source"] == "retrieval" and errors[0]["message"] == "belief retrieval error: " + FAULT
                        assert "RuntimeError: " + FAULT in errors[0]["traceback"]
                    payload = response.get_json()
                    assert payload["text"] == REPLY and payload["voice_ok"] is True and payload["tool_used"] == "beliefs_query"
                    assert [(r["role"], r["content"], r["tool_used"]) for r in writes] == [("user", QUERY, None), ("nex", REPLY, "beliefs_query")]
                    block = "Tool used: beliefs_query\nResult: " + result["output"] + "\nAnswer the question using this information. Be direct."
                    model_payload = current["models"][0]["payload"]
                    user_prompt = next(m["content"] for m in model_payload["messages"] if m["role"] == "user")
                    system_prompt = next(m["content"] for m in model_payload["messages"] if m["role"] == "system")
                    assert user_prompt.count(block) == 1 and block not in system_prompt
                    assert user_prompt.count(CONTENT) == (2 if matched and not inject else 1 if matched else 0)
                    execution = lineage._one(events, event="tool_execution")
                    injection = lineage._one(events, event="tool_prompt_injected")
                    prompt_event = lineage._one(events, event="chat_prompt_ready")
                    output = lineage._one(events, stage="output")
                    assert execution["metadata"] == {"tool_name": "beliefs_query", "success": True, "error_type": None}
                    assert injection["parent_ids"] == [execution["event_id"]]
                    assert injection["metadata"] == {"tool_name": "beliefs_query", "injection_length": len(block)}
                    assert injection["event_id"] in prompt_event["parent_ids"]
                    assert execution["event_id"] in lineage._ancestors(events, output)
                    by_id = {e["event_id"]: e for e in events}
                    assert len(by_id) == len(events) and all(p in by_id for e in events for p in e["parent_ids"])
                    candidates = [e for e in events if e["event"] in {"voice_model_reply", "anti_repeat_retry_candidate", "provenance_retry_candidate"}]
                    assert [e["event"] for e in candidates] == ["voice_model_reply"]
                    assert output["metadata"]["tool_used"] == {
                        "sha256": "sha256:" + sha(b"beliefs_query"), "length": len("beliefs_query"), "value_type": "str"}
                    assert output["metadata"]["assistant_store_status"] == "committed"
                    raw = {"case": case_name, "fixture": fixture_name, "injected_fault": inject,
                           "shared_reader_identity_verified": True, "reader_observer_binding_restored": reader.read is f["observer_read"],
                           "eligible_pool_before": eligible_before, "eligible_pool_after": eligible_after,
                           "target_row_before": dict(target_before) if target_before else None,
                           "target_row_after": dict(target_after) if target_after else None,
                           "reader_calls": current["reads"], "retrieval_calls": current["retrievals"],
                           "actual_tool_calls": current["tools"], "ordinary_belief_writes": current["belief_writes"],
                           "injected_reader_failures": current["faults"], "model_requests": current["models"],
                           "model_requests_beyond_first": len(current["models"]) - 1,
                           "model_candidate_events": candidates, "tool_block": block,
                           "tool_block_user_occurrences": user_prompt.count(block), "tool_block_in_system": block in system_prompt,
                           "ordinary_content_occurrences_in_user_prompt": user_prompt.count(CONTENT),
                           "response_status": response.status_code, "actual_response_body": response.get_data(as_text=True),
                           "response": payload, "messages": writes, "trace_events": events,
                           "trace_raw_sha256": sha(sink.read_bytes()), "error_channel_delta": recent_errors,
                           "server_open_calls": [o for o in server_opens if o["case"] == case_name],
                           "server_log_files_after": {p: {"sha256": sha(Path(p).read_bytes()), "raw": Path(p).read_text()}
                               for p in sorted({o["opened_path"] for o in server_opens if o["case"] == case_name and Path(o["opened_path"]).is_file()})},
                           "focal_state_after": server._focal_set.state(),
                           "disk": error_scope.observe_disk()}
                    write_json(folder / "observation.json", raw)
                    cases.append(raw)
                    current["case"] = None
                assert network_attempts == [] and embedding_attempts == [] and unexpected_server_writes == []
                assert len([o for o in server_opens if o["original_path"] == "/tmp/nex5_last_chat_prompt.log"]) == len(cases)
                assert len(secret_calls) == len(fixtures)
            finally:
                current["route"] = False
                current["tool"] = False
                for name, f in fixtures.items():
                    f["reader"].read = f["observer_read"]
                    close_reports[name] = f["state"].close()
                    assert close_reports[name]["success"], close_reports[name]
            final_disk = error_scope.observe_disk()
            assert server._ensure_secret is secret_provider
        isolation = error_scope.receipt
    assert server._ensure_secret is original_secret
    assert server._focal_set is original_focal
    assert ("open" in vars(server)) == server_had_open
    assert getattr(server, "open", builtins.open) is original_server_open
    for f in fixtures.values():
        assert f["reader"].read.__self__ is f["reader"] and f["reader"].read.__func__ is f["original_read"].__func__
    return {"cases": cases, "close_reports": close_reports, "error_isolation": isolation,
            "final_disk": final_disk, "session_secret_provider_calls": len(secret_calls),
            "session_secret_helper_restored": server._ensure_secret is original_secret,
            "focal_set_global_restored": server._focal_set is original_focal,
            "server_open_binding_restored": getattr(server, "open", builtins.open) is original_server_open,
            "server_open_calls": server_opens, "unexpected_server_writes": unexpected_server_writes,
            "redirected_server_log_globals": log_names,
            "network_guard_attempts": network_attempts, "embedding_model_guard_attempts": embedding_attempts,
            "source_reader_methods_restored": True}


def semantic(result):
    rows = []
    for c in result["cases"]:
        target = c["target_row_before"]
        executions = [e for e in c["trace_events"] if e["event"] == "tool_execution"]
        rows.append({"case": c["case"], "fixture": c["fixture"],
                     "eligible_count": len(c["eligible_pool_before"]),
                     "ordinary_returned_count": len(c["retrieval_calls"][0]["returned_beliefs"]),
                     "auxiliary_returned_count": len(c["retrieval_calls"][1]["returned_beliefs"]),
                     "focal_returned_count": len(c["retrieval_calls"][2]["returned_beliefs"]),
                     "retrieval_limits": [r["kwargs"]["limit"] for r in c["retrieval_calls"]],
                     "ordinary_belief_write_count": len(c["ordinary_belief_writes"]),
                     "auxiliary_read_delegated": next(r["delegated_to_canonical_reader"] for r in c["reader_calls"] if r["owner"] == "auxiliary_tool" and r["exact_initial_query"]),
                     "injected_read_failures": len(c["injected_reader_failures"]),
                     "actual_tool_result": c["actual_tool_calls"][0]["result"], "tool_block": c["tool_block"],
                     "model_requests": len(c["model_requests"]), "requests_beyond_first": c["model_requests_beyond_first"],
                     "ordinary_content_occurrences": c["ordinary_content_occurrences_in_user_prompt"],
                     "execution_metadata": executions[0]["metadata"],
                     "stored_returned_tool_used": [c["messages"][1]["tool_used"], c["response"]["tool_used"]],
                     "ordinary_use_count_before_after": [target["use_count"], c["target_row_after"]["use_count"]] if target else None,
                     "new_error_records": [{"source": e["source"], "level": e["level"], "message": e["message"]} for e in c["error_channel_delta"]]})
    return {"head": HEAD, "cases": rows,
            "healthy_empty_and_failure_tool_results_equal": rows[1]["actual_tool_result"] == rows[2]["actual_tool_result"],
            "healthy_empty_and_failure_tool_blocks_equal": rows[1]["tool_block"] == rows[2]["tool_block"],
            "matched_and_restored_tool_results_equal": rows[0]["actual_tool_result"] == rows[3]["actual_tool_result"]}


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
    helper = load(helper_path, "belief_query_containment")
    assert helper.git(code, "rev-parse", "HEAD") == HEAD
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    actual_pins = {p: sha((code / p).read_bytes()) for p in PINS}
    assert actual_pins == PINS
    script = Path(__file__).resolve()
    script_sha = sha(script.read_bytes())
    before = helper.runtime_snapshot(code)
    sys.path.insert(0, str(code))
    lineage = load(code / "tests/test_chat_turn_lineage_characterization.py", "belief_query_lineage")
    workdir.mkdir(parents=True, exist_ok=False)
    result = run(code, workdir, helper, lineage)
    after = helper.runtime_snapshot(code)
    assert before == after, "Runtime changed, including ignored paths"
    assert actual_pins == {p: sha((code / p).read_bytes()) for p in PINS}
    assert sha(script.read_bytes()) == script_sha and sha(helper_path.read_bytes()) == HELPER_SHA
    assert helper.git(code, "status", "--porcelain", "--untracked-files=all") == ""
    projection = semantic(result)
    assert projection["healthy_empty_and_failure_tool_results_equal"]
    assert projection["healthy_empty_and_failure_tool_blocks_equal"]
    assert projection["matched_and_restored_tool_results_equal"]
    result.update({"runtime_head": HEAD, "runtime_path": str(code), "source_pins": actual_pins,
                   "script_sha256": script_sha, "python_version": platform.python_version(),
                   "helper_dependencies": {"query_containment": {"path": str(helper_path), "sha256": HELPER_SHA,
                       "used": ["IsolatedErrorChannel", "runtime_snapshot", "git"]},
                       "lineage": {"path": "tests/test_chat_turn_lineage_characterization.py", "sha256": PINS["tests/test_chat_turn_lineage_characterization.py"], "used": ["_read_events", "_one", "_ancestors"]}},
                   "fixture_construction": {"ordinary_route": "Actual fallback chat retrieval; membrane=None, dynamic=None.",
                       "focal_set": "Real default FocalSet remains enabled via a fresh source instance with the original K; the later limit=10 ordinary retrieval and its second erosion write are retained. Original global restored.",
                       "logs": "Server _LOG globals point under evidence. A server-module-only open pass-through redirects its two known hardcoded /tmp log destinations; other paths delegate unchanged and writes outside evidence fail. No builtins.open substitution.",
                       "world_model": "Actual WorldModelState constructor; real ordinary retriever, erosion and activation. Unused promoter, harmonizer and hooks=None; no builder/background loops.",
                       "reader_ownership": "One canonical Reader shared by ordinary retriever and tool registry within each fixture; matching/fault/restored use the same objects and DB.",
                       "data_preparation": "Canonical init_all, pause seed beliefs via Writer, add one eligible manual-source belief only to matching fixture; no seed deletion.",
                       "ranking": "NEX5_SEMANTIC_RETRIEVAL=0, lexical overlap >=2 and empty belief_edges verified; no ranking/embedding substitute.",
                       "model": "Real VoiceClient with deterministic request_fn; all requests retained, no model adoption measured.",
                       "fault": "One exception at the exact auxiliary initial Reader.read boundary before canonical delegation, guarded by actual tool-execution ownership; not a SQLite outage."},
                   "runtime_integrity": {"entry_count_including_ignored": len(before), "all_entries_unchanged": before == after,
                       "before_sha256": sha(canonical(before)), "after_sha256": sha(canonical(after)), "git_status_clean": True},
                   "semantic_comparison": {"projection": projection, "sha256": sha(canonical(projection)),
                       "scope": "Only this explicit projection is compared. Raw full model prompts, traces, IDs, timestamps, logs, paths, close timing and full rows remain retained and are not claimed byte-identical. No whole-prompt equality claim."},
                   "limits": ["Result.success contract remains open; no production remedy or verification gate selected.",
                       "Named Python socket guards and embeddings.get_model guard only; not a universal network audit.",
                       "Actual host, live model adoption and native GUI remain UNKNOWN."]})
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, result)
    print(json.dumps({"output": str(output), "cases": len(result["cases"]),
                      "model_requests": sum(len(c["model_requests"]) for c in result["cases"]),
                      "faults": sum(len(c["injected_reader_failures"]) for c in result["cases"]),
                      "semantic_sha256": result["semantic_comparison"]["sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
