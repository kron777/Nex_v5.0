"""Independently validate three immutable actual PM/Fountain receipts.

No NEX producer, prompt builder, matcher, model or clock is executed here.
The companion closed_store_audit.py supplies the separately recorded original
Reader readback. Full raw differences are retained; this audit deliberately
does not make random draws or physical timestamps equal between executions.
"""
from __future__ import annotations

import ast
from collections import Counter, defaultdict
import copy
from datetime import datetime
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

BASE = Path('/workspace/scratch/2c1bbb32384d')
HERE = BASE / 'problem-close-fountain-independent'
RUNTIME = BASE / 'nex-problem-close-fountain-review505'
HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
DRIVER = BASE / 'problem-close-fountain-evidence/exp_problem_close_fountain_actual_2026_11_30.py'
DRIVER_SHA = 'b071eb08a09172ab0e9d0fb8e40863dcc3d0a2ec32b5f206bffd8311aeeee99b'
PROTOCOL_SHA = '8fd9b525b1ed71f39382b4ef00fc93fd94dc18489656e60669f3f2c3294aa132'
RUNS = {
    'author': (BASE / 'problem-close-fountain-evidence/author.results.json', BASE / 'problem-close-fountain-evidence/author-run', 'db26751d05414f5137f10b3391ed7452444dc36bf34f761c0da54dc67c66ae44'),
    'independent': (HERE / 'independent.results.json', HERE / 'run', 'dee8eb6ff7ae95957ecea40184e6e23bd4f2397c2630099590837a999fa6676f'),
    'root': (BASE / 'problem-close-fountain-root.results.json', BASE / 'problem-close-fountain-root-run', '3897132cb996cf8e6cc8cf04444ed3681156ef68eeebc91b405403d4349194d3'),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canon(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def write(path, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    path.write_bytes(raw)
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha(raw)}


def only(items):
    items = list(items)
    assert len(items) == 1, len(items)
    return items[0]


def calls(items, method):
    return [x for x in items if x['method'] == method]


def sql(text):
    return ' '.join(text.split())


def tables_changed(before, after):
    return sorted((db, table) for db in set(before) | set(after)
                  for table in set(before.get(db, {})) | set(after.get(db, {}))
                  if before.get(db, {}).get(table) != after.get(db, {}).get(table))


def rows(store, db, table):
    return store[db][table]


def by_id(items, field='id'):
    return {r[field]: r for r in items}


def ast_value(path, name):
    for node in ast.parse(path.read_text()).body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        if any(isinstance(x, ast.Name) and x.id == name for x in targets):
            return ast.literal_eval(node.value)
    raise AssertionError(name)


def prompt_inputs():
    generator = RUNTIME / 'theory_x/stage6_fountain/generator.py'
    template = ast_value(generator, '_DRIFT_SYSTEM_PROMPT_TEMPLATE')
    modes = RUNTIME / 'theory_x/modes/modes.py'
    pool = ast_value(modes, '_BASE_DRIFT_EXAMPLES')
    for node in ast.parse(modes.read_text()).body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == 'MODES':
            mode = only(v for k, v in zip(node.value.keys, node.value.values) if ast.literal_eval(k) == 'normal')
            expr = only(k.value for k in mode.keywords if k.arg == 'drift_prompt_examples')
            assert isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add) and expr.left.id == '_BASE_DRIFT_EXAMPLES'
            pool += ast.literal_eval(expr.right)
            assert ast.literal_eval(only(k.value for k in mode.keywords if k.arg == 'drift_prompt_focus')) == ''
    return template, {' / '.join('"' + x + '"' for x in choice): list(choice) for choice in itertools.permutations(pool, 3)}


def prompt_manifest(prompt):
    out = []
    for i, block in enumerate(re.split(r'\n\s*\n', prompt or '')):
        if block.strip():
            out.append([i, block.strip().splitlines()[0][:48], hashlib.blake2b(block.encode('utf-8', 'replace'), digest_size=8).hexdigest(), len(block), block.strip().replace('\n', ' ')[:96]])
    return out


def within(ts, call):
    assert call['started_real_time'] <= ts <= call['returned_real_time'], (ts, call['method'])


def store_except(before, after, permitted):
    changed = tables_changed(before, after)
    assert set(changed) <= set(permitted), changed
    return changed


def validate(name, result, workdir, template, example_choices):
    assert result['script_sha256'] == DRIVER_SHA and result['protocol_sha256'] == PROTOCOL_SHA
    assert result['runtime_head'] == HEAD
    assert all(result['object_ownership'].values()) and all(result['restoration'].values())
    for key in ('network_guard_attempts', 'embedding_guard_attempts', 'model_guard_attempts', 'unexpected_outside_writes', 'observer_failures', 'restore_errors', 'canonical_api_exceptions'):
        assert result[key] == [], key
    assert result['stderr_text'] == ''
    integrity = result['integrity']
    assert integrity['runtime_entry_count_including_ignored'] == 1101
    assert integrity['runtime_unchanged'] and integrity['runtime_before_sha256'] == integrity['runtime_after_sha256']
    assert len(integrity['known_external_paths']) == 24 and integrity['external_before'] == integrity['external_after']
    assert json.loads((workdir / 'integrity.json').read_text()) == integrity
    assert result['closed_store_readback'] == result['logical_store_final']
    assert result['closed_schema_readback'] == result['schema_final']
    assert result['closed_database_files_before_readback'] == result['closed_database_files_after_readback']
    assert all(x['queue_pending'] == 0 and x['worker_reference_cleared'] for x in result['close_receipts'])
    assert len(result['close_receipts']) == 6

    named, imported = result['source_pins'], result['imported_runtime_python_sources']
    union = dict(named)
    for path, expected in imported.items():
        if path in union:
            assert union[path] == expected
        union[path] = expected
    for path, expected in union.items():
        assert sha((RUNTIME / path).read_bytes()) == expected, path
        assert sha(subprocess.check_output(['git', '-C', str(RUNTIME), 'show', HEAD + ':' + path])) == expected, path
    assert len(named) == 48 and len(set(named) & set(imported)) == 40
    assert len(imported) == (90 if name == 'root' else 88)

    all_calls = result['all_observed_calls']
    api = result['all_observed_canonical_api_io']
    stmts = result['all_observed_canonical_statement_outcomes']
    counts = result['source_profile_totals']
    assert len(counts) == 69 and len(all_calls) == 148 and len(api) == 1529 and len(stmts) == 5046
    assert set(result['source_call_inventory']) == set(counts)
    for method, source in result['source_call_inventory'].items():
        tree = ast.parse((RUNTIME / source['path']).read_text())
        function_name = method.split('.')[-1]
        assert any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                   and node.name == function_name
                   and min([node.lineno] + [d.lineno for d in node.decorator_list]) == source['first_line']
                   for node in ast.walk(tree)), (method, source)
    assert Counter(x['method'] for x in api) == {'write': 422, 'write_many': 8, 'read': 1097, 'read_one': 2}
    for call in all_calls:
        assert call['returned'] and call['exception'] is None
        assert call['started_real_time'] <= call['returned_real_time']
    assert all(x['returned'] and x['exception'] is None for x in api)
    profiled = Counter()
    for row in result['source_profile_counts']:
        profiled[row['method']] += row['count']
    assert all(profiled[method] == count for method, count in counts.items())
    for method, count in Counter(x['method'] for x in all_calls).items():
        assert counts[method] == count
    connections = by_id(result['canonical_connection_events'], 'connection_index')
    assert list(connections) == list(range(1, 1183))
    for statement in stmts:
        assert statement['connection_index'] in connections
        assert statement['db_path'] == connections[statement['connection_index']]['db_path']
        assert Path(statement['db_path']).resolve().is_relative_to(workdir / 'data')
    assert len(result['canonical_connection_cleanup']) == 1182
    assert len({x['connection_index'] for x in result['canonical_connection_cleanup']}) == 1182
    exceptions = [x for x in stmts if x['exception'] is not None]
    assert exceptions == result['ancillary_statement_exceptions'] and len(exceptions) == 12
    assert Counter(x['exception']['message'] for x in exceptions) == {'no such table: momentum': 3, 'no such table: affect_state': 6, 'no such table: identity_log': 3}
    assert all(x['exception']['type'] == 'OperationalError' and not x['returned'] for x in exceptions)
    assert all(x['returned'] for x in stmts if x['exception'] is None)
    assert len(result['logging_records']) == 12
    for exc, log in zip(exceptions, result['logging_records']):
        assert log['name'] == 'substrate.schema_tripwire' and log['level'] == 'ERROR'
        assert log['message'] == 'SCHEMA TRIPWIRE: ' + exc['exception']['message'] + ' | sql: ' + exc['args'][0]
        assert log['phase'] == exc['phase']
    assert len(result['error_channel_events']) == 3
    assert counts['errors.record'] == counts['errors._to_disk'] == 3 and counts['errors._disk_sink'] == 0
    assert not result['error_channel_disk']['exists'] and result['error_channel_disk']['raw_text'] == ''
    assert result['error_channel_disk']['raw_sha256'] == sha(b'')

    partial = json.loads((workdir / 'partial-observations.json').read_text())
    assert partial['complete_three_stage_body'] and partial['completed_stages'] == 3
    for p, key in [('calls', 'all_observed_calls'), ('canonical_api_io', 'all_observed_canonical_api_io'), ('canonical_statement_outcomes', 'all_observed_canonical_statement_outcomes'), ('logging', 'logging_records'), ('connection_cleanup', 'canonical_connection_cleanup'), ('close_receipts', 'close_receipts'), ('profile_counts', 'source_profile_counts'), ('observer_failures', 'observer_failures'), ('restore_errors', 'restore_errors')]:
        assert partial[p] == result[key], p
    assert partial['stderr'] == result['stderr_text']

    init, constructed, produced = (result[k] for k in ('logical_store_initialized', 'logical_store_constructed', 'logical_store_after_production'))
    assert tables_changed(init, constructed) == [('dynamic', x) for x in ('emphasis_log', 'fountain_prompt_blocks', 'fountain_retrieval_log', 'topic_gate_shadow_log')]
    assert all(constructed[db][table] == [] for db, table in tables_changed(init, constructed))
    constructor_api = [x for x in api if x['phase'] == 'construct_components']
    assert len(constructor_api) == 25 and Counter(x['method'] for x in constructor_api) == {'write': 24, 'read': 1}
    seeds = by_id(rows(init, 'beliefs', 'beliefs'))
    assert len(seeds) == 76
    store_except(constructed, produced, [('conversations', 'open_problems'), ('conversations', 'narrative_log'), ('conversations', 'sqlite_sequence')])
    problems = by_id(rows(produced, 'conversations', 'open_problems'))
    assert list(problems) == result['problem_ids'] and len(problems) == 3
    opens = calls(all_calls, 'ProblemMemory.open')
    tag_calls = calls(all_calls, 'tag_protocol.generate')
    narratives = calls(all_calls, 'SelfNarrative.write_narrative')
    for opening, tagging in zip(opens, tag_calls):
        row = problems[opening['result']]
        assert [row['title'], row['description']] == opening['args']
        assert row['state'] == 'open' and row['observations'] == '[]'
        assert row['created_at'] == row['last_touched_at'] and row['resolved_at'] is None
        within(row['created_at'], opening)
        assert tagging['args'] == [row['title'] + ' ' + row['description']]
        assert json.loads(row['tags']) == tagging['result']
        hook = only(c for c in narratives if c['args'][1:] == ['problem_opened', row['id']])
        assert hook['args'][0] == "Beginning to track open problem: '" + row['title'] + "'"
        within(hook['started_real_time'], opening)
        within(hook['returned_real_time'], opening)
    creation_times = [problems[x['result']]['created_at'] for x in opens]
    assert creation_times[0] < creation_times[1] < creation_times[2]

    winner = result['selected_winner']
    chosen_id = winner['id']
    close = result['close_control']
    assert close['result'] is None
    close_call = only(calls(close['calls'], 'ProblemMemory.close'))
    assert close_call['args'] == [chosen_id] and close_call['result'] is None
    before_row = by_id(rows(close['store_before'], 'conversations', 'open_problems'))[chosen_id]
    after_row = by_id(rows(close['store_after'], 'conversations', 'open_problems'))[chosen_id]
    other_before = {k: v for k, v in by_id(rows(close['store_before'], 'conversations', 'open_problems')).items() if k != chosen_id}
    other_after = {k: v for k, v in by_id(rows(close['store_after'], 'conversations', 'open_problems')).items() if k != chosen_id}
    assert other_before == other_after
    assert {k for k in before_row if before_row[k] != after_row[k]} == {'state', 'resolved_at', 'last_touched_at'}
    assert after_row['state'] == 'closed' and after_row['resolved_at'] == after_row['last_touched_at'] > before_row['last_touched_at']
    within(after_row['resolved_at'], close_call)
    assert close['store_before'] == result['cases'][0]['store_after']
    store_except(close['store_before'], close['store_after'], [('conversations', 'open_problems'), ('conversations', 'narrative_log'), ('conversations', 'sqlite_sequence')])
    close_write = only(x for x in close['io'] if x['method'] == 'write' and x['sql'].startswith('UPDATE open_problems'))
    assert close_write['params'] == [after_row['resolved_at'], after_row['resolved_at'], chosen_id]
    assert close_write['result'] == 3  # observed cursor.lastrowid, not changed-row count
    resume = result['resume_control']
    assert resume['store_before'] == resume['store_after'] == result['cases'][1]['store_after']
    projection_columns = ('id', 'title', 'description', 'state', 'created_at', 'last_touched_at', 'plan', 'observations', 'resolved_at')
    expected_resume = {k: after_row[k] for k in projection_columns}
    expected_resume['observations'] = json.loads(after_row['observations'])
    assert resume['result'] == expected_resume and resume['stored_full_row'] == after_row
    assert len(resume['io']) == 1 and resume['io'][0]['method'] == 'read_one'
    assert len(resume['calls']) == 1 and resume['calls'][0]['result'] == expected_resume

    activation_state = {}
    stage_summaries = []
    prior_stage = produced
    retrieval_parts = []
    stable_branches = result['cases'][0]['arguments']['dynamic_status']['branches']
    # The source's boot timestamp is not separately observed. Bound the single
    # possible original timestamp using each actual status call's start/end,
    # its integer uptime and completed real Bonsai initialization.
    possible_boot_lower = max(b['last_attended_at'] for b in stable_branches)
    possible_boot_upper = result['cases'][0]['arguments']['calls'][0]['started_real_time']
    log_segments = re.findall(r'=== Retrieval at ([0-9.]+) \(2 beliefs\) ===\n(.*?)(?==== Retrieval at |\Z)', result['retrieval_log']['text'], re.S)
    assert len(log_segments) == 3
    assert sha(result['retrieval_log']['text'].encode()) == result['retrieval_log']['sha256']
    assert (workdir / result['retrieval_log']['relative_path']).read_text() == result['retrieval_log']['text']
    for index, case in enumerate(result['cases']):
        stage = ('open', 'closed', 'resumed')[index]
        assert case['stage'] == stage
        assert json.loads((workdir / f'{index+1}_{stage}/observation.json').read_text()) == case
        expected_before = produced if index == 0 else close['store_after'] if index == 1 else resume['store_after']
        assert case['store_before_build'] == expected_before
        assert rows(case['store_after'], 'beliefs', 'beliefs') == list(seeds.values())
        assert case['selected'] == winner
        assert case['selected_full_row'] == (problems[chosen_id] if index == 0 else after_row)
        assert case['matcher_selected_ids'] == ([chosen_id] if index == 0 else [])
        build = only(calls(case['builder_calls'], 'FountainGenerator._build_prompt'))
        args = case['arguments']
        assert args['belief_count'] == 76 and args['tier_dist'] == {'1': 76}
        assert build['args'] == [args['dynamic_status'], 76, {'1': 76}]
        assert build['result'] == [case['prompt'], case['retrieval_manifest']]
        assert args['calls'][0]['result'] == args['dynamic_status']
        status = args['dynamic_status']
        assert status['total_branches'] == len(status['branches']) == 10
        assert status['active_branch_count'] == sum(b['focus_num'] > 0.05 for b in status['branches']) == 0
        assert all(b['last_attended_at'] < args['calls'][0]['started_real_time'] for b in status['branches'])
        assert status['branches'] == stable_branches
        assert status['aggregate_focus'] == status['aggregate_texture'] == 'a'
        assert status['aperture'] == 0.5 and status['consolidation_active'] is False and status['pipeline_runs'] == 0
        uptime = status['uptime_seconds']
        assert type(uptime) is int and uptime >= 0
        possible_boot_lower = max(possible_boot_lower, args['calls'][0]['started_real_time'] - uptime - 1)
        possible_boot_upper = min(possible_boot_upper, args['calls'][0]['returned_real_time'] - uptime)
        assert possible_boot_lower < possible_boot_upper
        assert args['io'][0]['result'] == [{'cnt': 76}] and args['io'][1]['result'] == [{'tier': 1, 'cnt': 76}]
        assert case['builder_calls'] == [c for c in all_calls if c['phase'] == 'build_' + stage]
        assert case['builder_io'] == [x for x in api if x['phase'] == 'build_' + stage]
        assert case['builder_statement_outcomes'] == [x for x in stmts if x['phase'] == 'build_' + stage]
        for call in case['builder_calls'][1:]:
            within(call['started_real_time'], build)
            within(call['returned_real_time'], build)
        selector = only(calls(case['builder_calls'], 'ProblemMemory.select_for_injection'))
        assert selector['result'] == winner
        select_read = only(x for x in case['builder_io'] if x['caller_name'] == 'select_for_injection')
        assert sql(select_read['sql']) == 'SELECT id, title, description, observations FROM open_problems WHERE created_at > ?'
        assert select_read['params'] == [selector['args'][0] - 14 * 86400]
        assert build['started_real_time'] <= selector['args'][0] <= selector['started_real_time']
        expected_candidates = {pid: {k: row[k] for k in ('id', 'title', 'description', 'observations')} for pid, row in problems.items()}
        assert by_id(select_read['result']) == expected_candidates
        assert select_read['result'][0]['id'] == chosen_id
        assert all(c['result'] is True for c in calls(case['builder_calls'], 'problem_classify.is_real_question'))
        assert all(c['result'] is False for c in calls(case['builder_calls'], 'problem_classify.is_template'))
        assert all(c['result'] is True for c in calls(case['builder_calls'], 'problem_classify.has_anchor') + calls(case['builder_calls'], 'crystallizer._has_anchor'))
        for key in ('_total_fires', '_last_problem_injection_ts'):
            assert case['generator_before'][key] == case['generator_after'][key] == 0
        assert case['generator_after']['_pending_problem_injection'] == winner
        block = ('A question you posed yourself is still open — attend to this instead of drifting:\n'
                 f"  {winner['title']}\n  {(winner['description'] or '')[:400]}\n"
                 'One step forward. One observation, hypothesis, or question.')
        assert case['problem_block'] == block and case['problem_block_count'] == case['prompt'].count(block) == 1
        assert sha(case['prompt'].encode()) == case['prompt_sha256']
        assert prompt_manifest(case['prompt']) == case['generator_after']['_last_prompt_blocks']

        retrieved_call = only(calls(case['builder_calls'], 'FountainGenerator._retrieve_context_beliefs'))
        retrieved = retrieved_call['result']
        assert len(retrieved) == 2 and len({x['id'] for x in retrieved}) == 2
        for belief in retrieved:
            original = seeds[belief['id']]
            for k in ('id', 'content', 'source', 'tier', 'confidence', 'created_at'):
                assert belief[k] == original[k]
            assert belief['boost_value'] == 1.0
        assert case['retrieval_manifest'] == [[b['id'], 'seed', i+1, None] for i, b in enumerate(retrieved)]
        seed_read = only(x for x in case['builder_io'] if x.get('sql') and 'ORDER BY RANDOM()' in x['sql'] and 'source IN' in x['sql'])
        assert seed_read['result'] == retrieved
        assert seed_read['params'] == ['koan', 'tao', 'dont_know', 'heart_sutra', 'keystone_seed', 'reification_recognition', 'self_location', 'alpha', 'identity', 2]
        inline = re.search(r'For style reference only \(do NOT echo, do NOT list, do NOT quote\): (.*?)\n', case['prompt']).group(1)
        assert inline in example_choices
        footer = case['prompt'].split('\n')[-1]
        possible_times = {datetime.fromtimestamp(t, ZoneInfo('Africa/Johannesburg')).strftime('%H:%M') for t in (build['started_real_time'], build['returned_real_time'])}
        assert footer in {f'Time: {clock}  |  Beliefs held: 76' for clock in possible_times}
        rebuilt_prompt = '\n'.join([template.format(focus_block='\n', examples_inline=inline, examples_block='\n'.join('- "' + x + '"' for x in example_choices[inline])), '', "Things you've read that sometimes come to mind:", *[f"  ({b['source']}) {b['content']}" for b in retrieved], '', block, '', footer])
        assert rebuilt_prompt == case['prompt'], 'full prompt reconstruction'
        retrieval_time, log_content = log_segments[index]
        within(float(retrieval_time), retrieved_call)
        assert log_content == ''.join(f"[{b['source']}] {b['content'][:120]}\n" for b in retrieved)
        retrieval_parts.append(f'=== Retrieval at {retrieval_time} (2 beliefs) ===\n' + log_content)
        assert case['retrieval_log_after'] == ''.join(retrieval_parts)

        bump_calls = calls(case['builder_calls'], 'activation.bump_activation')
        bump_writes = [x for x in case['builder_io'] if x.get('sql') and 'INSERT INTO belief_activation ' in sql(x['sql'])]
        assert len(bump_calls) == len(bump_writes) == 2
        for belief, call, update in zip(retrieved, bump_calls, bump_writes):
            bid, now, alias, decay, final_alias = update['params']
            assert bid == belief['id'] == call['args'][1] and now == alias == final_alias and decay == 1800
            within(now, call)
            previous = activation_state.get(bid)
            value = 1.0 if previous is None else min(10.0, previous['activation'] * math.exp(-(now - previous['last_touched_at']) / 1800) + 1.0)
            activation_state[bid] = {'belief_id': bid, 'activation': value, 'last_touched_at': now}
        assert by_id(rows(case['store_after'], 'beliefs', 'belief_activation'), 'belief_id') == activation_state

        binds = calls(case['builder_calls'], 'self_binding.bind')
        assert len(binds) == len(case['self_state_history_added']) == 2
        bind_writes = [x for x in case['builder_io'] if x.get('sql', '').startswith('INSERT INTO self_state_history ')]
        assert len(bind_writes) == 2
        for call, row, update in zip(binds, case['self_state_history_added'], bind_writes):
            within(row['bound_at'], call)
            assert call['result'] == {'synthesis': row['synthesis'], 'components': json.loads(row['components'])}
            assert update['params'] == [row[k] for k in ('bound_at', 'emotion', 'raga', 'drive', 'drift', 'readiness', 'synthesis', 'components')]
            assert json.loads(row['components'])['attending'] == 'Velvet signal 43'
        assert by_id(rows(case['store_after'], 'dynamic', 'self_state'))[1] == dict(case['self_state_history_added'][-1], id=1)
        bridge = only(calls(case['builder_calls'], 'WorldBridgeSelector.select_and_log'))
        assert bridge['kwargs'] == {'mark_injected': True} and bridge['result'] == []
        for method in ('WorldBridgeSelector._identify_active_streams', 'WorldBridgeSelector._compute_stream_cadences'):
            method_call = only(calls(case['builder_calls'], method))
            assert method_call['result'] in ([], {})
            read = only(x for x in case['builder_io'] if x['caller_name'] == method.split('.')[-1])
            assert read['returned'] and read['exception'] is None and read['result'] == []
        wb = case['world_bridge_added_row']
        assert wb['id'] == index + 1
        assert {k: v for k, v in wb.items() if k not in ('id', 'ts')} == {'fountain_event_id': None, 'selected_events_json': '[]', 'selection_count': 0, 'streams_seen': '', 'injected': 0, 'notes': 'no_active_streams'}
        within(wb['ts'], bridge)
        wb_write = only(x for x in case['builder_io'] if 'INSERT INTO world_bridge_log ' in sql(x.get('sql', '')))
        assert wb_write['params'] == [wb[k] for k in ('ts', 'fountain_event_id', 'selected_events_json', 'selection_count', 'streams_seen', 'injected', 'notes')]
        assert wb_write['caller_name'] == 'write' and wb_write['db'] == 'beliefs'
        changed = store_except(case['store_before_build'], case['store_after'], [('beliefs', 'belief_activation'), ('beliefs', 'world_bridge_log'), ('beliefs', 'sqlite_sequence'), ('dynamic', 'self_state'), ('dynamic', 'self_state_history'), ('dynamic', 'sqlite_sequence')])
        matcher_call = only(calls(case['matcher_calls'], 'ProblemMemory.find_matching'))
        assert matcher_call['args'] == [winner['title']] and matcher_call['result'] == case['matcher_result']
        assert [x['id'] for x in matcher_call['result']] == case['matcher_selected_ids']
        assert len(case['matcher_io']) == 1 and case['matcher_io'][0]['caller_name'] == 'list_open'
        assert {x['id'] for x in case['matcher_io'][0]['result']} == (set(problems) if index == 0 else set(problems) - {chosen_id})
        assert sql(case['matcher_io'][0]['sql']) == "SELECT id, title, description, state, created_at, last_touched_at, plan, observations FROM open_problems WHERE state = 'open' ORDER BY last_touched_at DESC"
        expected_open = sorted((row for row in rows(case['store_after'], 'conversations', 'open_problems') if row['state'] == 'open'), key=lambda row: row['last_touched_at'], reverse=True)
        open_columns = ('id', 'title', 'description', 'state', 'created_at', 'last_touched_at', 'plan', 'observations')
        assert case['matcher_io'][0]['result'] == [{k: row[k] for k in open_columns} for row in expected_open]
        parsed_open = copy.deepcopy(case['matcher_io'][0]['result'])
        for row in parsed_open:
            row['observations'] = json.loads(row['observations'])
        assert only(calls(case['matcher_calls'], 'ProblemMemory.list_open'))['result'] == parsed_open
        stopwords = ast_value(RUNTIME / 'theory_x/stage7_sustained/problem_memory.py', '_STOPWORDS')
        punctuation = ast_value(RUNTIME / 'theory_x/stage7_sustained/problem_memory.py', '_PUNCT')
        def clean(text):
            return {w for w in (token.strip(punctuation) for token in text.lower().split()) if w not in stopwords and len(w) > 2}
        for token_call in calls(case['matcher_calls'], 'ProblemMemory._clean_tokens'):
            assert set(token_call['result']) == clean(token_call['args'][0])
        expected_matches = [row for row in parsed_open if len(clean(winner['title']) & clean(row['title'] + ' ' + row['description'])) >= 2]
        assert expected_matches == case['matcher_result']
        event = result['error_channel_events'][index]
        assert event == {'timestamp': event['timestamp'], 'source': 'stage6_fountain', 'level': 'DEBUG', 'message': 'Fountain context: own=0 seed=2 (most recent own: NONE)', 'traceback': None}
        assert int(build['started_real_time']) <= event['timestamp'] <= int(build['returned_real_time'])
        assert case['error_channel_events_after'] == result['error_channel_events'][:index+1]
        stage_summaries.append({'stage': stage, 'selected_id': chosen_id, 'stored_state': case['selected_full_row']['state'], 'full_problem_block_count': 1, 'matcher_target_count': len(case['matcher_selected_ids']), 'prompt_utf8_bytes': len(case['prompt'].encode()), 'prompt_characters': len(case['prompt']), 'prompt_sha256': case['prompt_sha256'], 'full_prompt_reconstructed_exactly': True, 'prompt_manifest_recomputed_exactly': True, 'selected_seed_ids': [b['id'] for b in retrieved], 'sampled_drift_examples': example_choices[inline], 'full_retrieval_log_segment_validated': True, 'activation_row_count_after': len(activation_state), 'source_clock_values_retained': {'builder_start': build['started_real_time'], 'builder_end': build['returned_real_time'], 'retrieval_log': float(retrieval_time), 'world_bridge': wb['ts'], 'self_binding': [x['bound_at'] for x in case['self_state_history_added']]}, 'complete_changed_tables': changed, 'selector_raw_sql_id_order': [r['id'] for r in select_read['result']]})

    final = result['logical_store_final']
    assert final == result['cases'][-1]['store_after']
    assert len(rows(final, 'conversations', 'narrative_log')) == 4
    for hook in narratives:
        assert hook['result'] is None
        row = only(x for x in rows(final, 'conversations', 'narrative_log') if [x['content'], x['trigger'], x['source_id']] == hook['args'])
        assert [row['content'], row['trigger'], row['source_id']] == hook['args']
        within(row['created_at'], hook)
        write_call = only(x for x in api if x['method'] == 'write' and x.get('sql', '').startswith('INSERT INTO narrative_log ') and x['params'][:3] == hook['args'])
        assert write_call['params'][3] == row['created_at'] and write_call['result'] == row['id']
    assert len(rows(final, 'dynamic', 'self_state_history')) == 6
    assert len(rows(final, 'beliefs', 'world_bridge_log')) == 3
    assert rows(final, 'dynamic', 'fountain_prompt_blocks') == []
    assert rows(final, 'dynamic', 'fountain_retrieval_log') == []
    assert counts['Writer.__init__'] == counts['Writer._run'] == counts['Writer.close'] == 12
    for phase in ('canonical_initialization', 'canonical_handles'):
        workers = [x for x in result['source_profile_counts'] if x['phase'] == phase and x['method'] == 'Writer._run']
        assert {x['thread'] for x in workers} == {'Writer(' + db + ')' for db in ('beliefs', 'sense', 'dynamic', 'intel', 'conversations', 'probes')}
        assert all(x['count'] == 1 for x in workers)
    assert result['semantic_comparison']['sha256'] == sha(canon(result['semantic_comparison']['projection']))
    assert result['semantic_comparison']['sha256'] == 'd0764f7a3a32a7ebb26e96f806b84def58a8dc295b653e8d0f1b10a5bf1f3aaa'
    phase_counts = {phase: dict(Counter(x['method'] for x in api if x['phase'] == phase)) for phase in sorted({x['phase'] for x in api})}
    return {'status': 'PASS', 'named_source_pin_count': len(named), 'imported_python_count': len(imported), 'overlap_count': len(set(named) & set(imported)), 'source_union_count': len(union), 'source_union_exact_505_verified': union, 'profile_target_count': len(counts), 'profile_totals': counts, 'observed_method_records': len(all_calls), 'canonical_api_records': len(api), 'canonical_api_phase_decomposition': phase_counts, 'canonical_statement_outcomes': len(stmts), 'connection_events': len(connections), 'retained_partial_transcript_exact': True, 'all_three_stage_files_exact': True, 'source_and_captured_timestamp_aliases_validated': True, 'timestamp_normalization_applied': False, 'random_choices_normalized': False, 'constructor_existing_rows_unchanged': True, 'constructor_added_empty_dynamic_tables': [t for db, t in tables_changed(init, constructed)], 'constructor_canonical_api_calls': 25, 'close_writer_return': close_write['result'], 'close_writer_return_semantics': 'Original cursor.lastrowid; before/after shows one target row changed in exactly state/resolved_at/last_touched_at, plus the separate narrative hook.', 'closed_resume_nine_column_projection_exact': True, 'stages': stage_summaries, 'final_activation_rows': len(activation_state), 'error_statement_counts': dict(Counter(x['exception']['message'] for x in exceptions)), 'canonical_api_errors': 0, 'central_debug_record_count': 3, 'central_disk_sink_entries': 0, 'connection_cleanup_outcomes': dict(Counter(x['cleanup_status'] for x in result['canonical_connection_cleanup'])), 'restoration_scope': 'All recorded tracked bindings/environment/thread/profile/logger checks true; root lazy-import alias is outside that check, explicitly qualified in the review.', 'semantic_sha256': result['semantic_comparison']['sha256']}


