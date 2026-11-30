"""Reply-accuracy probe v2: signed-value, non-assertion and notation controls.

Research artifact, not a CI test: this file name is not test_*.py. It is a corrected
successor to exp_reply_communication_probe_2026_11_29.py (v1, kept byte-identical for
reproducibility; SHA-256 29c711eb...d8da). Changes are driven by the independent review
research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md:

  * signs are part of a numeric claim ("-555" and U+2212 "−555" are not 555);
  * a reply containing a question mark is not treated as an assertion (abstain);
  * exponent notation ("5.55e2") is an unsupported numeric form (abstain), instead of
    being mis-tokenized to "5";
  * the 16 v1 cases are retained unchanged in intent; four controls are added.

Run by copying it to <dir>/test_probe.py with the #491-stack checkout on sys.path (it
imports tests.test_chat_turn_lineage_characterization). Expected on #505 head 997d8dac:
20 passed. Mutation matrix: exp_reply_communication_mutations_v2_2026_11_30.py.
It deliberately avoids importing the sqlite3 module directly (repository-wide compliance
scans grep for that import). Real /api/chat route, real ToolCaller / ToolRegistry, real
influence_trace TraceContext, deterministic VoiceClient stub. Disposable data and trace
files. The expected value is a fixture constant, independent of tool and model.
The verification and communication events are appended AFTER the route returns (post-hoc).

The communication check below is TEST-ONLY and deterministic. It is an observability
experiment, not a decision mechanism: nothing reads its verdict. A "consistent" verdict
means only "the sole numeric claim equals the verified string and no abstention cue
fired"; it does not establish that the sentence asserts the answer to this operation.
"""
from __future__ import annotations

import dataclasses
import datetime
import json
import os
import re

import pytest

SENTENCE = "calculate 15 * 37"
EXPECTED = "555"                       # fixture-supplied: 15 * 37 computed by hand

# ------------------------------------------------------------ harness ------

def run_turn(tmp_path, monkeypatch, *, reply="The result is 555.", voice_raises=False,
             fail_tool=False):
    """The lineage harness (#491) with a configurable model reply."""
    from tests.test_chat_turn_lineage_characterization import _read_events
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    sink = tmp_path / "chat-trace.jsonl"
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY", "1")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_CONTEXT", "fixture")
    monkeypatch.setenv("NEX5_TRACE_OVERLAY_PATH", str(sink))
    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from voice.llm import VoiceClient
    from gui.server import AppState, create_app, _working_memory_by_session
    from theory_x.stage_capability import tools as tools_mod
    from theory_x.stage_capability.tool_caller import ToolCaller
    import nex_config
    monkeypatch.setattr(nex_config, "local_now", lambda: datetime.datetime(2026, 11, 29, 12, 0, 0))
    init_all()
    paths = db_paths()
    writers = {n: Writer(p, name=n) for n, p in paths.items()}
    readers = {n: Reader(p) for n, p in paths.items()}
    captured = []
    real_execute = tools_mod.ToolRegistry.execute

    def spy(self, tool_name, **kwargs):          # observes only
        result = real_execute(self, tool_name, **kwargs)
        captured.append((tool_name, kwargs, result))
        return result

    monkeypatch.setattr(tools_mod.ToolRegistry, "execute", spy)

    def deterministic_model(url, payload):
        if voice_raises:
            raise RuntimeError("injected voice failure")
        return {"choices": [{"message": {"content": reply}}]}

    _working_memory_by_session.clear()
    state = AppState(writers=writers, readers=readers,
                     voice=VoiceClient(request_fn=deterministic_model),
                     now_fn=lambda: 1_700_000_000)
    registry = tools_mod.ToolRegistry(beliefs_reader=readers["beliefs"])
    if fail_tool:
        def _broken(**_):
            raise RuntimeError("injected tool failure")
        registry._tools["python_exec"]["fn"] = _broken
    state.tool_registry = registry
    state.tool_caller = ToolCaller(registry)
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
        ("probe-session", 1_700_000_000, 0))
    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "probe-session"
        response = client.post("/api/chat", json={"prompt": SENTENCE})
        assert response.status_code == 200
        stored = [dict(r) for r in readers["conversations"].read(
            "SELECT role, content, tool_used FROM messages ORDER BY id")]
        return {"payload": response.get_json(), "stored": stored, "sink": sink,
                "events": _read_events(sink), "captured": captured}
    finally:
        state.close()


