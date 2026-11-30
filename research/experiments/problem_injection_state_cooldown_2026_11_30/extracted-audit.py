"""Read-only audit of retained G-59 receipts; does not execute the probe or NEX."""
import ast
import copy
import hashlib
import json
import subprocess
import tarfile
from pathlib import Path

ROOT = Path('/workspace/scratch/2c1bbb32384d')
EVIDENCE = ROOT / 'g59-extracted-independent'
REPO = ROOT / 'nex-limit50-docs'
RUNTIME = ROOT / 'nex-counterfactual-selection-review505'
DOC_HEAD = 'f1352fafa2e020774cf1cf8943d7c71b7afd46ea'
RUNTIME_HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
ARCHIVE = REPO / 'research/experiments/problem_injection_state_cooldown_2026_11_30.tar.gz'
PINS = {
    'theory_x/stage7_sustained/problem_memory.py': '720ff939062ffbe52ff36da926f7aff71eb701ec',
    'theory_x/stage6_fountain/generator.py': '26061914b1dd80858c3568217cd1ef0c49ce2c51',
    'theory_x/sustained/focus_loop.py': '7096072a3d347cef5844ee4d7934b62ac86fbe85',
    'theory_x/stage_counterfactual/counterfactual_node.py': 'f833fcd9ecd914478bb7d0c156493ac238082aba',
    'theory_x/stage7_sustained/problem_classify.py': '0f0bd6c331539ce331d4404c4606ca53c5fa799c',
    'theory_x/stage6_fountain/crystallizer.py': 'c0a5cf1388825e7fc9438cf1188aedd8e2ed8959',
    'gui/server.py': 'ecaa6982544e883a50dbf85c5de1e10f74180c67',
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args])

def pin(path):
    b = path.read_bytes()
    return {'path': str(path), 'bytes': len(b), 'sha256': sha(b)}

archive = pin(ARCHIVE)
assert archive['sha256'] == 'a4c9ed629f0a92286a49ad28cea586efe9a2c940b207ae9ca8bf3d4d832c886d'
members = []
with tarfile.open(ARCHIVE, 'r:gz') as tf:
    entries = tf.getmembers()
    assert [e.name for e in entries] == ['probe.py', 'source_slices.json', 'first.json', 'second.json']
    for entry in entries:
        assert entry.isfile() and not entry.issym() and not entry.islnk()
        assert '/' not in entry.name and entry.name not in ('.', '..')
        content = tf.extractfile(entry).read()
        assert content == (EVIDENCE / entry.name).read_bytes()
        members.append({'name': entry.name, 'bytes': len(content), 'sha256': sha(content), 'regular_file': True, 'matches_private_extraction': True})

ast.parse((EVIDENCE / 'probe.py').read_text())
slices = json.loads((EVIDENCE / 'source_slices.json').read_text())
assert set(slices) == {'OBS', 'SELECT', 'WRITE', 'CHOOSE'}
sources = {}
source_bytes = {}
for path, blob in PINS.items():
    doc_blob = git('rev-parse', f'{DOC_HEAD}:{path}').decode().strip()
    runtime_blob = git('rev-parse', f'{RUNTIME_HEAD}:{path}').decode().strip()
    content = git('show', f'{DOC_HEAD}:{path}')
    assert doc_blob == runtime_blob == blob
    assert git('show', f'{RUNTIME_HEAD}:{path}') == content == (RUNTIME / path).read_bytes()
    sources[path] = {'git_blob': blob, 'sha256': sha(content), 'bytes': len(content), 'documentation_and_runtime_bytes_equal': True}
    source_bytes[path] = content

expected_fingerprints = {'OBS': 'ea354d64', 'SELECT': 'd164cd95', 'WRITE': 'f7892adb', 'CHOOSE': '6e064135'}
slice_review = {}
for key, value in slices.items():
    path = 'theory_x/stage7_sustained/problem_memory.py' if key in ('OBS', 'SELECT') else 'theory_x/stage6_fountain/generator.py'
    encoded = value.encode()
    source = source_bytes[path]
    assert source.count(encoded) == 1
    h = 2166136261
    for c in value:
        h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    assert f'{h:08x}' == expected_fingerprints[key]
    start = source[:source.index(encoded)].count(b'\n') + 1
    slice_review[key] = {'full_source': path, 'sha256': sha(encoded), 'fnv1a_codepoints': f'{h:08x}', 'exact_occurrences': 1, 'start_line': start, 'end_line': start + len(value.splitlines()) - 1}

raw = (EVIDENCE / 'first.json').read_bytes()
assert raw == (EVIDENCE / 'second.json').read_bytes() == (EVIDENCE / 'independent.stdout.json').read_bytes()
assert len(raw) == 34321 and sha(raw) == 'db9c6a4933bb9a604fad642c8343ad98b238e3a68ed1567f93b712dbbaeb96a8'
record = json.loads(raw)
execution = json.loads((EVIDENCE / 'independent.execution.json').read_text())
assert execution['exit_code'] == 0 and execution['stderr'] == ''
assert execution['stdout_sha256'] == sha(raw) and execution['stdout_bytes'] == len(raw)
assert execution['first_equal'] is True and execution['second_equal'] is True
assert set(record) == {'cases', 'scope', 'source_fingerprints'}
assert record['source_fingerprints'] == expected_fingerprints
assert record['scope'] == 'exact extracted Python blocks; synthetic row, clock, classifier, and generator object; no SQL execution or runtime'
assert len(record['cases']) == 6