def walk_differences(a, b, path=''):
    """Complete structural differences, including key/list cardinality changes."""
    if type(a) is not type(b):
        yield {'path': path, 'kind': 'type', 'before': a, 'after': b}
    elif isinstance(a, dict):
        for key in sorted(set(a) | set(b)):
            sub = path + '/' + str(key).replace('~', '~0').replace('/', '~1')
            if key not in a:
                yield {'path': sub, 'kind': 'added', 'after': b[key]}
            elif key not in b:
                yield {'path': sub, 'kind': 'removed', 'before': a[key]}
            else:
                yield from walk_differences(a[key], b[key], sub)
    elif isinstance(a, list):
        for index in range(max(len(a), len(b))):
            sub = path + '/' + str(index)
            if index >= len(a):
                yield {'path': sub, 'kind': 'added', 'after': b[index]}
            elif index >= len(b):
                yield {'path': sub, 'kind': 'removed', 'before': a[index]}
            else:
                yield from walk_differences(a[index], b[index], sub)
    elif a != b:
        yield {'path': path, 'kind': 'value', 'before': a, 'after': b}


def map_paths(value, runtime, workdir):
    if isinstance(value, str):
        return value.replace(runtime, '{RUNTIME}').replace(str(workdir), '{WORKDIR}')
    if isinstance(value, list):
        return [map_paths(x, runtime, workdir) for x in value]
    if isinstance(value, dict):
        return {map_paths(k, runtime, workdir): map_paths(v, runtime, workdir) for k, v in value.items()}
    return value


