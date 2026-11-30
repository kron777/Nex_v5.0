#!/usr/bin/env python3
"""Independent bounded review of the frozen Meta-awareness fixture receipts."""
from pathlib import Path
import copy
import hashlib
import json
import os
import re
import subprocess

BASE = Path('/workspace/scratch/2c1bbb32384d/meta-preview-independent')
CODE = Path('/workspace/scratch/2c1bbb32384d/meta-preview-independent505')
AUTHOR_DIR = Path('/workspace/scratch/2c1bbb32384d/meta-preview-evidence')
PYTHON = '/workspace/scratch/1b942bb52323/nex-test-venv/bin/python'
SCRIPT = AUTHOR_DIR / 'exp_meta_awareness_preview_2026_11_30.py'
NODE_SCRIPT = AUTHOR_DIR / 'exp_meta_awareness_preview_source_2026_11_30.cjs'
HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
ARTIFACT_HASHES = {
    SCRIPT.name: 'a351c66956fd2810e546cbba9d36a881c5810a3e39bb32c8da8f3593965de84b',
    NODE_SCRIPT.name: 'ca2a9a0f07aa170e3856a86df22db95477e93beb2e4ae2947695e3549fd4ea95',
}
RECEIPTS = {
    'author': AUTHOR_DIR / 'exp_meta_awareness_preview_2026_11_30.results.json',
    'independent': BASE / 'exp_meta_awareness_preview_2026_11_30.independent.results.json',
    'root': Path('/workspace/scratch/2c1bbb32384d/meta-preview-root.results.json'),
}
FAULT_MESSAGE = 'research fixture: one recorded error for the MetaAwareness preview boundary'
FAULT_SOURCE = 'research.meta_preview'
EXCEPTION_MESSAGE = 'controlled fixture exception; no live component fault'
SEMANTIC_SHA = 'abaaf10f25c6e80dab3b23ad0fd465843070de03f1cc4f1b8d79297738453ccb'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def snapshot(code):
    result = {}
    for path in sorted(code.rglob('*')):
        name = path.relative_to(code).as_posix()
        if path.is_symlink():
            result[name] = {'kind': 'symlink', 'target': os.readlink(path)}
        elif path.is_file():
            result[name] = {'kind': 'file', 'sha256': sha(path.read_bytes())}
        elif path.is_dir():
            result[name] = {'kind': 'directory'}
        else:
            raise AssertionError(name)
    return result


def git(code, *args):
    return subprocess.check_output(['git', '-C', str(code), *args], text=True).strip()


