"""Enumerate complete JSON differences; no runtime execution or normalization.

This is a private review helper. Root remapping is explicit and limited to the
two runtime-directory literals supplied on the command line. All remaining
differences are retained for case-specific independent review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def remap(value, runtime):
    if isinstance(value, str):
        return value.replace(runtime, "<RUNTIME>")
    if isinstance(value, list):
        return [remap(item, runtime) for item in value]
    if isinstance(value, dict):
        return {key.replace(runtime, "<RUNTIME>"): remap(item, runtime)
                for key, item in value.items()}
    return value


def differences(left, right, path="$", output=None):
    if output is None:
        output = []
    if type(left) is not type(right):
        output.append({"path": path, "left": left, "right": right,
                       "left_type": type(left).__name__,
                       "right_type": type(right).__name__})
    elif isinstance(left, dict):
        for key in sorted(set(left) | set(right)):
            child = path + "[" + json.dumps(key, ensure_ascii=False) + "]"
            if key not in left or key not in right:
                entry = {"path": child, "left_present": key in left,
                         "right_present": key in right}
                if key in left:
                    entry["left"] = left[key]
                if key in right:
                    entry["right"] = right[key]
                output.append(entry)
            else:
                differences(left[key], right[key], child, output)
    elif isinstance(left, list):
        for index in range(max(len(left), len(right))):
            child = path + "[" + str(index) + "]"
            if index >= len(left) or index >= len(right):
                entry = {"path": child, "left_present": index < len(left),
                         "right_present": index < len(right)}
                if index < len(left):
                    entry["left"] = left[index]
                if index < len(right):
                    entry["right"] = right[index]
                output.append(entry)
            else:
                differences(left[index], right[index], child, output)
    elif left != right:
        output.append({"path": path, "left": left, "right": right})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("--left-runtime", required=True)
    parser.add_argument("--right-runtime", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("review output must be a new file")
    left_raw, right_raw = args.left.read_bytes(), args.right.read_bytes()
    left, right = json.loads(left_raw), json.loads(right_raw)
    raw = differences(left, right)
    mapped = differences(remap(left, args.left_runtime),
                         remap(right, args.right_runtime))
    result = {
        "scope": "Complete recursive JSON comparison, before and after only literal runtime-root remapping. No volatility justification or semantic/full equality conclusion is made by this helper.",
        "left": {"path": str(args.left), "sha256": sha(left_raw)},
        "right": {"path": str(args.right), "sha256": sha(right_raw)},
        "runtime_literals": {"left": args.left_runtime,
                             "right": args.right_runtime},
        "raw_difference_count": len(raw),
        "runtime_remapped_difference_count": len(mapped),
        "raw_differences": raw,
        "runtime_remapped_differences": mapped,
    }
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps({"raw": len(raw), "runtime_remapped": len(mapped),
                      "output": str(args.output),
                      "sha256": sha(args.output.read_bytes())}))


if __name__ == "__main__":
    main()
