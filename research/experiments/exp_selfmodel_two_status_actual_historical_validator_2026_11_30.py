#!/usr/bin/env python3
"""Independent full historical audit. Requires retained original runtimes/stores.

This is not a portable receipt-only checker. It reads all six closed databases
through pinned canonical Reader.connection, verifies unchanged bytes, and
audits all raw leaves before the explicitly listed normalizations below.
"""
import ast
from collections import Counter
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
BASE = Path('/workspace/scratch/2c1bbb32384d')
OUT = BASE / 'selfmodel-two-status-independent'
SCRIPT = BASE / 'selfmodel-two-status-evidence/exp_selfmodel_two_status_actual_2026_11_30.py'
SCRIPT_SHA = '9f3619fe2d8817b54d1339ba539ef649fde12e7723d9924b4449c21aadc64fdb'
HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
CONFIG = {
    'author': (BASE / 'selfmodel-two-status-evidence/author.results.json', BASE / 'selfmodel-two-status-evidence/author-run'),
    'independent': (OUT / 'independent.results.json', OUT / 'run'),
    'root': (BASE / 'selfmodel-two-status-root.results.json', BASE / 'selfmodel-two-status-root-run'),
}
REVIEW_RUNTIME = BASE / 'nex-selfmodel-two-status-review505'
LABELS = ['stable_before', 'between_call_attendance', 'stable_after']
DBS = ['beliefs', 'sense', 'dynamic', 'intel', 'conversations', 'probes']

def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(v): return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
def git(r, *a): return subprocess.check_output(['git', '-C', str(r), *a], text=True).strip()
def finite(v): return type(v) in (int, float) and math.isfinite(v) and v >= 0

def constants(path):
    out = {}
    for n in ast.parse(path.read_text()).body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            try: out[n.targets[0].id] = ast.literal_eval(n.value)
            except (ValueError, TypeError): pass
    return out

def inventory(root):
    out = {}
    for p in sorted(root.rglob('*')):
        key = p.relative_to(root).as_posix()
        if p.is_symlink(): out[key] = {'kind': 'symlink', 'target': os.readlink(p)}
        elif p.is_file(): out[key] = {'kind': 'file', 'sha256': sha(p.read_bytes())}
        elif p.is_dir(): out[key] = {'kind': 'directory'}
        else: raise AssertionError(str(p))
    return out

def pointer(k): return str(k).replace('~', '~0').replace('/', '~1')
def differences(a, b, p=''):
    if type(a) is not type(b): return [{'path': p, 'reference': a, 'other': b}]
    if isinstance(a, dict):
        assert a.keys() == b.keys(), (p, a.keys() ^ b.keys())
        return [d for k in sorted(a) for d in differences(a[k], b[k], p + '/' + pointer(k))]
    if isinstance(a, list):
        assert len(a) == len(b), (p, len(a), len(b))
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, p + '/' + str(i))]
    return [] if a == b else [{'path': p, 'reference': a, 'other': b}]

def remap(v, runtime):
    if isinstance(v, str): return v.replace(str(runtime), '<RUNTIME>')
    if isinstance(v, dict): return {k: remap(x, runtime) for k, x in v.items()}
    if isinstance(v, list): return [remap(x, runtime) for x in v]
    return v

def node_projection(node):
    return {k: v for k, v in node.items() if k not in ('last_attended_at', 'prune_counter')}

assert sha(SCRIPT.read_bytes()) == SCRIPT_SHA
driver = constants(SCRIPT)
assert driver['HEAD'] == HEAD and len(driver['PINS']) == 36
inside = constants(REVIEW_RUNTIME / 'theory_x/stage4_membrane/classifier.py')['_INSIDE_SOURCES']
assert isinstance(inside, set) and len(inside) == 13
seed_branches = constants(REVIEW_RUNTIME / 'theory_x/stage2_dynamic/bonsai.py')['SEED_BRANCHES']
assert len(seed_branches) == 10 and seed_branches[0] == {'id': 'ai_research', 'curiosity_weight': 1.0}
inside_sql = ('SELECT id, content, tier, confidence, source, branch_id FROM beliefs WHERE paused = 0 AND tier <= 6 '
              'AND source IN (' + ','.join('?' * 13) + ') ORDER BY confidence DESC LIMIT 30')
