#!/usr/bin/env python3
"""Reproduce bounded v2 runner classifications; research artifact, not a CI test.

Requires pytest and the dependencies used by the original probe. --code MUST be
a fresh disposable checkout of 997d8dac. Never use a shared working checkout.
The six built-in synthetic guard fixtures do not target runtime files. Optional
--include-matrix runs C's original 15 mutations, and --check-output-shape runs a
separate in-memory prerequisite-assertion control for MP3a. Those options use
the original runner's temporary runtime edits and restoration.

Example after retention under research/experiments:
  python research/experiments/exp_reply_communication_v2_runner_review_2026_11_30.py \
    --repo . --code /tmp/fresh-505 --workdir /tmp/fresh-v2-review \
    --include-matrix --check-output-shape > /tmp/v2-review.results.json

The original _run/main implementations remain unchanged. An observation wrapper
copies each JUnit receipt before the next run replaces it, returns the exact
original _run result, and records terminal exception types. A JUnit <failure>
alone is not proof of an AssertionError. Synthetic fixture mappings are separate
from C's original mutation mapping. This does not approve an answer verifier.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import contextlib
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET


SOURCE_COMMIT = "a615b2eeabe07725696550f5dcb17441bd744387"
RUNTIME_COMMIT = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
PROBE = "research/experiments/exp_reply_communication_probe_v2_2026_11_30.py"
RUNNER = "research/experiments/exp_reply_communication_mutations_v2_2026_11_30.py"
SOURCE_PINS = {
    PROBE: "68f63d3acfb38ac30ea5556b96381acf3a4ea6aac1e75b2fe26a03bd3482d797",
    RUNNER: "452dffe4c912005ef6c776a78cbbabcf1294e1335fdc84ffbeed81d59a0a99af",
    "research/experiments/exp_reply_communication_probe_2026_11_29.py":
        "29c711eb80732f531130235637a71371b73e9d408b973923d3e40fca5980d8da",
    "research/experiments/exp_reply_communication_mutations_2026_11_30.py":
        "4f1a834b94683bd6995b96c040b8803c898f8d1b8b4809610f7db2b8c722c51c",
}
RUNTIME_PINS = {
    "gui/server.py": "9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735",
    "influence_trace.py": "6e89404d180c9206cb86dcee4715a396d1c7861768d7d1045bce796ebc989cac",
    "theory_x/stage_capability/tools.py": "b163c276e4d10a5f65a47156ecd698f92dfd370e4086f711a9aedaee84948c90",
}
SYNTHETIC = {
    "baseline_assertion_failure": (
        'def test_baseline_failure():\n    assert False, "injected baseline failure"\n',
        None, 2),
    "baseline_collection_error": (
        'import nex_review_missing_dependency_20261130\n', None, 2),
    "mutation_collection_error": (
        '# COLLECTION_ANCHOR\ndef test_control():\n    assert True\n',
        ("# COLLECTION_ANCHOR", "# COLLECTION_ANCHOR\nimport nex_review_missing_dependency_20261130"), 1),
    "mutation_call_exception": (
        'def test_control():\n    assert True  # CALL_ANCHOR\n',
        ("    assert True  # CALL_ANCHOR", '    raise RuntimeError("injected test-call exception")'), 0),
    "all_skipped_baseline": (
        'import pytest\n@pytest.mark.skip(reason="injected skipped baseline")\ndef test_control():\n    assert True  # SKIP_ANCHOR\n',
        ("    assert True  # SKIP_ANCHOR", "    assert False  # SKIP_ANCHOR"), 1),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(code, *args):
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def verify_pins(root, pins):
    actual = {name: sha(root / name) for name in pins}
    if actual != pins:
        raise RuntimeError(f"Source pin mismatch under {root}: {actual}")
    return actual


def junit_summary(path):
    cases = list(ET.parse(path).getroot().iter("testcase"))
    failures, errors, skipped, passed = [], [], [], 0
    for case in cases:
        name = case.get("name", "?")
        if not any(case.find(tag) is not None for tag in ("failure", "error", "skipped")):
            passed += 1
        for node in case.findall("failure"):
            lines = (node.text or "").splitlines()
            terminal = lines[-1] if lines else ""
            match = re.search(r": (\w+(?:\.\w+)*)$", terminal)
            location = re.search(r"\.py:(\d+): \w+(?:\.\w+)*$", terminal)
            failures.append({
                "test": name, "junit_tag": "failure",
                "exception_type": match.group(1) if match else "UNKNOWN",
                "message": node.get("message", ""),
                "probe_line": int(location.group(1)) if location else None,
                "terminal_traceback_line": terminal,
            })
        errors.extend({"test": name, **node.attrib} for node in case.findall("error"))
        skipped.extend({"test": name, **node.attrib} for node in case.findall("skipped"))
    return {"testcases": len(cases), "passed": passed, "skipped": skipped,
            "errors": errors, "failures": failures}


def matrix_summary(record):
    baseline, *mutants = record["runs"]
    assertion_tests, failed_tests = set(), set()
    types, messages, rows, other = Counter(), defaultdict(Counter), [], []
    assertion_supported = 0
    for run in mutants:
        failures = run["junit"]["failures"]
        counts = Counter(failure["exception_type"] for failure in failures)
        supported = counts["AssertionError"] > 0
        assertion_supported += supported
        for failure in failures:
            kind = failure["exception_type"]
            types[kind] += 1
            messages[kind][failure["message"]] += 1
            failed_tests.add(failure["test"])
            if kind == "AssertionError":
                assertion_tests.add(failure["test"])
            else:
                other.append({"mutation": run["name"], **failure})
        rows.append({
            "mutation": run["name"], "child_returncode": run["returncode"],
            "junit_failure_count": len(failures), "junit_error_count": len(run["junit"]["errors"]),
            "junit_skipped_count": len(run["junit"]["skipped"]),
            "failure_type_counts": dict(counts), "assertion_supported": supported,
            "failed_test_names": run["failed_names"], "junit_sha256": run["junit_sha256"],
        })
    return {
        "runner_returncode": record["runner_returncode"], "baseline": baseline,
        "runner_reported_killed": record["stdout"].count("\nKILLED"),
        "assertion_supported_mutations": assertion_supported,
        "failure_type_counts": dict(types),
        "failure_messages_by_type": {kind: dict(counts) for kind, counts in messages.items()},
        "tests_with_any_failure": len(failed_tests),
        "tests_with_assertion_failure": len(assertion_tests),
        "tests_with_only_nonassertion_failures": sorted(failed_tests - assertion_tests),
        "nonassertion_failures": other, "mutations": rows,
    }


def review(args):
    repo, code, workdir = args.repo.resolve(), args.code.resolve(), args.workdir.resolve()
    if workdir.is_relative_to(code):
        raise RuntimeError("The evidence workdir must be outside the disposable runtime checkout")
    if git(code, "rev-parse", "HEAD") != RUNTIME_COMMIT or git(code, "status", "--porcelain"):
        raise RuntimeError("--code must be a clean disposable checkout at the pinned runtime commit")
    source_before = verify_pins(repo, SOURCE_PINS)
    runtime_before = verify_pins(code, RUNTIME_PINS)
    workdir.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["PYTHONPATH"] = str(code)
    spec = importlib.util.spec_from_file_location("actual_nex_v2_runner", repo / RUNNER)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    original_mutations, actual_run = runner.MUTATIONS, runner._run
    source = (repo / PROBE).read_text(encoding="utf-8")

    def invoke(label, probe_src, mutations):
        print(f"Reviewing {label}", file=sys.stderr, flush=True)
        folder = workdir / label
        folder.mkdir()
        probe_path = folder / "input_probe.py"
        probe_path.write_text(probe_src, encoding="utf-8")
        runs, names = [], list(mutations)

        def observe_run(runtime, child_workdir, text):
            result = actual_run(runtime, child_workdir, text)
            index = len(runs)
            saved = folder / f"run_{index:02d}.junit.xml"
            shutil.copyfile(child_workdir / "case" / "junit.xml", saved)
            runs.append({
                "name": "BASELINE" if index == 0 else names[index - 1],
                "returncode": result[0], "reported_testcases": result[1],
                "failed_names": result[2], "errored_names": result[3],
                "junit_path": f"{label}/{saved.name}", "junit_sha256": sha(saved),
                "junit": junit_summary(saved),
            })
            return result

        runner.MUTATIONS, runner._run = mutations, observe_run
        old_argv = sys.argv
        sys.argv = [str(repo / RUNNER), "--code", str(code), "--probe", str(probe_path),
                    "--workdir", str(folder / "runner_work")]
        stdout = io.StringIO()
        try:
            with contextlib.redirect_stdout(stdout):
                rc = runner.main()
        finally:
            sys.argv = old_argv
            runner.MUTATIONS, runner._run = original_mutations, actual_run
            (folder / "runner.stdout.txt").write_text(stdout.getvalue())
        return {"label": label, "runner_returncode": rc, "stdout": stdout.getvalue(), "runs": runs}

    original = None
    if args.include_matrix:
        original = matrix_summary(invoke("original_matrix", source, original_mutations))
        assert original["baseline"]["junit"]["passed"] == 20
        assert not original["baseline"]["junit"]["skipped"]
        assert original["runner_reported_killed"] == 15
        assert original["failure_type_counts"] == {"AssertionError": 43, "TypeError": 2}
        assert original["assertion_supported_mutations"] == 14

    guards = []
    marker = code / "nex_v2_review_untracked_guard"
    assert not marker.exists()
    try:
        marker.write_text("disposable dirty-checkout fixture\n")
        dirty = invoke("dirty_checkout", source, original_mutations)
    finally:
        marker.unlink()
    assert dirty["runner_returncode"] == 3 and not dirty["runs"]
    guards.append(dirty)
    for label, (text, mutation, expected_rc) in SYNTHETIC.items():
        mapping = {label: ("probe", *mutation)} if mutation else original_mutations
        record = invoke(label, text, mapping)
        assert record["runner_returncode"] == expected_rc, record
        guards.append(record)
    by_name = {record["label"]: record for record in guards}
    assert "ERROR" in by_name["mutation_collection_error"]["stdout"]
    collection = by_name["mutation_collection_error"]["runs"][1]["junit"]
    assert len(collection["errors"]) == 1 and not collection["failures"]
    assert "KILLED" in by_name["mutation_call_exception"]["stdout"]
    assert by_name["mutation_call_exception"]["runs"][1]["junit"]["failures"][0]["exception_type"] == "RuntimeError"
    assert by_name["all_skipped_baseline"]["runs"][0]["junit"]["passed"] == 0
    assert len(by_name["all_skipped_baseline"]["runs"][0]["junit"]["skipped"]) == 1
    assert len(by_name["all_skipped_baseline"]["runs"]) == 2

    strengthened = None
    if args.check_output_shape:
        anchor = '    assert md["output"]["sha256"] == md["claims_as_strings"][0]["sha256"]'
        prerequisite = '    assert isinstance(md["output"], dict), ("output_digest_shape", type(md["output"]).__name__)'
        assert source.count(anchor) == 1
        changed = source.replace(anchor, prerequisite + "\n" + anchor, 1)
        name = "MP3a text-key branch disabled"
        strengthened = invoke("strengthened_output_shape", changed, {name: original_mutations[name]})
        strengthened["separate_from_original_matrix"] = True
        strengthened["in_memory_probe_prerequisite"] = prerequisite
        strengthened["probe_sha256"] = hashlib.sha256(changed.encode()).hexdigest()
        assert strengthened["runs"][0]["junit"]["passed"] == 20
        failures = strengthened["runs"][1]["junit"]["failures"]
        assert len(failures) == 1 and failures[0]["exception_type"] == "AssertionError"
        assert "output_digest_shape" in failures[0]["message"]

    source_after = verify_pins(repo, SOURCE_PINS)
    runtime_after = verify_pins(code, RUNTIME_PINS)
    assert git(code, "status", "--porcelain") == ""
    result = {
        "artifact": "Independent v2 communication-runner review",
        "instrument_sha256": sha(Path(__file__)),
        "source_baseline_commit": SOURCE_COMMIT, "runtime_commit": RUNTIME_COMMIT,
        "python_version": platform.python_version(),
        "pytest_version": importlib.metadata.version("pytest"),
        "source_sha256_before": source_before, "source_sha256_after": source_after,
        "runtime_sha256_before": runtime_before, "runtime_sha256_after": runtime_after,
        "runtime_clean_before_and_after": True,
        "execution_scope": {
            "retained_v1_v2_source_files_changed": False,
            "runtime_files_restored_after_temporary_mutations": True,
            "browser_executed": False,
            "network_monitoring": False, "approved_verifier": False,
            "original_matrix_executed": args.include_matrix,
            "synthetic_guards_are_not_original_mutations": True,
            "original_matrix_uses_real_route_with_deterministic_model_stub": args.include_matrix,
            "strengthened_control_is_separate_in_memory_probe_change": args.check_output_shape,
        },
        "exception_classification_method": "Terminal exception type in copied pytest JUnit traceback; the JUnit failure/error tag is recorded separately.",
        "original_matrix": original, "synthetic_guard_controls": guards,
        "strengthened_prerequisite_control": strengthened,
        "limitations_observed": [
            "A test-call RuntimeError is a JUnit failure and the unchanged runner labels it KILLED; its check does not require AssertionError.",
            "An all-skipped baseline is accepted because the unchanged runner counts testcases without rejecting skipped results.",
        ] + ([
            "In the original matrix MP3a is TypeError-only; MP3b contains both AssertionError and TypeError. Runner-reported kills and assertion-supported kills are distinct measures.",
        ] if original is not None else []),
        "characterization_checks_passed": True,
    }
    (workdir / "review.results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--code", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--include-matrix", action="store_true")
    parser.add_argument("--check-output-shape", action="store_true")
    print(json.dumps(review(parser.parse_args()), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