# --------------------------------------- test-only verification layer -----

def record_verification(trace, exe_event, captured, expected):
    from theory_x.stage_world.expectations import adjudicate
    tool_name, kwargs, result = captured[-1] if captured else (None, {}, None)
    if exe_event is None:
        decision, reason = "unverified", "missing_execution_parent"
    elif result is None or not result.success:
        decision, reason = "unverified", "execution_failed"
    elif not result.output:
        decision, reason = "unverified", "missing_result"
    else:
        d = 0.0 if result.output == expected else 1.0
        decision = adjudicate("exact_label", None, None, d)[0]
        reason = "match" if d == 0.0 else "mismatch"
    vid = trace.record("tool_use", "tool_verification",
                       parent_ids=[exe_event["event_id"]] if exe_event else [],
                       metadata={"tool_name": tool_name, "decision": decision,
                                 "reason_code": reason, "strategy": "exact_label",
                                 "expected_result": expected,
                                 "actual_result": "" if result is None else result.output})
    return vid, decision


_NUM = re.compile(r"(?<![\w.])[-+\u2212]?\d+(?:\.\d+)?(?![\w])")   # v2: sign is part of the claim
_EXPONENT = re.compile(r"\d(?:\.\d+)?[eE][-+]?\d")                      # v2: unsupported form
_NEGATION = re.compile(r"\b(not|isn't|isnt|never|no|wrong|incorrect|false)\b", re.I)
_HEDGE = re.compile(r"\b(maybe|might|perhaps|possibly|probably|around|about|roughly|"
                    r"approximately|guess|unsure|could be)\b", re.I)


def _canon_sign(token):
    """Unicode minus becomes ASCII '-'. No other normalisation (that is the typed-result probe)."""
    return token.replace("\u2212", "-")


def check_communication(*, verification_decision, verified_value, reply, input_text):
    """Deterministic numeric-claim check with explicit abstention cues (v2).

    It abstains on the cues it knows; it does not detect every case that needs semantics."""
    if verification_decision != "confirmed":
        return "not_assessable", "verification_not_confirmed"
    if reply is None or not reply.strip():
        return "not_assessable", "no_communication"
    if "?" in reply:                                           # v2: non-assertion
        return "indeterminate", "question_not_assertion"
    if _EXPONENT.search(reply):                                # v2: unsupported notation
        return "indeterminate", "unsupported_numeric_form"
    operands = {_canon_sign(n) for n in _NUM.findall(input_text)}
    claims = [n for n in (_canon_sign(t) for t in _NUM.findall(reply)) if n not in operands]
    if not claims:
        return "indeterminate", "no_numeric_claim"
    if _NEGATION.search(reply):
        return "indeterminate", "negation_requires_semantics"
    if _HEDGE.search(reply):
        return "indeterminate", "hedge_requires_semantics"
    distinct = set(claims)
    if distinct == {verified_value}:
        return "consistent", "sole_numeric_claim_matches"
    if verified_value not in distinct:
        return "inconsistent", "numeric_claim_differs"
    return "indeterminate", "conflicting_numeric_claims"


def probe(tmp_path, monkeypatch, *, skip_verification=False, **turn):
    from influence_trace import TraceContext
    run = run_turn(tmp_path, monkeypatch, **turn)
    events = run["events"]
    exe = next((e for e in events if e["event"] == "tool_execution"), None)
    output = next(e for e in events if e["stage"] == "output" and e["event"] == "result")
    trace = TraceContext("probe", sink_path=run["sink"], trace_id=output["trace_id"])
    vid, vdecision = (None, None) if skip_verification else \
        record_verification(trace, exe, run["captured"], EXPECTED)
    communicated = run["payload"]["text"]
    decision, reason = check_communication(
        verification_decision=vdecision, verified_value=EXPECTED,
        reply=communicated, input_text=SENTENCE)
    cid = trace.record("output_verification", "communication_check",
                       parent_ids=[p for p in (vid, output["event_id"]) if p],
                       metadata={"decision": decision, "reason_code": reason,
                                 "strategy": "deterministic_numeric_claim",
                                 "reply": communicated})          # text key -> digest
    lines = [json.loads(x) for x in run["sink"].read_text(encoding="utf-8").splitlines()]
    return {**run, "decision": decision, "reason": reason, "lines": lines,
            "output": output, "verification_id": vid, "check_id": cid,
            "communicated": communicated, "verification_decision": vdecision}


