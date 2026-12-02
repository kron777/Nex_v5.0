#!/usr/bin/env python3
"""Independent validation of frozen author/reviewer receipts and narrow volatility.

No fixture execution or production mutation occurs here. This separately checks
the retained raw response bytes, actual event membership, source/cursor oracle,
runtime integrity, and full-tree agreement before applying a leaf allowlist.
"""
from pathlib import Path
import ast
import copy
from datetime import datetime
import hashlib
import json
import os
import re
import subprocess


BASE = Path('/workspace/scratch/2c1bbb32384d')
OWN = BASE / 'query-failure-independent'
AUTHOR = BASE / 'query-failure-evidence'
CODE = BASE / 'nex-query-failure-review505'
AUTHOR_CODE = BASE / 'nex-query-failure505'
SCRIPT = AUTHOR / 'exp_chat_recent_query_failure_2026_11_30.py'
NODE = AUTHOR / 'exp_chat_recent_query_failure_source_2026_11_30.cjs'
REFERENCE = AUTHOR / 'exp_chat_recent_query_failure_final_2026_11_30.json'
INDEPENDENT = OWN / 'independent-results-final.json'
ROOT_RESULTS = BASE / 'query-failure-root.results.json'
ROOT_CODE = BASE / 'nex-query-failure-root505'
GUARDS = OWN / 'output-refusals-final.json'
RAW_DIFF = OWN / 'raw-comparison-final.json'
ROOT_RAW_DIFF = OWN / 'root-raw-comparison-final.json'
OUTPUT = OWN / 'independent-review-final.json'
RUNTIME_HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
PYTHON_PIN = '1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7'
NODE_PIN = '81a9b01d092dbba34e733af415fdc64c8f20ad93ff4b0a3ac259482e7468b13d'
REFERENCE_PIN = 'fb8a34a2faff4e70783b10cb2cef4cb9b0078d3fd7ffb02c1d6a982311dc1ba7'
T = 1700000000
FAULT = 'research fixture: one exact recent-query delegation fails'
MESSAGE = 'chat recent read failed: ' + FAULT
EXACT_QUERY = ('SELECT id, session_id, role, content, register, timestamp '
               'FROM messages WHERE timestamp > ? ORDER BY timestamp DESC LIMIT 50')
LEAF_ALLOWLIST = {
    '/cases/1/diagnostic_GET/body': 'Exact raw JSON serialization of the verified event; only event timestamp/runtime traceback path varies.',
    '/cases/1/diagnostic_GET/body_sha256': 'Recomputed SHA256 of the verified raw diagnostic body.',
    '/cases/1/diagnostic_GET/payload/events/0/timestamp': 'Actual positive integer wall-clock event timestamp.',
    '/cases/1/diagnostic_GET/payload/events/0/traceback': 'Exact runtime absolute prefix in the verified two-frame traceback.',
    '/cases/1/error_channel/disk/raw_sha256': 'Recomputed SHA256 of the verified disk log text.',
    '/cases/1/error_channel/disk/raw_text': 'Actual ISO-second log timestamp and the same verified traceback runtime prefix.',
    '/cases/1/error_channel/raw_events/0/timestamp': 'Same actual event timestamp as diagnostic payload.',
    '/cases/1/error_channel/raw_events/0/traceback': 'Same verified two-frame traceback as diagnostic payload.',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    return json.loads(path.read_text())


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def git(*args):
    return subprocess.check_output(['git', '-C', str(CODE), *args]).decode().strip()


def flask_json(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':')) + '\n'


