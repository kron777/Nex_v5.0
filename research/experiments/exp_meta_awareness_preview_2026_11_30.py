#!/usr/bin/env python3
"""Actual MetaAwareness.poll payloads through exact extracted parsePreview.

Run on clean exact #505 with NEW evidence/output paths outside that checkout:
  python exp_meta_awareness_preview_2026_11_30.py --code /tmp/fresh-505 \
    --workdir /tmp/new-meta-evidence --output /tmp/new-meta.results.json

The actual constructor receives writer=None (stored but unused), writers={},
and scheduler=None. Real poll/pack/now run before and after one explicitly
recorded fixture exception; this is not an observed component failure.
The real error record/disk functions execute with isolated same-capacity rings
and a redirected lazy disk sink. Globals and logger configuration are restored.
Raw payloads, wall-clock timestamps, traceback and log bytes are retained.
The semantic hash compares only declared stable payload/preview facts, not the
complete receipt. No scheduler, submit, database, HTTP, DOM, native browser or
delivery is exercised. Main-thread source call profiling has a bounded scope;
it is not general network or I/O monitoring.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
from dataclasses import asdict
import hashlib
import json
import logging
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys


RUNTIME_HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
SOURCE_PINS = {
    "gui/static/app.js": "8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768",
    "errors.py": "86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf",
    "theory_x/stage1_sense/internal/meta_awareness.py": "033454d2acca709ae45f1342fde3cee9422ec31042e0037d02fa3383d500fbf2",
    "theory_x/stage1_sense/base.py": "84085b01c410eea8e641a59fcacc9afcbd20a9b8b5f50ebae5a932d284786754",
    "theory_x/stage1_sense/__init__.py": "adc3efe9d533bd377b8cc2a36319ba7757b9b71e05092fb61c5aa682054246c5",
    "theory_x/__init__.py": "b6edf9936a6d2027dc8e48ad7a8086c3bbf84374aa64d026c55b3d0f45d18e1c",
    "substrate/__init__.py": "4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690",
}
FAULT_MESSAGE = "research fixture: one recorded error for the MetaAwareness preview boundary"
FAULT_SOURCE = "research.meta_preview"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def git(code, *args):
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def snapshot(root):
    """Include ignored files and directory/symlink names as well as tracked files."""
    result = {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            result[name] = {"kind": "symlink", "target": os.readlink(path)}
        elif path.is_file():
            result[name] = {"kind": "file", "sha256": sha(path.read_bytes())}
        elif path.is_dir():
            result[name] = {"kind": "directory"}
        else:
            raise AssertionError("Unexpected runtime entry: " + name)
    return result


class IsolatedErrors:
    """Original record/_to_disk/_disk_sink; only state and destination substituted."""
    def __init__(self, channel, folder):
        self.channel = channel
        self.log_path = folder / "error-channel" / "errors.log"
        self.receipt = {}

    def __enter__(self):
        c = self.channel
        self.original = {name: getattr(c, name) for name in
                         ("_LOG_DIR", "_LOG_PATH", "_disk", "_disk_failed", "_events", "_errors")}
        self.functions = {name: getattr(c, name) for name in
                          ("record", "_to_disk", "_disk_sink", "recent", "recent_errors")}
        self.logger = logging.getLogger("nex5._error_channel_disk")
        self.handlers = self.logger.handlers
        self.level, self.propagate = self.logger.level, self.logger.propagate
        c._LOG_DIR, c._LOG_PATH = str(self.log_path.parent), str(self.log_path)
        c._disk, c._disk_failed = None, False
        c._events = deque(maxlen=self.original["_events"].maxlen)
        c._errors = deque(maxlen=self.original["_errors"].maxlen)
        assert c.recent(500) == c.recent_errors(500) == []
        return self

    def disk(self):
        c = self.channel
        handlers = list(c._disk.handlers) if c._disk is not None else []
        for handler in handlers:
            handler.flush()
            assert Path(handler.baseFilename).resolve() == self.log_path.resolve()
        raw = self.log_path.read_bytes() if self.log_path.exists() else b""
        return {"exists": self.log_path.exists(), "relative_path": "error-channel/errors.log",
                "raw_text": raw.decode("utf-8"), "raw_sha256": sha(raw),
                "handler_count": len(handlers), "lazy_sink_failed": c._disk_failed}

    def __exit__(self, *_):
        new = [h for h in self.logger.handlers if h not in self.handlers]
        try:
            for handler in new:
                handler.flush()
                handler.close()
        finally:
            self.logger.handlers = self.handlers
            self.logger.setLevel(self.level)
            self.logger.propagate = self.propagate
            for name, value in self.original.items():
                setattr(self.channel, name, value)
        assert self.logger.handlers is self.handlers
        assert self.logger.level == self.level and self.logger.propagate == self.propagate
        assert all(getattr(self.channel, name) is value for name, value in self.original.items())
        assert all(getattr(self.channel, name) is value for name, value in self.functions.items())
        assert all(h._closed and h.stream is None for h in new)
        self.receipt = {"globals_and_original_rings_restored_by_identity": True,
                        "named_logger_handlers_identity_level_propagate_restored": True,
                        "original_function_identities_preserved": True,
                        "new_handlers_closed": len(new),
                        "substitutions": ["fresh same-capacity error rings", "fresh lazy sink state",
                                          "error disk path under evidence"],
                        "scope": "Named logger properties above only; not a claim to restore the full logging registry."}
        return False


def produce(code, workdir):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(code))
    import errors as channel
    calls = Counter()
    prefix = str(code) + os.sep

    def profile(frame, event, arg):
        filename = frame.f_code.co_filename
        if event == "call" and filename.startswith(prefix):
            calls[(filename[len(prefix):], frame.f_code.co_name, frame.f_code.co_firstlineno)] += 1

    with IsolatedErrors(channel, workdir) as isolated:
        from theory_x.stage1_sense.internal.meta_awareness import MetaAwareness
        from theory_x.stage1_sense.base import Adapter
        identities = (MetaAwareness.poll, Adapter.pack, Adapter.now)
        assert channel.recent(500) == []
        prior_profile = sys.getprofile()
        sys.setprofile(profile)
        try:
            adapter = MetaAwareness(None, meta_state={"writers": {}, "scheduler": None})
            cases = []
            for name in ("zero_errors", "one_recorded_error"):
                if name == "one_recorded_error":
                    try:
                        raise RuntimeError("controlled fixture exception; no live component fault")
                    except RuntimeError as exc:
                        channel.record(FAULT_MESSAGE, source=FAULT_SOURCE, exc=exc)
                events = adapter.poll()
                assert len(events) == 1
                cases.append({"name": name, "event": asdict(events[0]),
                              "channel_events": [e.to_dict() for e in channel.recent(500)],
                              "warning_events": [e.to_dict() for e in channel.recent_errors(500)],
                              "disk": isolated.disk()})
        finally:
            sys.setprofile(prior_profile)
        assert identities == (MetaAwareness.poll, Adapter.pack, Adapter.now)
    inventory = [{"file": f, "function": n, "first_line": line, "calls": count}
                 for (f, n, line), count in sorted(calls.items())]

    def count(file, names):
        return sum(n for (f, func, _), n in calls.items() if f == file and func in names)

    counts = {
        "meta_poll": count("theory_x/stage1_sense/internal/meta_awareness.py", {"poll"}),
        "adapter_pack": count("theory_x/stage1_sense/base.py", {"pack"}),
        "adapter_now": count("theory_x/stage1_sense/base.py", {"now"}),
        "error_record": count("errors.py", {"record"}),
        "canonical_writer_constructor": count("substrate/writer.py", {"__init__"}),
        "canonical_writer_write_or_submit": count("substrate/writer.py", {"submit", "write", "write_many", "write_many_with_counts", "transaction", "_execute"}),
        "adapter_submit": count("theory_x/stage1_sense/base.py", {"submit"}),
        "adapter_http_helpers": count("theory_x/stage1_sense/base.py", {"_fetch", "_fetch_json", "_default_fetch"}),
        "scheduler_constructor": count("theory_x/stage1_sense/scheduler.py", {"__init__"}),
        "voice_speak_or_default_request": count("voice/llm.py", {"speak", "_default_request"}),
        "tool_registry_execute": count("theory_x/stage_capability/tools.py", {"execute"}),
    }
    assert [counts[k] for k in ("meta_poll", "adapter_pack", "adapter_now", "error_record")] == [2, 2, 2, 1]
    assert all(value == 0 for key, value in counts.items() if key not in {"meta_poll", "adapter_pack", "adapter_now", "error_record"})
    return cases, isolated.receipt, {"scope": "Main-thread Python call events from actual adapter construction through both poll/record observations; excludes imports and Node execution. Counters cover named source entry points, not universal I/O.",
                                    "counts": counts, "complete_runtime_call_inventory": inventory}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--node", default=shutil.which("node"))
    args = parser.parse_args()
    code, workdir, output = args.code.resolve(), args.workdir.resolve(), args.output.resolve()
    problem = None
    if output == code or output.is_relative_to(code):
        problem = "output_inside_runtime"
    elif args.output.exists() or args.output.is_symlink() or output.exists():
        problem = "output_already_exists_or_symlink"
    elif workdir == code or workdir.is_relative_to(code):
        problem = "workdir_inside_runtime"
    elif args.workdir.exists() or args.workdir.is_symlink() or workdir.exists():
        problem = "workdir_already_exists_or_symlink"
    elif workdir == output or workdir.is_relative_to(output):
        problem = "output_would_be_evidence_directory"
    if problem:
        print(json.dumps({"exitcode": 3, "abort_reason": "unsafe_output_or_workdir", "detail": problem}))
        return 3
    assert git(code, "rev-parse", "HEAD") == RUNTIME_HEAD
    assert git(code, "status", "--porcelain", "--untracked-files=all") == ""
    actual_pins = {name: sha((code / name).read_bytes()) for name in SOURCE_PINS}
    assert actual_pins == SOURCE_PINS
    script = Path(__file__).resolve()
    observer = script.with_name("exp_meta_awareness_preview_source_2026_11_30.cjs")
    artifact_pins = {script.name: sha(script.read_bytes()), observer.name: sha(observer.read_bytes())}
    before = snapshot(code)
    workdir.mkdir(parents=True, exist_ok=False)
    cases, isolation, observations = produce(code, workdir)
    inputs = []
    for expected_count, case in enumerate(cases):
        event = case["event"]
        payload = json.loads(event["payload"])
        assert event["stream"] == "internal.meta_awareness" and event["provenance"] == "substrate://self"
        assert isinstance(event["timestamp"], int)
        assert payload == {"writer_queue_depths": {}, "error_channel_length": expected_count,
                           "sense_global_running": False, "sense_adapter_count": 0,
                           "sense_internal_count": 0, "sense_active_external_count": 0}
        assert len(case["channel_events"]) == len(case["warning_events"]) == expected_count
        case["payload_sha256"] = sha(event["payload"].encode())
        inputs.append({"name": case["name"], "input_kind": "actual MetaAwareness.poll payload",
                       "stream": event["stream"], "payload": event["payload"]})
    error = cases[1]["channel_events"][0]
    assert error["source"] == FAULT_SOURCE and error["message"] == FAULT_MESSAGE and error["level"] == "ERROR"
    assert "RuntimeError: controlled fixture exception; no live component fault" in error["traceback"]
    assert not cases[0]["disk"]["exists"]
    assert cases[1]["disk"]["exists"] and cases[1]["disk"]["handler_count"] == 1
    assert not cases[1]["disk"]["lazy_sink_failed"]
    assert FAULT_MESSAGE in cases[1]["disk"]["raw_text"] and error["traceback"].rstrip() in cases[1]["disk"]["raw_text"]
    synthetic = json.loads(cases[1]["event"]["payload"])
    synthetic.update(beliefs=23, pipeline_runs=17)
    inputs.append({"name": "synthetic_consumed_fields", "input_kind": "synthetic positive control: actual second payload plus beliefs=23 and pipeline_runs=17; not an adapter output",
                   "stream": "internal.meta_awareness", "payload": json.dumps(synthetic, ensure_ascii=False)})
    input_path = workdir / "preview-inputs.json"
    input_path.write_text(json.dumps(inputs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    env = dict(os.environ)
    env.pop("NODE_OPTIONS", None)
    completed = subprocess.run([args.node, str(observer), str(code), str(input_path)], cwd=workdir,
                               env=env, capture_output=True, timeout=15, check=False)
    (workdir / "node.stdout.json").write_bytes(completed.stdout)
    (workdir / "node.stderr.txt").write_bytes(completed.stderr)
    assert completed.returncode == 0 and completed.stderr == b"", completed.stderr.decode()
    node = json.loads(completed.stdout)
    assert node["parse_preview_calls"] == 3
    assert [row["preview"] for row in node["observations"]] == ["beliefs:? pipeline:?", "beliefs:? pipeline:?", "beliefs:23 pipeline:17"]
    assert [row["payload"] for row in node["observations"]] == [row["payload"] for row in inputs]
    after = snapshot(code)
    assert before == after, "Runtime filesystem changed, including ignored paths"
    assert git(code, "status", "--porcelain", "--untracked-files=all") == ""
    assert actual_pins == {name: sha((code / name).read_bytes()) for name in SOURCE_PINS}
    assert artifact_pins == {script.name: sha(script.read_bytes()), observer.name: sha(observer.read_bytes())}
    semantic = {"runtime_head": RUNTIME_HEAD, "source_pins": actual_pins,
                "cases": [{"name": row["name"], "input_kind": row["input_kind"], "stream": row["stream"],
                           "payload": json.loads(row["payload"]), "preview": row["preview"]} for row in node["observations"]],
                "observed_source_call_counts": observations["counts"]}
    receipt = {"runtime_head": RUNTIME_HEAD, "source_pins": actual_pins, "artifact_pins": artifact_pins,
               "python_version": platform.python_version(), "runtime_path": str(code), "evidence_path": str(workdir),
               "construction": {"writer_binding": None, "writers": {}, "scheduler": None,
                                "reason": "Constructor stores the unused writer; empty writers map makes no queue_depth calls."},
               "actual_cases": cases, "node": node, "source_observations": observations, "error_isolation": isolation,
               "runtime_integrity": {"all_entries_including_ignored_unchanged": True, "entry_count": len(before),
                                     "before_snapshot_sha256": sha(canonical(before)), "after_snapshot_sha256": sha(canonical(after)), "git_status_clean": True},
               "semantic_comparison": {"scope": "Only the explicit projection below is compared: source pins, complete decoded payloads, preview strings, labels and named call counts. Raw event timestamps, traceback/log bytes, runtime/evidence paths, runtime versions, source-call inventory and artifact hashes are retained elsewhere and are not asserted byte-identical.",
                                       "projection": semantic, "sha256": sha(canonical(semantic))},
               "limits": ["One explicitly recorded fixture exception; no live component failure.",
                          "No scheduler, submit, persistence, HTTP, DOM or native GUI execution; no delivery claim.",
                          "Source profiling observes named Python entry points in the declared main-thread scope only.",
                          "Actual host state remains UNKNOWN."]}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(json.dumps({"output": str(output), "actual_error_counts": [json.loads(case["event"]["payload"])["error_channel_length"] for case in cases],
                      "previews": [row["preview"] for row in node["observations"]],
                      "semantic_sha256": receipt["semantic_comparison"]["sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