def validate(name, receipt):
    code = Path(receipt['runtime_path'])
    workdir = Path(receipt['evidence_path'])
    assert receipt['runtime_head'] == git(code, 'rev-parse', 'HEAD') == HEAD
    assert git(code, 'status', '--porcelain', '--untracked-files=all') == ''
    assert receipt['artifact_pins'] == ARTIFACT_HASHES
    assert all(sha((code / path).read_bytes()) == expected for path, expected in receipt['source_pins'].items())
    runtime_now = snapshot(code)
    integrity = receipt['runtime_integrity']
    assert integrity['all_entries_including_ignored_unchanged'] and integrity['git_status_clean']
    assert integrity['entry_count'] == len(runtime_now)
    assert integrity['before_snapshot_sha256'] == integrity['after_snapshot_sha256'] == sha(canonical(runtime_now))
    assert not any(path.startswith('logs/') for path in runtime_now)

    cases, node = receipt['actual_cases'], receipt['node']
    assert [case['name'] for case in cases] == ['zero_errors', 'one_recorded_error']
    assert receipt['construction'] == {
        'writer_binding': None, 'writers': {}, 'scheduler': None,
        'reason': 'Constructor stores the unused writer; empty writers map makes no queue_depth calls.'}
    source = (code / 'gui/static/app.js').read_text()
    start, end = 'function parsePreview(payload, stream) {', 'async function refreshSense() {'
    assert source.count(start) == source.count(end) == 1
    a, b = source.index(start), source.index(end)
    excerpt = source[a:b]
    assert node['excerpt'] == {'sha256': sha(excerpt.encode()),
                               'start_line': source[:a].count('\n') + 1,
                               'end_line': source[:b].count('\n'), 'raw_source': excerpt}
    assert node['app_js_sha256'] == sha((code / 'gui/static/app.js').read_bytes())
    assert node['parse_preview_calls'] == len(node['observations']) == 3

    for expected_count, case in enumerate(cases):
        event = case['event']
        assert event['stream'] == 'internal.meta_awareness'
        assert event['provenance'] == 'substrate://self'
        assert type(event['timestamp']) is int and event['timestamp'] > 0
        expected = {'writer_queue_depths': {}, 'error_channel_length': expected_count,
                    'sense_global_running': False, 'sense_adapter_count': 0,
                    'sense_internal_count': 0, 'sense_active_external_count': 0}
        assert json.loads(event['payload']) == expected
        assert 'beliefs' not in expected and 'pipeline_runs' not in expected
        assert case['payload_sha256'] == sha(event['payload'].encode())
        assert case['channel_events'] == case['warning_events']
        assert len(case['channel_events']) == expected_count
        observation = node['observations'][expected_count]
        assert observation['name'] == case['name']
        assert observation['input_kind'] == 'actual MetaAwareness.poll payload'
        assert observation['stream'] == event['stream']
        assert observation['payload'] == event['payload']
        assert observation['payload_sha256'] == case['payload_sha256']
        assert observation['preview'] == 'beliefs:? pipeline:?'
        disk = case['disk']
        assert disk['raw_sha256'] == sha(disk['raw_text'].encode())
        assert not disk['lazy_sink_failed']
        assert disk['exists'] == bool(expected_count) and disk['handler_count'] == expected_count

    assert cases[0]['disk']['raw_text'] == ''
    error = cases[1]['channel_events'][0]
    assert error['source'] == FAULT_SOURCE and error['message'] == FAULT_MESSAGE and error['level'] == 'ERROR'
    assert type(error['timestamp']) is int and error['timestamp'] > 0
    trace = error['traceback']
    match = re.fullmatch(r'Traceback \(most recent call last\):\n  File "([^"\n]+)", line (\d+), in produce\n    raise RuntimeError\("controlled fixture exception; no live component fault"\)\nRuntimeError: controlled fixture exception; no live component fault\n', trace)
    assert match, trace
    traced_script = Path(match.group(1))
    assert traced_script.name == SCRIPT.name
    assert sha(traced_script.read_bytes()) == ARTIFACT_HASHES[SCRIPT.name]
    assert traced_script.read_text().splitlines()[int(match.group(2)) - 1].strip() == 'raise RuntimeError("' + EXCEPTION_MESSAGE + '")'
    text = cases[1]['disk']['raw_text']
    prefix = re.match(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2} ', text)
    assert prefix
    assert text[prefix.end():] == f'ERROR {FAULT_SOURCE} {FAULT_MESSAGE}\n' + trace
    disk_path = workdir / cases[1]['disk']['relative_path']
    assert disk_path.read_bytes() == text.encode()
    assert sorted(path.name for path in disk_path.parent.iterdir()) == ['errors.log']

    synthetic = node['observations'][2]
    expected_synthetic = json.loads(cases[1]['event']['payload'])
    expected_synthetic.update(beliefs=23, pipeline_runs=17)
    assert synthetic['name'] == 'synthetic_consumed_fields'
    assert synthetic['input_kind'].startswith('synthetic positive control:')
    assert synthetic['stream'] == 'internal.meta_awareness'
    assert json.loads(synthetic['payload']) == expected_synthetic
    assert synthetic['payload_sha256'] == sha(synthetic['payload'].encode())
    assert synthetic['preview'] == 'beliefs:23 pipeline:17'
    assert json.loads((workdir / 'node.stdout.json').read_bytes()) == node
    assert (workdir / 'node.stderr.txt').read_bytes() == b''
    inputs = json.loads((workdir / 'preview-inputs.json').read_text())
    assert [{key: obs[key] for key in ('name', 'input_kind', 'stream', 'payload')} for obs in node['observations']] == inputs

    observed = receipt['source_observations']
    expected_counts = {'meta_poll': 2, 'adapter_pack': 2, 'adapter_now': 2, 'error_record': 1,
                       'canonical_writer_constructor': 0, 'canonical_writer_write_or_submit': 0,
                       'adapter_submit': 0, 'adapter_http_helpers': 0, 'scheduler_constructor': 0,
                       'voice_speak_or_default_request': 0, 'tool_registry_execute': 0}
    assert observed['counts'] == expected_counts
    inventory = observed['complete_runtime_call_inventory']
    assert all(type(row['calls']) is int and row['calls'] > 0 for row in inventory)
    assert {(row['file'], row['function'], row['calls']) for row in inventory} == {
        ('errors.py', '_disk_sink', 1), ('errors.py', '_to_disk', 1), ('errors.py', 'recent', 4),
        ('errors.py', 'recent_errors', 2), ('errors.py', 'record', 1), ('errors.py', 'to_dict', 2),
        ('theory_x/stage1_sense/base.py', '__init__', 1), ('theory_x/stage1_sense/base.py', 'now', 2),
        ('theory_x/stage1_sense/base.py', 'pack', 2),
        ('theory_x/stage1_sense/internal/meta_awareness.py', '__init__', 1),
        ('theory_x/stage1_sense/internal/meta_awareness.py', 'poll', 2)}
    for row in inventory:
        line = (code / row['file']).read_text().splitlines()[row['first_line'] - 1].strip()
        assert line.startswith('def ' + row['function'] + '(') or line == '@staticmethod'

    isolation = receipt['error_isolation']
    assert all(isolation[key] is True for key in (
        'globals_and_original_rings_restored_by_identity',
        'named_logger_handlers_identity_level_propagate_restored', 'original_function_identities_preserved'))
    assert isolation['new_handlers_closed'] == 1
    independent_projection = {
        'runtime_head': HEAD, 'source_pins': receipt['source_pins'],
        'cases': [{'name': row['name'], 'input_kind': row['input_kind'], 'stream': row['stream'],
                   'payload': json.loads(row['payload']), 'preview': row['preview']} for row in node['observations']],
        'observed_source_call_counts': expected_counts}
    assert receipt['semantic_comparison']['projection'] == independent_projection
    assert receipt['semantic_comparison']['sha256'] == sha(canonical(independent_projection)) == SEMANTIC_SHA
    return {'receipt_sha256': sha(RECEIPTS[name].read_bytes()),
            'runtime_files_checked': sum(row['kind'] == 'file' for row in runtime_now.values()),
            'runtime_entries_checked': len(runtime_now), 'semantic_sha256_recomputed': SEMANTIC_SHA,
            'raw_trace_script': str(traced_script), 'runtime_source_call_inventory_entries': len(inventory),
            'raw_log_and_all_payload_hashes_verified': True}


