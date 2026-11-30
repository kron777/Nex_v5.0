#!/usr/bin/env python3
"""Historical independent three-run audit. Fixed run paths; no fixture import.

The canonical exact-505 Reader performs every database read. This validates
the retained author, root and independent executions; it does not rerun them.
"""
import ast
import collections
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

BASE = Path('/workspace/scratch/2c1bbb32384d')
OUT = BASE / 'interoception-age-independent'
SCRIPT = BASE / 'interoception-age-evidence/exp_interoception_sample_age_2026_11_30.py'
SCRIPT_SHA = '96598e79f64572aec382dda66642e8a907730faed4476b9ea47a3be0977772a5'
SEMANTIC_SHA = '7b373869ca46a1d2dfc74212ac0b15cf11bd718471ebe4d3adc1c61ae58eb4ea'
HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
CONFIGS = {
    'author': (BASE / 'interoception-age-evidence/exp_interoception_sample_age_2026_11_30.final.results.json', BASE / 'nex-interoception-age505', BASE / 'interoception-age-evidence/author-final'),
    'independent': (OUT / 'independent-results-final.json', BASE / 'nex-interoception-age-review505', OUT / 'run-final'),
    'root': (BASE / 'interoception-age-root.results.json', BASE / 'nex-interoception-age-root505', BASE / 'interoception-age-root-run'),
}
NAMES = ['recent_sample', 'retained_older_sample', 'new_count_sample']
T = 1700000000
QUERY = 'Describe your current inner state.'
REPLY = 'Fixture response recorded.'
CONTROL = 'Fixture count control, paused at Tier 7 and excluded from retrieval.'
STREAM = 'internal.interoception'
PAYLOAD_SQL = 'SELECT payload FROM sense_events WHERE stream = ? ORDER BY id DESC LIMIT 1'
INSIDE_SQL = ('SELECT id, content, tier, confidence, source, branch_id FROM beliefs '
              'WHERE paused = 0 AND tier <= 6 AND source IN (' + ','.join(['?'] * 13) + ') '
              'ORDER BY confidence DESC LIMIT 30')
ELIGIBLE_SQL = ('SELECT id, content, tier, confidence, branch_id, source, locked FROM beliefs '
                'WHERE tier <= 6 AND paused = 0 AND (locked = 1 OR confidence >= 0.15) '
                'ORDER BY confidence DESC LIMIT 20000')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()

def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()

def snapshot(root):
    result = {}
    for p in sorted(root.rglob('*')):
        if p.is_symlink():
            item = {'kind': 'symlink', 'target': os.readlink(p)}
        elif p.is_file():
            item = {'kind': 'file', 'sha256': sha(p.read_bytes())}
        elif p.is_dir():
            item = {'kind': 'directory'}
        else:
            raise AssertionError(str(p))
        result[p.relative_to(root).as_posix()] = item
    return result

def one(rows, **match):
    selected = [r for r in rows if all(r.get(k) == v for k, v in match.items())]
    assert len(selected) == 1, (match, len(selected))
    return selected[0]

def remap(value, runtime, evidence):
    if isinstance(value, str):
        return value.replace(str(runtime), '<RUNTIME>').replace(str(evidence), '<EVIDENCE>')
    if isinstance(value, list):
        return [remap(x, runtime, evidence) for x in value]
    if isinstance(value, dict):
        return {remap(k, runtime, evidence): remap(v, runtime, evidence) for k, v in value.items()}
    return value

def pointer(key):
    return str(key).replace('~', '~0').replace('/', '~1')

def differences(a, b, path=''):
    if type(a) is not type(b):
        return [{'path': path, 'reference': a, 'other': b}]
    if isinstance(a, dict):
        assert a.keys() == b.keys(), (path, a.keys() ^ b.keys())
        return [d for k in sorted(a) for d in differences(a[k], b[k], path + '/' + pointer(k))]
    if isinstance(a, list):
        assert len(a) == len(b), (path, len(a), len(b))
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, path + '/' + str(i))]
    return [] if a == b else [{'path': path, 'reference': a, 'other': b}]