def validate_receipt(receipt, runtime):
    assert receipt['runtime_head'] == RUNTIME_HEAD
    assert receipt['runtime_tree'] == git('rev-parse', 'HEAD^{tree}')
    assert receipt['python_instrument_sha256'] == PYTHON_PIN
    assert receipt['node_instrument_sha256'] == NODE_PIN
    assert receipt['source_sha256_before'] == receipt['source_sha256_after']
    for relative, digest in receipt['source_sha256_before'].items():
        actual = sha((CODE / relative).read_bytes())
        committed = subprocess.check_output(['git', '-C', str(CODE), 'show', RUNTIME_HEAD + ':' + relative])
        assert actual == digest == sha(committed)
    assert receipt['cases_passed'] == 2
    assert receipt['actual_polling_GET_calls'] == 4
    assert receipt['actual_diagnostic_GET_calls'] == 2
    assert receipt['actual_GET_calls'] == 6
    assert receipt['chat_POST_calls'] == receipt['model_request_fn_calls'] == receipt['tool_registry_execute_calls'] == 0
    assert receipt['initial_clock_epoch_seconds'] == T + 60 and receipt['initial_cursor'] == T
    assert receipt['corpus_message_offsets'] == [-1, 0, 1, 60, 74]
    rows = [{'id': i, 'session_id': 'internal_fixture', 'role': 'nex',
             'content': 'row-' + str(i), 'register': 'fixture', 'timestamp': T + offset}
            for i, offset in enumerate((-1, 0, 1, 60, 74), 1)]
    cases_summary = []
    for case_index, case in enumerate(receipt['cases']):
        failed = case_index == 1
        assert case['case'] == ('failed_query_then_restored' if failed else 'successful_baseline')
        expected_statuses = [500, 200] if failed else [200, 200]
        expected_ids = [[], [5, 4, 3]] if failed else [[5, 4, 3], []]
        expected_cursors = [T, T + 74] if failed else [T + 74, T + 74]
        expected_requests = [T, T] if failed else [T, T + 74]
        expected_appends = [0, 3] if failed else [3, 3]
        expected_json = [0, 1] if failed else [1, 1]
        ready = case['initialization_ready']['node_ready']
        assert ready['vm_contexts_created'] == 1 and ready['initial_cursor'] == T
        assert case['initialization_ready']['database_rows_at_ready'] == rows[:4]
        assert [entry['reader_confirmed_row'] for entry in case['message_commits']] == rows
        late = case['late_commit_ordering']
        assert late['clock_ack_before_commit']['after'] == T + 74
        assert late['real_writer_and_reader_receipt'] == case['message_commits'][4]
        assert late['checkpoint_after_commit']['snapshot']['fetch_count'] == 0
        assert late['checkpoint_after_commit']['snapshot']['cursor'] == T
        assert case['database_rows_final'] == rows
        for index, poll in enumerate(case['polls']):
            callback = index + 1
            assert poll['status'] == expected_statuses[index]
            assert poll['response_message_ids'] == expected_ids[index]
            assert poll['virtual_clock_epoch_seconds'] == T + (75 if index == 0 else 90)
            url = '/api/chat/recent?since=' + str(expected_requests[index])
            assert poll['source_request']['url'] == url
            assert poll['database_rows_before_callback'] == poll['database_rows_after_callback'] == rows
            raw = poll['actual_response_body']
            payload = poll['python_inspected_payload']
            assert json.loads(raw) == payload and sha(raw.encode()) == poll['actual_response_body_sha256']
            assert raw == flask_json(payload)
            assert poll['content_type'] == 'application/json'
            done = poll['completed_callback']
            snap = done['snapshot']
            assert done['callback_completed'] and not done['violations']
            assert done['own_json_call_count'] == done['own_json_consumption_count'] == expected_json[index]
            assert snap['fetch_count'] == snap['callback_count'] == snap['completed_callback_count'] == callback
            assert snap['api_call_count'] == snap['api_settlement_count'] == callback
            assert snap['json_call_count'] == snap['json_consumption_count'] == sum(expected_json[:callback])
            assert snap['cursor'] == expected_cursors[index] and snap['append_count'] == expected_appends[index]
            assert snap['active_callback_ids'] == snap['pending_fetch_request_ids'] == snap['pending_json_request_ids'] == []
            assert done['request']['url'] == url and done['response_status'] == poll['status']
            settlement = poll['api_fetch_settlement']
            if poll['status'] == 500:
                assert payload == {'error': FAULT}
                assert settlement['outcome'] == 'rejected'
                assert settlement['vm_realm_Error'] and settlement['exception_name'] == 'Error'
                assert settlement['exception_message'] == url + ' → 500'
                assert snap['source_ok_reads'] == [{'request_id': 1, 'callback_id': 1, 'value': False}]
                assert snap['source_status_reads'] == [{'request_id': 1, 'callback_id': 1, 'value': 500}]
                assert snap['released_body_request_ids'] == snap['json_request_ids'] == snap['consumed_body_request_ids'] == []
                assert done['consumed_response'] is None and done['own_appended_elements'] == []
                assert not poll['source_body_released_and_consumed']
            else:
                assert payload == {'messages': [rows[i - 1] for i in expected_ids[index]]}
                assert settlement['outcome'] == 'fulfilled' and settlement['returned_message_ids'] == expected_ids[index]
                assert poll['source_body_released_and_consumed']
                assert done['consumed_response']['body_sha256'] == poll['actual_response_body_sha256']
        wrapper = case['query_wrapper']
        assert wrapper['installed'] == failed
        exact_calls = [call for call in wrapper['calls'] if call['exact_recent_query_match']]
        assert len(exact_calls) == wrapper['exact_query_failure_count'] == int(failed)
        if failed:
            assert exact_calls[0] == {'sql': EXACT_QUERY, 'params': [T], 'exact_recent_query_match': True,
                                     'delegated_to_canonical_Reader': False,
                                     'injected_exception_type': 'RuntimeError', 'injected_exception_message': FAULT}
            assert len(wrapper['calls']) == 5
            assert all(call['delegated_to_canonical_Reader'] for call in wrapper['calls'] if not call['exact_recent_query_match'])
            restoration = wrapper['original_bound_read_restoration']
            assert restoration == {'captured_bound_method_identity_restored': True, 'same_reader_receiver': True,
                                   'same_function_and_code_identity': True, 'Reader_class_method_unchanged': True,
                                   'after_completed_callback_id': 1, 'before_next_callback_id': 2}
        events = case['error_channel']['raw_events']
        assert len(events) == int(failed)
        diagnostic = case['diagnostic_GET']
        assert diagnostic['status'] == 200 and diagnostic['content_type'] == 'application/json'
        assert diagnostic['payload'] == {'events': events}
        assert diagnostic['observer_requested'] and not diagnostic['source_requested']
        assert diagnostic['body'] == flask_json(diagnostic['payload'])
        assert json.loads(diagnostic['body']) == diagnostic['payload']
        assert sha(diagnostic['body'].encode()) == diagnostic['body_sha256']
        disk = case['error_channel']['disk']
        assert sha(disk['raw_text'].encode()) == disk['raw_sha256']
        assert disk['exists'] == failed and disk['handler_count'] == int(failed) and not disk['lazy_sink_failed']
        if failed:
            event = events[0]
            assert set(event) == {'timestamp', 'source', 'level', 'message', 'traceback'}
            assert event['source'] == 'gui.server' and event['level'] == 'ERROR' and event['message'] == MESSAGE
            assert type(event['timestamp']) is int and event['timestamp'] > 0
            expected_trace = ('Traceback (most recent call last):\n'
                              f'  File "{runtime}/gui/server.py", line 4076, in api_chat_recent\n'
                              '    rows = reader.read(\n           ^^^^^^^^^^^^\n'
                              f'  File "{SCRIPT}", line 360, in fail_exact_query_once\n'
                              '    raise injected_exception\nRuntimeError: ' + FAULT + '\n')
            assert event['traceback'] == expected_trace
            # logging.Formatter's default converter is localtime, not UTC.
            prefix = datetime.fromtimestamp(event['timestamp']).strftime('%Y-%m-%dT%H:%M:%S')
            assert disk['raw_text'] == prefix + ' ERROR gui.server ' + MESSAGE + '\n' + expected_trace
        else:
            assert disk['raw_text'] == '' and diagnostic['payload'] == {'events': []}
        isolation = case['error_channel']['isolation']
        for flag in ('record_and_disk_functions_execute_original_code', 'named_logger_configuration_restored',
                     'channel_globals_restored_by_identity', 'fixture_handlers_closed', 'original_function_identities_preserved'):
            assert isolation[flag] is True
        assert isolation['fixture_handlers_created_and_closed'] == int(failed)
        assert isolation['prior_handlers_closed_by_fixture'] == 0
        assert case['session_secret_boundary'] == {'fixture_provider_calls': 1, 'persistent_helper_substituted': True,
                                                  'session_initialization_tested': False, 'original_helper_binding_restored': True}
        assert case['state_closed_successfully'] and case['bridge_closed_successfully']
        assert case['actual_polling_GET_calls'] == 2 and case['actual_diagnostic_GET_calls'] == 1 and case['actual_GET_calls'] == 3
        assert case['node_terminal']['process_exitcode'] == 0 and case['node_terminal']['stderr_bytes'] == 0
        final = case['node_terminal']['receipt']
        assert final['vm_contexts_created'] == 1 and final['final_snapshot'] == case['polls'][1]['completed_callback']['snapshot']
        assert final['clock_changes'] == [{'before': T + 60, 'after': T + 74}, {'before': T + 74, 'after': T + 75}, {'before': T + 75, 'after': T + 90}]
        cases_summary.append({'case': case['case'], 'status': expected_statuses, 'request_cursors': expected_requests,
                              'response_message_ids': expected_ids, 'source_json_calls': expected_json,
                              'cursors_after': expected_cursors, 'cumulative_appends': expected_appends,
                              'diagnostic_event_count': len(events),
                              'poll_response_sha256': [poll['actual_response_body_sha256'] for poll in case['polls']]})
    return cases_summary


