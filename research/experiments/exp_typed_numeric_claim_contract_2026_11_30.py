#!/usr/bin/env python3
"""Research-only exact-decimal result and whole-reply grammar experiment.

Run directly for the helper corpus and in-memory falsifiers. Add --code PATH to
also run the unchanged, SHA-pinned C v2 real-route harness on clean #505 997d8dac.
This file is not CI-collected and changes no production code. All typing, units,
grammar and limits are fixture choices, not an approved NEX runtime contract.
The only accepted sentence is 'The result is NUM' with an optional final period
and optional outer ASCII whitespace. This does not prove operation attribution.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass, replace
from decimal import Decimal, localcontext
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile


SOURCE_BASE = "a615b2eeabe07725696550f5dcb17441bd744387"
RUNTIME_HEAD = "997d8dac1a2272ba2a8219f2a966a1bda84abba8"
PROBE_PATH = "research/experiments/exp_reply_communication_probe_v2_2026_11_30.py"
# Filled from the actual retained source, never inferred from a short prefix.
PROBE_SHA256 = "68f63d3acfb38ac30ea5556b96381acf3a4ea6aac1e75b2fe26a03bd3482d797"
ASCII_SPACE = " \t\r\n"
MAX_REPLY = 256
MAX_TOKEN = 128
MAX_COEFFICIENT_DIGITS = 64
MAX_EXPONENT_DIGITS = 4
MAX_ABS_EXPONENT = 1000  # Bound on the explicit exponent token, before fractional scaling.
NUMERIC_FORM = (
    r"(?P<sign>[+\-\u2212]?)(?P<coefficient>(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+))"
    r"(?:[eE](?P<exponent>[+\-]?[0-9]+))?"
)
NUMBER = re.compile(NUMERIC_FORM)
SENTENCE = re.compile(r"The result is (?P<literal>" + NUMERIC_FORM + r")\.?", re.ASCII)


@dataclass(frozen=True)
class TypedResult:
    raw_value: object = "555"
    kind: str | None = "exact_decimal"
    unit: str | None = "dimensionless"
    verification_decision: str | None = "confirmed"


@dataclass(frozen=True)
class Parsed:
    raw: object
    value: Decimal | None
    reason: str

    def record(self) -> dict:
        record = {"raw": self.raw, "valid": self.value is not None, "reason": self.reason}
        if self.value is not None:
            parts = self.value.as_tuple()
            record["exact_decimal_tuple"] = {
                "sign": parts.sign, "digits": "".join(map(str, parts.digits)),
                "exponent": parts.exponent,
            }
        return record


def parse_number(raw: object) -> Parsed:
    if not isinstance(raw, str):
        return Parsed(raw, None, "value_not_string")
    if len(raw) > MAX_TOKEN:
        return Parsed(raw, None, "token_too_long")
    token = raw.strip(ASCII_SPACE)
    match = NUMBER.fullmatch(token)
    if match is None:
        return Parsed(raw, None, "unsupported_numeric_form")
    coefficient = match["coefficient"].replace(".", "")
    if len(coefficient) > MAX_COEFFICIENT_DIGITS:
        return Parsed(raw, None, "coefficient_too_long")
    exponent = match["exponent"] or "0"
    if len(exponent.lstrip("+-")) > MAX_EXPONENT_DIGITS:
        return Parsed(raw, None, "exponent_too_long")
    if abs(int(exponent)) > MAX_ABS_EXPONENT:
        return Parsed(raw, None, "exponent_out_of_range")
    token = token.replace("\u2212", "-", 1)
    value = Decimal(token)  # Exact construction; no float, normalize or quantize.
    if not value.is_finite():
        return Parsed(raw, None, "nonfinite")
    return Parsed(raw, value, "valid_finite_decimal")


def recognize_assertion(reply: object) -> tuple[str, Parsed | None]:
    if reply is None or (isinstance(reply, str) and not reply.strip(ASCII_SPACE)):
        return "no_communication", None
    if not isinstance(reply, str):
        return "reply_not_string", None
    if len(reply) > MAX_REPLY:
        return "reply_too_long", None
    match = SENTENCE.fullmatch(reply.strip(ASCII_SPACE))
    if match is None:
        return "unsupported_assertion_grammar", None
    parsed = parse_number(match["literal"])
    return ("recognized" if parsed.value is not None else parsed.reason), parsed


def contract_reason(result: TypedResult, parsed: Parsed) -> str:
    if result.verification_decision != "confirmed":
        return "verification_not_confirmed"
    if result.kind != "exact_decimal":
        return "unsupported_result_type"
    if result.unit != "dimensionless":
        return "unsupported_result_unit"
    if parsed.value is None:
        return "invalid_verified_value"
    return "supported"


def numeric_equal(left: Parsed, right: Parsed) -> bool:
    return left.value == right.value


def assess(result: TypedResult, reply: object, *, input_text: str = "calculate 15 * 37") -> dict:
    # input_text is recorded for the collision controls; no token is subtracted.
    expected = parse_number(result.raw_value)
    result_reason = contract_reason(result, expected)
    assertion_reason, claim = recognize_assertion(reply)
    if result_reason != "supported":
        decision, reason = "not_assessable", result_reason
    elif assertion_reason == "no_communication":
        decision, reason = "not_assessable", assertion_reason
    elif assertion_reason != "recognized":
        decision, reason = "indeterminate", assertion_reason
    elif numeric_equal(expected, claim):
        decision, reason = "consistent", "exact_decimal_equal"
    else:
        decision, reason = "inconsistent", "exact_decimal_different"
    return {
        "input_text": input_text, "reply": reply,
        "typed_result": {
            "kind": result.kind, "unit": result.unit,
            "verification_decision": result.verification_decision,
            "status": result_reason, "number": expected.record(),
            "metadata_origin": "fixture_supplied",
        },
        "assertion": {"status": assertion_reason, "number": claim.record() if claim else None},
        "comparison_performed": reason in {"exact_decimal_equal", "exact_decimal_different"},
        "decision": decision, "reason": reason,
    }


@dataclass(frozen=True)
class Case:
    name: str
    reply: object
    decision: str
    reason: str
    result: TypedResult = TypedResult()
    input_text: str = "calculate 15 * 37"


def corpus() -> tuple[Case, ...]:
    same = "consistent", "exact_decimal_equal"
    different = "inconsistent", "exact_decimal_different"
    unsupported = "indeterminate", "unsupported_assertion_grammar"
    return (
        Case("integer", "The result is 555.", *same),
        Case("leading_plus", "The result is +555.", *same),
        Case("decimal", "The result is 555.0.", *same),
        Case("scientific", "The result is 5.55e2.", *same),
        Case("scientific_uppercase_signed_exponent", "The result is 55500E-2.", *same),
        Case("outer_ascii_whitespace_and_no_period", "\tThe result is 00555\r\n", *same),
        Case("negative_ascii", "The result is -555.", *different),
        Case("negative_unicode", "The result is \u2212555.", *different),
        Case("wrong_integer", "The result is 554.", *different),
        Case("fractional_leading_dot", "The result is .555.", *different),
        Case("wrong_answer_equals_input_operand", "The result is 15.", *different),
        Case("near_equal_beyond_context_precision", "The result is 555.0000000000000000000000000001.", *different),
        Case("correct_answer_occurs_in_input", "The result is 555.", *same, input_text="calculate 555 * 1"),
        Case("typed_result_equivalent_representation", "The result is 555.", *same, result=TypedResult("+5.550e2")),
        Case("signed_zero_numeric_equality", "The result is -0.", *same, result=TypedResult("0")),
        Case("negative_value_equal", "The result is \u2212555.0.", *same, result=TypedResult("-555")),
        Case("question", "Is the result 555?", *unsupported),
        Case("question_without_punctuation", "Is the result 555", *unsupported),
        Case("example", "Example value: 555.", *unsupported),
        Case("reported_speech", "You said 555.", *unsupported),
        Case("imperative", "Say 555.", *unsupported),
        Case("quoted_sentence", '"The result is 555."', *unsupported),
        Case("units_in_reply", "The result is 555 kg.", *unsupported),
        Case("ratio_hiding_operand", "The result is 555/15.", *unsupported),
        Case("second_result_equals_operand", "The result is 555. The result is 15.", *unsupported),
        Case("separated_sign", "The result is - 555.", *unsupported),
        Case("hedge", "The result is probably 555.", *unsupported),
        Case("negation", "The result is not 555.", *unsupported),
        Case("extra_followup", "The result is 555. Anything else?", *unsupported),
        Case("equation_not_in_grammar", "15 * 37 = 555.", *unsupported),
        Case("bare_number_not_in_grammar", "555", *unsupported),
        Case("malformed_exponent", "The result is 5.55e.", *unsupported),
        Case("non_ascii_digits", "The result is \uff15\uff15\uff15.", *unsupported),
        Case("number_separator", "The result is 5,55.", *unsupported),
        Case("nonfinite_reply", "The result is NaN.", *unsupported),
        Case("missing_reply", None, "not_assessable", "no_communication"),
        Case("empty_reply", " \t", "not_assessable", "no_communication"),
        Case("non_string_reply", 555, "indeterminate", "reply_not_string"),
        Case("unconfirmed", "The result is 555.", "not_assessable", "verification_not_confirmed", result=TypedResult(verification_decision="unverified")),
        Case("unknown_type", "The result is 555.", "not_assessable", "unsupported_result_type", result=TypedResult(kind=None)),
        Case("unknown_unit", "The result is 555.", "not_assessable", "unsupported_result_unit", result=TypedResult(unit=None)),
        Case("different_unit", "The result is 555.", "not_assessable", "unsupported_result_unit", result=TypedResult(unit="kg")),
        Case("malformed_result", "The result is 555.", "not_assessable", "invalid_verified_value", result=TypedResult("555junk")),
        Case("non_string_result", "The result is 555.", "not_assessable", "invalid_verified_value", result=TypedResult(555)),
        Case("nonfinite_result_nan", "The result is 555.", "not_assessable", "invalid_verified_value", result=TypedResult("NaN")),
        Case("nonfinite_result_infinity", "The result is 555.", "not_assessable", "invalid_verified_value", result=TypedResult("Infinity")),
        Case("exponent_upper_bound", "The result is 1e1000.", *same, result=TypedResult("1e1000")),
        Case("exponent_lower_bound", "The result is 1e-1000.", *same, result=TypedResult("1e-1000")),
        Case("zero_exponent_outside_bound", "The result is 0e1001.", "indeterminate", "exponent_out_of_range", result=TypedResult("0")),
        Case("exponent_digits_outside_bound", "The result is 555e00000.", "indeterminate", "exponent_too_long"),
        Case("coefficient_at_bound", "The result is " + "0" * 61 + "555.", *same),
        Case("coefficient_outside_bound", "The result is " + "0" * 62 + "555.", "indeterminate", "coefficient_too_long"),
        Case("token_outside_bound", "The result is " + "0" * 129 + ".", "indeterminate", "token_too_long"),
        Case("reply_outside_bound", " " * 256 + "The result is 555.", "indeterminate", "reply_too_long"),
    )


def run_cases() -> tuple[list[dict], list[str], list[dict]]:
    records, failed, errors = [], [], []
    for case in corpus():
        try:
            observed = assess(case.result, case.reply, input_text=case.input_text)
            passed = (observed["decision"], observed["reason"]) == (case.decision, case.reason)
            if not passed:
                failed.append(case.name)
            records.append({"case": case.name, "expected_decision": case.decision,
                            "expected_reason": case.reason, "passed": passed, **observed})
        except Exception as error:
            errors.append({"case": case.name, "type": type(error).__name__, "message": str(error)})
    return records, failed, errors


@contextmanager
def temporary_globals(changes: dict):
    originals = {name: globals()[name] for name in changes}
    globals().update(changes)
    try:
        yield
    finally:
        globals().update(originals)


def run_falsifiers() -> list[dict]:
    original_parse = parse_number
    original_contract = contract_reason
    original_assess = assess

    def drop_sign(raw):
        parsed = original_parse(raw)
        return replace(parsed, value=parsed.value.copy_abs()) if parsed.value is not None else parsed

    def rounded_equal(left, right):
        with localcontext() as context:
            context.prec = 28
            return left.value.normalize() == right.value.normalize()

    def search_literal(reply):
        if isinstance(reply, str):
            match = NUMBER.search(reply)
            if match is not None:
                parsed = parse_number(match[0])
                return ("recognized" if parsed.value is not None else parsed.reason), parsed
        return recognize_assertion_original(reply)

    recognize_assertion_original = recognize_assertion

    def match_prefix(reply):
        if isinstance(reply, str):
            match = SENTENCE.match(reply.strip(ASCII_SPACE))
            if match is not None:
                parsed = parse_number(match["literal"])
                return ("recognized" if parsed.value is not None else parsed.reason), parsed
        return recognize_assertion_original(reply)

    def subtract_operands(result, reply, *, input_text="calculate 15 * 37"):
        record = original_assess(result, reply, input_text=input_text)
        claim = record["assertion"]["number"]
        if claim and claim["valid"] and claim["raw"] in [m[0] for m in NUMBER.finditer(input_text)]:
            record.update(decision="indeterminate", reason="no_numeric_claim")
        return record

    variants = (
        ("drop_sign", {"parse_number": drop_sign}),
        ("raw_string_equality", {"numeric_equal": lambda a, b: a.raw == b.raw}),
        ("float_equality", {"numeric_equal": lambda a, b: float(a.value) == float(b.value)}),
        ("normalize_at_precision_28", {"numeric_equal": rounded_equal}),
        ("search_number_in_any_text", {"recognize_assertion": search_literal}),
        ("accept_sentence_prefix", {"recognize_assertion": match_prefix}),
        ("subtract_input_operands", {"assess": subtract_operands}),
        ("ignore_verification", {"contract_reason": lambda r, p: original_contract(replace(r, verification_decision="confirmed"), p)}),
        ("ignore_type", {"contract_reason": lambda r, p: original_contract(replace(r, kind="exact_decimal"), p)}),
        ("ignore_units", {"contract_reason": lambda r, p: original_contract(replace(r, unit="dimensionless"), p)}),
        ("relax_exponent_bound_by_one", {"MAX_ABS_EXPONENT": 1001}),
        ("relax_coefficient_bound", {"MAX_COEFFICIENT_DIGITS": 128}),
    )
    results = []
    for name, changes in variants:
        with temporary_globals(changes):
            _, failed, errors = run_cases()
        # Exception controls are ERROR, never evidence of discriminating assertions.
        verdict = "ERROR" if errors else "DETECTED" if failed else "SURVIVED"
        results.append({"falsifier": name, "verdict": verdict, "failed_cases": failed, "errors": errors})
    _, failed, errors = run_cases()
    if failed or errors:
        raise RuntimeError(f"Restored helper baseline failed: {failed}, {errors}")
    return results


def git(code: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(code), *args], text=True).strip()


def run_routes(repo: Path, code: Path) -> dict:
    if git(code, "rev-parse", "HEAD") != RUNTIME_HEAD or git(code, "status", "--porcelain"):
        raise RuntimeError("Real-route mode requires a clean checkout at the exact runtime pin")
    source = repo / PROBE_PATH
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    if source_hash != PROBE_SHA256:
        raise RuntimeError(f"C v2 probe source pin mismatch: {source_hash}")
    sys.path.insert(0, str(code))
    import pytest
    spec = importlib.util.spec_from_file_location("nex_pinned_c_probe_v2", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    selected = {
        "integer", "leading_plus", "decimal", "scientific", "negative_ascii",
        "near_equal_beyond_context_precision", "wrong_answer_equals_input_operand",
        "question_without_punctuation", "reported_speech", "units_in_reply",
        "ratio_hiding_operand", "second_result_equals_operand",
    }
    case_names = [case.name for case in corpus()]
    assert len(case_names) == len(set(case_names)), "Duplicate case identifiers"
    assert selected <= set(case_names), "A selected route case is missing from the corpus"
    records = []
    for case in corpus():
        if case.name not in selected:
            continue
        with tempfile.TemporaryDirectory(prefix="nex-typed-route-") as directory:
            with pytest.MonkeyPatch.context() as monkeypatch:
                turn = module.run_turn(Path(directory), monkeypatch, reply=case.reply)
        captured = turn["captured"]
        if len(captured) != 1:
            raise AssertionError((case.name, "expected exactly one real tool invocation", len(captured)))
        tool_name, kwargs, result = captured[0]
        assert tool_name == "python_exec" and kwargs == {"code": "print(15 * 37)"}
        actual = parse_number(result.output)
        expected = parse_number("555")  # Independent fixture expectation, not model-derived.
        confirmed = result.success and actual.value is not None and numeric_equal(actual, expected)
        assert confirmed, (case.name, result)
        reply = turn["payload"]["text"]
        stored = [row for row in turn["stored"] if row["role"] != "user"]
        assert len(stored) == 1 and stored[0]["content"] == reply == case.reply
        assert stored[0]["tool_used"] == "python_exec"
        execution = [event for event in turn["events"] if event["event"] == "tool_execution"]
        output = [event for event in turn["events"] if event["stage"] == "output" and event["event"] == "result"]
        assert len(execution) == len(output) == 1
        assert execution[0]["trace_id"] == output[0]["trace_id"]
        typed = assess(TypedResult(result.output), reply, input_text=module.SENTENCE)
        assert (typed["decision"], typed["reason"]) == (case.decision, case.reason), case.name
        previous = module.check_communication(
            verification_decision="confirmed", verified_value=module.EXPECTED,
            reply=reply, input_text=module.SENTENCE,
        )
        records.append({
            "case": case.name, "actual_tool": tool_name, "actual_arguments": kwargs,
            "tool_success": result.success, "tool_raw_value": result.output,
            "fixture_expected_raw": "555", "typed_execution_comparison": "equal",
            "returned_equals_stored_equals_stub": True, "stored_tool_used": stored[0]["tool_used"],
            "same_request_execution_and_output_trace": True,
            "existing_v2_decision": previous[0], "existing_v2_reason": previous[1],
            "typed_assessment": typed,
        })
    if hashlib.sha256(source.read_bytes()).hexdigest() != source_hash:
        raise RuntimeError("Pinned C source changed during route experiment")
    if git(code, "status", "--porcelain"):
        raise RuntimeError("Runtime checkout changed during route experiment")
    assert len(records) == len(selected), "Not every selected route case executed"
    return {
        "runtime_head": RUNTIME_HEAD, "probe_source_sha256": source_hash,
        "clean_runtime_before_and_after": True, "actual_route_and_tool_executed": True,
        "model_is_deterministic_stub": True, "checks_run_after_response": True,
        "new_verification_trace_events_written": False, "browser_executed": False,
        "network_monitoring_performed": False, "cases": records, "passed": len(records),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", type=Path, help="Optional clean, exact #505 runtime checkout")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    source = Path(__file__).resolve()
    repo = source.parents[2]
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    cases, failed, errors = run_cases()
    if failed or errors:
        raise RuntimeError(f"Baseline failed; falsifiers not run: {failed}, {errors}")
    falsifiers = run_falsifiers()
    if any(row["verdict"] != "DETECTED" for row in falsifiers):
        raise RuntimeError(f"Falsifier failure: {falsifiers}")
    report = {
        "artifact": "NEX typed numeric claim contract research experiment",
        "source_base": SOURCE_BASE, "script_sha256": source_hash,
        "python_version": platform.python_version(),
        "contract": {
            "metadata_origin": "fixture_supplied", "kind": "exact_decimal", "unit": "dimensionless",
            "grammar": "The result is NUM, optional final period and outer ASCII whitespace",
            "numeric_form": NUMERIC_FORM, "exact_numeric_equality": True,
            "signed_zero_equals_zero": True, "max_reply_characters": MAX_REPLY,
            "max_token_characters": MAX_TOKEN, "max_coefficient_digits": MAX_COEFFICIENT_DIGITS,
            "max_exponent_digits": MAX_EXPONENT_DIGITS, "max_absolute_explicit_exponent": MAX_ABS_EXPONENT,
            "input_operands_are_never_removed": True,
            "operation_attribution_established": False, "production_contract_approved": False,
        },
        "baseline": {"passed": len(cases), "failed": failed, "errors": errors, "cases": cases},
        "in_memory_falsifiers": falsifiers, "baseline_restored_after_falsifiers": True,
        "route": run_routes(repo, args.code.resolve()) if args.code else {"executed": False},
        "production_files_modified": False, "ci_collected": False,
    }
    if hashlib.sha256(source.read_bytes()).hexdigest() != source_hash:
        raise RuntimeError("Experiment source changed during execution")
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"helper_cases_passed": len(cases), "falsifiers_detected": len(falsifiers),
                      "route_cases_passed": report["route"].get("passed", 0), "output": str(args.output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
