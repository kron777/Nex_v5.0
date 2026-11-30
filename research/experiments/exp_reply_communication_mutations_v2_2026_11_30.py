"""Hardened mutation matrix for exp_reply_communication_probe_v2_2026_11_30.py.

Research artifact, not a CI test (file name is not test_*.py). Successor to
exp_reply_communication_mutations_2026_11_30.py (v1, kept byte-identical; it defines 12
mutations, not the 13 that v1's documentation claimed). Hardening, from the independent
review (research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md):

  * the --code checkout must be clean (git status --porcelain) before and after;
  * the baseline must pass completely (return code 0, no failure, no error) or the run
    aborts before any mutation is applied;
  * results are read from JUnit XML, not scraped from stdout; an assertion failure
    (<failure>) is distinguished from a collection/setup error (<error>);
  * a mutation counts as KILLED only with return code 1, >= 1 failure and 0 errors;
  * every mutated file is restored and its SHA-256 is checked against the original;
  * the reported mutation count is len(MUTATIONS), never a hand-typed number.

Each mutation is applied singly to the probe text (target "probe") or to one runtime file
in a DISPOSABLE checkout. Never point --code at a checkout another process is using.

    python exp_reply_communication_mutations_v2_2026_11_30.py \\
        --code <#491-stack checkout, e.g. #505 head 997d8dac> \\
        --probe research/experiments/exp_reply_communication_probe_v2_2026_11_30.py \\
        --workdir <empty scratch directory>

Exit status: 0 only if the baseline is clean and every mutation is KILLED; 1 if any
mutation SURVIVED or ERRORED; 2 if the baseline is not clean; 3 if the checkout is dirty.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

MUTATIONS = {
    # --- checker (probe text) ---
    "MK1 naive substring check": ("probe",
        '''    if "?" in reply:                                           # v2: non-assertion''',
        '''    return (("consistent", "sole_numeric_claim_matches") if verified_value in reply
            else ("inconsistent", "numeric_claim_differs"))
    if "?" in reply:                                           # v2: non-assertion'''),
    "MK2 no negation check": ("probe",
        '''    if _NEGATION.search(reply):''', '''    if False:'''),
    "MK3 no operand exclusion": ("probe",
        '''    operands = {_canon_sign(n) for n in _NUM.findall(input_text)}''',
        '''    operands = set()'''),
    "MK4 skip verification guard": ("probe",
        '''    if verification_decision != "confirmed":
        return "not_assessable", "verification_not_confirmed"''', ''),
    "MK5 no hedge check": ("probe",
        '''    if _HEDGE.search(reply):''', '''    if False:'''),
    "MK6 sign dropped from numeric claims (v1 tokenizer)": ("probe",
        '''_NUM = re.compile(r"(?<![\\w.])[-+\\u2212]?\\d+(?:\\.\\d+)?(?![\\w])")''',
        '''_NUM = re.compile(r"(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w])")'''),
    "MK7 no question check": ("probe",
        '''    if "?" in reply:                                           # v2: non-assertion''',
        '''    if False:'''),
    "MK8 no exponent-notation check": ("probe",
        '''    if _EXPONENT.search(reply):                                # v2: unsupported notation''',
        '''    if False:'''),
    # --- runtime (disposable checkout) ---
    "MP1 tool returns wrong result": ("theory_x/stage_capability/tools.py",
        '''            return ToolResult("python_exec", code, output, True)''',
        '''            return ToolResult("python_exec", code, "554", True)'''),
    "MP2 route alters communicated text": ("gui/server.py",
        '''text = _sanitize_reply(_strip_question_parrot(text, prompt))''',
        '''text = _sanitize_reply(_strip_question_parrot(text, prompt)).replace("555", "554")'''),
    "MP3a text-key branch disabled": ("influence_trace.py",
        '''    if key.lower() in _TEXT_KEYS and value is not None:''',
        '''    if False and key.lower() in _TEXT_KEYS and value is not None:'''),
    "MP3b plain strings written verbatim": ("influence_trace.py",
        '''        if key.lower() in _SAFE_LABEL_KEYS:
            return value[:160]''',
        '''        if True:
            return value[:160]'''),
    "MP4 empty reply replaced by fallback": ("gui/server.py",
        '''text = _sanitize_reply(_strip_question_parrot(text, prompt))''',
        '''text = _sanitize_reply(_strip_question_parrot(text, prompt)) or "I can't reach my voice right now."'''),
    # --- wiring ---
    "MW1 check loses its output parent": ("probe",
        'parent_ids=[p for p in (vid, output["event_id"]) if p]',
        'parent_ids=[p for p in (vid,) if p]'),
    "MW2 route detaches sanitized reply from candidate chain": ("gui/server.py",
        'if trace.reference("chat_reply_candidate") else\n                [trace.reference("input_arrival")],',
        'if False else\n                [trace.reference("input_arrival")],'),
}


def _sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _clean(code: pathlib.Path) -> bool:
    out = subprocess.run(["git", "-C", str(code), "status", "--porcelain"],
                         capture_output=True, text=True, check=True).stdout
    return out.strip() == ""


def _run(code: pathlib.Path, workdir: pathlib.Path, probe_src: str):
    case = workdir / "case"
    if case.exists():
        shutil.rmtree(case)
    case.mkdir(parents=True)
    (case / "test_probe.py").write_text(probe_src, encoding="utf-8")
    junit = case / "junit.xml"
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         f"--rootdir={case}", f"--junitxml={junit}", str(case / "test_probe.py")],
        cwd=code, capture_output=True, text=True, timeout=900)
    tests, failed, errored = 0, [], []
    if junit.exists():
        for tc in ET.parse(junit).getroot().iter("testcase"):
            tests += 1
            name = tc.get("name", "?")
            if tc.find("failure") is not None:
                failed.append(name)
            if tc.find("error") is not None:
                errored.append(name)
    return proc.returncode, tests, sorted(failed), sorted(errored)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True, type=pathlib.Path)
    ap.add_argument("--probe", required=True, type=pathlib.Path)
    ap.add_argument("--workdir", required=True, type=pathlib.Path)
    args = ap.parse_args()
    if not _clean(args.code):
        print("ABORT: --code checkout is not clean")
        return 3
    base = args.probe.read_text(encoding="utf-8")
    rc, tests, failed, errored = _run(args.code, args.workdir, base)
    print(f"BASELINE rc={rc} tests={tests} failed={len(failed)} errors={len(errored)}")
    if rc != 0 or tests == 0 or failed or errored:
        print("ABORT: baseline is not a clean full pass", failed, errored)
        return 2
    print(f"MUTATIONS: {len(MUTATIONS)}")
    bad, hit = [], set()
    for name, (target, old, new) in MUTATIONS.items():
        if target == "probe":
            assert base.count(old) == 1, f"{name}: anchor not unique in probe"
            rc, n, failed, errored = _run(args.code, args.workdir, base.replace(old, new, 1))
        else:
            path = args.code / target
            original = path.read_text(encoding="utf-8")
            before = _sha(path)
            assert original.count(old) == 1, f"{name}: anchor not unique in {target}"
            path.write_text(original.replace(old, new, 1), encoding="utf-8")
            try:
                rc, n, failed, errored = _run(args.code, args.workdir, base)
            finally:
                path.write_text(original, encoding="utf-8")
            assert _sha(path) == before, f"{name}: {target} not restored"
        if rc == 1 and failed and not errored:
            verdict = "KILLED"
            hit.update(failed)
        elif rc == 0 and not failed and not errored:
            verdict = "SURVIVED"
        else:
            verdict = "ERROR"
        if verdict != "KILLED":
            bad.append((name, verdict))
        print(f"{verdict:8} {name}: rc={rc} failed={len(failed)} errors={len(errored)} -> "
              + ", ".join(f.replace("test_", "") for f in failed))
    if not _clean(args.code):
        print("ABORT: --code checkout not clean after restoration")
        return 3
    print(f"TESTS KILLED BY >=1 MUTATION: {len(hit)}/{tests}")
    print("NOT KILLED:", bad or "none")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
