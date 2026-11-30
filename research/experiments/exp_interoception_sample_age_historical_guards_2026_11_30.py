#!/usr/bin/env python3
"""Three real output-refusal checks against the frozen Interoception fixture."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess

BASE = Path('/workspace/scratch/2c1bbb32384d')
OUT = BASE / 'interoception-age-independent'
RUNTIME = BASE / 'nex-interoception-age-review505'
SCRIPT = BASE / 'interoception-age-evidence/exp_interoception_sample_age_2026_11_30.py'
HELPER = BASE / 'nex-limit50-docs/research/experiments/exp_chat_recent_query_failure_2026_11_30.py'
PYTHON = '/workspace/scratch/1b942bb52323/nex-test-venv/bin/python'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def snapshot(root):
    entries = {}
    for p in sorted(root.rglob('*')):
        s = p.lstat()
        v = {'mode': stat.S_IMODE(s.st_mode)}
        if stat.S_ISREG(s.st_mode):
            v.update(type='file', size=s.st_size, sha256=sha(p.read_bytes()))
        elif stat.S_ISDIR(s.st_mode):
            v['type'] = 'directory'
        elif stat.S_ISLNK(s.st_mode):
            v.update(type='symlink', target=os.readlink(p))
        else:
            raise AssertionError(str(p))
        entries[p.relative_to(root).as_posix()] = v
    return entries

def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())

assert sha(SCRIPT.read_bytes()) == '96598e79f64572aec382dda66642e8a907730faed4476b9ea47a3be0977772a5'
assert sha(HELPER.read_bytes()) == '1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7'
before = snapshot(RUNTIME)
assert before == json.loads((OUT / 'runtime-before.json').read_text())['entries']
source_before = {str(p): sha(p.read_bytes()) for p in (SCRIPT, HELPER)}
guard_dir = OUT / 'refusal-controls'
guard_dir.mkdir(exist_ok=False)
inside = RUNTIME / 'research/interoception-output-refusal-must-not-exist.json'
assert not inside.exists() and not inside.is_symlink()
sentinel = guard_dir / 'existing-output.json'
sentinel.write_bytes(b'Independent Interoception refusal sentinel.\n')
sentinel_before = sentinel.read_bytes()
missing = guard_dir / 'absent-symlink-target.json'
dangling = guard_dir / 'dangling-output.json'
dangling.symlink_to(missing)
link_before = os.readlink(dangling)
cases = []
for label, output, reason in (
    ('runtime_contained_new_output', inside, 'output_inside_runtime'),
    ('existing_sentinel_output', sentinel, 'output_already_exists_or_symlink'),
    ('dangling_symlink_output', dangling, 'output_already_exists_or_symlink'),
):
    workdir = guard_dir / (label + '-workdir')
    assert not workdir.exists() and not workdir.is_symlink()
    command = [PYTHON, str(SCRIPT), '--code', str(RUNTIME), '--workdir', str(workdir),
               '--output', str(output), '--containment-helper', str(HELPER)]
    run = subprocess.run(command, text=True, capture_output=True, timeout=15,
                         env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
    parsed = json.loads(run.stdout)
    assert run.returncode == 3 and run.stderr == ''
    assert parsed == {'exitcode': 3, 'abort_reason': 'unsafe_output_or_workdir', 'detail': reason}
    assert not workdir.exists() and not workdir.is_symlink()
    assert not inside.exists() and not inside.is_symlink()
    assert sentinel.read_bytes() == sentinel_before
    assert dangling.is_symlink() and os.readlink(dangling) == link_before
    assert not missing.exists() and not missing.is_symlink()
    after = snapshot(RUNTIME)
    source_after = {str(p): sha(p.read_bytes()) for p in (SCRIPT, HELPER)}
    assert after == before and source_after == source_before
    clean = subprocess.check_output(['git', '-C', str(RUNTIME), 'status', '--porcelain=v1', '--untracked-files=all'], text=True)
    assert clean == ''
    cases.append({'case': label, 'command': command, 'exitcode': run.returncode,
                  'stdout': run.stdout, 'stderr': run.stderr, 'parsed_refusal': parsed,
                  'workdir_not_created': True, 'runtime_target_absent': True,
                  'sentinel_bytes_unchanged': True, 'dangling_symlink_unchanged': True,
                  'symlink_target_absent': True, 'runtime_snapshot_unchanged': True,
                  'instrument_files_unchanged': True, 'git_status': clean})
receipt = {'scope': 'Three actual CLI refusals only. No behavioral fixture was rerun.',
           'cases': cases, 'runtime_entry_count': len(before),
           'runtime_regular_file_count': sum(x['type'] == 'file' for x in before.values()),
           'runtime_snapshot_sha256': digest(before), 'source_sha256': source_before,
           'sentinel_sha256': sha(sentinel_before), 'dangling_symlink_target': link_before,
           'driver_sha256': sha(Path(__file__).read_bytes())}
target = OUT / 'output-refusals-final.json'
with target.open('x') as stream:
    json.dump(receipt, stream, indent=2)
    stream.write('\n')
print(json.dumps({'receipt': str(target), 'sha256': sha(target.read_bytes()),
                  'cases': len(cases), 'exitcodes': [x['exitcode'] for x in cases]}))