def normalized(receipt):
    value = copy.deepcopy(receipt)
    value['runtime_path'], value['evidence_path'] = '<RUNTIME>', '<EVIDENCE>'
    for key in ('before_snapshot_sha256', 'after_snapshot_sha256'):
        value['runtime_integrity'][key] = '<INDEPENDENTLY_VALIDATED_RUNTIME_SNAPSHOT>'
    for case in value['actual_cases']:
        case['event']['timestamp'] = '<OBSERVED_POSITIVE_WALL_CLOCK_INTEGER>'
        for key in ('channel_events', 'warning_events'):
            for event in case[key]:
                event['timestamp'] = '<OBSERVED_POSITIVE_WALL_CLOCK_INTEGER>'
                event['traceback'] = re.sub(r'(?m)^  File "[^"\n]+", line ', '  File "<FROZEN_INSTRUMENT>", line ', event['traceback'])
        disk = case['disk']
        disk['raw_text'] = re.sub(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2} ', '<OBSERVED_LOCAL_LOG_TIME> ', disk['raw_text'])
        disk['raw_text'] = re.sub(r'(?m)^  File "[^"\n]+", line ', '  File "<FROZEN_INSTRUMENT>", line ', disk['raw_text'])
        disk['raw_sha256'] = sha(disk['raw_text'].encode())
    return value


def differing_leaves(a, b, path='$'):
    assert type(a) is type(b), path
    if isinstance(a, dict):
        assert a.keys() == b.keys(), path
        return [p for key in a for p in differing_leaves(a[key], b[key], path + '.' + key)]
    if isinstance(a, list):
        assert len(a) == len(b), path
        return [p for index, (left, right) in enumerate(zip(a, b)) for p in differing_leaves(left, right, f'{path}[{index}]')]
    return [path] if a != b else []


def refusals():
    sentinel = BASE / 'existing-output.json'
    sentinel_raw = b'Preserve the independently owned existing output.\n'
    with sentinel.open('xb') as handle:
        handle.write(sentinel_raw)
    dangling_target = BASE / 'missing-output-target.json'
    link = BASE / 'symlink-output.json'
    link.symlink_to(dangling_target)
    controls = [
        ('runtime_output', CODE / 'review_must_not_write_here.json', 'output_inside_runtime'),
        ('existing_output', sentinel, 'output_already_exists_or_symlink'),
        ('symlink_output', link, 'output_already_exists_or_symlink')]
    results = []
    for name, output, detail in controls:
        workdir = BASE / (name + '-evidence-must-not-exist')
        assert not workdir.exists()
        command = [PYTHON, str(SCRIPT), '--code', str(CODE), '--workdir', str(workdir),
                   '--output', str(output), '--node', str(BASE / 'node-must-not-be-invoked')]
        finished = subprocess.run(command, capture_output=True, text=True, timeout=10)
        assert finished.returncode == 3 and finished.stderr == '', (name, finished)
        payload = json.loads(finished.stdout)
        assert payload == {'exitcode': 3, 'abort_reason': 'unsafe_output_or_workdir', 'detail': detail}
        assert not workdir.exists()
        results.append({'case': name, 'command': command, 'returncode': finished.returncode,
                        'stdout': payload, 'stderr': finished.stderr, 'evidence_workdir_created': False})
    assert sentinel.read_bytes() == sentinel_raw
    assert link.is_symlink() and os.readlink(link) == str(dangling_target) and not dangling_target.exists()
    assert not controls[0][1].exists()
    return results


