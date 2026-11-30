#!/usr/bin/env python3
"""Historical independent audit of the frozen actual display-failure runs.

This validates retained results rather than running another fixture. Original
paths, input pins and the independent initial runtime snapshot are deliberate.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import math
import os
import subprocess

BASE = Path('/workspace/scratch/2c1bbb32384d')
OWN = BASE / 'display-failure-independent'
AUTHOR = BASE / 'display-failure-evidence'
CODE = BASE / 'nex-display-failure-review505'
HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
REFERENCE = AUTHOR / 'exp_chat_display_failure_final_2026_11_30.results.json'
INDEPENDENT = OWN / 'independent-results-final.json'
REFERENCE_SHA = 'cb05d97924e6129292da3b7855f6ed64c669b574d2b9cbb97b41e03de8ca7799'
PINS = {
    'exp_chat_display_failure_2026_11_30.py': '133007d03d755ae5d26434ca46ef5f3ce6562a90d4f5ce373d67973ce71381e5',
    'exp_chat_display_failure_source_2026_11_30.cjs': '5e459c8028dc62da0bdf8f697898c0f3edff253b56186c93dccd2216f33ea47f',
    'exp_chat_recent_query_failure_2026_11_30.py': '1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7',
}
TIMINGS = ('started_monotonic', 'deadline_monotonic', 'elapsed_s', 'remaining_s')
ALLOWED_PATHS = {f'/cases/{i}/cleanup/state_close_report/{key}' for i in range(3) for key in TIMINGS}
T = 1700000000


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    return json.loads(path.read_text())


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def git(*args):
    return subprocess.check_output(['git', '-C', str(CODE), *args]).decode().strip()


def snapshot():
    result = {}
    for path in sorted(CODE.rglob('*')):
        name = str(path.relative_to(CODE))
        if path.is_symlink():
            result[name] = {'kind': 'symlink', 'target': os.readlink(path)}
        elif path.is_file():
            result[name] = {'kind': 'file', 'sha256': sha(path.read_bytes())}
        elif path.is_dir():
            result[name] = {'kind': 'directory'}
        else:
            raise AssertionError(name)
    return result


def normalize(receipt):
    result = copy.deepcopy(receipt)
    result.pop('semantic_comparison')
    for case in result['cases']:
        report = case['cleanup']['state_close_report']
        assert set(report) == {'success', *TIMINGS, 'deadline_exceeded', 'producer_threads_alive',
                               'producer_errors', 'scheduler_errors', 'writer_errors', 'writer_threads_alive'}
        assert report['success'] is True and report['deadline_exceeded'] is False
        for key in ('producer_threads_alive', 'producer_errors', 'scheduler_errors', 'writer_errors', 'writer_threads_alive'):
            assert report[key] == []
        assert all(type(report[key]) in (int, float) and math.isfinite(report[key]) and report[key] >= 0 for key in TIMINGS)
        budget = report['deadline_monotonic'] - report['started_monotonic']
        assert math.isclose(budget, 12.0, abs_tol=1e-6)
        assert math.isclose(report['elapsed_s'] + report['remaining_s'], budget, abs_tol=1e-6)
        for key in TIMINGS:
            report[key] = '<OBSERVED_FINITE_NONNEGATIVE_MONOTONIC_TIMING>'
    return result


def validate(receipt, expectations):
    assert receipt['runtime_head'] == HEAD and receipt['runtime_tree'] == git('rev-parse', 'HEAD^{tree}')
    assert receipt['artifact_pins'] == PINS
    assert receipt['source_sha256_before'] == receipt['source_sha256_after']
    for name, digest in receipt['source_sha256_before'].items():
        committed = subprocess.check_output(['git', '-C', str(CODE), 'show', HEAD + ':' + name])
        assert sha((CODE / name).read_bytes()) == digest == sha(committed)
    assert receipt['cases_passed'] == 3 and receipt['actual_source_GET_calls'] == 6
    assert receipt['chat_POST_calls'] == receipt['model_request_fn_calls'] == receipt['tool_registry_execute_calls'] == 0
    assert receipt['helper_dependency']['sha256'] == PINS['exp_chat_recent_query_failure_2026_11_30.py']
    assert receipt['helper_dependency']['bytecode_disabled_before_import'] is True
    adaptation = receipt['corpus_schema_adaptation']
    assert adaptation['source_model_role'] == 'assistant' and adaptation['canonical_fixture_role'] == 'nex'
    assert 'source' in adaptation['reason'].lower()
    rows = [{'id': i, 'session_id': 'internal_focus_loop', 'role': 'nex', 'content': f'row-{i}',
             'register': '', 'timestamp': T + i} for i in (1, 2, 3)]
    summaries = []
    for case in receipt['cases']:
        expected = expectations['cases'][case['case']]
        ready = case['initialization_ready']['node_ready']
        assert ready['initial_clock'] == T + 60 and ready['initial_cursor'] == T
        assert ready['vm_contexts_created'] == 1 and ready['interval_ms'] == 15000
        assert ready['initial_snapshot']['fetch_count'] == ready['initial_snapshot']['callback_count'] == 0
        assert case['initialization_ready']['database_rows_at_ready'] == rows[:2]
        assert [commit['reader_confirmed_row'] for commit in case['message_commits']] == rows
        assert [commit['writer_returned_row_id'] for commit in case['message_commits']] == [1, 2, 3]
        late = case['late_commit_ordering']
        assert late['real_writer_and_reader_receipt']['reader_confirmed_row'] == rows[2]
        assert late['real_writer_and_reader_receipt']['virtual_clock_epoch_seconds'] == T + 75
        point = late['source_checkpoint_after_commit']['snapshot']
        assert point['callback_completion_order'] == [1] and point['active_callback_ids'] == []
        assert point['virtual_clock_epoch_seconds'] == T + 75 and point['cursor'] == T + 2
        assert late['database_rows_after_commit'] == rows
        actual_ids, response_hashes, actual_new_appends = [], [], []
        for index, poll in enumerate(case['polls']):
            callback = index + 1
            before_cursor = T if callback == 1 else T + 2
            ids = [2, 1] if callback == 1 else [3]
            assert poll['status'] == 200 and poll['content_type'] == 'application/json'
            assert poll['source_request']['url'] == f'/api/chat/recent?since={before_cursor}'
            assert poll['virtual_clock_epoch_seconds'] == T + 60 + 15 * callback
            assert poll['clock_ack']['snapshot']['cursor'] == before_cursor
            assert poll['clock_ack']['after'] == poll['virtual_clock_epoch_seconds']
            payload = poll['python_inspected_actual_payload']
            assert payload == {'messages': [rows[i - 1] for i in ids]}
            assert json.loads(poll['actual_response_body']) == payload
            assert sha(poll['actual_response_body'].encode()) == poll['actual_response_body_sha256']
            assert poll['response_message_ids'] == ids
            assert poll['database_rows_before_callback'] == poll['database_rows_after_callback'] == rows[:callback + 1]
            gates = poll['response_body_gates']
            settlement, done = poll['api_fetch_settlement'], poll['completed_callback']
            sequence = [poll['clock_ack']['event_seq'], poll['callback_started']['event_seq'],
                        poll['source_request']['event_seq'], poll['pending_callback']['event_seq'],
                        gates['response_available']['event_seq'], gates['source_json_requested']['event_seq'],
                        gates['body_released']['event_seq'], gates['source_body_consumed']['event_seq'],
                        settlement['event_seq'], done['event_seq']]
            assert sequence == sorted(sequence) and len(set(sequence)) == len(sequence)
            assert gates['source_body_consumed']['snapshot']['cursor'] == settlement['snapshot']['cursor'] == before_cursor
            assert settlement['outcome'] == 'fulfilled' and settlement['returned_message_ids'] == ids
            assert done['callback_completed'] and done['violations'] == []
            assert done['own_json_call_count'] == done['own_json_consumption_count'] == 1
            assert done['consumed_response']['body_sha256'] == poll['actual_response_body_sha256']
            snap = done['snapshot']
            assert snap['cursor'] == T + callback + 1
            assert snap['fetch_count'] == snap['json_call_count'] == snap['json_consumption_count'] == callback
            assert snap['callback_count'] == snap['completed_callback_count'] == callback
            assert snap['api_call_count'] == snap['api_settlement_count'] == callback
            assert snap['active_callback_ids'] == snap['pending_fetch_request_ids'] == snap['pending_json_request_ids'] == []
            expected_created = expected['first_callback_created_database_associations'] if callback == 1 else [3]
            expected_appended = expected['first_callback_append_database_associations'] if callback == 1 else [3]
            assert [v['fixture_associated_database_id'] for v in done['own_append_attempts']] == expected_created
            assert [v['fixture_associated_database_id'] for v in done['own_appended_elements']] == expected_appended
            assert [v['fixture_associated_database_id'] for v in done['own_scroll_attempts']] == expected_appended
            assert len(done['own_scroll_effects']) == (expected['first_callback_scroll_effect_count'] if callback == 1 else 1)
            assert snap['append_count'] == expected['cumulative_appends'][index]
            assert done['append_delta_since_previous_completion'] == len(expected_appended)
            assert len(done['own_planned_faults']) == (expected['planned_fault_count'] if callback == 1 else 0)
            for fault in done['own_planned_faults']:
                assert fault['model_element_allocation_id'] == 1
                assert fault['fixture_row_label'] == 'row-2' and fault['fixture_associated_database_id'] == 2
                assert fault['modeled_exception_name'] == 'Error'
                assert fault['modeled_exception_message'] == 'Deliberate modeled display fault: ' + fault['site']
                at_fault = fault['snapshot_at_throw']
                assert at_fault['cursor'] == T + 2 and at_fault['virtual_clock_epoch_seconds'] == T + 75
                assert at_fault['json_consumption_count'] == at_fault['created_element_count'] == 1
                assert at_fault['append_count'] == expected['fault_boundary_append_count']
                assert at_fault['scroll_effect_count'] == at_fault['scroll_top'] == 0
                assert at_fault['completed_callback_count'] == 0 and at_fault['active_callback_ids'] == [1]
                assert settlement['event_seq'] < fault['event_seq'] < done['event_seq']
            actual_ids.append(ids)
            response_hashes.append(poll['actual_response_body_sha256'])
            actual_new_appends.append(done['append_delta_since_previous_completion'])
        terminal = case['node_terminal']
        assert terminal['process_exitcode'] == terminal['stderr_bytes'] == terminal['trailing_stdout_bytes'] == 0
        final = terminal['receipt']
        snap = final['final_snapshot']
        elements = snap['appended_elements']
        assert [v['fixture_associated_database_id'] for v in elements] == expected['final_append_database_associations']
        assert [v['model_element_allocation_id'] for v in elements] == expected['final_appended_allocation_ids']
        assert snap['planned_fault_count'] == len(final['planned_faults']) == expected['planned_fault_count']
        assert final['vm_contexts_created'] == 1 and final['violations'] == []
        assert [event['event_seq'] for event in final['events']] == list(range(1, len(final['events']) + 1))
        assert final['clock_changes'] == [{'before': T + 60, 'after': T + 75}, {'before': T + 75, 'after': T + 90}]
        assert snap['scroll_top'] == snap['append_count'] == len(elements)
        assert case['database_rows_final'] == case['cleanup']['database_rows_after_close'] == rows
        assert case['cleanup']['bridge_closed_successfully']
        assert case['actual_source_GET_calls'] == len(case['actual_flask_requests']) == 2
        for index, request in enumerate(case['actual_flask_requests']):
            assert request == {'method': 'GET', 'path': case['polls'][index]['source_request']['url'], 'fixture_callback_label': index + 1}
        assert len(case['actual_error_ring_observations']) == 10
        assert all(p['actual_recent_events'] == [] and p['observed_recent_event_count'] == 0 for p in case['actual_error_ring_observations'])
        disk = case['actual_error_disk_observation']
        assert disk['exists'] is False and disk['handler_count'] == 0 and disk['raw_text'] == ''
        assert disk['raw_sha256'] == sha(b'') and disk['lazy_sink_failed'] is False
        isolation = case['error_channel_isolation']
        assert isolation['fixture_handlers_created_and_closed'] == 0
        assert all(isolation[key] is True for key in ('named_logger_configuration_restored', 'channel_globals_restored_by_identity',
                                                     'fixture_handlers_closed', 'original_function_identities_preserved'))
        assert 'record_and_disk_functions_execute_original_code' not in isolation
        assert case['session_secret_boundary'] == {'fixture_provider_calls': 1, 'persistent_helper_substituted': True,
                                                   'session_initialization_tested': False, 'original_helper_binding_restored': True}
        summaries.append({'case': case['case'], 'statuses': [p['status'] for p in case['polls']],
                          'source_request_cursors': [T, T + 2], 'response_ids': actual_ids,
                          'response_sha256': response_hashes, 'source_JSON_calls': [1, 1],
                          'new_appends': actual_new_appends, 'cumulative_appends': expected['cumulative_appends'],
                          'final_fixture_row_associations': expected['final_append_database_associations'],
                          'final_allocation_labels': expected['final_appended_allocation_ids'],
                          'planned_fault_count': expected['planned_fault_count'], 'final_stored_ids': [1, 2, 3]})
    projected = normalize(receipt)
    assert sha(canonical(projected)) == receipt['semantic_comparison']['sha256']
    return summaries, projected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root-receipt', type=Path)
    parser.add_argument('--root-raw-comparison', type=Path)
    args = parser.parse_args()
    assert bool(args.root_receipt) == bool(args.root_raw_comparison)
    output = OWN / 'independent-review-final.json'
    assert not output.exists()
    expectations = load(OWN / 'review_expectations.json')
    assert sha(REFERENCE.read_bytes()) == REFERENCE_SHA
    assert {name: sha((AUTHOR / name).read_bytes()) for name in PINS} == PINS
    assert git('rev-parse', 'HEAD') == HEAD and git('status', '--porcelain', '--untracked-files=all') == ''
    before = load(OWN / 'runtime-before.json')
    after = snapshot()
    assert before['runtime_head'] == HEAD and before['entries'] == after
    assert before['runtime_logs_directory_exists'] is False and not (CODE / 'logs').exists()
    receipt_paths = [REFERENCE, INDEPENDENT] + ([args.root_receipt] if args.root_receipt else [])
    validated = [validate(load(path), expectations) for path in receipt_paths]
    assert all(value == validated[0] for value in validated)
    comparison_paths = [OWN / 'raw-comparison-final.json'] + ([args.root_raw_comparison] if args.root_raw_comparison else [])
    for comparison_path, secondary_path in zip(comparison_paths, receipt_paths[1:]):
        delta = load(comparison_path)
        assert delta['reference_sha256'] == sha(REFERENCE.read_bytes())
        assert delta['independent_sha256'] == sha(secondary_path.read_bytes())
        assert delta['raw_field_difference_count'] == 12
        assert {v['path'] for v in delta['raw_field_differences']} == ALLOWED_PATHS
    guards = load(OWN / 'output-refusals-final.json')
    assert guards['controls_passed'] == 3 and all(c['exit_code'] == 3 for c in guards['controls'])
    assert guards['instrument_sha256_before'] == guards['instrument_sha256_after'] == PINS
    execution = load(OWN / 'execution-final.json')
    assert execution['exit_code'] == 0 and execution['stderr'] == ''
    paths = receipt_paths + comparison_paths + [OWN / 'output-refusals-final.json', OWN / 'execution-final.json',
             OWN / 'runtime-before.json', OWN / 'review_expectations.json'] + [AUTHOR / name for name in PINS]
    report = {
        'artifact': 'Independent review of actual recent GETs with first-insertion modeled display faults',
        'verdict': 'PASS within the disclosed canonical-storage/Flask/extracted-source model scope',
        'runtime_head': HEAD, 'independently_executed': True, 'execution': execution,
        'complete_receipts_compared': len(receipt_paths),
        'files_sha256': {str(path): sha(path.read_bytes()) for path in paths},
        'case_results': validated[0][0],
        'actual_source_GETs_per_complete_run': 6, 'actual_diagnostic_GETs_per_complete_run': 0,
        'all_statuses_200_and_all_six_source_JSON_calls_consumed': True,
        'raw_byte_identity_claimed': False,
        'raw_difference_count_per_comparison': 12, 'raw_difference_allowlist': sorted(ALLOWED_PATHS),
        'independently_recomputed_full_projection_sha256': sha(canonical(validated[0][1])),
        'all_non_timing_fields_exactly_equal': True,
        'cleanup_timing_validation': 'Every raw value is finite and nonnegative; default deadline-start is 12s, elapsed+remaining matches that budget, success is true, deadline_exceeded is false, all error/alive lists are empty.',
        'runtime_integrity': {'entries_checked_including_ignored': len(after),
                              'regular_files_checked': sum(v['kind'] == 'file' for v in after.values()),
                              'all_entries_unchanged_from_independent_initial_snapshot': True,
                              'runtime_log_directory_absent_before_and_after': True, 'checkout_clean': True},
        'output_refusals': {'cases': ['runtime-contained new output', 'existing output', 'dangling output symlink'],
                            'exit_codes': [3, 3, 3], 'refused_before_workdir_creation': True,
                            'targets_all_three_instruments_and_runtime_preserved': True},
        'schema_adaptation': 'Original synthetic assistant role is invalid under pinned canonical schema; actual rows use nex. All other specified row values/sequence are retained. Same non-user rendering branch is source-established, not a literal identical corpus.',
        'identity_and_fault_scope': ['Source function excerpts remain verbatim; rebound apiFetch tap returns the original promise unchanged.',
                                   'Fault snapshots show cursor T+2 and one consumed response before one planned host Error; the before-insertion fault has zero appends, the after-insertion scroll setter fault has one.',
                                   'Fault identity in the source catch is not directly inspected; exact planned sites, operation arrays and model violations are checked outside the catch.',
                                   'Instrument allocation IDs and unique rendered row-N associations remain distinct; appendChat receives no production message trace ID.',
                                   'All actual database rows remain queried before/after callbacks and after AppState.close; the finite second callback excludes the old rows using its advanced cursor.',
                                   'Empty error-ring and absent-log observations are not invocation counts or a global visibility claim.'],
        'scope_limits': ['Three final controls only; rejected assistant-role development setup is not a passed fourth control.',
                         'No native browser/DOM fault, native timing, live outage or actual external network transport.',
                         'No permanent omission, automatic replay, complete delivery, recovery policy or selected repair claim.',
                         'Prior §189 and separate second-insertion source-model artifacts are not modified or conflated.',
                         'No production, document, PR or remote mutation by this reviewer.'],
    }
    with output.open('x') as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
        handle.write('\n')
    print(json.dumps({'verdict': report['verdict'], 'receipts': len(receipt_paths),
                      'semantic_sha256': report['independently_recomputed_full_projection_sha256'],
                      'output': str(output), 'output_sha256': sha(output.read_bytes())}))


if __name__ == '__main__':
    main()
