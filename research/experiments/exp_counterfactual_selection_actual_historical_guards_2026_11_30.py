#!/usr/bin/env python3
"""Historical three-refusal audit; retains original local runtime/artifact paths."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

BASE = Path('/workspace/scratch/2c1bbb32384d')
ROOT = BASE / 'nex-counterfactual-selection-review505'
SCRIPT = BASE / 'counterfactual-selection-evidence/exp_counterfactual_selection_actual_2026_11_30.py'
PIN = 'eb31455e5a0f2af3a6807e521f1792f55fe930310a2a2371ece28a80e5cf3946'
OUT = BASE / 'counterfactual-selection-independent'
PYTHON = '/workspace/scratch/1b942bb52323/nex-test-venv/bin/python'

def sha(b): return hashlib.sha256(b).hexdigest()

def inventory(root):
    result = {}
    for p in sorted(root.rglob('*')):
        key = p.relative_to(root).as_posix()
        if p.is_symlink(): result[key] = {'kind': 'symlink', 'target': os.readlink(p)}
        elif p.is_file(): result[key] = {'kind': 'file', 'sha256': sha(p.read_bytes())}
        elif p.is_dir(): result[key] = {'kind': 'directory'}
        else: raise AssertionError(str(p))
    return result

assert sha(SCRIPT.read_bytes()) == PIN
before = inventory(ROOT)
folder = OUT / 'guards'
folder.mkdir(exist_ok=False)
sentinel = folder / 'existing.json'
sentinel.write_bytes(b'original guard sentinel\n')
missing = folder / 'missing-target.json'
symlink = folder / 'dangling.json'
symlink.symlink_to(missing)
targets = [('runtime_contained', ROOT / 'must-not-write.json', 'output_inside_runtime'),
           ('existing_sentinel', sentinel, 'output_already_exists_or_symlink'),
           ('dangling_symlink', symlink, 'output_already_exists_or_symlink')]
receipts = []
for label, output, detail in targets:
    work = folder / (label + '-must-not-create')
    helper = folder / 'missing-helper-must-not-be-read.py'
    command = [PYTHON, str(SCRIPT), '--code', str(ROOT), '--workdir', str(work),
               '--output', str(output), '--containment-helper', str(helper)]
    p = subprocess.run(command, capture_output=True, text=True)
    report = json.loads(p.stdout)
    assert p.returncode == 3 and report == {'exitcode': 3, 'abort_reason': 'unsafe_output_or_workdir', 'detail': detail}
    assert p.stderr == '' and not work.exists()
    assert not helper.exists() and not missing.exists()
    assert sentinel.read_bytes() == b'original guard sentinel\n'
    assert symlink.is_symlink() and os.readlink(symlink) == str(missing)
    assert inventory(ROOT) == before and sha(SCRIPT.read_bytes()) == PIN
    receipts.append({'case': label, 'command': command, 'exit_code': p.returncode,
                     'stdout': p.stdout, 'stderr': p.stderr, 'workdir_absent': True,
                     'missing_helper_not_accessed': True, 'sentinel_and_symlink_preserved': True,
                     'complete_runtime_inventory_unchanged': True})
assert not (ROOT / 'must-not-write.json').exists()
result = {'script_sha256': PIN, 'runtime_head': subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
          'runtime_entries': len(before), 'cases': receipts, 'all_passed': True,
          'scope': 'Actual process preflight controls; no new CounterfactualNode observation. Missing helper proves rejection precedes helper read/setup.'}
path = OUT / 'output-guards.results.json'
with path.open('x') as f: json.dump(result, f, indent=2); f.write('\n')
print(json.dumps({'output': str(path), 'cases': len(receipts), 'sha256': sha(path.read_bytes())}))