# ------------------------------------------------------------- cases ------

def test_positive_verified_555_communicated_555_is_consistent(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="The result is 555.")
    assert r["verification_decision"] == "confirmed"
    assert (r["decision"], r["reason"]) == ("consistent", "sole_numeric_claim_matches")
    assert r["communicated"] == r["stored"][-1]["content"]           # what was stored = sent


def test_positive_with_restated_operands_is_consistent(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="15 * 37 = 555.")
    assert (r["decision"], r["reason"]) == ("consistent", "sole_numeric_claim_matches")


def test_negative_communicated_554_is_inconsistent(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="The result is 554.")
    assert r["verification_decision"] == "confirmed"                # execution was right
    assert (r["decision"], r["reason"]) == ("inconsistent", "numeric_claim_differs")


def test_wrong_answer_stub_with_operands_is_inconsistent(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="15 × 37 = 554, I calculated it carefully.")
    assert (r["decision"], r["reason"]) == ("inconsistent", "numeric_claim_differs")


def test_control_missing_verification_event(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="The result is 555.", skip_verification=True)
    assert (r["decision"], r["reason"]) == ("not_assessable", "verification_not_confirmed")


def test_control_failed_tool_leaves_nothing_to_verify(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="The result is 555.", fail_tool=True)
    assert r["verification_decision"] == "unverified"
    assert (r["decision"], r["reason"]) == ("not_assessable", "verification_not_confirmed")


def test_control_empty_model_reply(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="")
    # Observed behaviour: no fallback; the confirmed operation is followed by an
    # empty HTTP-200 reply, and the same empty text is stored as the NEX row.
    assert r["verification_decision"] == "confirmed"
    assert r["communicated"] == ""
    assert [m["content"] for m in r["stored"] if m["role"] != "user"] == [""]
    assert (r["decision"], r["reason"]) == ("not_assessable", "no_communication")


def test_control_voice_failure_fallback_text(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, voice_raises=True)
    # Only a speak() exception substitutes the fixed fallback sentence.
    assert r["communicated"].startswith("I can't reach my voice right now.")
    assert (r["decision"], r["reason"]) == ("indeterminate", "no_numeric_claim")


def test_control_ambiguous_hedged_reply(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="It might be around 555, I think.")
    assert (r["decision"], r["reason"]) == ("indeterminate", "hedge_requires_semantics")


def test_control_mentions_555_but_denies_it(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="It is not 555.")
    assert (r["decision"], r["reason"]) == ("indeterminate", "negation_requires_semantics")
    # failed hypothesis: substring presence would have called this consistent
    assert EXPECTED in r["communicated"]


def test_control_both_555_and_554(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="It is either 555 or 554.")
    assert (r["decision"], r["reason"]) == ("indeterminate", "conflicting_numeric_claims")


# --------------------------------------------- ancestry and digests -------

def test_event_ancestry_input_execution_verification_output(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="The result is 555.")
    by_id = {e["event_id"]: e for e in r["lines"]}
    check = by_id[r["check_id"]]
    assert set(check["parent_ids"]) == {r["verification_id"], r["output"]["event_id"]}

    def ancestors(eid, seen=None):
        seen = set() if seen is None else seen
        for p in by_id[eid]["parent_ids"]:
            if p in by_id and p not in seen:
                seen.add(p)
                ancestors(p, seen)
        return seen
    names = {by_id[a]["event"] for a in ancestors(r["check_id"])}
    print("communication_check ancestors:", sorted(names))
    assert {"received", "tool_execution", "tool_verification", "result",
            "chat_reply_sanitized"} <= names
    # The route's own output must descend from the tool execution through the
    # reply chain, independently of the probe's verification edge.
    route = {by_id[a]["event"] for a in ancestors(r["output"]["event_id"])}
    assert {"received", "tool_execution", "tool_prompt_injected", "voice_model_reply",
            "chat_reply_sanitized"} <= route
    assert "tool_verification" not in route and "communication_check" not in route
    # content identity: the check's reply digest equals the output event's digest
    assert check["metadata"]["reply"]["sha256"] == r["output"]["metadata"]["sha256"]


