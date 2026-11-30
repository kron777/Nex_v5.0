"""Read complete original receipts and compare original/revised trace selectors."""
import ast
import hashlib
import json
from pathlib import Path
import sys

old_source, new_source, runtime_source, *receipt_paths = map(Path, sys.argv[1:])


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def source_bytes(path):
    raw = path.read_bytes()
    if path.suffix == ".json":
        receipt = json.loads(raw)
        raw = receipt["content"].encode()
        assert len(raw) == receipt["bytes"] and digest(raw) == receipt["sha256"]
    return raw


def prefix(path):
    tree = ast.parse(source_bytes(path))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "startswith" and len(node.args) == 1:
                argument = node.args[0]
                if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
                    value = argument.value
                    if "corroboration_count" in value and "locked" in value:
                        found.append(value)
    assert len(found) == 1
    return found[0]


old, new = prefix(old_source), prefix(new_source)
old_raw, new_raw = source_bytes(old_source), source_bytes(new_source)
assert new == old + " FROM beliefs"
assert old_raw.count(old.encode()) == 1
assert new_raw == old_raw.replace(old.encode(), new.encode(), 1)
runtime_queries = [node.value for node in ast.walk(ast.parse(runtime_source.read_bytes()))
                   if isinstance(node, ast.Constant) and isinstance(node.value, str)
                   and node.value.startswith(new)]
assert len(runtime_queries) == 1


def matches(value, selected_prefix, location=()):
    found = []
    if isinstance(value, dict):
        for key, child in value.items():
            found.extend(matches(child, selected_prefix, location + (key,)))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(matches(child, selected_prefix, location + (index,)))
    elif isinstance(value, str) and value.startswith(selected_prefix):
        found.append({"path": list(location), "value": value})
    return found


receipts = []
assert len(receipt_paths) == 3
for path in receipt_paths:
    raw = path.read_bytes()
    data = json.loads(raw)
    assert data["script_sha256"] == digest(old_raw)
    original_matches, revised_matches = matches(data, old), matches(data, new)
    assert original_matches == revised_matches
    witnesses = []
    for witness in data["transaction_witnesses"]:
        trace = witness["complete_transaction_trace"]
        before = [row for row in trace if row["sql"].startswith(old)]
        after = [row for row in trace if row["sql"].startswith(new)]
        assert before == after and len(after) == 1
        assert trace[0]["sql"] == "BEGIN IMMEDIATE" and trace[-1]["sql"] == "COMMIT"
        witnesses.append({"belief_id": witness["belief_id"], "matching_count_before": len(before),
                          "matching_count_after": len(after), "matched_row": after[0]})
    assert len(witnesses) == 2
    receipts.append({"path": str(path), "bytes": len(raw), "sha256": digest(raw),
                     "complete_raw_matches_identical": True, "all_matches": revised_matches,
                     "transaction_witnesses": witnesses})

print(json.dumps({"scope": "Complete original raw receipts, trace-prefix selection only; no cross-run equality claim.",
                  "original_source_sha256": digest(old_raw), "revised_source_sha256": digest(new_raw),
                  "only_exact_constant_extension": True, "original_prefix": old, "revised_prefix": new,
                  "original_runtime_source_sha256": digest(runtime_source.read_bytes()),
                  "original_runtime_query": runtime_queries[0], "receipts": receipts}, indent=2))