def narrow_projection(receipt, runtime):
    """Keep every key, replace only explicitly validated volatile leaf values."""
    result = copy.deepcopy(receipt)
    failure = result['cases'][1]
    for event in (failure['error_channel']['raw_events'][0], failure['diagnostic_GET']['payload']['events'][0]):
        event['timestamp'] = '<verified actual integer wall-clock timestamp>'
        event['traceback'] = event['traceback'].replace(str(runtime), '<RUNTIME>')
    disk = failure['error_channel']['disk']
    disk['raw_text'] = re.sub(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2} ', '<verified log wall-clock timestamp> ', disk['raw_text'])
    disk['raw_text'] = disk['raw_text'].replace(str(runtime), '<RUNTIME>')
    disk['raw_sha256'] = sha(disk['raw_text'].encode())
    diagnostic = failure['diagnostic_GET']
    diagnostic['body'] = flask_json(diagnostic['payload'])
    diagnostic['body_sha256'] = sha(diagnostic['body'].encode())
    return result


def independently_recompute_author_digest(receipt, runtime):
    # Reimplementation of the published normalization; no fixture function import.
    result = copy.deepcopy(receipt)
    result.pop('semantic_comparison')
    for case in result['cases']:
        for collection in (case['error_channel']['raw_events'], case['diagnostic_GET']['payload']['events']):
            for event in collection:
                event['timestamp'] = '<OBSERVED_WALL_CLOCK_INTEGER>'
                event['traceback'] = event['traceback'].replace(str(runtime), '<RUNTIME>').replace(str(SCRIPT), '<INSTRUMENT>')
        disk = case['error_channel']['disk']
        value = disk.pop('raw_text').replace(str(runtime), '<RUNTIME>').replace(str(SCRIPT), '<INSTRUMENT>')
        value = re.sub(r'(?m)^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2} ', '<OBSERVED_LOG_WALL_CLOCK> ', value)
        disk.pop('raw_sha256')
        disk['normalized_text'] = value
        disk['normalized_text_sha256'] = sha(value.encode())
        case['diagnostic_GET'].pop('body')
        case['diagnostic_GET'].pop('body_sha256')
    return sha(canonical(result))