stream_sql = 'SELECT payload FROM sense_events WHERE stream = ? ORDER BY id DESC LIMIT 1'
streams = ['internal.proprioception', 'internal.temporal', 'internal.interoception', 'internal.meta_awareness']
reader_pins = {p: sha((REVIEW_RUNTIME / p).read_bytes()) for p in ('substrate/__init__.py', 'substrate/reader.py', 'substrate/db.py', 'substrate/paths.py', 'substrate/writer.py')}
assert all(v == driver['PINS'][p] for p, v in reader_pins.items())
sys.path.insert(0, str(REVIEW_RUNTIME))
from substrate import Reader
import substrate.reader as reader_module
assert Path(reader_module.__file__).resolve() == REVIEW_RUNTIME / 'substrate/reader.py'

def database_audit(folder, reported):
    files_before = {db: {'bytes': (folder / 'data' / (db + '.db')).stat().st_size,
                         'sha256': sha((folder / 'data' / (db + '.db')).read_bytes())} for db in DBS}
    assert files_before == reported['closed_database_files']
    stores = {}
    for db in DBS:
        stores[db] = {}
        with Reader(folder / 'data' / (db + '.db')).connection() as conn:
            names = [r['name'] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            for name in names:
                quoted = name.replace('"', '""')
                rows = [dict(r) for r in conn.execute('SELECT * FROM "' + quoted + '"')]
                stores[db][name] = sorted(rows, key=canonical)
    assert stores == reported['canonical_logical_store_before'] == reported['canonical_logical_store_after'] == reported['closed_store_readback']
    files_after = {db: {'bytes': (folder / 'data' / (db + '.db')).stat().st_size,
                        'sha256': sha((folder / 'data' / (db + '.db')).read_bytes())} for db in DBS}
    assert files_after == files_before
    return stores, {'database_count': 6, 'closed_bytes_unchanged': True,
                    'all_tables_equal_before_after_closed': True, 'file_hashes': files_before,
                    'nonempty_table_counts': {db: {t: len(rows) for t, rows in tables.items() if rows} for db, tables in stores.items()}}

def source_definition_line(root, name, path):
    tree = ast.parse((root / path).read_text())
    if '.' in name:
        cls, fn = name.split('.', 1)
        if cls == 'errors': nodes = tree.body
        else:
            classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls]
            assert len(classes) == 1, name
            nodes = classes[0].body
    else: fn, nodes = name, tree.body
    found = [n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == fn]
    assert len(found) == 1, name
    return found[0].lineno

