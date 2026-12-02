#!/usr/bin/env python3
"""Qualify the additive v3 runner with real synthetic pytest runs and report faults.

Keep this beside exp_reply_communication_mutations_v3_2026_11_30.py.
Use a clean isolated exact-505 checkout and a new evidence directory. No
production file is mutated by these controls; the separate full matrix does
exercise and verify runtime restoration. This command exits zero only when
every expected refusal/classification is reproduced.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

RUNNER = "exp_reply_communication_mutations_v3_2026_11_30.py"
SIMPLE = "def test_control():\n    assert True  # ANCHOR\n"
MIXED = "MODE = False\ndef test_assertion():\n    if MODE: assert False, 'injected assertion'\ndef test_exception():\n    if MODE: raise TypeError('injected exception')\n"
TEARDOWN = "import pytest\nMODE = False\n@pytest.fixture\ndef resource():\n    yield\n    if MODE: raise RuntimeError('injected teardown')\ndef test_control(resource):\n    if MODE: assert False, 'injected assertion'\n"


def qualify(args):
    path = Path(__file__).resolve().with_name(RUNNER)
    spec = importlib.util.spec_from_file_location("nex_v3_runner_under_review", path)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    code, root = args.code.resolve(), args.workdir.resolve()
    if root == code or root.is_relative_to(code):
        raise ValueError("Evidence must be outside the runtime checkout")
    if runner.git(code, "rev-parse", "HEAD") != runner.RUNTIME_HEAD or runner.git(code, "status", "--porcelain"):
        raise ValueError("Use a clean isolated exact-505 runtime")
    root.mkdir(parents=True, exist_ok=False)
    before = runner.source_hashes(code)
    assert before == runner.RUNTIME_PINS
    cases = []

    def check(name, source, old, new, count, expected_exit, verdict=None):
        mapping = {name: ("probe", old, new)}
        result = runner.run_matrix(code, source, mapping, root / name, expected_tests=count)
        assert result["exitcode"] == expected_exit, (name, result)
        if verdict is None:
            assert result["mutations"] == [], name
            assert result["baseline"] is not None, name
        else:
            assert result["baseline"]["assessment"]["clean_full_pass"], name
            assert len(result["mutations"]) == 1, name
            assert result["mutations"][0]["assessment"]["verdict"] == verdict, (name, result)
        assert result["runtime_clean_after"] and result["runtime_source_after"] == before
        cases.append({"control": name, "expected_exitcode": expected_exit,
                      "expected_mutation_verdict": verdict, "result": result})
        print(name + ": passed", file=sys.stderr, flush=True)

    marker = code / "nex_v3_dirty_checkout_control"
    assert not marker.exists()
    try:
        marker.write_text("intentional disposable dirty-checkout control\n", encoding="utf-8")
        dirty = runner.run_matrix(code, SIMPLE, {"unused": ("probe", "ANCHOR", "CHANGED")}, root / "dirty_checkout", expected_tests=1)
    finally:
        marker.unlink()
    assert dirty["exitcode"] == 3 and dirty["baseline"] is None and dirty["mutations"] == []
    cases.append({"control": "dirty_checkout", "expected_exitcode": 3, "expected_mutation_verdict": None, "result": dirty})
    check("baseline_assertion", "def test_control():\n    assert False\n", "unused", "changed", 1, 2)
    check("baseline_collection_error", "import nex_v3_missing_dependency_20261130\n", "unused", "changed", 1, 2)
    check("baseline_no_tests", "# No tests by design\n", "unused", "changed", 1, 2)
    check("baseline_all_skipped", "import pytest\n@pytest.mark.skip(reason='injected')\n" + SIMPLE, "ANCHOR", "CHANGED", 1, 2)
    check("baseline_partial_skip", "import pytest\n" + SIMPLE + "\n@pytest.mark.skip(reason='injected')\ndef test_skipped():\n    assert True\n", "ANCHOR", "CHANGED", 2, 2)
    check("baseline_xfail", "import pytest\n@pytest.mark.xfail(reason='injected')\ndef test_control():\n    assert False\n", "unused", "changed", 1, 2)
    check("mutation_assertion", SIMPLE, "assert True  # ANCHOR", "assert False, 'injected assertion'", 1, 0, "KILLED")
    check("mutation_call_exception", SIMPLE, "assert True  # ANCHOR", "raise RuntimeError('injected exception')", 1, 1, "ERROR")
    check("mutation_spoofed_assertion_message", SIMPLE, "assert True  # ANCHOR", "raise TypeError('AssertionError: misleading message')", 1, 1, "ERROR")
    check("mutation_collection_error", SIMPLE, "def test_control():", "import nex_v3_missing_dependency_20261130\ndef test_control():", 1, 1, "ERROR")
    check("mutation_skip", SIMPLE, "assert True  # ANCHOR", "__import__('pytest').skip('injected mutation skip')", 1, 1, "ERROR")
    check("mutation_changed_inventory", SIMPLE, "def test_control():", "def test_changed_identity():", 1, 1, "ERROR")
    check("mutation_mixed_call_failures", MIXED, "MODE = False", "MODE = True", 2, 1, "MIXED")
    check("mutation_assertion_and_teardown_error", TEARDOWN, "MODE = False", "MODE = True", 1, 1, "ERROR")

    pure = next(c["result"]["mutations"][0] for c in cases if c["control"] == "mutation_assertion")
    faults = []
    payloads = [("null_payload", None), ("list_payload", [])]
    damaged = copy.deepcopy(pure)
    damaged["reports"] = None
    payloads.append(("reports_not_list", damaged))
    damaged = copy.deepcopy(pure)
    del damaged["reports"][1]["exception"]
    payloads.append(("missing_exception_field", damaged))
    damaged = copy.deepcopy(pure)
    damaged["returncode"] = 0
    payloads.append(("subprocess_report_exit_disagreement", damaged))
    for label, payload in payloads:
        assessment = runner.assess(payload, expected_count=1)
        assert assessment["verdict"] == "ERROR" and not assessment["clean_full_pass"], (label, assessment)
        faults.append({"control": label, "assessment": assessment})
    empty_originals = root / "empty_originals"
    empty_originals.mkdir()
    abort_receipt = root / "missing_originals.results.json"
    child = subprocess.run([sys.executable, str(path), "--code", str(code), "--originals", str(empty_originals),
                            "--workdir", str(root / "must_not_execute"), "--output", str(abort_receipt)],
                           capture_output=True, text=True, timeout=30)
    refused = json.loads(abort_receipt.read_text(encoding="utf-8"))
    assert child.returncode == refused["exitcode"] == 3
    assert refused["abort_reason"] == "preflight_or_instrument_failure"
    assert refused["complete_matrix_receipt"] is False and not (root / "must_not_execute").exists()
    cli_guards = [{"control": "missing_original_files", "returncode": child.returncode, "receipt": refused}]
    existing = root / "existing_receipt.txt"
    existing.write_text("preserve this existing artifact\n", encoding="utf-8")
    for label, executable, destination in (
            ("runner_output_inside_runtime", path, code / "nex_v3_forbidden_output.json"),
            ("runner_existing_output", path, existing),
            ("controls_output_inside_runtime", Path(__file__).resolve(), code / "nex_v3_forbidden_output.json")):
        unused = root / label
        child = subprocess.run([sys.executable, str(executable), "--code", str(code), "--workdir", str(unused),
                                "--output", str(destination)], capture_output=True, text=True, timeout=30)
        refusal = json.loads(child.stdout)
        assert child.returncode == refusal["exitcode"] == 3 and refusal["abort_reason"] == "unsafe_output_path"
        assert refusal["receipt_written"] is False and not unused.exists()
        assert not (code / "nex_v3_forbidden_output.json").exists()
        assert existing.read_text(encoding="utf-8") == "preserve this existing artifact\n"
        cli_guards.append({"control": label, "returncode": child.returncode, "receipt": refusal})
    after = runner.source_hashes(code)
    assert after == before and not runner.git(code, "status", "--porcelain")
    return {"artifact": "Independent guard controls for the v3 research runner",
            "runner_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "runtime_head": runner.RUNTIME_HEAD, "runtime_source_before": before,
            "runtime_source_after": after, "runtime_clean_after": True,
            "synthetic_process_controls": cases, "report_fault_controls": faults,
            "cli_preflight_controls": cli_guards,
            "summary": {"synthetic_process_controls_passed": len(cases), "report_fault_controls_passed": len(faults), "cli_preflight_controls_passed": len(cli_guards)},
            "network_monitoring": False,
            "claim_boundary": "Synthetic pytest instrument controls plus direct malformed-report assessments; no production behavior, browser, real model or complete runtime matrix is exercised here."}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--code", required=True, type=Path)
    ap.add_argument("--workdir", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    sys.dont_write_bytecode = True
    runtime, destination = args.code.resolve(), args.output.resolve()
    problem = ("output_inside_runtime" if destination == runtime or destination.is_relative_to(runtime)
               else "output_already_exists" if args.output.exists() or args.output.is_symlink() else None)
    if problem:
        print(json.dumps({"exitcode": 3, "abort_reason": "unsafe_output_path", "detail": problem, "receipt_written": False}, sort_keys=True))
        return 3
    result = qualify(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
