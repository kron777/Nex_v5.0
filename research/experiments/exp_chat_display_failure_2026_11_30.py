#!/usr/bin/env python3
"""Real recent-message GETs with two deliberately modeled display faults.

Three cases reuse the §189 row sequence: normal; appendChild throws before its first
insertion; scrollTop throws after that first insertion. Canonical Writer rows
1/2 at T+1/T+2 precede source initialization at virtual T+60 (cursor T). The
actual first source URL is serviced at T+75. After callback one completes,
row 3 is Writer-committed/Reader-confirmed with stored timestamp T+3 while
the virtual clock is still T+75. The second callback runs at virtual T+90.
Actual rows use canonical role='nex': §189's in-memory role='assistant' is
rejected by the unchanged schema. Both take appendChat's non-user branch.

The source excerpts, API decisions and silent polling catch are unchanged.
Element operations, faults, clock, timer dispatch and fetch delivery are
modeled. Allocation labels and unique row-N content associations are fixture
observations, not production trace IDs. Flask/canonical storage execute.

Requires adjacent unchanged exp_chat_recent_query_failure_2026_11_30.py,
SHA256 1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7,
for its reviewed JSONL bridge, containment and source/filesystem helpers.
That dependency is verified before importing it with bytecode disabled.

python exp_chat_display_failure_2026_11_30.py --code /tmp/fresh-505 \
  --workdir /tmp/new-display-evidence --output /tmp/new-display.results.json

Output/workdir refusals precede fixture side effects. Final receipt creation
is exclusive. Raw AppState.close monotonic timing fields remain in the full
receipt; only those four per case are normalized for semantic comparison.
No native browser/display fault, live outage, replay or delivery guarantee.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import sys


RUNTIME_HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
HELPER_NAME = 'exp_chat_recent_query_failure_2026_11_30.py'
HELPER_SHA = '1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7'
T = 1_700_000_000
SESSION = 'internal_focus_loop'
CLOSE_TIMINGS = ('started_monotonic', 'deadline_monotonic', 'elapsed_s', 'remaining_s')
CONTROLS = (
    {'name': 'normal', 'first_attempts': [2, 1], 'first_appends': [2, 1],
     'first_scroll_effects': [2, 1], 'fault_site': None,
     'final_fixture_associations': [2, 1, 3], 'final_allocation_labels': [1, 2, 3]},
    {'name': 'throw_before_first_insertion', 'first_attempts': [2], 'first_appends': [],
     'first_scroll_effects': [], 'fault_site': 'appendChild_before_first_insertion',
     'final_fixture_associations': [3], 'final_allocation_labels': [2]},
    {'name': 'throw_after_first_insertion', 'first_attempts': [2], 'first_appends': [2],
     'first_scroll_effects': [], 'fault_site': 'scrollTop_after_first_insertion',
     'final_fixture_associations': [2, 3], 'final_allocation_labels': [1, 2]},
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def load_helper(script):
    path = script.with_name(HELPER_NAME)
    assert sha(path.read_bytes()) == HELPER_SHA, 'Adjacent reviewed helper hash mismatch'
    assert sys.dont_write_bytecode
    spec = importlib.util.spec_from_file_location('nex_display_prior_helpers', path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    assert helper.RUNTIME_HEAD == RUNTIME_HEAD
    return helper, path


def model_element(allocation, callback, row_id):
    return {'model_element_allocation_id': allocation, 'created_by_callback': callback,
            'tag': 'div', 'class_name': 'chat-msg nex-msg',
            'inner_html': f'<div class="who">nex</div><div class="text">row-{row_id}</div><div class="chat-meta">(unprompted: )</div>',
            'fixture_row_label': f'row-{row_id}', 'fixture_associated_database_id': row_id}


def assert_close(report):
    assert report['success'] is True and report['deadline_exceeded'] is False
    for key in ('producer_threads_alive', 'producer_errors', 'scheduler_errors',
                'writer_errors', 'writer_threads_alive'):
        assert report[key] == []
    assert all(type(report[key]) in (int, float) and math.isfinite(report[key]) and report[key] >= 0
               for key in CLOSE_TIMINGS)
    budget = report['deadline_monotonic'] - report['started_monotonic']
    assert math.isclose(budget, 12.0, abs_tol=1e-6)
    assert math.isclose(report['elapsed_s'] + report['remaining_s'], budget, abs_tol=1e-6)


def run_case(code, workdir, node_script, node_binary, node_hash, control, helper, monkeypatch):
    folder = workdir / control['name']
    data = folder / 'data'
    data.mkdir(parents=True)
    model_calls, tool_calls, flask_calls, error_points = [], [], [], []
    bridge, state, result = None, None, None
    writers = {}
    with monkeypatch.context() as patch:
        for key in list(os.environ):
            if key.startswith('NEX5_'):
                patch.delenv(key, raising=False)
        patch.setenv('NEX5_DATA_DIR', str(data))
        patch.setenv('NEX5_ADMIN_HASH_FILE', str(data / 'admin.argon2'))
        patch.setenv('NEX5_SPEECH_ENABLED', 'false')
        patch.setenv('NEX5_TRACE_OVERLAY', '0')
        import errors as channel
        with helper.IsolatedErrorChannel(channel, folder) as error_scope:
            from flask import request
            import gui.server as server_module
            from gui.server import AppState, create_app
            from substrate import Reader, Writer, db_paths
            from substrate.init_db import init_all
            from theory_x.stage_capability.tools import ToolRegistry
            from voice.llm import VoiceClient

            def forbidden_model(url, payload):
                model_calls.append({'url': url})
                raise AssertionError('GET fixture reached model request callback')

            def forbidden_tool(registry, tool_name, **kwargs):
                tool_calls.append({'tool_name': tool_name})
                raise AssertionError('GET fixture reached tool execution entry')

            def observe_errors(label):
                events = error_scope.events()
                point = {'checkpoint': label, 'actual_recent_events': events,
                         'observed_recent_event_count': len(events)}
                error_points.append(point)
                assert events == [], point
                return point

            original_secret = server_module._ensure_secret
            secret_calls = []
            fixture_secret = b'research-display-failure-fixture-only'

            def fixture_session_secret():
                secret_calls.append('create_app')
                return fixture_secret

            patch.setattr(server_module, '_ensure_secret', fixture_session_secret)
            patch.setattr(ToolRegistry, 'execute', forbidden_tool)
            try:
                init_all()
                paths = db_paths()
                assert all(Path(path).resolve().is_relative_to(data.resolve()) for path in paths.values())
                for name, path in paths.items():
                    writers[name] = Writer(path, name=name)
                readers = {name: Reader(path) for name, path in paths.items()}
                state = AppState(writers=writers, readers=readers,
                                 voice=VoiceClient(request_fn=forbidden_model), now_fn=lambda: T)
                writer, reader = writers['conversations'], readers['conversations']

                def rows():
                    return [dict(row) for row in reader.read(
                        'SELECT id, session_id, role, content, register, timestamp FROM messages ORDER BY id')]

                assert rows() == []
                writer.write('INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)', (SESSION, T, 0))
                commits = []

                def commit_row(index, phase, virtual_clock):
                    row_id = writer.write(
                        'INSERT INTO messages (session_id, role, content, register, timestamp) VALUES (?, ?, ?, ?, ?)',
                        (SESSION, 'nex', f'row-{index}', '', T + index))
                    expected = {'id': row_id, 'session_id': SESSION, 'role': 'nex',
                                'content': f'row-{index}', 'register': '', 'timestamp': T + index}
                    assert row_id == index
                    visible = reader.read_one(
                        'SELECT id, session_id, role, content, register, timestamp FROM messages WHERE id=?', (row_id,))
                    assert dict(visible) == expected
                    receipt = {'phase': phase, 'virtual_clock_epoch_seconds': virtual_clock,
                               'writer_returned_row_id': row_id, 'reader_confirmed_row': dict(visible)}
                    commits.append(receipt)
                    return receipt

                for index in (1, 2):
                    commit_row(index, 'before_source_initialization', T + 60)
                initial_rows = rows()
                assert initial_rows == [item['reader_confirmed_row'] for item in commits]
                app = create_app(state)
                assert app.secret_key == fixture_secret and secret_calls == ['create_app']
                observe_errors('app_and_storage_ready')
                current_callback = [None]

                @app.before_request
                def observe_http_request():
                    call = {'method': request.method, 'path': request.full_path,
                            'fixture_callback_label': current_callback[0]}
                    flask_calls.append(call)
                    assert request.method == 'GET' and request.path == '/api/chat/recent'
                    assert current_callback[0] in (1, 2)

                client = app.test_client()
                bridge = helper.JsonlBridge([node_binary, str(node_script), str(code), control['name'], str(T + 60)], folder)
                ready = bridge.receive('ready')
                assert ready['case'] == control['name'] and ready['initial_cursor'] == T
                assert ready['initial_clock'] == T + 60 and ready['interval_ms'] == 15000
                assert ready['vm_contexts_created'] == 1
                assert ready['source_sha256'] == helper.SOURCE_PINS
                assert ready['node_instrument_sha256'] == node_hash
                assert ready['initial_snapshot']['cursor'] == T
                assert ready['initial_snapshot']['created_elements'] == ready['initial_snapshot']['appended_elements'] == []
                assert ready['initial_snapshot']['callback_count'] == ready['initial_snapshot']['fetch_count'] == 0
                assert rows() == initial_rows and flask_calls == []
                observe_errors('source_ready')
                polls, expected_created, expected_appended = [], [], []
                late_commit_ordering = None

                for callback, epoch in ((1, T + 75), (2, T + 90)):
                    expected_before_cursor = T if callback == 1 else T + 2
                    bridge.send({'kind': 'clock', 'epoch_seconds': epoch})
                    clock_set = bridge.receive('clock_set')
                    assert clock_set['after'] == epoch and clock_set['snapshot']['cursor'] == expected_before_cursor
                    assert clock_set['snapshot']['active_callback_ids'] == []
                    before_rows = rows()
                    assert before_rows == [item['reader_confirmed_row'] for item in commits]
                    assert len(before_rows) == callback + 1
                    observe_errors(f'before_callback_{callback}')
                    bridge.send({'kind': 'start', 'callback_id': callback})
                    started = bridge.receive('callback_started', callback)
                    generated = bridge.receive('get_request', callback, callback)
                    pending = bridge.receive('callback_pending', callback, callback)
                    assert clock_set['event_seq'] < started['event_seq'] < generated['event_seq'] < pending['event_seq']
                    assert generated['method'] == 'GET'
                    assert generated['url'] == f'/api/chat/recent?since={expected_before_cursor}'
                    assert pending['snapshot']['cursor'] == expected_before_cursor
                    assert pending['snapshot']['virtual_clock_epoch_seconds'] == epoch
                    assert pending['snapshot']['pending_fetch_request_ids'] == [callback]
                    current_callback[0] = callback
                    response = client.get(generated['url'])
                    raw_body = response.get_data()
                    payload = response.get_json()
                    expected_ids = [2, 1] if callback == 1 else [3]
                    expected_response_rows = [before_rows[row_id - 1] for row_id in expected_ids]
                    assert response.status_code == 200 and response.content_type == 'application/json'
                    assert payload == {'messages': expected_response_rows}
                    actual_ids = [row['id'] for row in payload['messages']]
                    assert actual_ids == expected_ids
                    body_text = raw_body.decode('utf-8')
                    assert json.loads(body_text) == payload and body_text.encode() == raw_body
                    assert rows() == before_rows
                    assert flask_calls[-1] == {'method': 'GET', 'path': generated['url'], 'fixture_callback_label': callback}
                    observe_errors(f'after_actual_GET_{callback}')
                    (folder / f'poll_{callback}.response.json').write_bytes(raw_body)
                    body_hash = sha(raw_body)
                    bridge.send({'kind': 'release_response', 'request_id': callback,
                                 'status': response.status_code, 'body_sha256': body_hash})
                    available = bridge.receive('response_available', callback, callback)
                    requested = bridge.receive('json_requested', callback, callback)
                    assert available['snapshot']['json_call_count'] == callback - 1
                    assert requested['snapshot']['json_call_count'] == callback
                    assert requested['snapshot']['json_consumption_count'] == callback - 1
                    assert requested['snapshot']['pending_json_request_ids'] == [callback]
                    bridge.send({'kind': 'release_body', 'request_id': callback,
                                 'body': body_text, 'body_sha256': body_hash})
                    released = bridge.receive('body_released', callback, callback)
                    consumed = bridge.receive('body_consumed', callback, callback)
                    settled = bridge.receive('api_fetch_settled', callback)
                    done = bridge.receive('callback_done', callback)
                    assert pending['event_seq'] < available['event_seq'] < requested['event_seq'] < released['event_seq'] < consumed['event_seq'] < settled['event_seq'] < done['event_seq']
                    assert consumed['body_sha256'] == body_hash and consumed['returned_message_ids'] == actual_ids
                    assert consumed['snapshot']['cursor'] == settled['snapshot']['cursor'] == expected_before_cursor
                    assert settled['outcome'] == 'fulfilled' and settled['returned_message_ids'] == actual_ids
                    assert done['callback_completed'] and done['violations'] == []
                    assert done['response_status'] == 200
                    assert done['own_json_call_count'] == done['own_json_consumption_count'] == 1
                    assert done['consumed_response'] == {'request_id': callback, 'callback_id': callback,
                                                         'body_sha256': body_hash, 'returned_message_ids': actual_ids}
                    expected_attempts = control['first_attempts'] if callback == 1 else [3]
                    expected_appends = control['first_appends'] if callback == 1 else [3]
                    expected_scroll_effects = control['first_scroll_effects'] if callback == 1 else [3]
                    for key, expected in (('own_append_attempts', expected_attempts),
                                          ('own_scroll_attempts', expected_appends),
                                          ('own_scroll_effects', expected_scroll_effects)):
                        actual = done[key]
                        assert [item['fixture_associated_database_id'] for item in actual] == expected
                        assert all(item['source_cursor_at_boundary'] == T + callback + 1 for item in actual)
                        assert all(settled['event_seq'] < item['event_seq'] < done['event_seq'] for item in actual)
                    for row_id in expected_attempts:
                        expected_created.append(model_element(len(expected_created) + 1, callback, row_id))
                    for row_id in expected_appends:
                        expected_appended.append(next(item for item in expected_created
                                                      if item['created_by_callback'] == callback and item['fixture_associated_database_id'] == row_id))
                    snapshot = done['snapshot']
                    assert snapshot['created_elements'] == expected_created
                    assert snapshot['appended_elements'] == expected_appended
                    assert snapshot['created_element_count'] == len(expected_created)
                    assert snapshot['append_count'] == len(expected_appended)
                    assert done['append_delta_since_previous_completion'] == len(expected_appends)
                    assert snapshot['cursor'] == T + callback + 1
                    assert snapshot['json_call_count'] == snapshot['json_consumption_count'] == callback
                    assert snapshot['active_callback_ids'] == snapshot['pending_fetch_request_ids'] == snapshot['pending_json_request_ids'] == []
                    assert snapshot['callback_completion_order'] == list(range(1, callback + 1))
                    faults = done['own_planned_faults']
                    expected_site = control['fault_site'] if callback == 1 else None
                    assert [fault['site'] for fault in faults] == ([expected_site] if expected_site else [])
                    if faults:
                        fault = faults[0]
                        point = fault['snapshot_at_throw']
                        assert fault['fixture_associated_database_id'] == 2 and fault['fixture_row_label'] == 'row-2'
                        assert fault['model_element_allocation_id'] == 1
                        assert point['cursor'] == T + 2 and point['virtual_clock_epoch_seconds'] == T + 75
                        assert point['json_call_count'] == point['json_consumption_count'] == 1
                        assert point['created_element_count'] == 1 and point['created_elements'] == [model_element(1, 1, 2)]
                        assert point['appended_elements'] == expected_appended
                        assert point['append_count'] == len(control['first_appends'])
                        assert point['scroll_effect_count'] == 0
                        assert point['completed_callback_count'] == 0 and point['active_callback_ids'] == [1]
                        assert fault['insertion_already_occurred'] == bool(control['first_appends'])
                        assert settled['event_seq'] < fault['event_seq'] < done['event_seq']
                    assert rows() == before_rows
                    observe_errors(f'after_callback_{callback}')
                    polls.append({'callback_id': callback, 'virtual_clock_epoch_seconds': epoch,
                                  'clock_ack': clock_set, 'callback_started': started,
                                  'source_request': generated, 'pending_callback': pending,
                                  'status': response.status_code, 'content_type': response.content_type,
                                  'actual_response_body': body_text, 'actual_response_body_sha256': body_hash,
                                  'python_inspected_actual_payload': payload,
                                  'response_message_ids': actual_ids,
                                  'response_body_gates': {'response_available': available, 'source_json_requested': requested,
                                                          'body_released': released, 'source_body_consumed': consumed},
                                  'api_fetch_settlement': settled, 'completed_callback': done,
                                  'database_rows_before_callback': before_rows, 'database_rows_after_callback': rows()})
                    if callback == 1:
                        late_commit = commit_row(3, 'after_callback_one_completed_before_callback_two', T + 75)
                        assert rows() == [item['reader_confirmed_row'] for item in commits]
                        bridge.send({'kind': 'checkpoint', 'label': 'row_3_committed_after_completed_callback_one'})
                        checkpoint = bridge.receive('checkpoint')
                        assert checkpoint['snapshot']['callback_completion_order'] == [1]
                        assert checkpoint['snapshot']['callback_count'] == checkpoint['snapshot']['fetch_count'] == 1
                        assert checkpoint['snapshot']['cursor'] == T + 2
                        assert checkpoint['snapshot']['virtual_clock_epoch_seconds'] == T + 75
                        assert checkpoint['snapshot']['active_callback_ids'] == [] and checkpoint['violations'] == []
                        late_commit_ordering = {'after_callback_one_completion_event_seq': done['event_seq'],
                                               'real_writer_and_reader_receipt': late_commit,
                                               'source_checkpoint_after_commit': checkpoint,
                                               'database_rows_after_commit': rows(),
                                               'timestamp_scope': 'Stored row timestamp is T+3; actual insertion follows callback one while the explicit virtual clock remains T+75.'}
                        observe_errors('late_row_committed')
                terminal = bridge.finish()
                final = terminal['receipt']
                assert final['source_sha256'] == helper.SOURCE_PINS
                assert final['node_instrument_sha256'] == node_hash and final['vm_contexts_created'] == 1
                assert final['executed_excerpts'] == helper.excerpt_receipts(code)
                assert final['final_snapshot'] == polls[-1]['completed_callback']['snapshot']
                assert final['clock_changes'] == [{'before': T + 60, 'after': T + 75}, {'before': T + 75, 'after': T + 90}]
                assert final['violations'] == []
                assert [event['event_seq'] for event in final['events']] == list(range(1, len(final['events']) + 1))
                operations = {'element_created', 'append_attempt', 'element_appended', 'scroll_attempt', 'scroll_effect', 'planned_display_fault'}
                normal_operations = ['element_created', 'append_attempt', 'element_appended', 'scroll_attempt', 'scroll_effect']
                first_operations = normal_operations * 2 if control['name'] == 'normal' else (
                    ['element_created', 'append_attempt', 'planned_display_fault'] if control['name'] == 'throw_before_first_insertion'
                    else ['element_created', 'append_attempt', 'element_appended', 'scroll_attempt', 'planned_display_fault'])
                for callback, expected in ((1, first_operations), (2, normal_operations)):
                    actual = [event['kind'] for event in final['events'] if event['kind'] in operations and event.get('callback_id') == callback]
                    assert actual == expected
                elements = final['final_snapshot']['appended_elements']
                assert [e['fixture_associated_database_id'] for e in elements] == control['final_fixture_associations']
                assert [e['model_element_allocation_id'] for e in elements] == control['final_allocation_labels']
                assert len(flask_calls) == 2 and all(call['method'] == 'GET' for call in flask_calls)
                assert model_calls == tool_calls == []
                assert rows() == [item['reader_confirmed_row'] for item in commits]
                disk = error_scope.observe_disk()
                assert disk['exists'] is False and disk['handler_count'] == 0
                assert disk['raw_text'] == '' and disk['lazy_sink_failed'] is False
                result = {'case': control['name'], 'control': control,
                          'canonical_paths_relative_to_case_data': {name: str(Path(path).relative_to(data)) for name, path in paths.items()},
                          'initialization_ready': {'node_ready': ready, 'database_rows_at_ready': initial_rows},
                          'message_commits': commits, 'polls': polls, 'late_commit_ordering': late_commit_ordering,
                          'node_terminal': terminal, 'database_rows_final': rows(),
                          'actual_flask_requests': flask_calls,
                          'actual_source_GET_calls': sum(call['method'] == 'GET' for call in flask_calls),
                          'chat_POST_calls': sum(call['method'] == 'POST' for call in flask_calls),
                          'model_request_fn_calls': len(model_calls), 'tool_registry_execute_calls': len(tool_calls),
                          'actual_error_ring_observations': error_points, 'actual_error_disk_observation': disk,
                          'session_secret_boundary': {'fixture_provider_calls': len(secret_calls),
                                                      'persistent_helper_substituted': True,
                                                      'session_initialization_tested': False}}
            finally:
                if bridge is not None:
                    bridge.close()
                if state is not None:
                    close_report = state.close()
                    assert_close(close_report)
                    if result is not None:
                        observe_errors('after_AppState_close')
                        assert error_scope.observe_disk() == result['actual_error_disk_observation']
                        assert rows() == result['database_rows_final']
                        result['cleanup'] = {'state_close_report': close_report,
                                             'bridge_closed_successfully': bridge.closed,
                                             'database_rows_after_close': rows()}
                else:
                    for writer in writers.values():
                        writer.close()
        assert result is not None
        isolation = error_scope.receipt
        result['error_channel_isolation'] = {key: isolation[key] for key in (
            'substitutions', 'disk_destination_relative_to_case', 'named_logger_configuration_restored',
            'channel_globals_restored_by_identity', 'fixture_handlers_closed',
            'original_function_identities_preserved', 'fixture_handlers_created_and_closed')}
        result['error_channel_isolation']['scope'] = 'Original function identities and restored state are verified; empty ring/disk snapshots do not assert a count of record or sink invocations.'
    assert server_module._ensure_secret is original_secret
    result['session_secret_boundary']['original_helper_binding_restored'] = True
    return result


def semantic_projection(receipt):
    projection = copy.deepcopy(receipt)
    projection.pop('semantic_comparison', None)
    for case in projection['cases']:
        report = case['cleanup']['state_close_report']
        assert_close(report)
        for key in CLOSE_TIMINGS:
            report[key] = '<OBSERVED_FINITE_NONNEGATIVE_MONOTONIC_TIMING>'
    return projection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--code', type=Path, required=True)
    parser.add_argument('--workdir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--node', default='node')
    args = parser.parse_args()
    code, workdir, output = args.code.resolve(), args.workdir.resolve(), args.output.resolve()
    problem = None
    if output == code or output.is_relative_to(code):
        problem = 'output_inside_runtime'
    elif args.output.exists() or args.output.is_symlink() or output.exists():
        problem = 'output_already_exists_or_symlink'
    elif workdir == code or workdir.is_relative_to(code):
        problem = 'workdir_inside_runtime'
    elif args.workdir.exists() or args.workdir.is_symlink() or workdir.exists():
        problem = 'workdir_already_exists_or_symlink'
    elif workdir == output or workdir.is_relative_to(output):
        problem = 'output_would_be_evidence_directory'
    if problem:
        print(json.dumps({'exitcode': 3, 'abort_reason': 'unsafe_output_or_workdir',
                          'detail': problem, 'receipt_written': False}, sort_keys=True))
        return 3
    sys.dont_write_bytecode = True
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    script = Path(__file__).resolve()
    helper, helper_path = load_helper(script)
    node_script = script.with_name('exp_chat_display_failure_source_2026_11_30.cjs')
    artifact_pins = {path.name: sha(path.read_bytes()) for path in (script, node_script, helper_path)}
    assert helper.git(code, 'rev-parse', 'HEAD') == RUNTIME_HEAD
    assert helper.git(code, 'status', '--porcelain', '--untracked-files=all') == ''
    sources = helper.verify_sources(code)
    before = helper.runtime_snapshot(code)
    workdir.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(code))
    import pytest
    cases = [run_case(code, workdir, node_script, args.node, artifact_pins[node_script.name], control,
                      helper, pytest.MonkeyPatch) for control in CONTROLS]
    after = helper.runtime_snapshot(code)
    assert before == after, 'Runtime files/directories/symlinks changed, including ignored entries'
    assert helper.verify_sources(code) == sources
    assert helper.git(code, 'status', '--porcelain', '--untracked-files=all') == ''
    assert artifact_pins == {path.name: sha(path.read_bytes()) for path in (script, node_script, helper_path)}
    receipt = {'artifact': 'Actual canonical-storage/Flask recent GETs with modeled first-insertion display faults',
               'runtime_head': RUNTIME_HEAD, 'runtime_tree': helper.git(code, 'rev-parse', 'HEAD^{tree}'),
               'artifact_pins': artifact_pins, 'source_sha256_before': sources, 'source_sha256_after': helper.verify_sources(code),
               'helper_dependency': {'adjacent_filename': HELPER_NAME, 'sha256': HELPER_SHA,
                                     'bytecode_disabled_before_import': sys.dont_write_bytecode,
                                     'used_components': ['JsonlBridge', 'IsolatedErrorChannel', 'source/excerpt checks', 'complete runtime filesystem snapshot', 'git identity reader']},
               'python_version': platform.python_version(), 'pytest_version': pytest.__version__,
               'corpus_schema_adaptation': {'source_model_role': 'assistant', 'canonical_fixture_role': 'nex',
                                             'reason': 'Pinned messages schema accepts user/nex/system; source-model assistant is invalid for actual Writer storage. Source inspection establishes that both roles use the unchanged non-user appendChat rendering branch; actual row/body evidence here uses only nex.'},
               'T': T, 'control_inventory': list(CONTROLS), 'cases_passed': len(cases), 'cases': cases,
               'actual_source_GET_calls': sum(case['actual_source_GET_calls'] for case in cases),
               'chat_POST_calls': sum(case['chat_POST_calls'] for case in cases),
               'model_request_fn_calls': sum(case['model_request_fn_calls'] for case in cases),
               'tool_registry_execute_calls': sum(case['tool_registry_execute_calls'] for case in cases),
               'runtime_integrity': {'tracked_checkout_clean_before_and_after': True,
                                     'all_files_directories_symlinks_unchanged_including_ignored': True,
                                     'regular_files_checked': sum(item['kind'] == 'file' for item in before.values()),
                                     'filesystem_entries_checked': len(before),
                                     'runtime_error_log_paths_before': [name for name in before if name.startswith('logs/errors.log')],
                                     'runtime_error_log_paths_after': [name for name in after if name.startswith('logs/errors.log')]},
               'claim_boundaries': [
                   'Actual canonical Writer/Reader, storage initialization and Flask test-client recent GETs execute; no external HTTP transport or network-isolation claim.',
                   'One persistent VM per case executes unchanged pinned source excerpts. Clock, registered timer dispatch, response/body gates and element operations are explicit models.',
                   'The apiFetch binding is tapped with extra observer reactions while returning its original promise; its source body and polling catch are unchanged.',
                   'Faults are deliberately thrown by modeled appendChild/scrollTop operations; no native DOM/browser fault or live host observation is claimed.',
                   'Allocation labels are instrument IDs. Database-row association uses unique fixture row-N rendered content; appendChat receives no production message trace ID.',
                   'Stored row3 timestamp T+3 is separate from its actual Writer commit after callback one completes while the explicit virtual clock remains T+75.',
                   'Error-ring and disk states are observed at listed checkpoints with isolated rings/evidence-owned sink paths; zero state is not an invocation count.',
                   'A fixture session-secret provider replaces persistent _ensure_secret initialization, then its original binding is restored; authentication/session initialization is outside scope.',
                   'The two completed callbacks establish this controlled sequence, not permanent omission, automatic retry, complete delivery, pagination or recovery guarantees.',
                   'Raw AppState.close timing fields are retained. Only those four per case are normalized for semantic comparison; all source/body/fault/operation/storage/integrity observations remain unchanged.',
                   'No production fix, specification/policy choice, activation or Gate advancement is made.']}
    receipt['semantic_comparison'] = {'sha256': sha(canonical(semantic_projection(receipt))),
                                      'normalizations': ['Only cleanup.state_close_report.' + field + ' in each case' for field in CLOSE_TIMINGS],
                                      'raw_receipt_byte_identity_claimed': False}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8') as handle:
        json.dump(receipt, handle, indent=2, ensure_ascii=False)
        handle.write('\n')
    print(json.dumps({'cases_passed': len(cases), 'actual_source_GET_calls': receipt['actual_source_GET_calls'],
                      'statuses': [[poll['status'] for poll in case['polls']] for case in cases],
                      'final_fixture_associations': [[e['fixture_associated_database_id'] for e in case['node_terminal']['receipt']['final_snapshot']['appended_elements']] for case in cases],
                      'final_allocation_labels': [[e['model_element_allocation_id'] for e in case['node_terminal']['receipt']['final_snapshot']['appended_elements']] for case in cases],
                      'semantic_sha256': receipt['semantic_comparison']['sha256'], 'output': str(output)}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