def validate(label, r, folder):
    runtime = Path(r['runtime_path'])
    assert r['runtime_head'] == git(runtime, 'rev-parse', 'HEAD') == HEAD
    assert git(runtime, 'status', '--porcelain', '--untracked-files=all') == ''
    assert r['source_pins'] == driver['PINS']
    assert all(sha((runtime / p).read_bytes()) == v for p, v in r['source_pins'].items())
    assert r['script_sha256'] == SCRIPT_SHA
    assert r['helper_dependency']['sha256'] == driver['HELPER_SHA']
    assert sha(Path(r['helper_dependency']['path']).read_bytes()) == driver['HELPER_SHA']
    assert len(r['imported_runtime_python_sources']) == 28
    assert all(sha((runtime / p).read_bytes()) == v == driver['PINS'][p] for p, v in r['imported_runtime_python_sources'].items())
    for method, source in r['source_call_inventory'].items():
        assert source_definition_line(runtime, method, source['path']) == source['first_line']
    inv = inventory(runtime)
    assert len(inv) == r['integrity']['runtime_entry_count_including_ignored'] == 1101
    assert sha(canonical(inv)) == r['integrity']['runtime_before_sha256'] == r['integrity']['runtime_after_sha256']
    assert r['integrity']['runtime_unchanged'] and r['integrity']['known_external_paths_unchanged']
    assert r['integrity']['external_before'] == r['integrity']['external_after']
    outside = set()
    for p in ('gui/server.py', 'theory_x/stage1_sense/internal/interoception.py'):
        outside.update(n.value for n in ast.walk(ast.parse((runtime / p).read_text())) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.startswith('/tmp/nex5'))
    assert r['integrity']['known_external_paths'] == sorted(outside) and len(outside) == 15
    assert set(r['integrity']['external_before']) == outside
    assert all(r['object_ownership'].values()) and all(r['restoration'].values())
    assert r['network_attempts'] == r['error_ring_after_close'] == []
    disk = r['contained_error_disk']
    assert disk == {'exists': False, 'relative_path': 'error-channel/errors.log', 'raw_text': '', 'raw_sha256': sha(b''), 'handler_count': 0, 'lazy_sink_failed': False}
    assert not (folder / 'error-channel/errors.log').exists()
    for key in ('named_logger_configuration_restored', 'channel_globals_restored_by_identity', 'fixture_handlers_closed', 'original_function_identities_preserved'):
        assert r['error_scope'][key] is True
    assert r['error_scope']['fixture_handlers_created_and_closed'] == r['error_scope']['prior_handlers_closed_by_fixture'] == 0
    assert r['SelfModel_cache'] == {'cache_is_none': True, 'snapshot_ts': 0.0}
    assert r['final_aperture'] == {'aperture': 0.5, 'accumulator_size': 0, 'accumulator_total_weight': 0.0}

    totals = {'init_all': 1, 'Writer.__init__': 12, 'Writer.close': 12, 'Writer.write': 368, 'Writer.write_many': 2, 'Writer.submit': 370, 'Writer._run': 12,
              'BonsaiTree.init_tree': 1, 'BonsaiTree.snapshot': 7, 'BonsaiTree.attend': 1, 'DynamicState.status': 6, 'SelfModel.snapshot': 3, 'SelfModel.tick': 0,
              'SelfModel.state': 0, 'format_self_state': 3, 'build_dynamic': 0, 'build_membrane': 0, 'run_pipeline': 0, 'step_F': 0,
              'errors.record': 0, 'errors._to_disk': 0, 'errors._disk_sink': 0}
    assert r['source_profile_totals'] == totals
    counted = Counter()
    for x in r['source_profile_counts']:
        assert isinstance(x['count'], int) and x['count'] > 0
        counted[x['method']] += x['count']
        if x['method'] in ('Writer.write', 'Writer.write_many', 'Writer.submit'): assert x['phase'] == 'canonical_initialization'
        if x['method'] != 'Writer._run': assert x['thread'] == 'MainThread'
    assert {k: counted[k] for k in totals} == totals
    for phase in ('canonical_initialization', 'canonical_handles'):
        workers = [x for x in r['source_profile_counts'] if x['phase'] == phase and x['method'] == 'Writer._run']
        assert {x['thread'] for x in workers} == {'Writer(' + db + ')' for db in DBS}
        assert all(x['count'] == 1 for x in workers)
    assert len(r['all_source_call_records']) == 22
    detailed_counts = Counter(x['method'] for x in r['all_source_call_records'])
    assert {k: detailed_counts[k] for k in totals if not k.startswith('Writer.')} == {k: v for k, v in totals.items() if not k.startswith('Writer.')}
    assert [c['case'] for c in r['cases']] == LABELS
    assert len(r['all_measured_reader_calls']) == 15
    assert finite(r['dynamic_started_at'])
    assert [c['actual_snapshot']['timestamp'] for c in r['cases']] == sorted(c['actual_snapshot']['timestamp'] for c in r['cases'])
    stores, db_receipt = database_audit(folder, r)
    rows = stores['beliefs']['beliefs']
    assert len(rows) == 76 and all(x['tier'] == x['locked'] == 1 and x['paused'] == 0 for x in rows)
    assert Counter(x['source'] for x in rows) == {'keystone_seed': 7, 'heart_sutra': 1, 'reification_recognition': 1, 'koan': 39, 'tao': 20, 'dont_know': 8}
    assert len(stores['beliefs']['belief_blacklist']) == 20
    assert stores['sense']['sense_events'] == stores['dynamic']['pipeline_events'] == stores['conversations']['messages'] == []
    keystone_times = {x['created_at'] for x in rows if x['source'] in ('keystone_seed', 'heart_sutra', 'reification_recognition')}
    koan_times = {x['created_at'] for x in rows if x['source'] in ('koan', 'tao', 'dont_know')}
    blacklist_times = {x['added_at'] for x in stores['beliefs']['belief_blacklist']}
    assert len(keystone_times) == len(koan_times) == len(blacklist_times) == 1
    kt, bt, ot = next(iter(keystone_times)), next(iter(blacklist_times)), next(iter(koan_times))
    assert type(kt) is int and finite(bt) and finite(ot) and kt <= bt <= ot <= r['dynamic_started_at']
    undo = stores['beliefs']['undo_log_meta']
    assert len(undo) == 1 and undo[0]['id'] == 1 and finite(undo[0]['installed_at']) and undo[0]['installed_at'] <= bt

    initial = r['cases'][0]['actual_status_returns'][0]['returned']
    post = r['cases'][1]['actual_status_returns'][1]['returned']
    assert [b['branch_id'] for b in initial['branches']] == [s['id'] for s in seed_branches]
    assert all(b['focus_num'] == b['texture_num'] == 0 and b['is_seed'] and b['parent_id'] is None for b in initial['branches'])
    assert all(b['curiosity_weight'] == s['curiosity_weight'] for b, s in zip(initial['branches'], seed_branches))
    assert all(finite(b['last_attended_at']) and b['last_attended_at'] <= r['dynamic_started_at'] for b in initial['branches'])
    assert initial['branches'][1:] == post['branches'][1:]
    changed = {k for k in initial['branches'][0] if initial['branches'][0][k] != post['branches'][0][k]}
    assert changed == {'focus_num', 'texture_num', 'focus_increment', 'last_attended_at'}
    assert post['branches'][0]['focus_num'] == 0.1 and post['branches'][0]['texture_num'] == 0.03
    assert initial['branches'][0]['focus_increment'] == 'a' and post['branches'][0]['focus_increment'] == 'b'
    assert len(r['mutation']) == 1
    mut = r['mutation'][0]
    assert mut['same_node_object'] and mut['case'] == LABELS[1] and mut['branch_id'] == 'ai_research' and mut['magnitude'] == 1.0
    assert node_projection(mut['before']) == node_projection(initial['branches'][0]) and node_projection(mut['after']) == node_projection(post['branches'][0])
    assert mut['before']['prune_counter'] == mut['after']['prune_counter'] == 0
    assert mut['first_status_copy_retained'] == initial == r['cases'][1]['actual_status_returns'][0]['returned']
    assert r['cases'][1]['actual_snapshot']['timestamp'] <= mut['after']['last_attended_at'] <= r['cases'][2]['actual_snapshot']['timestamp']
    expected_order = []
    for ci, case in enumerate(r['cases']):
        name = LABELS[ci]
        expected_order.extend([{'case': name, 'event': 'status_enter', 'index': 1}, {'case': name, 'event': 'status_return', 'index': 1}])
        if ci == 1: expected_order.extend([{'case': name, 'event': 'attend_enter'}, {'case': name, 'event': 'attend_return'}])
        expected_order.extend([{'case': name, 'event': 'status_enter', 'index': 2}, {'case': name, 'event': 'status_return', 'index': 2}])
        snap = case['actual_snapshot']
        assert finite(snap['timestamp']) and snap['timestamp'] >= r['dynamic_started_at']
        assert snap['membrane_side'] == 'INSIDE'
        assert snap['proprioception'] == {'cpu_percent': None, 'mem_percent': None, 'load_1min': None, 'thermal': None}
        assert snap['temporal'] == {'hour_of_day': None, 'day_of_week': None, 'iso_local': None}
        assert snap['interoception'] == {'belief_count': 0, 'tier_distribution': {}, 'locked_count': 0}
        records = case['actual_status_returns']
        assert len(records) == 2 and [x['index'] for x in records] == [1, 2]
        for si, record in enumerate(records):
            assert record['case'] == name and record['caller_is_original_SelfModel_snapshot']
            status = record['returned']
            expected_state = initial if ci == 0 or (ci == 1 and si == 0) else post
            assert status == expected_state
            assert status['total_branches'] == len(status['branches']) == 10
            assert status['active_branch_count'] == sum(b['focus_num'] > 0.05 for b in status['branches'])
            assert status['uptime_seconds'] == 0  # observed exact in all three runs; NEVER normalized
            assert status['pipeline_runs'] == 0 and status['consolidation_active'] is False and status['aperture'] == 0.5
            assert status['aggregate_focus'] == status['aggregate_texture'] == 'a'
        assert (snap['meta_awareness']['active_branches'], snap['attention']['active_branch_count']) == [(0, 0), (0, 1), (1, 1)][ci]
        assert snap['meta_awareness'] == {'pipeline_runs': records[0]['returned']['pipeline_runs'], 'active_branches': records[0]['returned']['active_branch_count'], 'consolidation_active': records[0]['returned']['consolidation_active']}
        active = [b for b in records[1]['returned']['branches'] if b['focus_num'] > 0.05]
        hot = max(active, key=lambda b: b['focus_num']) if active else None
        assert snap['attention'] == {'hottest_branch': hot['branch_id'] if hot else None, 'hottest_focus': hot['focus_num'] if hot else None, 'active_branch_count': len(active), 'aggregate_texture': 'a'}
        io = case['io']
        assert io == r['all_measured_reader_calls'][ci * 5:(ci + 1) * 5] and len(io) == 5
        for i, stream in enumerate(streams):
            assert io[i] == {'phase': name, 'db': 'sense', 'method': 'read_one', 'sql': stream_sql, 'params': [stream], 'result': None}
        query = io[4]
        assert query['phase'] == name and query['db'] == 'beliefs' and query['method'] == 'read'
        assert query['sql'] == inside_sql and len(query['params']) == len(set(query['params'])) == 13 and set(query['params']) == inside
        with Reader(folder / 'data/beliefs.db').connection() as conn:
            actual_rows = [dict(x) for x in conn.execute(query['sql'], query['params'])]
        assert query['result'] == actual_rows and [x['id'] for x in actual_rows] == [1, 2, 3, 4, 5, 6, 7, 9]
        weighted = [{**x, '_score': x['confidence'] * 0.98} for x in actual_rows]
        weighted.sort(key=lambda x: x['_score'], reverse=True)
        assert snap['inside_beliefs'] == weighted[:5]
        expected_text = "NEX's current inner state:\n- Belief graph: 0 beliefs, 0 locked\n- Standing-points:\n" + '\n'.join('  - ' + x['content'] for x in weighted[:3])
        if ci: expected_text += '\n- Attention: hottest branch is ai_research (focus 0.10), 1 branches active'
        assert case['formatted_text'] == expected_text and case['error_ring'] == []
        names = ['SelfModel.snapshot', 'DynamicState.status', 'BonsaiTree.snapshot']
        if ci == 1: names.append('BonsaiTree.attend')
        names += ['DynamicState.status', 'BonsaiTree.snapshot', 'format_self_state']
        assert [x['method'] for x in case['source_calls']] == names
        assert case['source_calls'] == [x for x in r['all_source_call_records'] if x['phase'] == name]
        for call in case['source_calls']:
            assert call['phase'] == name and call['thread'] == 'MainThread'
            if call['method'] == 'BonsaiTree.snapshot':
                assert call['caller_name'] == 'status' and Path(call['caller_file']) == runtime / 'theory_x/stage2_dynamic/__init__.py'
            else:
                assert Path(call['caller_file']) == SCRIPT
                assert call['caller_name'] == ('observed_status' if call['method'] in ('DynamicState.status', 'BonsaiTree.attend') else 'run')
    assert r['order'] == expected_order
    assert r['cases'][1]['formatted_text'] == r['cases'][2]['formatted_text']
    assert r['final_tree'] == {k: post[k] for k in ('branches', 'total_branches', 'active_branch_count', 'aggregate_focus', 'aggregate_texture')}
    assert [x['db'] for x in r['close_receipts']] == DBS
    assert all(finite(x['elapsed_seconds']) and x['elapsed_seconds'] < 10 and x['worker_reference_cleared'] and x['pending_requests'] == 0 for x in r['close_receipts'])
    projection = {'cases': [], 'source_profile_totals': totals, 'same_middle_after_text': True, 'logical_stores_unchanged': True, 'object_ownership': r['object_ownership'], 'restoration': r['restoration']}
    for case in r['cases']:
        statuses = copy.deepcopy([x['returned'] for x in case['actual_status_returns']])
        for st in statuses:
            del st['uptime_seconds']
            for b in st['branches']: del b['last_attended_at']
        snap = copy.deepcopy(case['actual_snapshot']); del snap['timestamp']
        projection['cases'].append({'case': case['case'], 'statuses_without_clock_fields': statuses, 'snapshot_without_timestamp': snap, 'formatted_text': case['formatted_text']})
    assert projection == r['semantic_comparison']['projection']
    assert sha(canonical(projection)) == r['semantic_comparison']['sha256'] == '8355a4aab7313c5e251007c022a531342a7904d6aa5c412bfc3d0f277b99ed57'
    assert inventory(runtime) == inv
    assert {db: {'bytes': (folder / 'data' / (db + '.db')).stat().st_size, 'sha256': sha((folder / 'data' / (db + '.db')).read_bytes())} for db in DBS} == r['closed_database_files']
    return {'runtime_entries': len(inv), 'source_pins': 36, 'imported_python_pins': 28, 'uptime_preserved_exact': [0] * 6,
            'inside_query_snapshot_formatted_counts': [8, 5, 3], 'source_counts': totals, 'closed_databases': db_receipt}, inv