# Independently validate every retained field against this explicit fixture's
# stated inputs and outcomes; no source method or extracted block is executed.
T = 2000000
READ = 'SELECT id, title, description, observations FROM open_problems WHERE created_at > ?'
READ_ONE = 'SELECT observations FROM open_problems WHERE id = ?'
WRITE = 'UPDATE open_problems SET observations = ?, last_touched_at = ? WHERE id = ?'

def choice(now, selected_id):
    if selected_id is None:
        return {'now': now, 'selected': None, 'parts': []}
    i = selected_id
    selected = {'id': i, 'title': f'Question {i}', 'description': f'Description {i}'}
    text = ('A question you posed yourself is still open — attend to this instead of drifting:\n'
            f'  Question {i}\n  Description {i}\nOne step forward. One observation, hypothesis, or question.')
    return {'now': now, 'selected': selected, 'parts': [text, '']}

case_reviews = []
for case, (state, thought) in zip(record['cases'], [(s, t) for s in ('open', 'stuck', 'closed') for t in (' prior text ', 'new text')]):
    rows = []
    for i in range(1, 5):
        observations = [{'text': 'prior text', 'ts': T - 36000, 'source': 'focus_loop'}] if i == 1 else [{'text': f'old {i}', 'ts': T - (12 - i) * 3600, 'source': 'problem_injection'}]
        rows.append({'id': i, 'title': f'Question {i}', 'description': f'Description {i}', 'state': state if i == 1 else 'open', 'created_at': T - 50000, 'last_touched_at': T - 36000, 'observations': json.dumps(observations)})
    after = copy.deepcopy(rows)
    duplicate = thought.strip() == 'prior text'
    calls = [['read', READ, [T - 14 * 86400]], ['read_one', READ_ONE, [1]]]
    if not duplicate:
        obs = json.loads(after[0]['observations']) + [{'text': thought, 'ts': T, 'source': 'problem_injection'}]
        after[0]['observations'] = json.dumps(obs)
        after[0]['last_touched_at'] = T
        calls.append(['write', WRITE, [json.dumps(obs), T, 1]])
    calls.append(['read', READ, [T + 2400 - 14 * 86400]])
    expected = {'state': state, 'thought': thought, 'initial': rows, 'first': choice(T, 1), 'after': after, 'global_stamp': T, 'early': choice(T + 2399, None), 'boundary': choice(T + 2400, 1 if duplicate else 2), 'calls': calls, 'final': after}
    assert case == expected, (state, thought)
    case_reviews.append({'state': state, 'thought': thought, 'all_raw_fields_match': True, 'first_selected_id': 1, 'write_count': 0 if duplicate else 1, 'boundary_selected_id': 1 if duplicate else 2, 'state_unchanged': True, 'all_rows_unchanged': duplicate, 'eligible_pool_at_boundary': 4 if duplicate else 3})
assert len({c['first']['parts'][0] for c in record['cases']}) == 1

receipt = {
    'status': 'complete_no_material_blocker_in_stated_extracted_scope',
    'reviewer': '/root/two_status_fixture',
    'review_scope': 'Independent source, archive and full retained raw-data review. Root performed the third unchanged portable-probe execution; this reviewer did not duplicate that execution.',
    'archive': archive,
    'archive_members': members,
    'documentation_source_head': DOC_HEAD,
    'runtime_source_comparison_head': RUNTIME_HEAD,
    'full_source_pins': sources,
    'slice_verification': slice_review,
    'full_raw_byte_comparison': {'files': [pin(EVIDENCE / n) for n in ('first.json', 'second.json', 'independent.stdout.json')], 'all_equal': True, 'normalization': 'none'},
    'root_portable_execution': {'receipt': pin(EVIDENCE / 'independent.execution.json'), 'details': execution},
    'case_reviews': case_reviews,
    'original_report': pin(REPO / 'research/NEX_PROBLEM_INJECTION_STATE_COOLDOWN_EXTRACTED_2026-11-30.md'),
    'qualifications': [
        'All clocks, rows, classifier outcomes, Reader/Writer operations and generator owner in the probe are synthetic. SQL text checks are not SQL execution.',
        'The CHOOSE slice contains the inner selection/render branch. Actual surrounding WorldBridge input-gap predicate and original builder reset are source-only; the fixture resets pending explicitly.',
        'The real classifier rejects templates and requires an anchor; the synthetic Question/Description rows are declared eligible by a stub.',
        'Real state mutation, canonical persistence, actual Fountain construction, actual prompt assembly, full generation/writeback, WorldBridge selection and model/GUI/HTTP behavior remain unexecuted by this probe.',
        'Any-state selection is explicit source behavior and wording/state disagreement alone establishes no governing lifecycle contract, defect classification, fairness rule or repair.',
        'The original report correctly describes two same-environment executions without an independent reviewer. The additional root execution and this independent review are later follow-through, not retroactive changes to that historical claim.',
        'Existing test_budgie_break already executes actual open-positive Fountain._build_prompt with canonical ProblemMemory and no WorldBridge owner; a next actual study must add a distinct producer/consumer boundary.',
        'No runtime, repository, host policy, remote state, activation or Gate 0 change was made by this audit.'
    ],
}
destination = EVIDENCE / 'extracted-source-and-raw-review.json'
with destination.open('x') as f:
    json.dump(receipt, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'path': str(destination), 'sha256': sha(destination.read_bytes()), 'cases': len(case_reviews), 'exact_source_slices': len(slice_review), 'root_raw_bytes_equal': True}))
