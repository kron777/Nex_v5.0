#!/usr/bin/env python3
"""Independent v2 audit: canonical exact-505 Reader; fixture is not imported."""
import ast
import collections
import copy
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import subprocess
import uuid

BASE = Path('/workspace/scratch/2c1bbb32384d')
OUT = BASE / 'beliefs-query-independent'
SCRIPT = BASE / 'beliefs-query-evidence/exp_beliefs_query_result_boundary_2026_11_30.py'
SCRIPT_SHA = 'f93891ff39d23e0e9160346237b7172dd915021cb0dcd46ff3824a65aaecccd2'
HELPER = BASE / 'nex-limit50-docs/research/experiments/exp_chat_recent_query_failure_2026_11_30.py'
SEMANTIC = '3a28f876d1c890fb557f41becd9bc8416010bd172ab00a7b43b64899e904d018'
CONFIGS = {
    'author': (BASE / 'beliefs-query-evidence/exp_beliefs_query_result_boundary_2026_11_30.results.json', BASE / 'nex-beliefs-query505', BASE / 'beliefs-query-evidence/author-run2'),
    'independent': (OUT / 'exp_beliefs_query_result_boundary_2026_11_30.independent.results.json', BASE / 'nex-beliefs-query-review505', OUT / 'run'),
    'root': (BASE / 'beliefs-query-root.results.json', BASE / 'nex-beliefs-query-root505', BASE / 'beliefs-query-root-run'),
}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()

def snapshot(root):
    result = {}
    for p in sorted(root.rglob('*')):
        if p.is_symlink():
            value = {'kind': 'symlink', 'target': os.readlink(p)}
        elif p.is_file():
            value = {'kind': 'file', 'sha256': sha(p.read_bytes())}
        elif p.is_dir():
            value = {'kind': 'directory'}
        else:
            raise AssertionError(str(p))
        result[p.relative_to(root).as_posix()] = value
    return result

def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()

def paths(value, runtime, evidence):
    if isinstance(value, str):
        return value.replace(str(runtime), '<RUNTIME>').replace(str(evidence), '<EVIDENCE>')
    if isinstance(value, list):
        return [paths(x, runtime, evidence) for x in value]
    if isinstance(value, dict):
        return {paths(k, runtime, evidence): paths(v, runtime, evidence) for k, v in value.items()}
    return value

def differences(a, b, path='$'):
    if type(a) is not type(b):
        return [[path, a, b]]
    if isinstance(a, dict):
        assert a.keys() == b.keys(), (path, a.keys() ^ b.keys())
        return [x for k in sorted(a) for x in differences(a[k], b[k], path + '.' + k)]
    if isinstance(a, list):
        assert len(a) == len(b), (path, len(a), len(b))
        return [x for i, (aa, bb) in enumerate(zip(a, b)) for x in differences(aa, bb, path + '[' + str(i) + ']')]
    return [] if a == b else [[path, a, b]]

def one(events, **criteria):
    found = [e for e in events if all(e.get(k) == v for k, v in criteria.items())]
    assert len(found) == 1, criteria
    return found[0]

def digest_value(value):
    return {'sha256': 'sha256:' + sha(value.encode()), 'length': len(value.encode()), 'value_type': 'str'}

constants = {}
for statement in ast.parse(SCRIPT.read_text()).body:
    if isinstance(statement, ast.Assign) and len(statement.targets) == 1 and isinstance(statement.targets[0], ast.Name):
        try:
            constants[statement.targets[0].id] = ast.literal_eval(statement.value)
        except (ValueError, TypeError):
            pass
assert sha(SCRIPT.read_bytes()) == SCRIPT_SHA
assert sha(HELPER.read_bytes()) == constants['HELPER_SHA']
HEAD, QUERY, CONTENT, REPLY, EMPTY, FAULT, SQL, T = [constants[k] for k in ('HEAD', 'QUERY', 'CONTENT', 'REPLY', 'EMPTY', 'FAULT', 'SQL', 'T')]
CASE_NAMES = ['matching_belief', 'healthy_empty', 'failed_auxiliary_read', 'restored_matching']
# Use the published architecture boundary for all audit database reads.
# The selected runtime is exact505 and every imported source file is verified
# against that commit before any canonical connection is opened.
CANONICAL_RUNTIME = CONFIGS['independent'][1]
assert git(CANONICAL_RUNTIME, 'rev-parse', 'HEAD') == HEAD
canonical_source_pins = {}
for relative in ('substrate/__init__.py', 'substrate/reader.py', 'substrate/db.py', 'substrate/paths.py', 'substrate/writer.py'):
    source_path = CANONICAL_RUNTIME / relative
    committed = subprocess.check_output(['git', '-C', str(CANONICAL_RUNTIME), 'show', HEAD + ':' + relative])
    assert source_path.read_bytes() == committed
    canonical_source_pins[relative] = sha(committed)