def normalize(r):
    n = remap(copy.deepcopy(r), r['runtime_path'])
    n['dynamic_started_at'] = '<dynamic_start>'
    def branches(rows):
        for b in rows: b['last_attended_at'] = '<real_branch_time:' + b['branch_id'] + ':' + str(b['focus_num']) + '>'
    for c in n['cases']:
        c['actual_snapshot']['timestamp'] = '<snapshot_time:' + c['case'] + '>'
        for st in c['actual_status_returns']: branches(st['returned']['branches'])
        c['io'][4]['params'] = sorted(c['io'][4]['params'])
    for i in (4, 9, 14): n['all_measured_reader_calls'][i]['params'] = sorted(n['all_measured_reader_calls'][i]['params'])
    branches(n['final_tree']['branches'])
    branches(n['mutation'][0]['first_status_copy_retained']['branches'])
    for key in ('before', 'after'):
        node = n['mutation'][0][key]
        node['last_attended_at'] = '<real_branch_time:ai_research:' + str(node['focus_num']) + '>'
    for key in ('canonical_logical_store_before', 'canonical_logical_store_after', 'closed_store_readback'):
        db = n[key]['beliefs']
        for row in db['beliefs']: row['created_at'] = '<keystone_seed_clock>' if row['source'] in ('keystone_seed', 'heart_sutra', 'reification_recognition') else '<koan_seed_clock>'
        for row in db['belief_blacklist']: row['added_at'] = '<blacklist_seed_clock>'
        db['undo_log_meta'][0]['installed_at'] = '<sqlite_julianday_install_clock>'
    for close in n['close_receipts']: close['elapsed_seconds'] = '<real_close_elapsed>'
    n['closed_database_files']['beliefs']['sha256'] = '<validated_closed_beliefs_bytes_with_real_seed_clocks>'
    for key in ('runtime_before_sha256', 'runtime_after_sha256'): n['integrity'][key] = '<recomputed_runtime_inventory_with_worktree_git_file>'
    return n

