"""Offline formatter projection replay; no NEX imports, DB, or host activity."""
import argparse
import copy
import hashlib
import json
import pathlib
import sys

PINS = {"formatter.source.txt": "2609faf26530adf010a81e5418335f29d6756129",
        "captured_snapshots.json": "d27dd2dd1ee0c4527e09dfd84ec5cb38177a5f87"}


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()
    root = pathlib.Path(__file__).resolve().parent
    target = args.output.absolute()
    if target.exists() or target.is_symlink() or not target.parent.is_dir() or target.parent.resolve().is_relative_to(root):
        parser.error("output must be new and outside the instrument directory")
    # Do not open the output until verification is complete. Exclusive creation below.
    raw = {k: (root / k).read_bytes() for k in PINS}
    if {k: blob(v) for k, v in raw.items()} != PINS:
        raise AssertionError("input source pin mismatch")
    fixture = json.loads(raw["captured_snapshots.json"])
    ns = {}
    exec(compile(raw["formatter.source.txt"], "<pinned formatter>", "exec"), ns)
    formatter = ns["format_self_state"]
    observations = []

    def observe(name, base, changes, expected, kind):
        snap = copy.deepcopy(base)
        for group, field, value in changes:
            snap[group][field] = value
        actual_changes = [[group, field, base[group][field], snap[group][field]]
                          for group in base if isinstance(base[group], dict)
                          for field in base[group] if base[group][field] != snap[group][field]]
        assert actual_changes == [[g, f, base[g][f], v] for g, f, v in changes if base[g][f] != v]
        before = copy.deepcopy(snap)
        text = formatter(snap)
        assert snap == before, name
        assert text == expected, (name, text, expected)
        observations.append({"name": name, "kind": kind, "changes": actual_changes,
                             "snapshot": snap, "formatted": text, "expected": expected})

    for c in fixture["cases"]:
        observe(c["case"], c["snapshot"], [], c["expected_text"], "historical captured snapshot")
    base = fixture["cases"][0]["snapshot"]
    original = fixture["cases"][0]["expected_text"]
    kind = "synthetic field perturbation of historical snapshot"
    m = "meta_awareness"
    a = "attention"
    hot = [(a, "hottest_branch", "ai_research"), (a, "hottest_focus", 0.1), (a, "active_branch_count", 1)]
    hot_text = original + "\n- Attention: hottest branch is ai_research (focus 0.10), 1 branches active"
    observe("meta_active_zero", base, [(m, "active_branches", 0)], original, kind)
    observe("meta_active_one", base, [(m, "active_branches", 1)], original, kind)
    observe("meta_pipeline", base, [(m, "pipeline_runs", 17)], original, kind)
    observe("meta_consolidation", base, [(m, "consolidation_active", True)], original, kind)
    observe("texture_only", base, [(a, "aggregate_texture", "e")], original, kind)
    observe("attention_count_only", base, [(a, "active_branch_count", 1)], original + "\n- Attention: 1 branches active", kind)
    observe("mixed_counts", base, [(m, "active_branches", 0)] + hot, hot_text, kind)
    observe("matched_counts", base, [(m, "active_branches", 1)] + hot, hot_text, kind)
    observe("hottest_focus_control", base, [(a, "hottest_branch", "ai_research"), (a, "hottest_focus", 0.2), (a, "active_branch_count", 1)], hot_text.replace("0.10", "0.20"), kind)
    assert observations[-3]["formatted"] == observations[-2]["formatted"]
    assert len(observations) == 12
    receipt = {"scope": "historical snapshot replay and synthetic formatter inputs only; no SelfModel.status, real Bonsai, canonical Reader, HTTP, model or native browser execution", "pins": PINS,
               "source_sha256": {k: hashlib.sha256(v).hexdigest() for k, v in raw.items()},
               "python": sys.version.split()[0], "instrument_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
               "observations": observations, "passed": len(observations)}
    with target.open("x", encoding="utf-8") as f:
        f.write(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(observations)} observations passed")


if __name__ == "__main__":
    main()
