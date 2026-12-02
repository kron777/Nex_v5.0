#!/usr/bin/env python3
"""Characterize the retained C helper; this is not an approved verifier or CI test.

Run with a Python environment containing pytest (imported by the original probe):
    python research/experiments/exp_reply_communication_boundary_review_2026_11_30.py \
        --repo . > research/experiments/exp_reply_communication_boundary_review_2026_11_30.results.json

The original probe is imported unchanged and only check_communication is called.
Its mutation runner is parsed as an AST, never imported or executed. Decimal
comparisons use explicitly supplied fixture literals, not a replacement semantic
checker. These observations do not execute the chat route, browser, or models.
"""
from __future__ import annotations

import argparse
import ast
from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import re
import sys


BASE_COMMIT = "670c42eb68792099aceefc04ec9b50d2a850394e"
PROBE = "research/experiments/exp_reply_communication_probe_2026_11_29.py"
RUNNER = "research/experiments/exp_reply_communication_mutations_2026_11_30.py"
PINS = {
    PROBE: "29c711eb80732f531130235637a71371b73e9d408b973923d3e40fca5980d8da",
    RUNNER: "4f1a834b94683bd6995b96c040b8803c898f8d1b8b4809610f7db2b8c722c51c",
}
# Expected labels below characterize this helper; they are not desired semantics.
CASES = (
    ("positive_integer", "The result is 555.", "555", "declaration",
     ["555"], "consistent", "sole_numeric_claim_matches", True),
    ("negative_integer", "The result is -555.", "-555", "declaration",
     ["555"], "consistent", "sole_numeric_claim_matches", False),
    ("question", "Is the result 555?", "555", "question",
     ["555"], "consistent", "sole_numeric_claim_matches", True),
    ("equivalent_decimal", "The result is 555.0.", "555.0", "declaration",
     ["555.0"], "inconsistent", "numeric_claim_differs", True),
    ("equivalent_exponent", "The result is 5.55e2.", "5.55e2", "declaration",
     ["5"], "inconsistent", "numeric_claim_differs", True),
)


def pinned_sources(repo: Path) -> dict[str, bytes]:
    sources = {name: (repo / name).read_bytes() for name in PINS}
    for name, source in sources.items():
        actual = hashlib.sha256(source).hexdigest()
        if actual != PINS[name]:
            raise RuntimeError(f"Source pin mismatch for {name}: {actual}")
    return sources


def mutation_inventory(sources: dict[str, bytes]) -> dict:
    tree = ast.parse(sources[RUNNER], filename=RUNNER)
    dictionaries = [
        node.value for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "MUTATIONS"
                for target in node.targets)
    ]
    assert len(dictionaries) == 1 and isinstance(dictionaries[0], ast.Dict)
    dictionary = dictionaries[0]
    assert all(key is not None for key in dictionary.keys), "No dict unpacking expected"
    names = [ast.literal_eval(key) for key in dictionary.keys]
    assert all(isinstance(name, str) for name in names)
    assert len(names) == len(set(names)) == 12
    probe_doc = ast.get_docstring(ast.parse(sources[PROBE], filename=PROBE)) or ""
    runner_doc = ast.get_docstring(tree) or ""
    probe_claim = re.search(r"\d+/\d+ killed", probe_doc)
    runner_claim = re.search(r"all (\d+) mutations killed", runner_doc)
    assert probe_claim and runner_claim
    return {
        "method": "AST inspection of the single literal MUTATIONS dictionary",
        "retained_dictionary_entries": len(names),
        "mutation_names": names,
        "probe_docstring_claim": probe_claim.group(0),
        "runner_docstring_claim": runner_claim.group(0),
        "runner_docstring_claimed_count": int(runner_claim.group(1)),
        "runner_executed": False,
        "historical_mutation_runs_reproduced": False,
    }


def review(repo: Path) -> dict:
    before = pinned_sources(repo)
    inventory = mutation_inventory(before)
    # Import the actual file without writing a __pycache__ beside it.
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("nex_retained_c_probe", repo / PROBE)
    assert spec is not None and spec.loader is not None
    probe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probe)
    assert probe.SENTENCE == "calculate 15 * 37" and probe.EXPECTED == "555"
    observations = []
    for case, reply, literal, form, tokens, decision, reason, equivalent in CASES:
        actual = probe.check_communication(
            verification_decision="confirmed", verified_value=probe.EXPECTED,
            reply=reply, input_text=probe.SENTENCE,
        )
        observed_tokens = probe._NUM.findall(reply)
        numeric_value = Decimal(literal)
        numerically_equal = numeric_value == Decimal(probe.EXPECTED)
        assert actual == (decision, reason), (case, actual)
        assert observed_tokens == tokens, (case, observed_tokens)
        assert numerically_equal is equivalent, case
        observations.append({
            "case": case,
            "reply": reply,
            "fixture_sentence_form": form,
            "original_tokenizer_matches": observed_tokens,
            "observed_decision": actual[0],
            "observed_reason": actual[1],
            "fixture_numeric_literal": literal,
            "decimal_value": str(numeric_value),
            "decimal_equals_verified_value": numerically_equal,
        })
    assert pinned_sources(repo) == before
    return {
        "artifact": "NEX retained C communication-helper boundary review",
        "source_baseline_commit": BASE_COMMIT,
        "source_sha256": PINS,
        "source_pins_verified_before_and_after": True,
        "python_version": platform.python_version(),
        "pytest_version": probe.pytest.__version__,
        "execution_scope": {
            "actual_unchanged_helper_called": True,
            "helper_calls": len(observations),
            "full_route_executed": False,
            "browser_executed": False,
            "models_called": False,
            "tools_executed": False,
            "mutation_runner_executed": False,
            "production_files_modified": False,
            "approved_verifier": False,
            "classification_is_current_helper_behavior_only": True,
        },
        "fixed_arguments": {
            "verification_decision": "confirmed",
            "verified_value": probe.EXPECTED,
            "input_text": probe.SENTENCE,
            "original_input_tokenizer_matches": probe._NUM.findall(probe.SENTENCE),
        },
        "numeric_comparison_scope": (
            "Decimal compares manually supplied fixture literals with 555. "
            "It does not parse sentence meaning or decide whether a question is an assertion."
        ),
        "cases": observations,
        "mutation_inventory": inventory,
        "characterization_assertions_passed": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    print(json.dumps(review(args.repo.resolve()), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