receipts, checks, inventories = {}, {}, {}
for label, (path, folder) in CONFIG.items():
    receipts[label] = json.loads(path.read_text())
    checks[label], inventories[label] = validate(label, receipts[label], folder)
for label in ('independent', 'root'):
    a, b = inventories['author'], inventories[label]
    assert a.keys() == b.keys() and all(a[k] == b[k] for k in a if k != '.git')
    assert (Path(receipts[label]['runtime_path']) / '.git').read_text().startswith('gitdir: ')
normal = {label: normalize(r) for label, r in receipts.items()}
assert normal['author'] == normal['independent'] == normal['root']
comparisons = {}
for label in ('independent', 'root'):
    raw = differences(receipts['author'], receipts[label])
    mapped = differences(remap(receipts['author'], receipts['author']['runtime_path']), remap(receipts[label], receipts[label]['runtime_path']))
    filename = 'raw-diff-author-' + label + '.json'
    path = OUT / filename
    path.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + '\n')
    comparisons[label] = {'raw_different_leaves': len(raw), 'different_leaves_after_literal_runtime_remap': len(mapped),
                          'raw_diff_file': filename, 'raw_diff_sha256': sha(path.read_bytes()), 'remaining_stable_differences': 0,
                          'normalized_full_sha256': sha(canonical(normal[label]))}
