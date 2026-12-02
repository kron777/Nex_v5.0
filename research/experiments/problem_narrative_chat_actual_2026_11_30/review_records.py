"""Read-only independent audit of the three frozen narrative-study records.

No application import or further observation case is performed here. Raw
differences remain authoritative; mapping paths and UUIDs does not discard any
clock, ordering, age, activation, SQL argument, or diagnostic content.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess

BASE = Path('/workspace/scratch/2c1bbb32384d')
OUT = BASE / 'problem-narrative-independent'
INPUTS = {
    'author': BASE / 'problem-narrative-evidence/author.final.results.json',
    'independent': OUT / 'independent.results.json',
    'root': BASE / 'problem-narrative-root.results.json',
}
RUNS = {
    'author': BASE / 'problem-narrative-evidence/author-run-final',
    'independent': OUT / 'run',
    'root': BASE / 'problem-narrative-root-run',
}
PROMPTS = ['your attention continuity', 'Tell me about your attention continuity', 'your attention continuity']
MARKER = "Beginning to track open problem: 'your attention continuity'"
PM_TEXT = 'Open problem: your attention continuity\nDescription: Track attention continuity across successive exchanges.\nPlan: none yet'
SQL = 'SELECT content, created_at FROM narrative_log WHERE LOWER(content) LIKE LOWER(?) ORDER BY created_at DESC LIMIT ?'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def save(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write('\n')
    return {'path': str(path), 'sha256': sha(path.read_bytes()), 'bytes': path.stat().st_size}


def calls(case, method):
    return [row for row in case['calls'] if row['method'] == method]


def one(case, method):
    result = calls(case, method)
    assert len(result) == 1, (case['case'], method, len(result))
    return result[0]


def mapping(label, data):
    replacements = {data['runtime_path']: '<RUNTIME>', str(RUNS[label]): '<RUN>'}
    seen = set()
    for case in data['cases']:
        sid = case['session_id']
        assert re.fullmatch('[0-9a-f]{32}', sid) and sid not in seen
        seen.add(sid)
        replacements[sid] = '<SESSION:' + case['case'] + '>'
        events = case['trace_events']
        tids = {e['trace_id'] for e in events}
        assert len(tids) == 1
        tid = next(iter(tids))
        assert re.fullmatch('[0-9a-f]{32}', tid) and tid not in seen
        seen.add(tid)
        replacements[tid] = '<TRACE:' + case['case'] + '>'
        ids = {e['event_id'] for e in events}
        assert len(ids) == len(events)
        for event in events:
            eid = event['event_id']
            assert re.fullmatch('[0-9a-f]{32}', eid) and eid not in seen
            seen.add(eid)
            assert all(parent in ids for parent in event['parent_ids'])
            replacements[eid] = '<EVENT:' + case['case'] + ':' + str(event['sequence']) + '>'
    return replacements


def remap(value, replacements):
    if isinstance(value, str):
        for source, target in replacements.items():
            value = value.replace(source, target)
        return value
    if isinstance(value, list):
        return [remap(item, replacements) for item in value]
    if isinstance(value, dict):
        result = {remap(k, replacements): remap(v, replacements) for k, v in value.items()}
        assert len(result) == len(value)
        return result
    return value


def segments(path):
    decoder = json.JSONDecoder()
    output = []
    pos = 1
    while pos < len(path):
        assert path[pos] == '['
        value, end = decoder.raw_decode(path, pos + 1)
        assert path[end] == ']'
        output.append(value)
        pos = end + 1
    return output


def get(value, keys):
    for key in keys:
        value = value[key]
    return value


def classify(diff, left, right):
    keys = segments(diff['path'])
    field = keys[-1]
    if field in {'started_real_time', 'returned_real_time', 'created_at', 'last_touched_at',
                 'added_at', 'installed_at', 'timestamp', 'started_at', 'behavioural_cache_ts',
                 'harmonizer_cache_ts', 'self_model_cache_ts'}:
        return 'retained_original_clock_fields'
    if keys[0] == 'close_report':
        assert field in {'started_monotonic', 'deadline_monotonic', 'elapsed_s', 'remaining_s'}
        return 'retained_close_clock_and_duration'
    if field == 'cache_age_s':
        return 'retained_behavioural_cache_age'
    if 'focal_state_observer' in keys:
        assert 'focal_ids' in keys
        return 'retained_focal_set_iteration_order'
    if 'working_memory_observer' in keys:
        return 'retained_working_memory_order_and_decay'
    if 'sessions' in keys and field == 'id':
        return 'retained_original_logical_table_row_order_after_session_remapping'
    if 'logs_after' in keys:
        return 'retained_full_diagnostic_text_or_derived_hash'
    if field == 'trace_sha256':
        return 'retained_hash_of_original_trace'
    if keys[0] in {'closed_database_files_before_readback', 'closed_database_files_after_readback'}:
        assert keys[1] in {'beliefs', 'conversations'} and field == 'sha256'
        return 'retained_hash_of_original_database_bytes'
    if keys[0] == 'integrity':
        assert field in {'runtime_before_sha256', 'runtime_after_sha256'}
        return 'retained_runtime_inventory_digest_including_unique_git_pointer'
    if 'args' in keys or 'params' in keys:
        # Classify only the original call/SQL parent, never arbitrary numbers.
        arg_index = keys.index('args') if 'args' in keys else keys.index('params')
        parent = get(left, keys[:arg_index])
        other = get(right, keys[:arg_index])
        if parent.get('method') == 'SelfNarrative._age_str':
            assert parent['args'][0] == left['producer_narrative']['created_at']
            return 'retained_original_age_formatter_clock_arguments'
        sql = parent.get('sql', '')
        if sql.startswith('SELECT id, content, tier, confidence, source, branch_id FROM beliefs WHERE paused = 0'):
            assert parent['sql'] == other['sql'] and set(parent['params']) == set(other['params']) and len(parent['params']) == 13
            assert parent['result'] == other['result']
            return 'retained_thirteen_member_inside_source_set_parameter_order'
        if parent.get('method') == 'write_many':
            assert parent['phase'] == 'canonical_initialization'
            assert isinstance(diff['left'], (int, float)) and isinstance(diff['right'], (int, float))
            assert 1_700_000_000 < diff['left'] < 2_000_000_000 and 1_700_000_000 < diff['right'] < 2_000_000_000
            return 'retained_canonical_initializer_timestamp_parameters'
        if parent.get('method') == 'write':
            assert any(word in sql for word in ('created_at', 'started_at', 'timestamp'))
            assert isinstance(diff['left'], (int, float)) and isinstance(diff['right'], (int, float))
            assert 1_700_000_000 < diff['left'] < 2_000_000_000 and 1_700_000_000 < diff['right'] < 2_000_000_000
            return 'retained_original_timestamp_insert_parameters'
    return 'UNCLASSIFIED'


def normalize_logical_store(store, replacements):
    # This separately named logical-store projection removes only the six
    # measured timestamp columns and maps session nonces. It is not a full
    # receipt normalizer and does not touch retrieval order or cache state.
    clock_columns = {
        ('beliefs', 'belief_blacklist'): {'added_at'},
        ('beliefs', 'beliefs'): {'created_at'},
        ('beliefs', 'undo_log_meta'): {'installed_at'},
        ('conversations', 'messages'): {'timestamp'},
        ('conversations', 'narrative_log'): {'created_at'},
        ('conversations', 'open_problems'): {'created_at', 'last_touched_at'},
        ('conversations', 'sessions'): {'started_at'},
    }
    normalized = {}
    for db, tables in store.items():
        normalized[db] = {}
        for table, rows in tables.items():
            projected = []
            for row in rows:
                row = remap(row, replacements)
                for key in clock_columns.get((db, table), set()):
                    assert isinstance(row[key], (int, float))
                    row[key] = '<ORIGINAL_CLOCK:' + key + '>'
                projected.append(row)
            normalized[db][table] = sorted(projected, key=canonical)
    return normalized


def audit_one(label, data):
    runtime = Path(data['runtime_path'])
    assert data['script_sha256'] == 'b06a6ad4640345690ddc85cbdbd92573da2b1d1e66d6e344c058ce66925fdc0c'
    assert data['protocol_sha256'] == '3b5b7cada8aeaabef62f27d991a3fbc380e332e371881bc6670909787895d30a'
    assert [c['prompt'] for c in data['cases']] == PROMPTS
    assert all(row['returned'] and row['exception'] is None for row in data['all_observed_calls'] + data['all_observed_canonical_io'])
    total = Counter()
    for row in data['source_profile_counts']:
        total[row['method']] += row['count']
    assert {k: total[k] for k in data['source_profile_totals']} == data['source_profile_totals']
    for row in data['all_observed_calls']:
        assert row['started_real_time'] <= row['returned_real_time']
    io_counts = Counter(row['method'] for row in data['all_observed_canonical_io'])
    for method, original in [('read', 'Reader.read'), ('read_one', 'Reader.read_one'),
                             ('write', 'Writer.write'), ('write_many', 'Writer.write_many')]:
        assert io_counts[method] == total[original]
    observed_counts = Counter(row['method'] for row in data['all_observed_calls'])
    assert all(total[key] == value for key, value in observed_counts.items())
    assert len(data['all_observed_calls']) == 82 and len(data['all_observed_canonical_io']) == 1105
    assert all(data['object_ownership'].values()) and all(data['restoration'].values())
    assert data['stderr_text'] == ''
    for key in ('error_channel_events', 'network_guard_attempts', 'embedding_model_guard_attempts',
                'unexpected_server_writes', 'observer_failures', 'restore_errors'):
        assert data[key] == []
    assert data['integrity']['runtime_unchanged'] and data['integrity']['known_external_paths_unchanged']
    assert data['close_report']['success'] and not data['close_report']['writer_threads_alive']
    assert len(data['close_receipts']) == 6 and all(r['queue_pending'] == 0 and r['worker_reference_cleared'] for r in data['close_receipts'])
    pins = data['source_pins'] | data['imported_runtime_python_sources']
    tree = subprocess.check_output(['git', '-C', str(runtime), 'ls-tree', '-r', '--full-tree', data['runtime_head']], text=True)
    git_hashes = {line.split('\t', 1)[1]: line.split()[2] for line in tree.splitlines()}
    for path, digest in pins.items():
        raw = (runtime / path).read_bytes()
        assert sha(raw) == digest
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == git_hashes[path]
    assert (len(data['source_pins']), len(data['imported_runtime_python_sources']), len(pins)) == (60, 73, 85)
    initial_beliefs = data['canonical_logical_store_initial']['beliefs']['beliefs']
    assert len(initial_beliefs) == 76 and all(r['locked'] == 1 and r['paused'] == 0 and r['tier'] == 1 for r in initial_beliefs)
    producer = [r for r in data['all_observed_canonical_io'] if r['phase'] == 'producer_open']
    assert len(producer) == 2 and all(r['method'] == 'write' and r['db'] == 'conversations' and r['result'] == 1 for r in producer)
    assert data['producer_narrative']['content'] == MARKER and data['producer_narrative']['trigger'] == 'problem_opened'
    assert data['producer_narrative']['source_id'] == data['problem_id'] == data['producer_problem']['id'] == 1
    previous = data['canonical_logical_store_after_open']
    summaries = []
    for index, case in enumerate(data['cases']):
        expected = (1, 0, 1)[index]
        assert case['problem_before'] == case['problem_after'] == [data['producer_problem']]
        assert case['narrative_before'] == case['narrative_after'] == [data['producer_narrative']]
        match = one(case, 'ProblemMemory.find_matching')
        assert match['args'] == [case['prompt']] and [r['id'] for r in match['result']] == [1]
        assert case['pm_selected_ids'] == [1]
        assert one(case, 'ProblemMemory.format_for_prompt')['result'] == case['pm_text'] == PM_TEXT
        fmt = one(case, 'SelfNarrative.format_for_prompt')
        assert fmt['args'] == [{'current_topic': case['prompt'][:100]}]
        assert fmt['result'] == case['narrative_text']
        query = case['narrative_query']
        assert query['sql'] == SQL and query['params'] == ['%' + case['prompt'][:100] + '%', 5]
        assert query['returned'] and query['exception'] is None
        assert query['result'] == ([{'content': MARKER, 'created_at': data['producer_narrative']['created_at']}] if expected else [])
        assert query in case['io'] and query in data['all_observed_canonical_io']
        ages = calls(case, 'SelfNarrative._age_str')
        assert len(ages) == expected
        if expected:
            assert ages[0]['args'][0] == data['producer_narrative']['created_at']
            assert case['narrative_text'] == '- ' + MARKER + ' (' + ages[0]['result'] + ')'
        else:
            assert case['narrative_text'] == ''
        assert len(case['model_requests']) == 1
        request = case['model_requests'][0]
        messages = request['payload']['messages']
        assert [m['role'] for m in messages] == ['system', 'user']
        system, user = [m['content'] for m in messages]
        assert user.count(MARKER) == expected == case['narrative_sentence_user_count']
        assert system.count(MARKER) == 0 == case['narrative_sentence_system_count']
        assert user.count(PM_TEXT) == 1 == case['pm_block_user_count'] and PM_TEXT not in system
        assert one(case, 'VoiceClient.speak')['args'][0]['prompt'] == user
        assert case['response_status'] == 200 and json.loads(case['response_body']) == case['response']
        assert case['response']['text'] == 'Observation recorded.' and case['response']['voice_ok']
        assert [m['content'] for m in case['stored_messages']] == [case['prompt'], 'Observation recorded.']
        assert all(m['session_id'] == case['session_id'] for m in case['stored_messages'])
        trace = case['trace_events']
        prompt_events = [event for event in trace if event['event'] == 'chat_prompt_ready']
        assert len(prompt_events) == 1
        assert prompt_events[0]['metadata']['prompt'] == {'sha256': 'sha256:' + sha(user.encode()), 'length': len(user.encode()), 'value_type': 'str'}
        assert [e['event'] for e in trace if e['event'] in {'voice_model_reply', 'anti_repeat_retry_candidate', 'provenance_retry_candidate'}] == ['voice_model_reply']
        trace_path = RUNS[label] / case['case'] / 'trace.jsonl'
        assert sha(trace_path.read_bytes()) == case['trace_sha256']
        assert [json.loads(line) for line in trace_path.read_text().splitlines()] == trace
        for path, entry in case['logs_after'].items():
            assert sha(entry['text'].encode()) == entry['sha256']
            assert (RUNS[label] / path).read_text().startswith(entry['text'])
        increments = Counter(str(r['args'][0]) for r in calls(case, 'ProvenanceErosion.record_use'))
        assert dict(increments) == case['belief_use_increments']
        before = {row['id']: row for row in previous['beliefs']['beliefs']}
        after = {row['id']: row for row in case['logical_store_after']['beliefs']['beliefs']}
        assert set(before) == set(after)
        for bid, row in before.items():
            expected_row = dict(row)
            expected_row['use_count'] += increments[str(bid)]
            assert after[bid] == expected_row
        for db, tables in previous.items():
            for table, rows in tables.items():
                if (db, table) not in {('beliefs', 'beliefs'), ('conversations', 'messages'), ('conversations', 'sessions'), ('conversations', 'sqlite_sequence')}:
                    assert case['logical_store_after'][db][table] == rows
        prior_messages = previous['conversations']['messages']
        current_messages = case['logical_store_after']['conversations']['messages']
        assert sorted(prior_messages + case['stored_messages'], key=canonical) == current_messages
        current_sessions = case['logical_store_after']['conversations']['sessions']
        new_sessions = [r for r in current_sessions if r['id'] == case['session_id']]
        assert len(new_sessions) == 1 and new_sessions[0]['admin'] == 0
        assert sorted(previous['conversations']['sessions'] + new_sessions, key=canonical) == current_sessions
        previous = case['logical_store_after']
        retrievals = calls(case, 'BeliefRetriever.retrieve')
        assert len(retrievals) == 2 and [r['kwargs']['limit'] for r in retrievals] == [5, 10]
        assert set(case['focal_state_observer']['focal_ids']) == {'6', '11', '65', '74'}
        for wm in case['working_memory_observer'].values():
            assert {r['belief_id'] for r in wm['items']} == {'6', '11', '65', '74'}
        summaries.append({'case': case['case'], 'prompt': case['prompt'], 'narrative_query_rows': len(query['result']),
                          'actual_narrative_text': case['narrative_text'], 'actual_age_strings': [r['result'] for r in ages],
                          'user_message_sha256': sha(user.encode()), 'user_message_bytes': len(user.encode()),
                          'actual_retrievals': [{'caller': r['caller_name'], 'kwargs': r['kwargs'], 'ids': [v['id'] for v in r['result']]} for r in retrievals],
                          'use_count_increments': dict(increments), 'focal_observer': case['focal_state_observer'],
                          'working_memory_observer': case['working_memory_observer']})
    assert previous == data['canonical_logical_store_final'] == data['closed_store_readback']
    assert data['all_model_requests'] == [c['model_requests'][0] for c in data['cases']]
    assert sha(canonical(data['semantic_comparison']['projection'])) == data['semantic_comparison']['sha256']
    return {'result_file': str(INPUTS[label]), 'result_sha256': sha(INPUTS[label].read_bytes()),
            'runtime': str(runtime), 'source_pins_verified': len(data['source_pins']),
            'imported_source_paths_verified': len(data['imported_runtime_python_sources']), 'union_pins_verified_against_git_blobs': len(pins),
            'source_profile_counts_recomputed': dict(total), 'observed_original_calls': len(data['all_observed_calls']),
            'canonical_api_observations': len(data['all_observed_canonical_io']),
            'canonical_api_observation_counts': dict(io_counts),
            'original_writer_calls_by_phase': [{'phase': phase, 'method': method, 'count': count} for (phase, method), count in Counter((r['phase'], r['method']) for r in data['all_observed_canonical_io'] if r['method'] in {'write', 'write_many'}).items()],
            'cases': summaries, 'all_assertions_passed': True}


def main():
    spec = importlib.util.spec_from_file_location('raw_compare', OUT / 'raw_compare.py')
    compare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(compare)
    data = {label: json.loads(path.read_text()) for label, path in INPUTS.items()}
    reviews = {label: audit_one(label, item) for label, item in data.items()}
    maps = {label: mapping(label, item) for label, item in data.items()}
    mapped = {label: remap(item, maps[label]) for label, item in data.items()}
    pairs = []
    for left, right in [('author', 'independent'), ('author', 'root'), ('independent', 'root')]:
        raw = json.loads((OUT / (left + '-vs-' + right + '.full-raw-differences.json')).read_text())
        diffs = compare.differences(mapped[left], mapped[right])
        counts = Counter()
        for diff in diffs:
            diff['review_category'] = classify(diff, mapped[left], mapped[right])
            counts[diff['review_category']] += 1
        artifact = save(OUT / (left + '-vs-' + right + '.identity-mapped-differences.json'),
                        {'scope': 'Full comparison after only validated literal runtime/workdir and bijective session/trace/event identity remapping. No times, orderings, hashes, text, SQL values, age or activation fields removed.',
                         'left': left, 'right': right, 'left_map': maps[left], 'right_map': maps[right],
                         'differences': diffs, 'difference_count': len(diffs), 'category_counts': dict(counts)})
        assert not counts['UNCLASSIFIED'], [x['path'] for x in diffs if x['review_category'] == 'UNCLASSIFIED']
        pairs.append({'left': left, 'right': right, 'raw_difference_count': raw['raw_difference_count'],
                      'only_runtime_remapped_difference_count': raw['runtime_remapped_difference_count'],
                      'path_and_identity_mapped_difference_count': len(diffs), 'retained_category_counts': dict(counts),
                      'full_receipts_equal': False, 'differences_artifact': artifact})
    normalized_stores = {label: normalize_logical_store(item['canonical_logical_store_final'], maps[label]) for label, item in data.items()}
    assert normalized_stores['author'] == normalized_stores['independent'] == normalized_stores['root']
    assert data['author']['all_model_requests'] == data['independent']['all_model_requests'] == data['root']['all_model_requests']
    retrievals = {label: [r['result'] for r in item['all_observed_calls'] if r['method'] == 'BeliefRetriever.retrieve'] for label, item in data.items()}
    assert retrievals['author'] == retrievals['independent'] == retrievals['root']
    report = {'status': 'independent_reproduction_and_complete_raw_review_passed_with_explicit_retained_variation',
              'instrument_sha256': data['independent']['script_sha256'], 'protocol_sha256': data['independent']['protocol_sha256'],
              'reviews': reviews, 'pairwise_complete_comparisons': pairs,
              'all_actual_full_model_request_arrays_equal_across_three_runs': True,
              'all_six_actual_retrieval_result_arrays_equal_across_three_runs': True,
              'semantic_projection_sha256': data['independent']['semantic_comparison']['sha256'],
              'normalized_logical_store_scope': 'Only named timestamp columns in seven tables are replaced with explicit clock-column markers; validated session IDs are mapped by case; logical table rows are re-sorted after mapping. Actual SQL return order and all raw stores remain retained. This is not full receipt equality.',
              'normalized_logical_store_sha256': sha(canonical(normalized_stores['independent'])),
              'normalized_logical_stores_equal_across_runs': True,
              'no_full_normalized_receipt_equality_claim': True,
              'remaining_limits': [
                  'The semantic projection and equal payloads for these three controlled reproductions do not establish universal paraphrase, elapsed-time, ordering or provider/model behavior.',
                  'The healthy original prefixed narrative SQL read returns []; the same real source row is preserved and reaches the separate original ProblemMemory block in all three user messages.',
                  'Raw _INSIDE_SOURCES SQL parameter order varies because original SelfModel converts a set to a tuple. Membership and actual results agree.',
                  'Raw FocalSet state lists a set; WorkingMemory order and rounded activation/cache ages differ under original clocks. These are retained, not erased as harmless volatility.',
                  'The exact-title and prefixed requests return different real INSIDE and Focal retrieval sets; all 34 real belief-use increments are retained.',
                  'Only named original Python methods after imports through AppState.close are profiled. Reader.read/read_one and Writer.write/write_many observations do not cover every direct canonical connection internal.',
                  'VoiceEngine is absent, optional memory/provenance retries are off, sessions are fresh non-admin, and the transport reply is controlled. No external model use or benefit is measured.',
                  'The failed first author instrument attempt is preserved separately and is not counted as a successful trio.'
              ]}
    artifact = save(OUT / 'independent-full-review.json', report)
    print(json.dumps({'artifact': artifact, 'pairs': [{k: p[k] for k in ('left', 'right', 'raw_difference_count', 'only_runtime_remapped_difference_count', 'path_and_identity_mapped_difference_count')} for p in pairs],
                      'normalized_logical_store_sha256': report['normalized_logical_store_sha256']}, indent=2))


if __name__ == '__main__':
    main()