def main():
    assert {path.name: sha(path.read_bytes()) for path in (SCRIPT, NODE_SCRIPT)} == ARTIFACT_HASHES
    receipts = {name: json.loads(path.read_text()) for name, path in RECEIPTS.items()}
    validations = {name: validate(name, value) for name, value in receipts.items()}
    differences = {}
    for name in ('independent', 'root'):
        differences[name + '_vs_author'] = differing_leaves(receipts['author'], receipts[name])
        assert normalized(receipts['author']) == normalized(receipts[name])
        for key in ('artifact_pins', 'source_observations', 'error_isolation', 'source_pins', 'node', 'limits', 'construction', 'python_version'):
            assert receipts['author'][key] == receipts[name][key], (name, key)
    initial = json.loads((BASE / 'runtime-before.json').read_text())
    assert snapshot(CODE) == initial['entries']
    controls = refusals()
    final_snapshot = snapshot(CODE)
    assert final_snapshot == initial['entries'] and git(CODE, 'status', '--porcelain', '--untracked-files=all') == ''
    assert {path.name: sha(path.read_bytes()) for path in (SCRIPT, NODE_SCRIPT)} == ARTIFACT_HASHES
    result = {
        'review': 'Independent bounded Meta-awareness producer-to-preview fixture review',
        'verdict': 'pass', 'runtime_head': HEAD, 'frozen_artifact_hashes': ARTIFACT_HASHES,
        'receipts_validated': validations, 'author_semantic_projection_sha256': SEMANTIC_SHA,
        'author_semantic_hash_scope': 'Explicit decoded-payload/preview/label/named-count/source-pin projection, not the whole receipt.',
        'stable_excluded_fields_independently_equal': ['artifact_pins', 'complete source call inventory and scope',
                                                    'error isolation', 'Node raw payload strings/hashes/excerpt/version',
                                                    'construction', 'Python version', 'limits'],
        'complete_receipts_equal_after_independent_volatile_normalization': True,
        'independent_normalizations': [
            'Runtime/evidence absolute paths; all three runtime contents and snapshot hashes are independently verified.',
            'Actual SenseEvent and ErrorEvent positive integer wall-clock timestamps only.',
            'Exact frozen instrument path in independently validated single-frame raw traceback; message/type/source/line remain.',
            'Raw disk local-time prefix only; retained normalized remainder equals the actual event traceback and message.',
            'Disk hash is recomputed over normalized text after verifying its original raw bytes/hash.',
            'Runtime snapshot hashes normalized only after recomputing each actual snapshot and checking before/after equality.'],
        'raw_differing_leaf_paths': differences, 'pre_execution_output_refusals': controls,
        'refusal_controls_passed': len(controls),
        'independent_runtime_full_snapshot_unchanged': True,
        'independent_runtime_files_checked': sum(entry['kind'] == 'file' for entry in final_snapshot.values()),
        'independent_runtime_entries_checked': len(final_snapshot),
        'bounded_findings': [
            'Actual producer payload error_channel_length changes 0 to 1; both exact parsePreview results are beliefs:? pipeline:?.',
            'Synthetic copy adds beliefs=23 and pipeline_runs=17 and previews beliefs:23 pipeline:17; it is not a producer output.',
            'Actual error record, raw disk sink, poll, pack and now execute; full raw payloads/events/traceback/log bytes are retained.',
            'Named source entry counts are main-thread Python call observations after imports; not universal network/I/O or thread monitoring.',
            'No actual scheduler, submit/storage delivery, HTTP transport, DOM or GUI behavior is established by this fixture.',
            'No direct Python exception argument identity or native GUI display observation is claimed.']}
    target = BASE / 'independent-review-final.json'
    with target.open('x') as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False)
        handle.write('\n')
    print(json.dumps({'verdict': result['verdict'], 'refusals_passed': len(controls),
                      'raw_difference_counts': {name: len(paths) for name, paths in differences.items()},
                      'report': str(target), 'report_sha256': sha(target.read_bytes())}, sort_keys=True))


if __name__ == '__main__':
    main()