sys.dont_write_bytecode = True
sys.path.insert(0, str(CANONICAL_RUNTIME))
from substrate import Reader
import substrate.reader as canonical_reader_module
import substrate.db as canonical_db_module
assert Path(canonical_reader_module.__file__).resolve() == CANONICAL_RUNTIME / 'substrate/reader.py'
assert Path(canonical_db_module.__file__).resolve() == CANONICAL_RUNTIME / 'substrate/db.py'
assert Reader is canonical_reader_module.Reader
all_receipts, normalized, snapshots, summaries = {}, {}, {}, {}

def projection(receipt):
    rows = []
    for c in receipt['cases']:
        retr = c['retrieval_calls']
        rows.append({
            'case': c['case'], 'fixture': c['fixture'],
            'eligible_count': len(c['eligible_pool_before']),
            'ordinary_returned_count': len(retr[0]['returned_beliefs']),
            'auxiliary_returned_count': len(retr[1]['returned_beliefs']),
            'focal_returned_count': len(retr[2]['returned_beliefs']),
            'retrieval_limits': [x['kwargs']['limit'] for x in retr],
            'ordinary_belief_write_count': len(c['ordinary_belief_writes']),
            'auxiliary_read_delegated': one(c['reader_calls'], owner='auxiliary_tool', exact_initial_query=True)['delegated_to_canonical_reader'],
            'injected_read_failures': len(c['injected_reader_failures']),
            'actual_tool_result': c['actual_tool_calls'][0]['result'], 'tool_block': c['tool_block'],
            'model_requests': len(c['model_requests']), 'requests_beyond_first': len(c['model_requests']) - 1,
            'ordinary_content_occurrences': next(x['content'] for x in c['model_requests'][0]['payload']['messages'] if x['role'] == 'user').count(CONTENT),
            'execution_metadata': one(c['trace_events'], event='tool_execution')['metadata'],
            'stored_returned_tool_used': [c['messages'][1]['tool_used'], c['response']['tool_used']],
            'ordinary_use_count_before_after': [c['target_row_before']['use_count'], c['target_row_after']['use_count']] if c['target_row_before'] else None,
            'new_error_records': [{k: e[k] for k in ('source', 'level', 'message')} for e in c['error_channel_delta']],
        })
    return {'head': HEAD, 'cases': rows,
            'healthy_empty_and_failure_tool_results_equal': rows[1]['actual_tool_result'] == rows[2]['actual_tool_result'],
            'healthy_empty_and_failure_tool_blocks_equal': rows[1]['tool_block'] == rows[2]['tool_block'],
            'matched_and_restored_tool_results_equal': rows[0]['actual_tool_result'] == rows[3]['actual_tool_result']}

def verify_disk(disk, expected_error):
    assert sha(disk['raw_text'].encode()) == disk['raw_sha256']
    assert disk['relative_path'] == 'error-channel/errors.log' and disk['lazy_sink_failed'] is False
    if expected_error is None:
        assert disk['exists'] is False and disk['raw_text'] == '' and disk['handler_count'] == 0
        return disk['raw_text']
    assert disk['exists'] is True and disk['handler_count'] == 1
    prefix, tail = disk['raw_text'].split(' ', 1)
    dt = datetime.datetime.strptime(prefix, '%Y-%m-%dT%H:%M:%S')
    # Source logging.Formatter uses local time; no UTC claim is added.
    assert abs(dt.timestamp() - expected_error['timestamp']) <= 2
    assert tail == 'ERROR retrieval ' + expected_error['message'] + '\n' + expected_error['traceback'].rstrip() + '\n'
    return '<LOCAL_LOG_TIME> ' + tail

