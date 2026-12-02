#!/usr/bin/env python3
"""Assertion-aware research runner for the unchanged C v2 probe/inventory.

This is an additive instrument, not a production verifier or a CI test.
It reads the original, hash-pinned 15-entry v2 mutation inventory unchanged.
A pytest hook records actual exception objects and each execution phase;
JUnit remains a secondary receipt, never an exception-type oracle.

Only a complete passing baseline is admitted. Every collected test must pass
setup, call and teardown, with no skips, xfails or collection failures. Mutation
runs must retain that inventory and all phases. KILLED requires call-phase
AssertionError evidence only; MIXED has both assertion and other failures;
ERROR includes exception-only, collection/setup/teardown and incomplete runs.
MIXED retains assertion support but is not a clean kill or successful matrix.

Use a clean, isolated exact-505 checkout. Runtime mutations are temporary and
restored byte-for-byte, including on subprocess failure. Do not share --code.
Exit: 0 all clean kills; 1 survivor/mixed/error; 2 rejected baseline; 3 preflight
or restoration failure. The unchanged v2 matrix is expected to return 1.
Output must be a new file outside the runtime. Unsafe output paths produce a
structured refusal on stdout without writing a receipt at that unsafe path.

python exp_reply_communication_mutations_v3_2026_11_30.py --code /tmp/fresh-505 \
  --workdir /tmp/new-v3-evidence --output /tmp/v3.results.json
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

RUNTIME_HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
V2_RUNNER = "exp_reply_communication_mutations_v2_2026_11_30.py"
V2_PROBE = "exp_reply_communication_probe_v2_2026_11_30.py"
V2_PINS = {
    V2_RUNNER: "452dffe4c912005ef6c776a78cbbabcf1294e1335fdc84ffbeed81d59a0a99af",
    V2_PROBE: "68f63d3acfb38ac30ea5556b96381acf3a4ea6aac1e75b2fe26a03bd3482d797",
}
RUNTIME_PINS = {
    "gui/server.py": "9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735",
    "influence_trace.py": "6e89404d180c9206cb86dcee4715a396d1c7861768d7d1045bce796ebc989cac",
    "theory_x/stage_capability/tools.py": "b163c276e4d10a5f65a47156ecd698f92dfd370e4086f711a9aedaee84948c90",
}

PLUGIN = r'''
import json
import os
from pathlib import Path
import pytest
DEST = Path(os.environ["NEX_RESEARCH_PYTEST_REPORT"])
DATA = {"collected_nodeids": [], "collection_events": [], "reports": []}
def pytest_collection_finish(session):
    DATA["collected_nodeids"] = [item.nodeid for item in session.items]
def pytest_collectreport(report):
    if report.outcome != "passed":
        DATA["collection_events"].append({"nodeid": report.nodeid, "outcome": report.outcome})
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    exception = None
    if call.excinfo is not None:
        value = call.excinfo.value
        exception = {"type": type(value).__module__ + "." + type(value).__qualname__,
                     "is_assertion_error": isinstance(value, AssertionError),
                     "message": str(value)}
    DATA["reports"].append({"nodeid": report.nodeid, "when": report.when,
                            "outcome": report.outcome, "wasxfail": hasattr(report, "wasxfail"),
                            "exception": exception})
def pytest_sessionfinish(session, exitstatus):
    DATA["pytest_exitstatus"] = int(exitstatus)
    DEST.write_text(json.dumps(DATA, indent=2, sort_keys=True) + "\n", encoding="utf-8")
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(code, *args):
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def source_hashes(code):
    return {name: sha((code / name).read_bytes()) for name in RUNTIME_PINS}


def report_shape_issue(payload):
    if not isinstance(payload, dict):
        return "report_not_object"
    ids = payload.get("collected_nodeids")
    if not isinstance(ids, list) or any(not isinstance(n, str) for n in ids):
        return "invalid_collected_nodeids"
    if type(payload.get("pytest_exitstatus")) is not int:
        return "invalid_pytest_exitstatus"
    events = payload.get("collection_events")
    if not isinstance(events, list) or any(not isinstance(e, dict) or
            not isinstance(e.get("nodeid"), str) or e.get("outcome") not in ("failed", "skipped") for e in events):
        return "invalid_collection_events"
    reports = payload.get("reports")
    if not isinstance(reports, list):
        return "reports_not_list"
    for report in reports:
        if not isinstance(report, dict) or not isinstance(report.get("nodeid"), str):
            return "invalid_test_report"
        if report.get("when") not in ("setup", "call", "teardown") or report.get("outcome") not in ("passed", "failed", "skipped"):
            return "invalid_phase_or_outcome"
        if type(report.get("wasxfail")) is not bool or "exception" not in report:
            return "missing_exception_or_xfail_field"
        exc = report["exception"]
        if exc is not None and (not isinstance(exc, dict) or not isinstance(exc.get("type"), str) or
                type(exc.get("is_assertion_error")) is not bool or not isinstance(exc.get("message"), str)):
            return "invalid_exception_record"
    return None


def run_pytest(code, folder, source):
    folder.mkdir(parents=True, exist_ok=False)
    case = folder / "case"
    case.mkdir()
    (case / "test_probe.py").write_text(source, encoding="utf-8")
    (case / "nex_v3_pytest_reporter.py").write_text(PLUGIN, encoding="utf-8")
    report_path = folder / "pytest-reports.json"
    env = dict(os.environ)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
               PYTEST_ADDOPTS="", PYTEST_PLUGINS="", PYTHONPATH=os.pathsep.join((str(case), str(code))),
               NEX_RESEARCH_PYTEST_REPORT=str(report_path))
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
               "-p", "nex_v3_pytest_reporter", f"--rootdir={case}", f"--confcutdir={case}",
               f"--basetemp={folder / 'tmp'}", f"--junitxml={folder / 'junit.xml'}", str(case / "test_probe.py")]
    try:
        proc = subprocess.run(command, cwd=code, env=env, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return {"returncode": None, "instrument_error": "pytest_timeout", "reports": [],
                "collected_nodeids": [], "collection_events": []}
    (folder / "stdout.txt").write_text(proc.stdout, encoding="utf-8")
    (folder / "stderr.txt").write_text(proc.stderr, encoding="utf-8")
    data = {"returncode": proc.returncode, "instrument_error": None, "reports": [],
            "collected_nodeids": [], "collection_events": []}
    if report_path.exists():
        try:
            payload = json.loads(report_path.read_text(encoding="utf-8"))
            problem = report_shape_issue(payload)
            if problem:
                data["instrument_error"] = "invalid_pytest_report:" + problem
            else:
                data.update({key: payload[key] for key in ("collected_nodeids", "collection_events", "reports", "pytest_exitstatus")})
        except (ValueError, OSError):
            data["instrument_error"] = "invalid_pytest_report"
    else:
        data["instrument_error"] = "missing_pytest_report"
    data["receipts"] = {name: sha((folder / name).read_bytes())
                        for name in ("pytest-reports.json", "junit.xml", "stdout.txt", "stderr.txt")
                        if (folder / name).exists()}
    return data


def assess(run, expected_nodeids=None, expected_count=None):
    problem = report_shape_issue(run)
    if not problem and type(run.get("returncode")) is not int:
        problem = "invalid_subprocess_returncode"
    if problem:
        instrument_error = run.get("instrument_error") if isinstance(run, dict) else None
        return {"verdict": "ERROR", "clean_full_pass": False, "passed_calls": 0,
                "assertion_failures": [], "other_failures": [], "assertion_supported": False,
                "issues": [instrument_error or "invalid_pytest_report:" + problem]}
    ids = run["collected_nodeids"]
    reports = run["reports"]
    issues = []
    if run.get("instrument_error"):
        issues.append(run["instrument_error"])
    if not ids or len(ids) != len(set(ids)):
        issues.append("empty_or_duplicate_inventory")
    if expected_count is not None and len(ids) != expected_count:
        issues.append("unexpected_inventory_count")
    if expected_nodeids is not None and set(ids) != set(expected_nodeids):
        issues.append("changed_test_inventory")
    if run.get("collection_events"):
        issues.append("collection_failure_or_skip")
    if run.get("pytest_exitstatus") != run["returncode"]:
        issues.append("exitstatus_mismatch")
    for nodeid in ids:
        phases = [r["when"] for r in reports if r["nodeid"] == nodeid]
        if phases != ["setup", "call", "teardown"]:
            issues.append("incomplete_or_duplicate_phases:" + nodeid)
    if any(r["nodeid"] not in ids for r in reports):
        issues.append("uncollected_test_report")
    if any(r["outcome"] == "skipped" or r["wasxfail"] for r in reports):
        issues.append("skipped_or_xfailed_test")
    assertions, other = [], []
    for report in reports:
        if report["outcome"] == "failed":
            if report["when"] != "call":
                issues.append("non_call_phase_failure:" + report["when"] + ":" + report["nodeid"])
            dest = assertions if (report["when"] == "call" and report["exception"]
                                  and report["exception"]["is_assertion_error"]) else other
            dest.append(report)
        elif report["outcome"] != "passed":
            if report["outcome"] != "skipped":
                issues.append("unknown_report_outcome")
        elif report["exception"] is not None:
            issues.append("exception_on_passed_report")
    passed_calls = sum(r["when"] == "call" and r["outcome"] == "passed" for r in reports)
    clean_pass = (run["returncode"] == 0 and not issues and not assertions and not other
                  and passed_calls == len(ids) and len(ids) > 0)
    if clean_pass:
        verdict = "SURVIVED"
    elif run["returncode"] == 1 and not issues and assertions and not other:
        verdict = "KILLED"
    elif run["returncode"] == 1 and not issues and assertions and other:
        verdict = "MIXED"
    else:
        verdict = "ERROR"
    return {"verdict": verdict, "clean_full_pass": clean_pass, "passed_calls": passed_calls,
            "assertion_failures": assertions, "other_failures": other, "issues": issues,
            "assertion_supported": bool(assertions)}


def run_matrix(code, source, mutations, workdir, expected_tests=20):
    code, workdir = Path(code).resolve(), Path(workdir).resolve()
    if workdir == code or workdir.is_relative_to(code):
        raise ValueError("Evidence directory must be outside the disposable runtime checkout")
    workdir.mkdir(parents=True, exist_ok=False)
    result = {"artifact": "C v3 assertion-aware mutation runner", "runtime_head": git(code, "rev-parse", "HEAD"),
              "expected_tests": expected_tests, "mutation_inventory": list(mutations),
              "mutation_count": len(mutations), "baseline": None, "mutations": [],
              "exitcode": None, "abort_reason": None, "plugin_sha256": sha(PLUGIN.encode()),
              "probe_sha256": sha(source.encode()), "network_monitoring": False,
              "claim_boundary": "Research runner classification on controlled pytest reports; no production verifier, native browser or live-model result."}
    if result["runtime_head"] != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        result.update(exitcode=3, abort_reason="not_clean_exact_runtime")
        return result
    before = source_hashes(code)
    result["runtime_source_before"] = before
    if before != RUNTIME_PINS:
        result.update(exitcode=3, abort_reason="runtime_source_pin_mismatch")
        return result
    baseline = run_pytest(code, workdir / "baseline", source)
    baseline["assessment"] = assess(baseline, expected_count=expected_tests)
    result["baseline"] = baseline
    if not baseline["assessment"]["clean_full_pass"]:
        result.update(exitcode=2, abort_reason="baseline_not_complete_pass")
    else:
        for number, (name, (target, old, new)) in enumerate(mutations.items(), 1):
            original = None
            path = None
            restored = True
            try:
                if target == "probe":
                    if source.count(old) != 1:
                        raise ValueError("nonunique probe mutation anchor")
                    candidate = source.replace(old, new, 1)
                else:
                    if target not in RUNTIME_PINS:
                        raise ValueError("mutation target is outside pinned runtime files")
                    path = code / target
                    original = path.read_bytes()
                    text = original.decode("utf-8")
                    if text.count(old) != 1:
                        raise ValueError("nonunique runtime mutation anchor")
                    path.write_bytes(text.replace(old, new, 1).encode("utf-8"))
                    candidate = source
                run = run_pytest(code, workdir / f"mutation_{number:02d}", candidate)
                run["assessment"] = assess(run, expected_nodeids=baseline["collected_nodeids"])
            finally:
                if path is not None and original is not None:
                    path.write_bytes(original)
                    restored = path.read_bytes() == original
            result["mutations"].append({"name": name, "target": target, "runtime_restored": restored, **run})
            if not restored or source_hashes(code) != before or git(code, "status", "--porcelain"):
                result.update(exitcode=3, abort_reason="runtime_not_restored")
                break
        if result["exitcode"] is None:
            result["exitcode"] = 0 if all(r["assessment"]["verdict"] == "KILLED" for r in result["mutations"]) else 1
    after = source_hashes(code)
    result["runtime_source_after"] = after
    result["runtime_clean_after"] = not git(code, "status", "--porcelain")
    if after != before or not result["runtime_clean_after"]:
        result.update(exitcode=3, abort_reason="runtime_not_restored")
    counts = Counter(r["assessment"]["verdict"] for r in result["mutations"])
    assertion_tests = {f["nodeid"] for r in result["mutations"] for f in r["assessment"]["assertion_failures"]}
    types = Counter(f["exception"]["type"] if f["exception"] else "UNKNOWN"
                    for r in result["mutations"] for f in r["reports"] if f["outcome"] == "failed")
    result["summary"] = {"verdict_counts": dict(counts), "assertion_supported_mutations": sum(r["assessment"]["assertion_supported"] for r in result["mutations"]),
                         "tests_with_assertion_failure": len(assertion_tests), "assertion_test_nodeids": sorted(assertion_tests),
                         "failure_type_counts": dict(types)}
    return result


def load_original_inventory(directory):
    directory = Path(directory)
    actual = {name: sha((directory / name).read_bytes()) for name in V2_PINS}
    if actual != V2_PINS:
        raise ValueError("Original v2 probe/inventory pin mismatch")
    spec = importlib.util.spec_from_file_location("unchanged_c_v2_inventory", directory / V2_RUNNER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.MUTATIONS, (directory / V2_PROBE).read_text(encoding="utf-8"), actual


def output_path_problem(code, output):
    runtime, destination = Path(code).resolve(), Path(output).resolve()
    if destination == runtime or destination.is_relative_to(runtime):
        return "output_inside_runtime"
    if Path(output).exists() or Path(output).is_symlink():
        return "output_already_exists"
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--code", required=True, type=Path)
    ap.add_argument("--workdir", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--originals", type=Path, default=Path(__file__).resolve().parent)
    args = ap.parse_args()
    sys.dont_write_bytecode = True
    problem = output_path_problem(args.code, args.output)
    if problem:
        print(json.dumps({"exitcode": 3, "abort_reason": "unsafe_output_path", "detail": problem, "receipt_written": False}, sort_keys=True))
        return 3
    try:
        mutations, source, pins = load_original_inventory(args.originals)
        result = run_matrix(args.code, source, mutations, args.workdir)
        result["original_v2_sha256"] = pins
        result["original_v2_sha256_after"] = {name: sha((args.originals / name).read_bytes()) for name in V2_PINS}
        if result["original_v2_sha256_after"] != pins:
            result.update(exitcode=3, abort_reason="original_v2_source_changed")
    except Exception as exc:
        result = {"artifact": "C v3 assertion-aware mutation runner", "exitcode": 3,
                  "abort_reason": "preflight_or_instrument_failure", "complete_matrix_receipt": False,
                  "exception": {"type": type(exc).__module__ + "." + type(exc).__qualname__, "message": str(exc)}}
        try:
            result["runtime_clean_after"] = not git(args.code, "status", "--porcelain")
            result["runtime_source_after"] = source_hashes(args.code)
        except Exception:
            result["runtime_integrity_after"] = "UNKNOWN"
    result["runner_sha256"] = sha(Path(__file__).read_bytes())
    result["python_version"] = sys.version.split()[0]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"exitcode": result["exitcode"], "abort_reason": result["abort_reason"], "summary": result.get("summary")}, sort_keys=True))
    return result["exitcode"]


if __name__ == "__main__":
    raise SystemExit(main())
