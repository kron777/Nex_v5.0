"""Mutation matrix for exp_reply_communication_probe_2026_11_29.py.

Research artifact, not a CI test (file name is not test_*.py). Each mutation is
applied singly to either the probe text (target "probe") or one runtime file in a
DISPOSABLE checkout, the probe is run, the failing tests are listed, and the file
is restored. Never point --code at a checkout another process is using.

    python exp_reply_communication_mutations_2026_11_30.py \
        --code <#491-stack checkout, e.g. #505 head 997d8dac> \
        --probe research/experiments/exp_reply_communication_probe_2026_11_29.py \
        --workdir <empty scratch directory>

Expected on 997d8dac: baseline 16 passed; all 13 mutations killed.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import shutil
import subprocess
import sys

MUTATIONS = {
 "MK1 naive substring check": ("probe", '''    operands = set(_NUM.findall(input_text))''',
     '''    return (("consistent", "sole_numeric_claim_matches") if verified_value in reply
            else ("inconsistent", "numeric_claim_differs"))
    operands = set(_NUM.findall(input_text))'''),
 "MK2 no negation check": ("probe", '''    if _NEGATION.search(reply):''', '''    if False:'''),
 "MK3 no operand exclusion": ("probe", '''    operands = set(_NUM.findall(input_text))''', '''    operands = set()'''),
 "MK4 skip verification guard": ("probe", '''    if verification_decision != "confirmed":
        return "not_assessable", "verification_not_confirmed"''', ''),
 "MK5 no hedge check": ("probe", '''    if _HEDGE.search(reply):''', '''    if False:'''),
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
 "MW1 check loses its output parent": ("probe",
     'parent_ids=[p for p in (vid, output["event_id"]) if p]',
     'parent_ids=[p for p in (vid,) if p]'),
 "MW2 route detaches sanitized reply from candidate chain": ("gui/server.py",
     'if trace.reference("chat_reply_candidate") else\n                [trace.reference("input_arrival")],',
     'if False else\n                [trace.reference("input_arrival")],'),
 "MP4 empty reply replaced by fallback": ("gui/server.py",
     '''text = _sanitize_reply(_strip_question_parrot(text, prompt))''',
     '''text = _sanitize_reply(_strip_question_parrot(text, prompt)) or "I can't reach my voice right now."'''),
}


def _run(code: pathlib.Path, workdir: pathlib.Path, probe_src: str):
    case = workdir / "case"
    if case.exists():
        shutil.rmtree(case)
    case.mkdir(parents=True)
    (case / "test_probe.py").write_text(probe_src, encoding="utf-8")
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         f"--rootdir={case}", str(case / "test_probe.py")],
        cwd=code, capture_output=True, text=True, timeout=900).stdout
    failed = sorted(set(re.findall(r"FAILED \S+::(\w+)", out)))
    summary = [line for line in out.splitlines() if " passed" in line or " failed" in line][-1:]
    return failed, summary


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True, type=pathlib.Path)
    ap.add_argument("--probe", required=True, type=pathlib.Path)
    ap.add_argument("--workdir", required=True, type=pathlib.Path)
    args = ap.parse_args()
    base = args.probe.read_text(encoding="utf-8")
    failed, summary = _run(args.code, args.workdir, base)
    print("BASELINE", summary, failed)
    survivors = []
    for name, (target, old, new) in MUTATIONS.items():
        if target == "probe":
            assert base.count(old) == 1, name
            failed, summary = _run(args.code, args.workdir, base.replace(old, new, 1))
        else:
            path = args.code / target
            original = path.read_text(encoding="utf-8")
            assert original.count(old) == 1, name
            path.write_text(original.replace(old, new, 1), encoding="utf-8")
            try:
                failed, summary = _run(args.code, args.workdir, base)
            finally:
                path.write_text(original, encoding="utf-8")
        if not failed:
            survivors.append(name)
        print(f"{name}: killed by {len(failed)} {summary} -> "
              + ", ".join(f.replace("test_", "") for f in failed))
    print("SURVIVORS:", survivors or "none")
    return 1 if survivors else 0


if __name__ == "__main__":
    raise SystemExit(main())