def main():
    assert not OUTPUT.exists()
    assert sha(SCRIPT.read_bytes()) == PYTHON_PIN and sha(NODE.read_bytes()) == NODE_PIN
    assert sha(REFERENCE.read_bytes()) == REFERENCE_PIN
    assert git('rev-parse', 'HEAD') == RUNTIME_HEAD and git('status', '--porcelain', '--untracked-files=all') == ''
    before = load(OWN / 'runtime-files-before.json')
    files, directories, links = {}, [], {}
    for path in sorted(CODE.rglob('*')):
        if '.git' in path.parts:
            continue
        name = str(path.relative_to(CODE))
        if path.is_symlink():
            links[name] = os.readlink(path)
        elif path.is_file():
            files[name] = sha(path.read_bytes())
        elif path.is_dir():
            directories.append(name)
    assert files == before['regular_files_sha256'] and directories == before['directories'] and links == before['symlinks']
    assert not (CODE / 'logs').exists() and not before['runtime_logs_directory_exists']
    reference, independent, root_receipt = load(REFERENCE), load(INDEPENDENT), load(ROOT_RESULTS)
    reference_cases = validate_receipt(reference, AUTHOR_CODE)
    independent_cases = validate_receipt(independent, CODE)
    root_cases = validate_receipt(root_receipt, ROOT_CODE)
    assert reference_cases == independent_cases == root_cases
    diffs, root_diffs, guards = load(RAW_DIFF), load(ROOT_RAW_DIFF), load(GUARDS)
    assert {entry['path'] for entry in diffs['raw_field_differences']} == set(LEAF_ALLOWLIST) and diffs['raw_field_difference_count'] == 8
    assert {entry['path'] for entry in root_diffs['raw_field_differences']} == set(LEAF_ALLOWLIST) and root_diffs['raw_field_difference_count'] == 8
    assert diffs['reference_sha256'] == root_diffs['reference_sha256'] == sha(REFERENCE.read_bytes())
    assert diffs['independent_sha256'] == sha(INDEPENDENT.read_bytes())
    assert root_diffs['independent_sha256'] == sha(ROOT_RESULTS.read_bytes())
    left = narrow_projection(reference, AUTHOR_CODE)
    right = narrow_projection(independent, CODE)
    root_projection = narrow_projection(root_receipt, ROOT_CODE)
    assert left == right == root_projection
    independently_computed = independently_recompute_author_digest(independent, CODE)
    assert independently_computed == independently_recompute_author_digest(reference, AUTHOR_CODE)
    assert independently_computed == independently_recompute_author_digest(root_receipt, ROOT_CODE)
    assert independently_computed == independent['semantic_comparison']['sha256'] == reference['semantic_comparison']['sha256'] == root_receipt['semantic_comparison']['sha256']
    assert guards['controls_passed'] == 3
    assert guards['instrument_sha256_before'] == guards['instrument_sha256_after'] == {SCRIPT.name: PYTHON_PIN, NODE.name: NODE_PIN}
    node_text = NODE.read_text()
    assert node_text.count('vm.createContext(') == 1 and node_text.count('vmContextsCreated += 1;') == 1
    # Pin the original forwarding source rather than claim a new argument observer.
    module = ast.parse((CODE / 'gui/server.py').read_text())
    route = next(n for n in ast.walk(module) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == 'api_chat_recent')
    calls = [n for n in ast.walk(route) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and isinstance(n.func.value, ast.Name) and n.func.value.id == 'error_channel' and n.func.attr == 'record']
    assert len(calls) == 1 and any(k.arg == 'exc' and isinstance(k.value, ast.Name) and k.value.id == 'e' for k in calls[0].keywords)
    result = {
        'artifact': 'Independent review, reproduction, narrow semantic comparison, and output-refusal receipt',
        'verdict': 'PASS within the declared canonical-storage/Flask-test-client/extracted-source model scope',
        'runtime_head': RUNTIME_HEAD,
        'reproduction_command': ['/workspace/scratch/1b942bb52323/nex-test-venv/bin/python', str(SCRIPT), '--code', str(CODE),
                                 '--workdir', str(OWN / 'run-final'), '--output', str(INDEPENDENT)],
        'reproduction_exit_code_observed': 0,
        'source_pins_independently_matched_to_committed_runtime': independent['source_sha256_before'],
        'files_sha256': {str(path): sha(path.read_bytes()) for path in (SCRIPT, NODE, REFERENCE, INDEPENDENT, ROOT_RESULTS, RAW_DIFF, ROOT_RAW_DIFF, GUARDS)},
        'behavior': independent_cases,
        'actual_polling_GETs': 4, 'actual_observer_diagnostic_GETs': 2, 'total_actual_GETs': 6,
        'zero_observed_POST_model_tool_calls': True,
        'raw_receipts_byte_identical': False,
        'raw_differing_leaf_count': 8,
        'root_vs_author_raw_differing_leaf_count': 8,
        'raw_differing_leaf_allowlist': LEAF_ALLOWLIST,
        'author_independent_and_root_receipts_all_semantically_equal': True,
        'all_other_raw_fields_exactly_equal': True,
        'narrow_projection_keeps_all_keys_and_recomputes_derived_raw_fields': True,
        'independent_narrow_projection_sha256': sha(canonical(left)),
        'independently_recomputed_author_semantic_sha256': independently_computed,
        'raw_diagnostic_serialization_and_hash_verified': True,
        'raw_log_hash_and_exact_event_trace_membership_verified': True,
        'event_count_source_level_message_and_exact_two_frame_trace_verified': True,
        'event_timestamp_converted_using_default_localtime_equals_disk_ISO_second_in_all_three_runs': True,
        'raw_log_prefix_timezone': 'logging.Formatter default localtime; raw prefixes must not be labelled UTC',
        'source_non_OK_path_distinguished_from_JSON_and_transport_failure': {
            'real_test_client_response_status': 500, 'intended_route_error_body': {'error': FAULT},
            'source_observed_ok': False, 'source_observed_status': 500,
            'original_apiFetch_promise_rejection_name': 'Error',
            'original_apiFetch_promise_rejection_message': '/api/chat/recent?since=1700000000 → 500',
            'first_failed_callback_fetches': 1, 'first_failed_callback_json_calls': 0,
            'first_failed_callback_json_consumptions': 0, 'first_failed_callback_appends': 0,
            'error_body_observed_by': 'Python test client only; Node receives status and raw-body hash metadata but no body',
        },
        'identity_observation_boundaries': {
            'captured_bound_Reader_same_receiver_function_code': 'Direct assertions after callback one, before callback two.',
            'original_apiFetch_promise': 'Tap returns the same original promise; no rethrow/await replacement.',
            'apiFetch_error': 'Actual original promise rejection object checked as VM Error with exact name/message; catch variable not inspected.',
            'Python_injected_exception': 'Wrapper raises captured RuntimeError; pinned route source passes caught e to original record(exc=e). No direct argument-identity observer.',
            'error_channel': 'Original record, _to_disk, _disk_sink, recent bindings preserved; actual ring/disk/diagnostic evidence checked.',
            'VM_creation_count': 'Final CJS initializes counter to zero and increments after the successful createContext call; ready/terminal report one.',
        },
        'runtime_after_reproduction_and_refusals': {
            'head_and_checkout_clean': True, 'regular_files_including_ignored_compared': len(files),
            'directories_compared': len(directories), 'symlinks_compared': len(links),
            'all_unchanged_from_independent_initial_snapshot': True, 'runtime_logs_directory_absent_before_and_after': True,
            'note': 'Independent snapshot excludes the .git worktree pointer; fixture snapshot also checks it (1010 files, 1101 entries).',
        },
        'refusal_controls_passed': ['runtime-contained new output', 'existing output sentinel', 'dangling output symlink'],
        'refusal_control_exit_codes': [c['exit_code'] for c in guards['controls']],
        'refusal_targets_instruments_and_runtime_unchanged': True,
        'refusals_precede_evidence_workdir_creation': True,
        'reviewed_substitutions': ['Exact-query pre-delegation failure for first callback only',
                                   'apiFetch binding tap returning original promise',
                                   'Minimal frontend element/fetch/clock model and manually dispatched registered callbacks',
                                   'Fresh real error ring deques, evidence disk paths, restored disk cache/logger fields',
                                   'Fixture session-secret provider restored after each case'],
        'scope_limits': ['Injected delegation exception does not demonstrate a native SQLite outage.',
                         'No direct Python record(exc) argument identity measurement or polling catch-variable inspection.',
                         'Diagnostic GET proves existing API event transport; current GUI display is not established.',
                         'No native browser, native DOM, actual network transport, live clock waiting, automatic retry or full-delivery guarantee.',
                         'No production edit, selected repair, CI coverage, merge, or Gate 0 completion is claimed.'],
        'earlier_v1_artifacts_preserved_and_superseded': True,
    }
    with OUTPUT.open('x') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({'verdict': result['verdict'], 'raw_differing_leaf_count': 8,
                      'author_semantic_sha256': independently_computed,
                      'output': str(OUTPUT), 'output_sha256': sha(OUTPUT.read_bytes())}))


if __name__ == '__main__':
    main()