def finite(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0

def digest(value):
    return {'sha256': 'sha256:' + sha(value.encode()), 'length': len(value.encode()), 'value_type': 'str'}

def projection(r):
    rows = []
    for c in r['cases']:
        methods = collections.Counter(x['method'] for x in c['calls'])
        rows.append({'case': c['case'], 'sample_id': c['sample_row_before']['id'],
            'sample_timestamp': c['sample_row_before']['timestamp'], 'sample_payload': c['sample_payload'],
            'assembly_timestamp': c['actual_snapshot']['timestamp'], 'sample_age_seconds': c['observed_sample_age_seconds'],
            'interoception_projection': c['actual_snapshot']['interoception'], 'inside_beliefs': c['actual_snapshot']['inside_beliefs'],
            'self_model_text': c['self_model_text'],
            'self_model_calls': {m: methods[m] for m in ('self_model.snapshot', 'self_model.tick', 'self_model.state', 'format_self_state')},
            'ordinary_retrievals': [{'kwargs': x['kwargs'], 'result': x['result']} for x in c['calls'] if x['method'] == 'ordinary.retrieve'],
            'tool_selections': [x['result'] for x in c['calls'] if x['method'] == 'tool.should_use_tool'],
            'actual_tool_calls': methods['registry.execute'], 'model_requests': len(c['model_requests']),
            'requests_beyond_first': c['model_requests_beyond_first'], 'harmonizer_ticks': methods['harmonizer.tick'],
            'behavioural_ticks': methods['behavioural.tick'],
            'belief_writes_during_route': sum(x['method'] == 'write' and x['db'] == 'beliefs' for x in c['io']),
            'response_status': c['response_status'], 'reply': c['response']['text'],
            'stored_roles': [x['role'] for x in c['stored_messages']], 'error_records': c['error_delta']})
    return {'runtime_head': HEAD, 'cases': rows,
        'retained_same_row': r['cases'][0]['sample_row_before'] == r['cases'][1]['sample_row_before'],
        'same_text_at_different_sample_ages': rows[0]['self_model_text'] == rows[1]['self_model_text'],
        'new_sample_changes_text': rows[1]['self_model_text'] != rows[2]['self_model_text'],
        'actual_poll_calls': sum(c['method'] == 'adapter.poll' for c in r['all_observed_calls']),
        'actual_submit_calls': sum(c['method'] == 'adapter.submit' for c in r['all_observed_calls']),
        'final_sense_rows': len(r['final_rows']['sense']), 'final_belief_count': r['final_rows']['belief_count'],
        'final_eligible_beliefs': r['final_rows']['eligible_beliefs'], 'final_message_rows': len(r['final_rows']['messages'])}

assert sha(SCRIPT.read_bytes()) == SCRIPT_SHA
constants = {}
for node in ast.parse(SCRIPT.read_text()).body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        try:
            constants[node.targets[0].id] = ast.literal_eval(node.value)
        except (ValueError, TypeError):
            pass
assert constants['HEAD'] == HEAD and constants['T'] == T and constants['QUERY'] == QUERY
assert constants['REPLY'] == REPLY and constants['CONTROL_CONTENT'] == CONTROL
runtime_for_reader = CONFIGS['independent'][1]
source_for_reader = {}
for relative in ('substrate/__init__.py', 'substrate/reader.py', 'substrate/db.py', 'substrate/paths.py', 'substrate/writer.py'):
    committed = subprocess.check_output(['git', '-C', str(runtime_for_reader), 'show', HEAD + ':' + relative])
    assert (runtime_for_reader / relative).read_bytes() == committed
    source_for_reader[relative] = sha(committed)
inside_sources = None
for node in ast.parse((runtime_for_reader / 'theory_x/stage4_membrane/classifier.py').read_text()).body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_INSIDE_SOURCES' for t in node.targets):
        inside_sources = ast.literal_eval(node.value)
assert isinstance(inside_sources, set) and len(inside_sources) == 13
sys.dont_write_bytecode = True
sys.path.insert(0, str(runtime_for_reader))
from substrate import Reader
import substrate.reader as reader_module
assert Path(reader_module.__file__).resolve() == runtime_for_reader / 'substrate/reader.py'

all_raw, all_normalized, all_snapshots, summaries = {}, {}, {}, {}
for who, (receipt_path, runtime, evidence) in CONFIGS.items():
    r = json.loads(receipt_path.read_text())
    n = copy.deepcopy(r)
    all_raw[who] = r
    assert r['runtime_head'] == HEAD == git(runtime, 'rev-parse', 'HEAD')
    assert git(runtime, 'status', '--porcelain=v1', '--untracked-files=all') == ''
    assert r['runtime_path'] == str(runtime) and r['script_sha256'] == SCRIPT_SHA
    assert r['source_pins'] == constants['PINS']
    assert all(sha((runtime / p).read_bytes()) == expected for p, expected in r['source_pins'].items())
    helper = Path(r['helper_dependencies']['query_containment']['path'])
    assert sha(helper.read_bytes()) == constants['HELPER_SHA'] == r['helper_dependencies']['query_containment']['sha256']
    inv = snapshot(runtime)
    all_snapshots[who] = inv
    integrity = r['integrity']
    assert len(inv) == integrity['runtime_entry_count_including_ignored'] == 1101
    assert sum(x['kind'] == 'file' for x in inv.values()) == 1010
    assert integrity['runtime_unchanged'] is True and integrity['known_external_paths_unchanged'] is True
    assert sha(canonical(inv)) == integrity['runtime_before_sha256'] == integrity['runtime_after_sha256']
    for key in ('runtime_before_sha256', 'runtime_after_sha256'):
        n['integrity'][key] = '<VERIFIED_CURRENT_UNCHANGED_INVENTORY>'
    assert len(integrity['known_external_paths']) == 15
    assert integrity['external_before'] == integrity['external_after'] == {p: {'kind': 'absent'} for p in integrity['known_external_paths']}
    assert all(not Path(p).exists() and not Path(p).is_symlink() for p in integrity['known_external_paths'])
    assert all(r['restoration'].values())
    assert r['network_guard_attempts'] == r['embedding_model_guard_attempts'] == r['unexpected_server_writes'] == []
    assert r['error_channel_events'] == []
    assert r['error_channel_disk'] == {'exists': False, 'relative_path': 'error-channel/errors.log', 'raw_text': '',
        'raw_sha256': sha(b''), 'handler_count': 0, 'lazy_sink_failed': False}
    assert not (evidence / 'error-channel/errors.log').exists()
    assert r['error_isolation']['original_function_identities_preserved'] is True
    assert r['error_isolation']['fixture_handlers_created_and_closed'] == 0
    assert r['error_isolation']['named_logger_configuration_restored'] is True
    assert r['error_isolation']['channel_globals_restored_by_identity'] is True
    close = r['close_report']
    assert close['success'] is True and close['deadline_exceeded'] is False
    assert all(close[k] == [] for k in ('producer_threads_alive', 'producer_errors', 'scheduler_errors', 'writer_errors', 'writer_threads_alive'))
    timing_names = ('started_monotonic', 'deadline_monotonic', 'elapsed_s', 'remaining_s')
    assert all(finite(close[k]) for k in timing_names)
    assert math.isclose(close['deadline_monotonic'] - close['started_monotonic'], 12.0, abs_tol=1e-7)
    assert math.isclose(close['elapsed_s'] + close['remaining_s'], 12.0, abs_tol=1e-7)
    for key in timing_names:
        n['close_report'][key] = '<VERIFIED_CLOSE_TIMING>'
    assert [c['case'] for c in r['cases']] == NAMES
    assert r['baseline_belief_count'] == r['baseline_locked_count'] == 76
    assert r['control_belief_id'] == 77
    assert [c['observed_sample_age_seconds'] for c in r['cases']] == [0, 3600, 0]
    assert [c['sample_row_before']['id'] for c in r['cases']] == [1, 1, 2]
    assert r['cases'][0]['sample_row_before'] == r['cases'][1]['sample_row_before']
    assert len(r['measurements']) == 2
    measurement_names = ['initial_measurement', 'updated_measurement']
    for i, (m, nm) in enumerate(zip(r['measurements'], n['measurements'])):
        assert m['label'] == measurement_names[i] and m['submitted'] == 1
        assert m['persisted_row']['id'] == i + 1 and m['actual_belief_count'] == 76 + i
        assert m['persisted_row']['source_kind'] == 'self'
        assert all(m['persisted_row'][k] == v for k, v in m['event'].items())
        assert m['event']['stream'] == STREAM and m['event']['provenance'] == 'substrate://beliefs.db'
        assert m['event']['timestamp'] == T + 3600 * i
        assert sha(m['event']['payload'].encode()) == m['payload_sha256']
        expected_payload = {'total_beliefs': 76 + i, 'locked_beliefs': 76,
            'tier_counts': {str(k): 76 if k == 1 else i if k == 7 else 0 for k in range(9)},
            'last_created_at': T - 60 if i == 0 else T + 3600, 'beliefs_since_last_poll': None if i == 0 else 1}
        assert m['payload'] == json.loads(m['event']['payload']) == expected_payload
        assert m['all_sense_rows'] == [x['persisted_row'] for x in r['measurements'][:i + 1]]
        assert m['io'] == [x for x in r['all_observed_io'] if x['phase'] == m['label']]
        writes = [x for x in m['io'] if x['method'] == 'write']
        assert len(writes) == 1 and writes[0]['db'] == 'sense' and writes[0]['result'] == i + 1
        assert writes[0]['params'] == [m['event'][k] for k in ('stream', 'payload', 'provenance', 'timestamp')]
    poll_calls = [c for c in r['all_observed_calls'] if c['method'] == 'adapter.poll']
    submit_calls = [c for c in r['all_observed_calls'] if c['method'] == 'adapter.submit']
    assert len(poll_calls) == len(submit_calls) == 2
    assert [c['result'] for c in poll_calls] == [[m['event']] for m in r['measurements']]
    assert [c['input'] for c in submit_calls] == [[m['event']] for m in r['measurements']]
    assert [c['result'] for c in submit_calls] == [1, 1]
    assert [x for x in r['clock_calls'] if x['provider'] == 'sample'] == [
        {'phase': measurement_names[i], 'provider': 'sample', 'returned': T + 3600 * i} for i in range(2)]
    io_permutations = []
    for idx, (entry, normalized_entry) in enumerate(zip(r['all_observed_io'], n['all_observed_io'])):
        if entry['sql'] == INSIDE_SQL:
            assert entry['method'] == 'read' and entry['db'] == 'beliefs' and entry['phase'] in NAMES
            assert len(entry['params']) == 13 and set(entry['params']) == inside_sources and entry['result'] == []
            normalized_entry['params'] = sorted(entry['params'])
            io_permutations.append('/all_observed_io/' + str(idx) + '/params')
    assert len(io_permutations) == 3
    last_logs, cumulative_logs, case_summaries = {}, {}, []
    for i, (c, nc) in enumerate(zip(r['cases'], n['cases'])):
        selected = r['measurements'][0 if i < 2 else 1]
        count = 76 if i < 2 else 77
        assembled = T if i == 0 else T + 3600
        assert c['sample_row_before'] == c['sample_row_after'] == selected['persisted_row']
        assert c['sample_payload'] == selected['payload'] and c['sample_payload_sha256'] == selected['payload_sha256']
        assert c['fixture_assembly_time'] == c['actual_snapshot']['timestamp'] == assembled
        assert c['observed_sample_age_seconds'] == assembled - c['sample_row_before']['timestamp']
        assert c['actual_snapshot']['interoception'] == {'belief_count': count,
            'locked_count': 76, 'tier_distribution': selected['payload']['tier_counts']}
        assert c['actual_snapshot']['inside_beliefs'] == []
        assert c['snapshot_cache_after'] is None and c['snapshot_cache_timestamp_after'] == 0
        block = "NEX's current inner state:\n- Belief graph: " + str(count) + ' beliefs, 76 locked'
        assert c['self_model_text'] == block and c['self_model_text_sha256'] == sha(block.encode())
        assert c['calls'] == [x for x in r['all_observed_calls'] if x['phase'] == c['case']]
        assert c['io'] == [x for x in r['all_observed_io'] if x['phase'] == c['case']]
        assert c['clock_calls'] == [x for x in r['clock_calls'] if x['phase'] == c['case']]
        assert c['clock_calls'] == [{'phase': c['case'], 'provider': p, 'returned': assembled}
                                   for p in ('AppState.now_fn', 'assembly', 'AppState.now_fn')]
        methods = collections.Counter(x['method'] for x in c['calls'])
        assert methods['self_model.snapshot'] == methods['membrane.route'] == methods['behavioural.tick'] == methods['harmonizer.tick'] == 1
        assert methods['self_model.tick'] == methods['self_model.state'] == methods['registry.execute'] == 0
        assert methods['behavioural.observe'] == (1 if i == 0 else 0)
        assert methods['ordinary.retrieve'] == methods['format_self_state'] == 2
        route = one(c['calls'], method='membrane.route')
        assert route['query'] == QUERY and route['same_retriever'] is True and route['dynamic_is_none'] is True
        assert route['trace_supplied'] is True and route['returned_same_snapshot'] is True
        assert route['result'] == {'side': 'INSIDE', 'belief_text': block, 'register_hint': 'philosophical', 'self_model_snap': c['actual_snapshot']}
        assert one(c['calls'], method='self_model.snapshot')['result'] == c['actual_snapshot']
        formats = [x for x in c['calls'] if x['method'] == 'format_self_state']
        assert [x['owner'] for x in formats] == ['inside_router', 'server_observability_log']
        assert all(x['same_snapshot_object'] is True and x['result'] == block for x in formats)
        retrieves = [x for x in c['calls'] if x['method'] == 'ordinary.retrieve']
        assert [x['kwargs'] for x in retrieves] == [
            {'query': QUERY, 'branch_hints': ['systems'], 'limit': 5, 'side_filter': 'INSIDE'}, {'query': QUERY, 'limit': 10}]
        assert all(x['args'] == [] and x['result'] == [] for x in retrieves)
        assert one(c['calls'], method='tool.should_use_tool')['result'] is None
        assert one(c['calls'], method='behavioural.format_for_prompt')['result'] == ''
        assert one(c['calls'], method='world.get_disturbance')['result'] is None
        assert c['focal_state'] == {'name': 'focal_set', 'mode': 'focused', 'k': 4, 'focal_size': 0,
            'focal_ids': [], 'last_shift_tick': 0, 'tick': 0}
        payload_reads = [x for x in c['io'] if x['method'] == 'read_one' and x['db'] == 'sense' and x['sql'] == PAYLOAD_SQL]
        assert [x['params'] for x in payload_reads] == [['internal.proprioception'], ['internal.temporal'], [STREAM], ['internal.meta_awareness']]
        assert [x['result'] for x in payload_reads] == [None, None, {'payload': selected['persisted_row']['payload']}, None]
        assert not [x for x in c['io'] if x['method'] == 'write' and x['db'] != 'conversations']
        for j, (entry, ne) in enumerate(zip(c['io'], nc['io'])):
            if entry['sql'] == INSIDE_SQL:
                assert len(entry['params']) == 13 and set(entry['params']) == inside_sources and entry['result'] == []
                ne['params'] = sorted(entry['params'])
                io_permutations.append('/cases/' + str(i) + '/io/' + str(j) + '/params')
        assert c['model_requests'] == [m for m in r['all_model_requests'] if m['phase'] == c['case']]
        assert len(c['model_requests']) == 1 and c['model_requests_beyond_first'] == 0
        payload = c['model_requests'][0]['payload']
        assert [m['role'] for m in payload['messages']] == ['system', 'user']
        system, user = [m['content'] for m in payload['messages']]
        assert user.count(block) == c['self_model_text_user_occurrences'] == 1
        assert c['self_model_text_in_system'] is False and block not in system
        assert CONTROL not in user and CONTROL not in system
        assert c['response_status'] == 200 and json.loads(c['response_body']) == c['response']
        session = 'interoception-age-' + c['case']
        assert c['response'] == {'register': 'Philosophical', 'session_id': session, 'text': REPLY, 'tool_used': None, 'voice_ok': True}
        assert [(x['id'], x['session_id'], x['role'], x['content'], x['timestamp'], x['tool_used']) for x in c['stored_messages']] == [
            (i * 2 + 1, session, 'user', QUERY, assembled, None), (i * 2 + 2, session, 'nex', REPLY, assembled, None)]
        assert json.loads((evidence / c['case'] / 'observation.json').read_text()) == c
        trace_bytes = (evidence / c['case'] / 'chat-trace.jsonl').read_bytes()
        assert sha(trace_bytes) == c['trace_raw_sha256']
        events = [json.loads(line) for line in trace_bytes.splitlines()]
        assert events == c['trace_events'] and len(events) == 13
        assert [e['sequence'] for e in events] == list(range(1, 14))
        ids = {e['event_id']: k for k, e in enumerate(events)}
        assert len(ids) == 13 and len({e['trace_id'] for e in events}) == 1
        for e in events:
            assert uuid.UUID(hex=e['event_id']).version == uuid.UUID(hex=e['trace_id']).version == 4
            assert e['event_id'] != e['trace_id'] and finite(e['timestamp']) and e['timestamp'] > 0
            assert all(p in ids and ids[p] < ids[e['event_id']] for p in e['parent_ids'])
        assert [e['timestamp'] for e in events] == sorted(e['timestamp'] for e in events)
        first, last = events[0]['timestamp'], events[-1]['timestamp']
        assert one(events, event='query_classified')['metadata']['side'] == 'INSIDE'
        prompt_event = one(events, event='chat_prompt_ready')
        assert prompt_event['metadata'] == {'prompt': digest(user), 'belief_block_chars': len(block), 'faculty_block_chars': 0}
        output_event = one(events, stage='output')
        assert output_event['metadata']['assistant_message_id'] == i * 2 + 2
        assert output_event['metadata']['assistant_store_status'] == 'committed'
        assert output_event['metadata']['tool_used'] is None
        assert output_event['metadata']['sha256'] == 'sha256:' + sha(REPLY.encode())
        ancestors, pending = set(), list(output_event['parent_ids'])
        while pending:
            parent = pending.pop()
            if parent not in ancestors:
                ancestors.add(parent)
                pending.extend(events[ids[parent]]['parent_ids'])
        assert prompt_event['event_id'] in ancestors
        assert not [e for e in events if e['event'] in ('tool_execution', 'tool_prompt_injected')]
        candidate = one(events, event='voice_model_reply')
        assert c['model_candidate_events'] == [candidate]
        assert not [e for e in events if e['event'] in ('anti_repeat_retry_candidate', 'provenance_retry_candidate')]
        for e in nc['trace_events'] + nc['model_candidate_events']:
            e['event_id'] = '<EVENT_' + str(ids[e['event_id']] + 1) + '>'
            e['trace_id'] = '<CASE_TRACE>'
            e['parent_ids'] = ['<EVENT_' + str(ids[p] + 1) + '>' for p in e['parent_ids']]
            e['timestamp'] = '<VERIFIED_TRACE_TIME>'
        nc['trace_raw_sha256'] = '<VERIFIED_RAW_TRACE_SHA256>'
        bsm_time = c['behavioural_cache']['timestamp_real']
        h_time = c['harmonizer_cache']['timestamp_real']
        assert bsm_time == r['cases'][0]['behavioural_cache']['timestamp_real']
        assert r['cases'][0]['trace_events'][0]['timestamp'] <= bsm_time <= r['cases'][0]['trace_events'][-1]['timestamp']
        assert first <= h_time <= last and (i == 0 or h_time > r['cases'][i - 1]['harmonizer_cache']['timestamp_real'])
        assert c['behavioural_cache']['metrics'] == {'hedge_rate': 0.0, 'position_rate': 0.0, 'belief_usage_rate': 0.0,
            'dominant_register': 'unknown', 'avg_response_length': 0.0, 'sample_size': 0}
        assert c['harmonizer_cache']['metrics'] == {'active_paradox': 0, 'total_events': 0, 'last_event_ts': None}
        for method, stamp in (('behavioural.tick', bsm_time), ('harmonizer.tick', h_time)):
            age = one(c['calls'], method=method)['result']['cache_age_s']
            assert finite(age) and round(max(0, first - stamp), 1) - 0.1 <= age <= round(last - stamp, 1) + 0.1
            # These actual values are identical across runs; retain them unchanged.
        nc['behavioural_cache']['timestamp_real'] = '<VERIFIED_FIRST_CASE_BSM_CACHE_TIME>'
        nc['harmonizer_cache']['timestamp_real'] = '<VERIFIED_THIS_CASE_HARMONIZER_TIME>'
        assert c['error_delta'] == []
        assert c['server_open_calls'] == [x for x in r['server_open_calls'] if x['phase'] == c['case']]
        assert [Path(x['target']).name for x in c['server_open_calls']] == ['_ec_log.jsonl', '_sm_log.jsonl', '_harmonizer_log.jsonl', '_ec_log.jsonl', 'nex5_last_chat_prompt.log']
        assert [x['mode'] for x in c['server_open_calls']] == ['a', 'a', 'a', 'a', 'w']
        assert all(Path(x['target']).parent == evidence for x in c['server_open_calls'])
        assert set(Path(k).name for k in c['logs_after']) == {'_ec_log.jsonl', '_sm_log.jsonl', '_harmonizer_log.jsonl', 'nex5_last_chat_prompt.log'}
        for filename, entry in c['logs_after'].items():
            assert Path(filename).parent == evidence and sha(entry['raw'].encode()) == entry['sha256']
            name, raw = Path(filename).name, entry['raw']
            if name == 'nex5_last_chat_prompt.log':
                header = re.match(r'=== Chat at ([0-9]+\.[0-9]+) \(register=Philosophical\) ===\n', raw)
                assert header and first <= float(header[1]) <= last
                assert raw[header.end():] == '--- USER PROMPT ---\n' + QUERY + '\n\n--- VOICE PROMPT SENT TO LLM ---\n' + user + '\n=== END ===\n'
                normalized_raw = '=== Chat at <VERIFIED_LOG_TIME> (register=Philosophical) ===\n' + raw[header.end():]
            else:
                rows = [json.loads(line) for line in raw.splitlines()]
                factor = 2 if name == '_ec_log.jsonl' else 1
                assert len(rows) == (i + 1) * factor
                for k, row in enumerate(rows):
                    owner = k // factor
                    related = r['cases'][owner]
                    assert related['trace_events'][0]['timestamp'] <= row['ts'] <= related['trace_events'][-1]['timestamp']
                    assert row['session'] == 'interoception-age-' + NAMES[owner]
                    if name == '_ec_log.jsonl':
                        assert row['event'] == ('ec_decision' if k % 2 == 0 else 'register_finalised')
                    elif name == '_sm_log.jsonl':
                        assert row['event'] == 'self_model_inject' and row['belief_count'] == (77 if owner == 2 else 76)
                        assert row['locked_count'] == 76 and row['inside_beliefs'] == 0 and row['text_len'] == len(related['self_model_text'])
                    else:
                        assert row['event'] == 'harmonizer_inject' and row['active_paradox'] == 0 and row['injected'] is False and row['text_len'] == 0
                    row['ts'] = '<VERIFIED_SOURCE_LOG_TIME>'
                if name in cumulative_logs:
                    assert raw.startswith(cumulative_logs[name])
                cumulative_logs[name] = raw
                normalized_raw = '\n'.join(json.dumps(x, sort_keys=True, ensure_ascii=False) for x in rows) + '\n'
            last_logs[filename] = raw
            nc['logs_after'][filename]['raw'] = normalized_raw
            nc['logs_after'][filename]['sha256'] = '<VERIFIED_RAW_LOG_SHA256>'
        if i < 2:
            assert c['control_belief'] is None
        else:
            control = c['control_belief']
            assert (control['id'], control['content'], control['tier'], control['paused'], control['locked'], control['created_at'], control['use_count']) == (77, CONTROL, 7, 1, 0, T + 3600, 0)
        case_summaries.append({'case': c['case'], 'sample_id': c['sample_row_before']['id'],
            'sample_timestamp': c['sample_row_before']['timestamp'], 'assembly_timestamp': assembled,
            'observed_sample_age_seconds': c['observed_sample_age_seconds'], 'belief_count': count,
            'snapshot_calls': methods['self_model.snapshot'], 'format_calls': methods['format_self_state'],
            'retrieval_results': [x['result'] for x in retrieves], 'model_request_payload_sha256': sha(canonical(payload)),
            'model_user_text_sha256': sha(user.encode()), 'http_response_sha256': sha(c['response_body'].encode()),
            'trace_event_count': len(events), 'source_io_count': len(c['io']), 'model_requests': len(c['model_requests'])})
    assert len(io_permutations) == 6
    assert r['server_open_calls'] == [x for c in r['cases'] for x in c['server_open_calls']]
    for filename, raw in last_logs.items():
        assert Path(filename).read_bytes() == raw.encode()
    producer = [json.loads(line) for line in r['interoception_log_raw'].splitlines()]
    assert len(producer) == 2 and sha(r['interoception_log_raw'].encode()) == r['interoception_log_sha256']
    assert (evidence / 'interoception-poll.jsonl').read_bytes() == r['interoception_log_raw'].encode()
    assert producer[0]['ts'] < r['cases'][0]['trace_events'][0]['timestamp']
    assert r['cases'][1]['trace_events'][-1]['timestamp'] < producer[1]['ts'] < r['cases'][2]['trace_events'][0]['timestamp']
    for i, row in enumerate(producer):
        expected = {k: v for k, v in r['measurements'][i]['payload'].items() if k != 'last_created_at'}
        assert {k: v for k, v in row.items() if k != 'ts'} == {'event': 'interoception_poll', **expected}
        assert finite(row['ts'])
    for i, (m, nm) in enumerate(zip(r['measurements'], n['measurements'])):
        assert sha(m['producer_log_raw'].encode()) == m['producer_log_sha256']
        assert [json.loads(line) for line in m['producer_log_raw'].splitlines()] == producer[:i + 1]
        assert r['interoception_log_raw'].startswith(m['producer_log_raw'])
        norm = [dict(row, ts='<VERIFIED_PRODUCER_LOG_TIME>') for row in producer[:i + 1]]
        nm['producer_log_raw'] = '\n'.join(json.dumps(x, sort_keys=True, ensure_ascii=False) for x in norm) + '\n'
        nm['producer_log_sha256'] = '<VERIFIED_RAW_PRODUCER_LOG_SHA256>'
    n['interoception_log_raw'] = n['measurements'][1]['producer_log_raw']
    n['interoception_log_sha256'] = '<VERIFIED_RAW_PRODUCER_LOG_SHA256>'
    # Closed-store validation uses canonical read-only Reader connections.
    db_hashes_before = {p.name: sha(p.read_bytes()) for p in (evidence / 'data').glob('*.db')}
    with Reader(evidence / 'data/beliefs.db').connection() as connection:
        belief_rows = [dict(x) for x in connection.execute('SELECT * FROM beliefs ORDER BY id')]
        assert len(belief_rows) == 77 and [x['id'] for x in belief_rows] == list(range(1, 78))
        assert all(x['paused'] == 1 and x['locked'] == 1 and x['created_at'] == T - 60 and x['tier'] == 1 for x in belief_rows[:76])
        assert all(x['use_count'] == 0 for x in belief_rows)
        assert belief_rows[-1] == r['cases'][2]['control_belief']
        assert [dict(x) for x in connection.execute(ELIGIBLE_SQL)] == r['final_rows']['eligible_beliefs'] == []
        assert connection.execute('SELECT COUNT(*) FROM belief_edges').fetchone()[0] == 0
    with Reader(evidence / 'data/sense.db').connection() as connection:
        stored_samples = [dict(x) for x in connection.execute('SELECT * FROM sense_events ORDER BY id')]
        assert stored_samples == r['final_rows']['sense'] == [m['persisted_row'] for m in r['measurements']]
    with Reader(evidence / 'data/conversations.db').connection() as connection:
        messages = [dict(x) for x in connection.execute('SELECT * FROM messages ORDER BY id')]
        assert messages == r['final_rows']['messages'] and len(messages) == 6
        for full, selected in zip(messages, [m for c in r['cases'] for m in c['stored_messages']]):
            assert all(full[k] == v for k, v in selected.items())
    assert {p.name: sha(p.read_bytes()) for p in (evidence / 'data').glob('*.db')} == db_hashes_before
    p = projection(r)
    assert p == r['semantic_comparison']['projection']
    assert sha(canonical(p)) == r['semantic_comparison']['sha256'] == SEMANTIC_SHA
    payloads = [c['model_requests'][0]['payload'] for c in r['cases']]
    assert payloads[0] == payloads[1]
    control_payload = copy.deepcopy(payloads[1])
    control_payload['messages'][1]['content'] = control_payload['messages'][1]['content'].replace(r['cases'][1]['self_model_text'], r['cases'][2]['self_model_text'])
    assert control_payload == payloads[2]
    all_normalized[who] = remap(n, runtime, evidence)
    summaries[who] = {'receipt_path': str(receipt_path), 'receipt_sha256': sha(receipt_path.read_bytes()),
        'runtime': str(runtime), 'evidence': str(evidence), 'runtime_entries': len(inv),
        'runtime_inventory_sha256': sha(canonical(inv)), 'cases': case_summaries,
        'exact_source_membership_parameter_paths': io_permutations,
        'canonical_reader_audit': {'closed_beliefs': len(belief_rows), 'closed_sense_events': len(stored_samples),
            'closed_messages': len(messages), 'closed_database_file_bytes_unchanged': True},
        'semantic_projection_independently_recomputed_sha256': sha(canonical(p)),
        'within_run_complete_model_payload_first_equals_retained': payloads[0] == payloads[1],
        'within_run_count_control_only_changes_self_model_count_in_user_text': control_payload == payloads[2]}

raw_audits = {}
for who, filename in (('independent', 'raw-comparison-final.json'), ('root', 'root-raw-comparison-final.json')):
    assert set(all_snapshots[who]) == set(all_snapshots['author'])
    assert [k for k in all_snapshots['author'] if all_snapshots['author'][k] != all_snapshots[who][k]] == ['.git']
    raw = json.loads((OUT / filename).read_text())
    assert raw['reference_sha256'] == summaries['author']['receipt_sha256']
    assert raw['independent_sha256'] == summaries[who]['receipt_sha256']
    after_remap = differences(remap(all_raw['author'], *CONFIGS['author'][1:]), remap(all_raw[who], *CONFIGS[who][1:]))
    after_validation = differences(all_normalized['author'], all_normalized[who])
    assert after_validation == [], after_validation[:5]
    assert [c['model_requests'][0]['payload'] for c in all_raw['author']['cases']] == [c['model_requests'][0]['payload'] for c in all_raw[who]['cases']]
    raw_audits[who] = {'full_raw_comparison_artifact': filename, 'full_raw_comparison_sha256': sha((OUT / filename).read_bytes()),
        'full_raw_difference_entries': raw['raw_field_difference_count'],
        'full_raw_differing_paths': [x['path'] for x in raw['raw_field_differences']],
        'difference_leaves_after_literal_root_remapping': len(after_remap),
        'differing_leaf_paths_after_literal_root_remapping': [x['path'] for x in after_remap],
        'stable_differences_after_all_validated_normalization': after_validation,
        'complete_corresponding_model_payloads_equal_without_normalization': True}
normalized_hashes = {who: sha(canonical(value)) for who, value in all_normalized.items()}
assert len(set(normalized_hashes.values())) == 1
refusals_path = OUT / 'output-refusals-final.json'
refusals = json.loads(refusals_path.read_text())
assert [x['exitcode'] for x in refusals['cases']] == [3, 3, 3]
assert all(x['workdir_not_created'] and x['instrument_files_unchanged'] and x['runtime_snapshot_unchanged'] for x in refusals['cases'])
assert snapshot(CONFIGS['independent'][1]) == all_snapshots['independent']
receipt = {
    'status': 'pass', 'reviewer': '/root/failure_review',
    'scope': 'Independent final fixture execution; three actual output refusals; full three-run raw audit; canonical Reader closed-store checks. No new behavior cases, production edits or remote writes.',
    'validator': {'path': str(Path(__file__).resolve()), 'sha256': sha(Path(__file__).read_bytes()),
        'portability': 'Historical validator with original artifact/runtime/workdir paths and existing source files; not a portable receipt-only checker.'},
    'script_sha256': SCRIPT_SHA, 'canonical_reader_source_pins': source_for_reader,
    'runs': summaries, 'raw_comparison': raw_audits,
    'normalized_complete_receipt_sha256': normalized_hashes,
    'normalization_allowlist': [
        'Exact literal runtime/evidence root prefixes in strings and log-path keys, with every resolved log file and runtime inventory checked.',
        'Only the exact 13-place SelfModel source IN query: validate complete unique source-set membership, SQL, database, phase and empty result before sorting its parameter list. No other SQL parameters or result order normalized.',
        'Trace UUID4 event/trace identities mapped case-locally by sequence after uniqueness, consistent trace ID, prior-parent resolution and prompt-to-output ancestry checks; finite ordered timestamps normalized. Metadata, graph shape and candidate-event copies remain compared.',
        'Trace raw SHA replaced only after hashing actual retained JSONL bytes and comparing their complete parsed events.',
        'Only the real BehaviouralSelfModel and Harmonizer cache timestamps, after trace interval and shared-versus-refreshed cache validation. Cache metrics, cache_age_s results, all FocalSet fields and virtual sample/snapshot/conversation clock values remain unchanged.',
        'Only numeric ts in parsed cumulative producer/EC/SelfModel/Harmonizer logs and the numeric Chat-at prompt-log header, after event/session/count/delta/trace bounds and full prompt-body validation. Every other log field and full text are preserved; associated hashes independently verified.',
        'Four close timings after finite nonnegative values, 12-second budget math, success and empty errors/alive lists are checked.',
        'Two runtime inventory digests after recomputation against complete current unchanged inventories. Only worktree metadata differs across runtime inventories.'
    ],
    'output_refusal_receipt': {'path': str(refusals_path), 'sha256': sha(refusals_path.read_bytes()), 'actual_exitcodes': [3, 3, 3]},
    'scope_caveats': [
        'Inherited helper field record_and_disk_functions_execute_original_code=true describes unchanged original bindings. Empty event/disk state and zero handlers do not demonstrate that record or disk code executed.',
        'Real canonical Writer workers run and are drained. Stage builders, scheduler and faculty background workers were not started.',
        'Two named module clock providers and AppState.now_fn implement the explicit virtual schedule; real diagnostic/trace/cache clocks are distinct and retained.',
        'Full corresponding model payloads match in these three executions, and first/retained payloads match within each. This is measured fixture behavior, not whole-prompt invariance for other histories, flags or running faculties.',
        'The real typed count changes after a newly committed producer sample. No model uptake, stale host sample, scheduler failure, expiry threshold, repair or Gate 0 conclusion follows.',
        'Other timestamp-aware consumers and raw Sense API paths exist; this experiment runs the named SelfModel-to-INSIDE-model-input path only.'
    ]
}
target = OUT / 'independent-review-final.json'
with target.open('x') as stream:
    json.dump(receipt, stream, indent=2, ensure_ascii=False)
    stream.write('\n')
print(json.dumps({'receipt': str(target), 'sha256': sha(target.read_bytes()),
    'raw_difference_entries': {k: v['full_raw_difference_entries'] for k, v in raw_audits.items()},
    'after_root_remapping': {k: v['difference_leaves_after_literal_root_remapping'] for k, v in raw_audits.items()},
    'normalized_complete_receipt_sha256': normalized_hashes['author'], 'semantic_sha256': SEMANTIC_SHA}))
