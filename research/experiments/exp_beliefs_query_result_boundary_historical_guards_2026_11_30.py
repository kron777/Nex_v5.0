#!/usr/bin/env python3
"""Independent, bounded preflight checks for the frozen beliefs fixture."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

BASE = Path('/workspace/scratch/2c1bbb32384d/beliefs-query-independent')
RUNTIME = Path('/workspace/scratch/2c1bbb32384d/nex-beliefs-query-review505')
PYTHON = '/workspace/scratch/1b942bb52323/nex-test-venv/bin/python'
SCRIPT = Path('/workspace/scratch/2c1bbb32384d/beliefs-query-evidence/exp_beliefs_query_result_boundary_2026_11_30.py')
HELPER = Path('/workspace/scratch/2c1bbb32384d/nex-limit50-docs/research/experiments/exp_chat_recent_query_failure_2026_11_30.py')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def snapshot(root):
    out = {}
    for p in sorted(root.rglob('*')):
        k = p.relative_to(root).as_posix()
        if p.is_symlink():
            out[k] = {'kind': 'symlink', 'target': os.readlink(p)}
        elif p.is_file():
            out[k] = {'kind': 'file', 'sha256': sha(p.read_bytes())}
        elif p.is_dir():
            out[k] = {'kind': 'directory'}
        else:
            raise AssertionError(str(p))
    return out

def outside(paths):
    return {s: {'exists': Path(s).exists(),
                'symlink_target': os.readlink(s) if Path(s).is_symlink() else None,
                'sha256': sha(Path(s).read_bytes()) if Path(s).is_file() else None}
            for s in paths}

initial = json.loads((BASE / 'runtime-before.json').read_text())['entries']
external = json.loads((BASE / 'outside-log-before.json').read_text())
assert snapshot(RUNTIME) == initial
assert outside(external) == external
pins = {str(p): sha(p.read_bytes()) for p in (SCRIPT, HELPER)}
assert pins[str(SCRIPT)] == 'f93891ff39d23e0e9160346237b7172dd915021cb0dcd46ff3824a65aaecccd2'
assert pins[str(HELPER)] == '1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7'
guarddir = BASE / 'output-guards'
guarddir.mkdir(exist_ok=False)
sentinel = guarddir / 'existing.json'
sentinel.write_bytes(b'preserve existing output\n')
sentinel_sha = sha(sentinel.read_bytes())
target = guarddir / 'must-remain-absent.json'
link = guarddir / 'dangling.json'
link.symlink_to(target)
missing_helper = guarddir / 'missing-helper.py'
assert not missing_helper.exists()
observations = []
cases = [
    ('inside_runtime', RUNTIME / 'must-not-create-review-output.json', 'output_inside_runtime'),
    ('existing_output', sentinel, 'output_already_exists_or_symlink'),
    ('dangling_symlink', link, 'output_already_exists_or_symlink'),
]
for label, output, detail in cases:
    workdir = guarddir / ('workdir-' + label)
    assert not workdir.exists()
    command = [PYTHON, str(SCRIPT), '--code', str(RUNTIME), '--workdir', str(workdir),
               '--output', str(output), '--containment-helper', str(missing_helper)]
    proc = subprocess.run(command, text=True, capture_output=True, timeout=30)
    expected = {'exitcode': 3, 'abort_reason': 'unsafe_output_or_workdir', 'detail': detail}
    assert proc.returncode == 3, (label, proc.stdout, proc.stderr)
    assert json.loads(proc.stdout) == expected and proc.stderr == ''
    assert not workdir.exists()
    assert sentinel.read_bytes() == b'preserve existing output\n'
    assert link.is_symlink() and os.readlink(link) == str(target) and not target.exists()
    assert not cases[0][1].exists() and not missing_helper.exists()
    assert snapshot(RUNTIME) == initial
    assert outside(external) == external
    assert {str(p): sha(p.read_bytes()) for p in (SCRIPT, HELPER)} == pins
    observations.append({'case': label, 'command': command, 'returncode': proc.returncode,
                         'stdout': proc.stdout, 'stderr': proc.stderr,
                         'no_workdir_created': True, 'missing_helper_not_accessed': True,
                         'runtime_and_known_external_paths_unchanged': True,
                         'sentinel_and_dangling_symlink_preserved': True})
report = {'instrument_hashes': pins, 'cases': observations,
          'runtime_entry_count': len(initial), 'external_paths_count': len(external),
          'sentinel_sha256': sentinel_sha,
          'all_controls_passed': len(observations) == len(cases)}
path = BASE / 'output-refusals.results.json'
with path.open('x', encoding='utf-8') as handle:
    json.dump(report, handle, indent=2)
    handle.write('\n')
print(json.dumps({'output': str(path), 'sha256': sha(path.read_bytes()), 'controls': len(observations)}))