def main():
    assert sha(DRIVER.read_bytes()) == DRIVER_SHA
    template, examples = prompt_inputs()
    loaded, summaries = {}, {}
    for name, (path, workdir, expected) in RUNS.items():
        assert sha(path.read_bytes()) == expected
        loaded[name] = json.loads(path.read_text())
        summaries[name] = validate(name, loaded[name], workdir, template, examples)
        summaries[name]['raw_receipt'] = {'path': str(path), 'bytes': path.stat().st_size, 'sha256': expected}
    assert loaded['author']['imported_runtime_python_sources'] == loaded['independent']['imported_runtime_python_sources']
    extra = {p: h for p, h in loaded['root']['imported_runtime_python_sources'].items() if p not in loaded['author']['imported_runtime_python_sources']}
    assert set(extra) == {'theory_x/coincidence/__init__.py', 'theory_x/coincidence/tag_retrieval.py'}
    comparisons = {}
    for other in ('independent', 'root'):
        raw = list(walk_differences(loaded['author'], loaded[other]))
        remapped = list(walk_differences(map_paths(loaded['author'], loaded['author']['runtime_path'], RUNS['author'][1]), map_paths(loaded[other], loaded[other]['runtime_path'], RUNS[other][1])))
        artifact = write(HERE / f'author-vs-{other}.complete-differences.json', {'before_raw_sha256': RUNS['author'][2], 'after_raw_sha256': RUNS[other][2], 'raw_differences': raw, 'path_remapped_differences': remapped, 'path_remap_only': True, 'physical_clocks_random_choices_and_all_derived_data_retained': True})
        comparisons[other] = {'raw_difference_count': len(raw), 'difference_count_after_runtime_workdir_path_remap': len(remapped), 'path_remapped_difference_sections': dict(Counter(x['path'].split('/')[1] for x in remapped)), 'complete_detail_artifact': artifact}
    result = {'verdict': 'PASS_WITH_EXPLICIT_SCOPE_QUALIFICATION', 'driver_sha256': DRIVER_SHA, 'audit_script_sha256': sha(Path(__file__).read_bytes()), 'runtime_head': HEAD, 'all_three_runs': summaries, 'complete_raw_comparisons': comparisons, 'root_only_imports': extra, 'root_lazy_alias_qualification': {'evidence': 'Root final module inventory includes two exact-505 coincidence modules absent from the other runs. Original _build_prompt imports tag_retrieval only on its unchanged random()<0.25 path. That module imports connect from the then-observed substrate binding after the driver enumerated tracked aliases.', 'restoration_limit': 'The frozen driver restores the original bindings it tracked, substrate.db.connect and recorded environment/thread/profile/logger state. It does not enumerate/restore a connect alias first introduced by the later lazy module; no universal all-alias restoration claim is justified. The subprocess exits after producing its receipt.', 'consumer_observation_limit': 'tag_retrieval functions are not in the 69-target dynamic profile. The flag-off early return is source-established and consistent with the exact reconstructed prompts and core I/O, not a separately captured function-return observation.', 'frozen_driver_or_raw_receipts_changed': False, 'additional_experimental_runs': 0}, 'full_comparison_scope': 'Every full raw JSON value participates in structural comparison; all changed/added/removed values are retained. Only runtime/workdir prefixes are remapped for the second view. No common full-data digest is asserted: legitimate physical timestamps, SQLite/Python random samples, context/prompts, activation rows, import inventory and file hashes remain different. Each full prompt, seed manifest/log, activation trajectory, core selector/matcher/row transition, narrative/binding/log side effect and canonical error outcome is validated per run against captured original returns/SQL and pinned source.', 'closed_store_audit': {'path': str(HERE / 'closed-store-audit.json'), 'sha256': sha((HERE / 'closed-store-audit.json').read_bytes()), 'count': 18}, 'preflight_refusals': {'path': str(HERE / 'preflight-refusals.json'), 'sha256': sha((HERE / 'preflight-refusals.json').read_bytes()), 'cases': 3}, 'limits': ['Three direct original _build_prompt calls are not three actual fires. No generate/writeback/cooldown progression, model, background loop, stuck producer, G80 or repair/Gate0 claim.', 'Native direct execute outcomes are observed, but direct cursor fetched rows are not universally intercepted. Core Reader rows and named component return values are separately retained.', 'Full prompt/seed/activation differences are validated rather than erased; physical clocks and random choices remain original.', 'Source-defined caught momentum/affect_state/identity_log errors and three actual DEBUG records remain in full receipts; global healthy-SQL or zero-error-channel-activity claims are false.', 'Weak-reference handle cleanup does not establish a production connection leak.']}
    artifact = write(HERE / 'full-raw-audit.json', result)
    print(json.dumps({'verdict': result['verdict'], 'artifact': artifact, 'comparisons': {k: {n: v[n] for n in ('raw_difference_count', 'difference_count_after_runtime_workdir_path_remap')} for k, v in comparisons.items()}}))


if __name__ == '__main__':
    main()