for who, (receipt_path, runtime, evidence) in CONFIGS.items():
    r = json.loads(receipt_path.read_text())
    all_receipts[who] = r
    assert r['runtime_head'] == HEAD and r['runtime_path'] == str(runtime)
    assert r['script_sha256'] == SCRIPT_SHA
    assert r['source_pins'] == constants['PINS']
    assert {p: sha((runtime / p).read_bytes()) for p in constants['PINS']} == constants['PINS']
    assert r['helper_dependencies']['query_containment']['sha256'] == constants['HELPER_SHA']
    assert r['helper_dependencies']['query_containment']['used'] == ['IsolatedErrorChannel', 'runtime_snapshot', 'git']
    assert r['helper_dependencies']['lineage']['used'] == ['_read_events', '_one', '_ancestors']
    assert git(runtime, 'rev-parse', 'HEAD') == HEAD and git(runtime, 'status', '--porcelain', '--untracked-files=all') == ''
    snap = snapshot(runtime)
    snapshots[who] = snap
    assert len(snap) == r['runtime_integrity']['entry_count_including_ignored'] == 1101
    assert r['runtime_integrity']['all_entries_unchanged'] and r['runtime_integrity']['git_status_clean']
    assert sha(canonical(snap)) == r['runtime_integrity']['before_sha256'] == r['runtime_integrity']['after_sha256']
    if who == 'independent':
        assert snap == json.loads((OUT / 'runtime-before.json').read_text())['entries']
    assert [c['case'] for c in r['cases']] == CASE_NAMES
    assert all(r[k] is True for k in ('session_secret_helper_restored', 'focal_set_global_restored', 'server_open_binding_restored', 'source_reader_methods_restored'))
    assert r['session_secret_provider_calls'] == 2
    assert all(r[k] == [] for k in ('unexpected_server_writes', 'network_guard_attempts', 'embedding_model_guard_attempts'))
    iso = r['error_isolation']
    assert iso['fixture_handlers_created_and_closed'] == 1 and iso['prior_handlers_closed_by_fixture'] == 0
    assert all(iso[k] is True for k in ('named_logger_configuration_restored', 'channel_globals_restored_by_identity', 'fixture_handlers_closed', 'original_function_identities_preserved'))
    n = copy.deepcopy(r)
    n['runtime_integrity']['before_sha256'] = '<VERIFIED_RUNTIME_SNAPSHOT_SHA>'
    n['runtime_integrity']['after_sha256'] = '<VERIFIED_RUNTIME_SNAPSHOT_SHA>'
    for fixture, close in r['close_reports'].items():
        assert close['success'] is True and close['deadline_exceeded'] is False
        assert all(close[k] == [] for k in ('producer_threads_alive', 'producer_errors', 'scheduler_errors', 'writer_errors', 'writer_threads_alive'))
        volatile = ('started_monotonic', 'deadline_monotonic', 'elapsed_s', 'remaining_s')
        assert all(isinstance(close[k], (int, float)) and math.isfinite(close[k]) and close[k] >= 0 for k in volatile)
        assert math.isclose(close['deadline_monotonic'] - close['started_monotonic'], 12, abs_tol=1e-6)
        assert math.isclose(close['elapsed_s'] + close['remaining_s'], 12, abs_tol=1e-6)
        for k in volatile:
            n['close_reports'][fixture][k] = '<VERIFIED_CLOSE_TIMING>'
    current_error = None
    case_summaries = []
    cumulative_log_rows = {}
    last_actual_logs = {}
    for index, (c, nc) in enumerate(zip(r['cases'], n['cases'])):
        matched, fault = index != 1, index == 2
        assert c['fixture'] == ('matching' if matched else 'empty') and c['injected_fault'] == fault
        assert c['shared_reader_identity_verified'] is True and c['reader_observer_binding_restored'] is True
        assert c['eligible_pool_before'] == c['eligible_pool_after']
        assert len(c['eligible_pool_before']) == int(matched)
        if matched:
            target = c['target_row_before']; after = c['target_row_after']
            assert target['content'] == CONTENT and target['created_at'] == T and target['source'] == 'manual'
            assert target['tier'] == 3 and target['confidence'] == .9 and target['paused'] == 0
            assert target['id'] == c['eligible_pool_before'][0]['id']
            assert (target['use_count'], after['use_count']) == [(0, 2), (2, 4), (4, 6)][[0, 2, 3].index(index)]
            assert {k: v for k, v in target.items() if k != 'use_count'} == {k: v for k, v in after.items() if k != 'use_count'}
        else:
            assert c['target_row_before'] is None and c['target_row_after'] is None
        retrieves = c['retrieval_calls']
        assert [x['owner'] for x in retrieves] == ['ordinary_chat', 'auxiliary_tool', 'ordinary_chat']
        assert [x['kwargs']['limit'] for x in retrieves] == [3, 5, 10]
        assert [x['retrieval_number'] for x in retrieves] == [1, 2, 3]
        assert all(x['same_shared_reader'] is True for x in retrieves)
        assert [(x['has_erosion'], x['has_edges_writer']) for x in retrieves] == [(True, True), (False, False), (True, True)]
        assert [len(x['returned_beliefs']) for x in retrieves] == [int(matched), int(matched and not fault), int(matched)]
        for x in retrieves:
            assert all(b['id'] == c['target_row_before']['id'] and b['content'] == CONTENT for b in x['returned_beliefs'])
        initials = [x for x in c['reader_calls'] if x['exact_initial_query']]
        assert len(initials) == 3
        assert [(x['owner'], x['retrieval_number']) for x in initials] == [('ordinary_chat', 1), ('auxiliary_tool', 2), ('ordinary_chat', 3)]
        assert all(x['sql'] == SQL and x['params'] == [] for x in initials)
        assert [x['delegated_to_canonical_reader'] for x in initials] == [True, not fault, True]
        for x in c['reader_calls']:
            if x['delegated_to_canonical_reader']:
                assert 'returned_rows' in x and 'injected_exception_type' not in x
            else:
                assert fault and x == initials[1] and 'returned_rows' not in x
        assert c['injected_reader_failures'] == ([initials[1]] if fault else [])
        if fault:
            assert initials[1]['injected_exception_type'] == 'RuntimeError' and initials[1]['injected_exception_message'] == FAULT
        writes = c['ordinary_belief_writes']
        assert [x['retrieval_number'] for x in writes] == ([1, 3] if matched else [])
        assert all(x['owner'] == 'ordinary_chat' and x['sql'] == 'UPDATE beliefs SET use_count = use_count + 1 WHERE id = ?' and x['params'] == [target['id']] for x in writes)
        assert len(c['actual_tool_calls']) == len(c['model_requests']) == 1 and c['model_requests_beyond_first'] == 0
        tool = c['actual_tool_calls'][0]
        assert tool['tool_name'] == 'beliefs_query' and tool['kwargs'] == {'query': QUERY}
        expected_output = 'Her current beliefs relevant to this topic:\n- [Tier 3 | 0.90] ' + CONTENT if matched and not fault else EMPTY
        assert tool['result'] == {'tool_name': 'beliefs_query', 'input': QUERY, 'output': expected_output, 'success': True, 'error': ''}
        block = 'Tool used: beliefs_query\nResult: ' + expected_output + '\nAnswer the question using this information. Be direct.'
        assert c['tool_block'] == block
        messages = c['model_requests'][0]['payload']['messages']
        assert [x['role'] for x in messages] == ['system', 'user']
        system, user = [x['content'] for x in messages]
        assert user.count(block) == 1 and block not in system
        assert user.count(CONTENT) == [2, 0, 1, 2][index] == c['ordinary_content_occurrences_in_user_prompt']
        assert c['tool_block_user_occurrences'] == 1 and c['tool_block_in_system'] is False
        assert c['response_status'] == 200 and json.loads(c['actual_response_body']) == c['response']
        assert c['response'] == {'register': 'Philosophical', 'session_id': 'beliefs-query-' + c['case'], 'text': REPLY, 'tool_used': 'beliefs_query', 'voice_ok': True}
        assert [(x['role'], x['content'], x['timestamp'], x['tool_used']) for x in c['messages']] == [('user', QUERY, T, None), ('nex', REPLY, T, 'beliefs_query')]
        assert all(x['session_id'] == c['response']['session_id'] for x in c['messages'])
        # Match the retained per-observation file and actual source JSONL bytes.
        assert json.loads((evidence / c['case'] / 'observation.json').read_text()) == c
        trace_raw = (evidence / c['case'] / 'chat-trace.jsonl').read_bytes()
        assert sha(trace_raw) == c['trace_raw_sha256']
        events = [json.loads(line) for line in trace_raw.splitlines()]
        assert events == c['trace_events']
        assert [e['sequence'] for e in events] == list(range(1, len(events) + 1))
        ids = {e['event_id']: i for i, e in enumerate(events)}
        assert len(ids) == len(events) and len({e['trace_id'] for e in events}) == 1
        for e in events:
            assert uuid.UUID(hex=e['event_id']).version == uuid.UUID(hex=e['trace_id']).version == 4
            assert e['event_id'] != e['trace_id']
            assert isinstance(e['timestamp'], (int, float)) and math.isfinite(e['timestamp']) and e['timestamp'] > 0
            assert all(p in ids and ids[p] < ids[e['event_id']] for p in e['parent_ids'])
        assert [e['timestamp'] for e in events] == sorted(e['timestamp'] for e in events)
        execution = one(events, event='tool_execution')
        injection = one(events, event='tool_prompt_injected')
        prompt = one(events, event='chat_prompt_ready')
        output = one(events, stage='output')
        assert execution['metadata'] == {'tool_name': 'beliefs_query', 'success': True, 'error_type': None}
        assert injection['parent_ids'] == [execution['event_id']] and injection['metadata'] == {'tool_name': 'beliefs_query', 'injection_length': len(block)}
        assert injection['event_id'] in prompt['parent_ids']
        assert prompt['metadata']['prompt'] == digest_value(user)
        ancestors, todo = set(), list(output['parent_ids'])
        while todo:
            pid = todo.pop()
            if pid not in ancestors:
                ancestors.add(pid); todo.extend(events[ids[pid]]['parent_ids'])
        assert execution['event_id'] in ancestors
        assert output['metadata']['tool_used'] == digest_value('beliefs_query')
        assert output['metadata']['assistant_store_status'] == 'committed'
        assert output['metadata']['assistant_message_id'] == c['messages'][1]['id']
        candidates = [e for e in events if e['event'] in {'voice_model_reply', 'anti_repeat_retry_candidate', 'provenance_retry_candidate'}]
        assert [e['event'] for e in candidates] == ['voice_model_reply'] and candidates == c['model_candidate_events']
        for e in nc['trace_events'] + nc['model_candidate_events']:
            e['event_id'] = '<EVENT_' + str(ids[e['event_id']] + 1) + '>'
            e['trace_id'] = '<CASE_TRACE>'
            e['parent_ids'] = ['<EVENT_' + str(ids[p] + 1) + '>' for p in e['parent_ids']]
            e['timestamp'] = '<VERIFIED_TRACE_TIME>'
        nc['trace_raw_sha256'] = '<VERIFIED_RAW_TRACE_SHA>'
        errors = c['error_channel_delta']
        assert [(e['source'], e['level']) for e in errors] == ([('retrieval', 'ERROR'), ('tools', 'INFO')] if fault else [('tools', 'INFO')])
        for e in errors:
            assert isinstance(e['timestamp'], int) and math.floor(events[0]['timestamp']) <= e['timestamp'] <= math.floor(events[-1]['timestamp'])
            if e['level'] == 'INFO':
                assert e['traceback'] is None and e['message'].startswith('tool beliefs_query executed: ')
            else:
                assert e['message'] == 'belief retrieval error: ' + FAULT
                tb = e['traceback']
                assert tb.startswith('Traceback (most recent call last):\n') and tb.endswith('RuntimeError: ' + FAULT + '\n')
                assert str(runtime / 'theory_x/stage3_world_model/retrieval.py') in tb and str(SCRIPT) in tb
                assert tb.count('  File ') == 2 and 'in fail_exact_auxiliary_read\n    raise RuntimeError(FAULT)' in tb
                current_error = e
        for e in nc['error_channel_delta']:
            e['timestamp'] = '<VERIFIED_ERROR_EVENT_TIME>'
        normalized_disk = verify_disk(c['disk'], current_error)
        nc['disk']['raw_text'] = normalized_disk
        if current_error:
            nc['disk']['raw_sha256'] = '<VERIFIED_RAW_ERROR_LOG_SHA>'
        assert len(c['server_open_calls']) == (5 if matched else 3)
        assert all(Path(x['opened_path']).is_relative_to(evidence) for x in c['server_open_calls'])
        assert [x['mode'] for x in c['server_open_calls']] == (['a', 'a', 'a', 'a', 'w'] if matched else ['a', 'a', 'w'])
        assert [x['original_path'] for x in c['server_open_calls'] if x['redirected_hardcoded_path']] == ['/tmp/nex5_last_chat_prompt.log']
        for filename, entry in c['server_log_files_after'].items():
            assert sha(entry['raw'].encode()) == entry['sha256']
            assert Path(filename).parent == evidence
            last_actual_logs[filename] = entry
            name = Path(filename).name
            raw = entry['raw']
            if name == '_ec_log.jsonl':
                logrows = [json.loads(line) for line in raw.splitlines()]
                assert len(logrows) == 2 * (index + 1)
                assert [x['event'] for x in logrows] == ['ec_decision', 'register_finalised'] * (index + 1)
                for k, row in enumerate(logrows):
                    corresponding = r['cases'][k // 2]['trace_events']
                    assert corresponding[0]['timestamp'] <= row['ts'] <= corresponding[-1]['timestamp']
                    assert row['session'] == 'beliefs-query-' + CASE_NAMES[k // 2]
                    row['ts'] = '<VERIFIED_EC_LOG_TIME>'
                normalized_raw = '\n'.join(json.dumps(x, sort_keys=True, ensure_ascii=False) for x in logrows) + '\n'
            elif name in ('_focal_log.jsonl', '_wm_log.jsonl'):
                headers = re.findall(r'^\[(\d\d:\d\d:\d\d)\]', raw, flags=re.M)
                assert len(headers) == ([1, 0, 2, 3][index])
                assert all(datetime.datetime.strptime(x, '%H:%M:%S') for x in headers)
                normalized_raw = re.sub(r'^\[\d\d:\d\d:\d\d\]', '[<LOCAL_LOG_TIME>]', raw, flags=re.M)
            elif name == 'nex5_last_chat_prompt.log':
                header = re.match(r'=== Chat at ([0-9]+\.[0-9]+) \(register=Philosophical\) ===\n', raw)
                assert header and events[0]['timestamp'] <= float(header[1]) <= events[-1]['timestamp']
                assert raw[header.end():] == '--- USER PROMPT ---\n' + QUERY + '\n\n--- VOICE PROMPT SENT TO LLM ---\n' + user + '\n=== END ===\n'
                normalized_raw = '=== Chat at <VERIFIED_LOG_TIME> (register=Philosophical) ===\n' + raw[header.end():]
            else:
                raise AssertionError('Unexpected observed server log: ' + name)
            if name != 'nex5_last_chat_prompt.log' and name in cumulative_log_rows:
                assert raw.startswith(cumulative_log_rows[name])
            cumulative_log_rows[name] = raw
            nc['server_log_files_after'][filename]['raw'] = normalized_raw
            nc['server_log_files_after'][filename]['sha256'] = '<VERIFIED_RAW_SERVER_LOG_SHA>'
        case_summaries.append({'case': c['case'], 'eligible_count': len(c['eligible_pool_before']),
                               'returned_counts': [len(x['returned_beliefs']) for x in retrieves],
                               'reader_calls': len(c['reader_calls']), 'ordinary_writes': len(writes),
                               'trace_events': len(events), 'model_requests': len(c['model_requests']),
                               'response_body_sha256': sha(c['actual_response_body'].encode()),
                               'source_error_levels': [e['level'] for e in errors]})
    assert r['final_disk'] == r['cases'][2]['disk'] == r['cases'][3]['disk']
    assert (evidence / 'error-channel/errors.log').read_text() == r['final_disk']['raw_text']
    n['final_disk']['raw_text'] = verify_disk(r['final_disk'], current_error)
    n['final_disk']['raw_sha256'] = '<VERIFIED_RAW_ERROR_LOG_SHA>'
    assert r['server_open_calls'] == [x for c in r['cases'] for x in c['server_open_calls']]
    for filename, entry in last_actual_logs.items():
        assert Path(filename).read_bytes() == entry['raw'].encode()
    # Read the real closed stores through the pinned canonical Reader connection context.
    database_checks = {}
    db_hashes_before = {str(p): sha(p.read_bytes()) for p in evidence.glob('*/data/*.db')}
    for fixture in ('matching', 'empty'):
        folder = evidence / fixture / 'data'
        with Reader(folder / 'beliefs.db').connection() as db:
            eligible = [dict(x) for x in db.execute(SQL)]
            assert eligible == r['cases'][3 if fixture == 'matching' else 1]['eligible_pool_after']
            counts = db.execute('SELECT count(*), sum(paused=0) FROM beliefs').fetchone()
            assert tuple(counts) == ((77, 1) if fixture == 'matching' else (76, 0))
            assert db.execute('SELECT count(*) FROM belief_edges').fetchone()[0] == 0
            if fixture == 'matching':
                assert dict(db.execute('SELECT * FROM beliefs WHERE id=77').fetchone()) == r['cases'][3]['target_row_after']
        with Reader(folder / 'conversations.db').connection() as db:
            messages = [dict(x) for x in db.execute('SELECT id, session_id, role, content, register, timestamp, tool_used FROM messages ORDER BY id')]
            expected = [row for c in r['cases'] if c['fixture'] == fixture for row in c['messages']]
            assert messages == expected
        database_checks[fixture] = {'total_beliefs': counts[0], 'eligible_beliefs': len(eligible), 'stored_messages': len(messages)}
    assert {str(p): sha(p.read_bytes()) for p in evidence.glob('*/data/*.db')} == db_hashes_before
    p = projection(r)
    assert p == r['semantic_comparison']['projection'] and sha(canonical(p)) == SEMANTIC == r['semantic_comparison']['sha256']
    normalized[who] = paths(n, runtime, evidence)
    summaries[who] = {'receipt_path': str(receipt_path), 'receipt_sha256': sha(receipt_path.read_bytes()),
                      'runtime_path': str(runtime), 'runtime_snapshot_sha256': sha(canonical(snap)),
                      'runtime_entries': len(snap), 'cases': case_summaries,
                      'database_post_cleanup_checks': database_checks,
                      'explicit_projection_recomputed_sha256': sha(canonical(p))}

# Only the worktree .git pointer differs among the complete runtime inventories.
base_snapshot = snapshots['author']
for who in ('independent', 'root'):
    assert set(snapshots[who]) == set(base_snapshot)
    assert [k for k in base_snapshot if base_snapshot[k] != snapshots[who][k]] == ['.git']
    assert len({str(CONFIGS[w][1]) for w in CONFIGS}) == 3
    assert differences(normalized['author'], normalized[who]) == []
raw_diffs = {}
for who in ('independent', 'root'):
    aa = paths(all_receipts['author'], CONFIGS['author'][1], CONFIGS['author'][2])
    bb = paths(all_receipts[who], CONFIGS[who][1], CONFIGS[who][2])
    ds = differences(aa, bb)
    assert len(ds) == 325
    raw_diffs[who] = {'different_leaf_count_after_literal_root_remapping': len(ds),
                     'paths': [x[0] for x in ds],
                     'groups': dict(collections.Counter(re.sub(r'\[\d+\]', '[]', x[0]) for x in ds))}
    assert [c['model_requests'] for c in all_receipts['author']['cases']] == [c['model_requests'] for c in all_receipts[who]['cases']]
external_before = json.loads((OUT / 'outside-log-before.json').read_text())
external_after = {s: {'exists': Path(s).exists(), 'symlink_target': os.readlink(s) if Path(s).is_symlink() else None,
                     'sha256': sha(Path(s).read_bytes()) if Path(s).is_file() else None} for s in external_before}
assert external_before == external_after
assert snapshot(CONFIGS['independent'][1]) == snapshots['independent']
refusals = json.loads((OUT / 'output-refusals.results.json').read_text())
assert refusals['all_controls_passed'] and len(refusals['cases']) == 3
normalized_sha = {k: sha(canonical(v)) for k, v in normalized.items()}
assert len(set(normalized_sha.values())) == 1
report = {
    'review_status': 'passed_no_blocker',
    'frozen_script_sha256': SCRIPT_SHA, 'frozen_helper_sha256': constants['HELPER_SHA'],
    'reviewer_program_sha256': sha(Path(__file__).read_bytes()),
    'review_scope': 'V2 audit rerun only: complete raw receipts, stored bytes and closed canonical databases through exact505 substrate.Reader. The main fixture and three refusal controls are not rerun; their unchanged retained evidence is validated. No author fixture code is imported.',
    'audit_version': 2,
    'canonical_reader_dependency': {'runtime_head': HEAD, 'runtime_path': str(CANONICAL_RUNTIME), 'source_pins': canonical_source_pins, 'entry_point': 'substrate.Reader.connection', 'read_only_mode': True, 'closed_db_file_bytes_unchanged': True},
    'superseded_audit': {'program_sha256': '932892bdac815dafe17c20a32c320d8e51f6355304bcb92f54d65dfe188f3305', 'receipt_sha256': '5704c490fea2b8aec153766d1071238568d57237873873f996fdd84a436927f1', 'preserved_privately_byte_unchanged': True, 'reason': 'The repository architecture gate rejected the historical validator direct database-module import outside substrate. V2 uses the exact505 canonical Reader; no allowlist or import-spelling workaround.'},
    'runs': summaries,
    'full_receipt_comparison': {
        'scope': 'Every field is compared after explicit literal runtime/evidence-root remapping and the validated replacements listed below. Raw receipts remain unchanged. This is distinct from the narrower author semantic projection.',
        'raw_differences': raw_diffs, 'normalized_full_receipt_sha256': normalized_sha,
        'remaining_stable_differences': [],
        'replacements': [
            'Exact runtime/evidence directory prefixes in strings and dictionary keys; actual receipts and locations verified.',
            'Runtime before/after inventory hashes, independently recomputed from all 1101 current entries; before==after in each receipt, independent before snapshot exact; between worktrees the only inventory difference is the .git pointer file.',
            'Trace UUID4 event/trace IDs replaced by case-local sequence labels, parent IDs mapped consistently after uniqueness, within-trace resolution and strict ancestry-order checks. Trace timestamps replaced after finite, ordered checks. Event metadata and graph structure remain compared.',
            'Raw trace hash replaced only after matching actual JSONL bytes/hash and every parsed event to retained trace_events; duplicated candidate events independently matched.',
            'Error-event integer timestamps checked against each trace interval; traceback remains exact apart from the runtime prefix. Local disk log prefix parsed and correlated with the error timestamp; complete error message/traceback equality and disk raw SHA verified.',
            'Server logs: only EC JSON ts numbers, focal/working-memory bracket clock prefixes, and prompt-log Chat-at numeric time are replaced. All other log characters/parsed fields remain compared. Every raw hash is verified; cumulative snapshots are prefix checked; final raw files agree. Complete prompt-log user/voice payload is bound to captured model request.',
            'Eight AppState close monotonic timing leaves across the two fixtures replaced after finite/nonnegative checks, deadline-start=12s and elapsed+remaining=12s; all success/errors/alive/deadline fields remain exact.'
        ],
        'corresponding_full_model_requests_equal_across_all_three_runs': True,
        'healthy_empty_vs_failure_complete_turn_equality_claimed': False,
    },
    'output_refusals': {'path': str(OUT / 'output-refusals.results.json'), 'sha256': sha((OUT / 'output-refusals.results.json').read_bytes()), 'controls': len(refusals['cases']), 'all_passed': True},
    'external_paths': {'before_snapshot': str(OUT / 'outside-log-before.json'), 'count': len(external_before), 'unchanged_after_run_and_refusals': external_before == external_after, 'scope': 'The 14 statically named server paths inspected include /tmp/nex5.pid; this is not a universal host-I/O audit.'},
    'distinctions': [
        'Healthy empty means zero eligible rows; 76 paused seed rows remain. Matching fixture has those seeds plus row77.',
        'Matching/failure/restoration share a canonical Reader and DB; ordinary retrievals are retained and produce use_count0→2→4→6. The auxiliary fault is before one exact delegated read, not an observed SQLite outage.',
        'Equal actual ToolResults/tool blocks/attribution do not imply equal full turns. The failure retains ordinary matching belief context and a retrieval ERROR; healthy empty does not.',
        'All-level ring has one tools INFO per case and one extra retrieval ERROR only in the fault case. The disk sink retains the ERROR only.',
        'Named socket/model-load guards and runtime/known-path inventory checks have bounded scope. Fixed model response, no live adoption or native GUI claim.',
        'Source trace classifies these events as L3 implemented with fixture context; trace existence is not a model-adoption or verified-gate claim.',
    ],
}
destination = OUT / 'independent-review-v2.json'
with destination.open('x', encoding='utf-8') as handle:
    json.dump(report, handle, ensure_ascii=False, indent=2)
    handle.write('\n')
print(json.dumps({'output': str(destination), 'sha256': sha(destination.read_bytes()),
                  'raw_different_leaves_per_comparison': [len(raw_diffs[x]['paths']) for x in ('independent', 'root')],
                  'semantic_sha256': SEMANTIC, 'normalized_full_sha256': normalized_sha['author']}))