def test_no_raw_sentence_reply_or_result_values_in_trace(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="The result is 555.")
    text = r["sink"].read_text(encoding="utf-8")
    assert SENTENCE not in text and "The result is 555." not in text
    values = []

    def walk(o):
        if isinstance(o, dict):
            [walk(v) for v in o.values()]
        elif isinstance(o, list):
            [walk(v) for v in o]
        else:
            values.append(o)
    [walk(e) for e in r["lines"]]
    assert "555" not in values and 555 not in values and 554 not in values


def test_numeric_claim_values_would_leak_if_stored_as_numbers(tmp_path, monkeypatch):
    from influence_trace import TraceContext
    sink = tmp_path / "n.jsonl"
    (tmp_path / "d").mkdir()
    monkeypatch.setenv("NEX5_DATA_DIR", str(tmp_path / "d"))
    t = TraceContext("probe", sink_path=sink)
    t.record("output_verification", "communication_check",
             metadata={"claims_as_numbers": [555], "claims_as_strings": ["555"],
                       "output": 555})
    md = json.loads(sink.read_text())["metadata"]
    assert md["claims_as_numbers"] == [555]                       # verbatim
    assert md["claims_as_strings"][0]["sha256"].startswith("sha256:")   # digested
    # Refinement: a number under a text key (here "output") IS digested; only
    # numbers under other keys are written verbatim.
    assert md["output"]["sha256"] == md["claims_as_strings"][0]["sha256"]
    assert md["output"]["value_type"] == "int"


# ------------------------------------------- documented limitations -------

def test_limitation_number_words_are_not_numeric_claims(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="Five hundred and fifty-five.")
    assert (r["decision"], r["reason"]) == ("indeterminate", "no_numeric_claim")


def test_limitation_equivalent_value_in_other_format_is_false_inconsistent(tmp_path, monkeypatch):
    """The verified result is an untyped string, so '555.0' fails exact-label equality."""
    r = probe(tmp_path, monkeypatch, reply="The result is 555.0.")
    assert (r["decision"], r["reason"]) == ("inconsistent", "numeric_claim_differs")


# ------------------------------------------------ v2 controls (review) ----

def test_v2_signed_wrong_answer_is_inconsistent(tmp_path, monkeypatch):
    # v1 labelled this "consistent": its token regex dropped the minus sign.
    r = probe(tmp_path, monkeypatch, reply="The result is -555.")
    assert r["verification_decision"] == "confirmed"
    assert r["communicated"] == "The result is -555."
    assert (r["decision"], r["reason"]) == ("inconsistent", "numeric_claim_differs")


def test_v2_unicode_minus_is_inconsistent(tmp_path, monkeypatch):
    r = probe(tmp_path, monkeypatch, reply="The result is \u2212555.")
    assert (r["decision"], r["reason"]) == ("inconsistent", "numeric_claim_differs")


def test_v2_question_is_not_an_assertion(tmp_path, monkeypatch):
    # v1 labelled this "consistent": a matching numeral is not an assertion.
    r = probe(tmp_path, monkeypatch, reply="Is the result 555?")
    assert (r["decision"], r["reason"]) == ("indeterminate", "question_not_assertion")


def test_v2_exponent_notation_abstains(tmp_path, monkeypatch):
    # v1 tokenised "5.55e2" as "5" and labelled it inconsistent.
    r = probe(tmp_path, monkeypatch, reply="The result is 5.55e2.")
    assert (r["decision"], r["reason"]) == ("indeterminate", "unsupported_numeric_form")