report = {'status': 'independent_source_reproduction_full_raw_and_closed_store_review_passed', 'script_sha256': SCRIPT_SHA,
          'runtime_head': HEAD, 'canonical_reader_source_pins': reader_pins,
          'receipt_files': {label: {'path': str(path), 'sha256': sha(path.read_bytes())} for label, (path, _) in CONFIG.items()},
          'checks': checks, 'comparisons': comparisons,
          'projection_sha256': receipts['author']['semantic_comparison']['sha256'],
          'full_normalized_sha256': sha(canonical(normal['author'])),
          'normalization_rules': ['Literal runtime-root prefix only; driver/helper paths already agree and remain exact.',
              'Six source-owned branch lists, the first-status retained copy, final tree, mutation node records, three snapshot clocks and dynamic start are validated as repeated real-time relationships before replacing only their named timestamps.',
              'All six integer uptimes remain exactly0 in every run and are NOT normalized in the full comparison.',
              'Exactly the three measured inside-source parameter lists plus their complete-call-list copies are sorted only after exact SQL, thirteen unique members, real8-row results and canonical closed-store query agreement verify.',
              'All three complete logical-store images retain every row/field; only76 belief created_at values,20 blacklist added_at values and one SQLite installed_at value are replaced after validating original seed source groups and per-run before/after/closed equality.',
              'Only the closed beliefs DB hash is replaced after all6 actual files are hash-checked, all tables read through canonical Reader, and unchanged database bytes verified. Other DB hashes and every size remain exact.',
              'Six finite nonnegative close durations and two recomputed worktree inventory digests are replaced. Full runtime maps agree across worktrees except their literal .git linkage file.'],
          'scope': ['One deliberately scheduled original Bonsai attendance, not an observed host race or within-status atomicity test.',
                    'Actual canonical initialization and direct SelfModel/formatter with real unchanged seed data; no HTTP/model/pipeline/faculty execution.',
                    'Named main/new-worker-thread source profiling begins after imports and ends after Writer cleanup; it is not universal I/O monitoring.',
                    'Historical validator requires original closed stores and runtime paths. Portable reproduction uses the separately frozen driver.',
                    'No cross-field atomicity contract, production remedy, model uptake, native visibility or Gate0 advancement is established.']}
path = OUT / 'independent-review.results.json'
path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
assert sha(SCRIPT.read_bytes()) == SCRIPT_SHA
print(json.dumps({'output': str(path), 'sha256': sha(path.read_bytes()), 'comparisons': comparisons, 'normalized_full_sha256': report['full_normalized_sha256']}))
