#!/usr/bin/env python3
"""Independent audit of retained G-51 execution receipts and closed stores.

Requires the historical runtimes and six canonical stores from each run. This
does not execute another CounterfactualNode case, import the frozen driver, or
patch production behavior. Every accepted clock replacement follows checks of
the original values and their row, SQL-parameter and profile-record aliases.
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
OUT = BASE / 'counterfactual-selection-independent'
SCRIPT = BASE / 'counterfactual-selection-evidence/exp_counterfactual_selection_actual_2026_11_30.py'
SCRIPT_SHA = 'eb31455e5a0f2af3a6807e521f1792f55fe930310a2a2371ece28a80e5cf3946'
HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
REVIEW_RUNTIME = BASE / 'nex-counterfactual-selection-review505'
CONFIG = {
    'author': (BASE / 'counterfactual-selection-evidence/author.final.results.json', BASE / 'counterfactual-selection-evidence/author-run-final'),
    'independent': (OUT / 'independent.results.json', OUT / 'run'),
    'root': (BASE / 'counterfactual-selection-root.results.json', BASE / 'counterfactual-selection-root-run'),
}
DBS = ['beliefs', 'sense', 'dynamic', 'intel', 'conversations', 'probes']
LABELS = ['first_tick', 'repeated_tick', 'after_touch_tick']
PM = 'theory_x/stage7_sustained/problem_memory.py'
SN = 'theory_x/stage_self_narrative/self_narrative.py'
CN = 'theory_x/stage_counterfactual/counterfactual_node.py'
TF = 'theory_x/stage_throw_net/time_fetch.py'
SELECT = "SELECT id, title, description, created_at, tags FROM open_problems WHERE state = 'open' ORDER BY last_touched_at ASC LIMIT 1"
FETCH = ('SELECT id, content, branch_id, confidence, reinforce_count FROM beliefs '
         'WHERE confidence > 0.4 AND LENGTH(content) > 30 AND (LOWER(content) LIKE ? OR LOWER(content) LIKE ?) '
         'ORDER BY confidence DESC, reinforce_count DESC LIMIT ?')
ELIGIBLE = ('SELECT id, content, confidence FROM beliefs WHERE confidence > 0.4 AND LENGTH(content) > 30 '
            'AND (LOWER(content) LIKE ? OR LOWER(content) LIKE ?) ORDER BY id')
OPEN = "INSERT INTO open_problems (title, description, state, created_at, last_touched_at, tags) VALUES (?, ?, 'open', ?, ?, ?)"
NARRATIVE = 'INSERT INTO narrative_log (content, trigger, source_id, created_at) VALUES (?, ?, ?, ?)'
TOUCH = 'UPDATE open_problems SET last_touched_at = ? WHERE id = ?'
ROWS = 'SELECT * FROM open_problems ORDER BY id'
NARRATIVE_ROWS = 'SELECT * FROM narrative_log ORDER BY id'

def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(v): return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
def git(r, *a): return subprocess.check_output(['git', '-C', str(r), *a], text=True).strip()
def finite(v): return type(v) in (int, float) and math.isfinite(v) and v >= 0

def write(path, obj):
    with path.open('x') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n')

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

def source_definition_line(root, name, path):
    tree = ast.parse((root / path).read_text())
    if '.' in name:
        cls, fn = name.split('.', 1)
        if cls in ('errors', 'tag_protocol'): nodes = tree.body
        else:
            classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls]
            assert len(classes) == 1, name
            nodes = classes[0].body
    else: fn, nodes = name, tree.body
    found = [n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == fn]
    assert len(found) == 1, name
    return found[0].lineno

assert sha(SCRIPT.read_bytes()) == SCRIPT_SHA
driver = constants(SCRIPT)
assert driver['HEAD'] == HEAD and len(driver['PINS']) == 38
reader_pins = {p: sha((REVIEW_RUNTIME / p).read_bytes()) for p in ('substrate/__init__.py', 'substrate/reader.py', 'substrate/db.py', 'substrate/paths.py', 'substrate/writer.py')}
assert all(v == driver['PINS'][p] for p, v in reader_pins.items())
sys.path.insert(0, str(REVIEW_RUNTIME))
from substrate import Reader
import substrate.reader as reader_module
assert Path(reader_module.__file__).resolve() == REVIEW_RUNTIME / 'substrate/reader.py'

def database_audit(folder, reported):
    def hashes():
        return {db: {'bytes': (folder / 'data' / (db + '.db')).stat().st_size,
                     'sha256': sha((folder / 'data' / (db + '.db')).read_bytes())} for db in DBS}
    before = hashes()
    assert before == reported['closed_database_files_before_readback'] == reported['closed_database_files_after_readback']
    stores = {}
    for db in DBS:
        stores[db] = {}
        with Reader(folder / 'data' / (db + '.db')).connection() as conn:
            tables = [r['name'] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            for table in tables:
                rows = [dict(r) for r in conn.execute('SELECT * FROM "' + table.replace('"', '""') + '"')]
                stores[db][table] = sorted(rows, key=canonical)
    assert stores == reported['canonical_logical_store_final'] == reported['closed_store_readback']
    assert hashes() == before
    return stores, {'database_count': 6, 'all_closed_tables_match_reported_final_store': True,
                    'closed_bytes_unchanged': True, 'file_hashes': before,
                    'nonempty_table_counts': {db: {t: len(rows) for t, rows in tables.items() if rows} for db, tables in stores.items()}}

def check_io(x, phase, db, method, sql, params, result, caller, file):
    assert x == {'phase': phase, 'db': db, 'method': method, 'sql': sql, 'params': params,
                 'result': result, 'caller_name': caller, 'caller_file': str(file),
                 'returned': True, 'exception': None}, x

def check_call(x, phase, method, arguments, result, caller, file):
    assert x == {'phase': phase, 'method': method, 'thread': 'MainThread', 'arguments': arguments,
                 'result': result, 'caller_name': caller, 'caller_file': str(file), 'returned': True}, x

def validate(label, r, folder):
    runtime = Path(r['runtime_path'])
    assert r['runtime_head'] == git(runtime, 'rev-parse', 'HEAD') == HEAD
    assert git(runtime, 'status', '--porcelain', '--untracked-files=all') == ''
    assert r['source_pins'] == driver['PINS']
    assert all(sha((runtime / p).read_bytes()) == v for p, v in r['source_pins'].items())
    assert r['script_sha256'] == SCRIPT_SHA
    assert r['helper_dependency']['sha256'] == driver['HELPER_SHA']
    assert sha(Path(r['helper_dependency']['path']).read_bytes()) == driver['HELPER_SHA']
    assert len(r['imported_runtime_python_sources']) == 36
    additional_imports = set(r['imported_runtime_python_sources']) - set(driver['PINS'])
    assert additional_imports == {'theory_x/stage_gate/__init__.py', 'theory_x/stage_gate/holding_zone.py',
        'theory_x/stage_gate/resolver.py', 'theory_x/stage_gate/transformer.py',
        'theory_x/stage_world/__init__.py', 'theory_x/stage_world/frozen_at_made.py'}
    for p, v in r['imported_runtime_python_sources'].items():
        assert sha((runtime / p).read_bytes()) == v
        if p in driver['PINS']: assert driver['PINS'][p] == v
        else: assert sha(subprocess.check_output(['git','-C',str(runtime),'show',HEAD+':'+p])) == v
    assert len(r['source_call_inventory']) == 38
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
    assert len(r['object_ownership']) == 16 and all(r['object_ownership'].values()) and all(r['restoration'].values())
    assert r['network_attempts'] == r['error_ring_after_close'] == [] and r['stderr_text'] == ''
    assert r['contained_error_disk'] == {'exists': False, 'relative_path': 'error-channel/errors.log', 'raw_text': '', 'raw_sha256': sha(b''), 'handler_count': 0, 'lazy_sink_failed': False}
    assert not (folder / 'error-channel/errors.log').exists()
    for key in ('named_logger_configuration_restored', 'channel_globals_restored_by_identity', 'fixture_handlers_closed', 'original_function_identities_preserved'):
        assert r['error_scope'][key] is True
    assert r['error_scope']['fixture_handlers_created_and_closed'] == r['error_scope']['prior_handlers_closed_by_fixture'] == 0

    totals = {name: 0 for name in r['source_call_inventory']}
    totals.update({'init_all': 1, 'Writer.__init__': 12, 'Writer.close': 12, 'Writer.write': 373, 'Writer.write_many': 2,
        'Writer.submit': 375, 'Writer._run': 12, 'Reader.read': 381, 'TaggingBeliefWriter.__init__': 1,
        'ProblemMemory.open': 2, 'ProblemMemory.touch': 1, 'SelfNarrative.write_narrative': 2, 'tag_protocol.generate': 2,
        'CounterfactualNode.tick': 3, 'CounterfactualNode._process_one': 3, 'CounterfactualNode.state': 3,
        '_constraint_from_problem': 3, 'TimeFetch.fetch_from_beliefs': 3, 'TimeFetch._extract_keywords': 5})
    assert r['source_profile_totals'] == totals
    counts = Counter()
    for x in r['source_profile_counts']:
        assert type(x['count']) is int and x['count'] > 0
        counts[x['method']] += x['count']
        if x['method'] != 'Writer._run': assert x['thread'] == 'MainThread'
        if x['method'] in ('Writer.write', 'Writer.submit'):
            assert x['count'] == {'canonical_initialization': {'Writer.write': 368, 'Writer.submit': 370},
                                  'open_A': {'Writer.write': 2, 'Writer.submit': 2},
                                  'open_B': {'Writer.write': 2, 'Writer.submit': 2},
                                  'external_touch_control': {'Writer.write': 1, 'Writer.submit': 1}}[x['phase']][x['method']]
        if x['method'] == 'Writer.write_many': assert x['phase'] == 'canonical_initialization' and x['count'] == 2
    assert {k: counts[k] for k in totals} == totals
    for phase in ('canonical_initialization', 'canonical_handles'):
        workers = [x for x in r['source_profile_counts'] if x['phase'] == phase and x['method'] == 'Writer._run']
        assert {x['thread'] for x in workers} == {'Writer(' + db + ')' for db in DBS}
        assert len(workers) == 6 and all(x['count'] == 1 for x in workers)
    detailed_counts = Counter(x['method'] for x in r['all_source_call_records'])
    assert len(r['all_source_call_records']) == 29
    assert {k: detailed_counts[k] for k in totals if not k.startswith(('Writer.', 'Reader.'))} == {k: v for k, v in totals.items() if not k.startswith(('Writer.', 'Reader.'))}

    stores, db_receipt = database_audit(folder, r)
    initial, after_open, final = [r[k] for k in ('canonical_logical_store_initial', 'canonical_logical_store_after_open', 'canonical_logical_store_final')]
    assert all(x['beliefs'] == initial['beliefs'] for x in (after_open, final, stores))
    beliefs = initial['beliefs']['beliefs']
    assert len(beliefs) == 76 and all(x['tier'] == x['locked'] == 1 and x['paused'] == 0 for x in beliefs)
    assert Counter(x['source'] for x in beliefs) == {'keystone_seed': 7, 'heart_sutra': 1, 'reification_recognition': 1, 'koan': 39, 'tao': 20, 'dont_know': 8}
    kt = {x['created_at'] for x in beliefs if x['source'] in ('keystone_seed', 'heart_sutra', 'reification_recognition')}
    ot = {x['created_at'] for x in beliefs if x['source'] in ('koan', 'tao', 'dont_know')}
    blacklist = initial['beliefs']['belief_blacklist']
    bt = {x['added_at'] for x in blacklist}
    assert len(kt) == len(ot) == len(bt) == 1 and len(blacklist) == 20
    kt, bt, ot = next(iter(kt)), next(iter(bt)), next(iter(ot))
    assert type(kt) is int and finite(bt) and finite(ot) and kt <= bt <= ot
    undo = initial['beliefs']['undo_log_meta']
    assert len(undo) == 1 and undo[0]['id'] == 1 and finite(undo[0]['installed_at']) and undo[0]['installed_at'] <= bt
    assert stores['sense']['sense_events'] == stores['dynamic']['pipeline_events'] == stores['conversations']['messages'] == []
    assert initial['conversations']['open_problems'] == initial['conversations']['narrative_log'] == []

    assert r['problem_ids'] == {'A': 1, 'B': 2}
    a, b = r['open_rows']
    na, nb = r['open_narrative_rows']
    final_a, final_b = r['touch_control']['rows_after']
    for ident, row, title, desc in ((1, a, 'nexg51alphaz', 'nexg51emptyaz'), (2, b, 'nexg51betaz', 'nexg51emptybz')):
        assert finite(row['created_at']) and row == {'id': ident, 'title': title, 'description': desc, 'state': 'open',
            'created_at': row['created_at'], 'last_touched_at': row['created_at'], 'plan': '', 'observations': '[]',
            'resolved_at': None, 'tags': json.dumps([title, desc])}
    for row, n in ((a, na), (b, nb)):
        assert finite(n['created_at']) and n == {'id': row['id'], 'content': "Beginning to track open problem: '" + row['title'] + "'",
            'trigger': 'problem_opened', 'source_id': row['id'], 'created_at': n['created_at']}
    assert ot <= a['created_at'] <= na['created_at'] < b['created_at'] <= nb['created_at'] < final_a['last_touched_at']
    assert a['last_touched_at'] < b['last_touched_at'] < final_a['last_touched_at']
    assert final_b == b and final_a == {**a, 'last_touched_at': final_a['last_touched_at']}
    assert after_open['conversations']['open_problems'] == sorted([a, b], key=canonical)
    assert after_open['conversations']['narrative_log'] == sorted([na, nb], key=canonical)
    restored = copy.deepcopy(after_open)
    restored['conversations']['open_problems'] = []
    restored['conversations']['narrative_log'] = []
    assert restored['conversations']['sqlite_sequence'] == [{'name': 'narrative_log', 'seq': 2}, {'name': 'open_problems', 'seq': 2}]
    restored['conversations']['sqlite_sequence'] = initial['conversations']['sqlite_sequence']
    assert restored == initial
    expected_final = copy.deepcopy(after_open)
    expected_final['conversations']['open_problems'] = sorted([final_a, final_b], key=canonical)
    assert final == expected_final

    io, calls = r['all_measured_io'], r['all_source_call_records']
    assert len(io) == 23 and all(x['returned'] and x['exception'] is None for x in io)
    check_call(calls[0], 'canonical_initialization', 'init_all', {}, None, 'run', SCRIPT)
    check_call(calls[1], 'canonical_handles', 'TaggingBeliefWriter.__init__', {}, None, 'run', SCRIPT)
    for j, row, narr in ((0, a, na), (1, b, nb)):
        label_open = 'open_' + 'AB'[j]
        check_io(io[2*j], label_open, 'conversations', 'write', OPEN,
                 [row['title'], row['description'], row['created_at'], row['last_touched_at'], row['tags']], row['id'], 'open', runtime / PM)
        check_io(io[2*j+1], label_open, 'conversations', 'write', NARRATIVE,
                 [narr['content'], narr['trigger'], narr['source_id'], narr['created_at']], narr['id'], 'write_narrative', runtime / SN)
        open_calls = calls[2+j*3:5+j*3]
        check_call(open_calls[0], label_open, 'ProblemMemory.open', {'title': row['title'], 'description': row['description']}, row['id'], 'run', SCRIPT)
        check_call(open_calls[1], label_open, 'tag_protocol.generate', {'content': row['title']+' '+row['description']}, [row['title'], row['description']], 'open', runtime / PM)
        check_call(open_calls[2], label_open, 'SelfNarrative.write_narrative', {k: narr[k] for k in ('content', 'trigger', 'source_id')}, None, 'open', runtime / PM)
        eligibility = r['initial_eligibility_observations'][j]
        expected_eligibility = {'label': 'AB'[j], 'problem_id': row['id'], 'constraint': row['title']+' '+row['description'],
                               'keywords': [row['title'], row['description']], 'sql': ELIGIBLE,
                               'params': ['%'+row['title']+'%', '%'+row['description']+'%'], 'rows': []}
        assert eligibility == expected_eligibility
        check_io(io[6+j], 'observer_eligibility', 'beliefs', 'read', ELIGIBLE, eligibility['params'], [], 'run', SCRIPT)
        check_call(calls[8+j], 'observer_eligibility', 'TimeFetch._extract_keywords', {'constraint': eligibility['constraint']}, eligibility['keywords'], 'run', SCRIPT)
        with Reader(folder / 'data/beliefs.db').connection() as conn:
            assert [dict(x) for x in conn.execute(ELIGIBLE, eligibility['params'])] == []
    check_io(io[4], 'observer_after_open', 'conversations', 'read', ROWS, [], [a,b], 'problem_rows', SCRIPT)
    check_io(io[5], 'observer_after_open', 'conversations', 'read', NARRATIVE_ROWS, [], [na,nb], 'run', SCRIPT)

    assert [c['case'] for c in r['cases']] == LABELS
    for ci, case in enumerate(r['cases']):
        name, selected = LABELS[ci], (a if ci < 2 else b)
        row_set = [a,b] if ci < 2 else [final_a,final_b]
        assert case['rows_before'] == case['rows_after'] == row_set
        assert case['selected_problem_id'] == selected['id'] and case['error_ring_after'] == []
        state = {'name': 'counterfactual_node', 'tick_count': ci+1, 'problems_processed': 0,
                 'candidates_accepted': 0, 'promotions_total': 0, 'interval_seconds': 300.0}
        assert case['returned_node_state'] == state
        selected_projection = {k: selected[k] for k in ('id','title','description','created_at','tags')}
        constraint = selected['title']+' '+selected['description']
        keywords = [selected['title'],selected['description']]
        expected_params = ['%'+w+'%' for w in keywords]+[10]
        assert case['production_io'] == [x for x in io if x['phase'] == name] and len(case['production_io']) == 2
        check_io(case['production_io'][0], name, 'conversations', 'read', SELECT, [], [selected_projection], '_process_one', runtime / CN)
        check_io(case['production_io'][1], name, 'beliefs', 'read', FETCH, expected_params, [], 'fetch_from_beliefs', runtime / TF)
        with Reader(folder / 'data/beliefs.db').connection() as conn:
            assert [dict(x) for x in conn.execute(FETCH, expected_params)] == []
        pc = case['production_calls']
        assert pc == [x for x in calls if x['phase'] == name] and len(pc) == 6
        check_call(pc[0], name, 'CounterfactualNode.tick', {}, state, 'tick_case', SCRIPT)
        check_call(pc[1], name, 'CounterfactualNode._process_one', {}, None, 'tick', runtime / CN)
        check_call(pc[2], name, '_constraint_from_problem', {'problem': selected_projection}, constraint, '_process_one', runtime / CN)
        check_call(pc[3], name, 'TimeFetch.fetch_from_beliefs', {'constraint': constraint,'limit': 10}, [], '_process_one', runtime / CN)
        check_call(pc[4], name, 'TimeFetch._extract_keywords', {'constraint': constraint}, keywords, 'fetch_from_beliefs', runtime / TF)
        check_call(pc[5], name, 'CounterfactualNode.state', {}, state, 'tick', runtime / CN)
        for direction in ('before','after'):
            entries = [x for x in io if x['phase'] == 'observer_'+direction+'_'+name]
            assert len(entries) == 1
            check_io(entries[0], 'observer_'+direction+'_'+name, 'conversations', 'read', ROWS, [], row_set, 'problem_rows', SCRIPT)
        phase_counts = {x['method']: x['count'] for x in r['source_profile_counts'] if x['phase'] == name}
        assert phase_counts == {**{x['method']: 1 for x in pc}, 'Reader.read': 2}
    tc = r['touch_control']
    assert tc == {'problem_id': 1, 'returned': None, 'rows_before': [a,b], 'rows_after': [final_a,b],
                  'production_io': [io[17]], 'initial_a_lt_b': True, 'touched_a_gt_b': True}
    check_io(io[16], 'observer_before_touch', 'conversations', 'read', ROWS, [], [a,b], 'problem_rows', SCRIPT)
    # Writer.write returns cursor.lastrowid, not an affected-row count.
    check_io(io[17], 'external_touch_control', 'conversations', 'write', TOUCH, [final_a['last_touched_at'],1], 2, 'touch', runtime / PM)
    check_io(io[18], 'observer_after_touch', 'conversations', 'read', ROWS, [], [final_a,b], 'problem_rows', SCRIPT)
    touch_calls = [x for x in calls if x['phase'] == 'external_touch_control']
    assert len(touch_calls) == 1
    check_call(touch_calls[0], 'external_touch_control', 'ProblemMemory.touch', {'problem_id': 1}, None, 'run', SCRIPT)
    assert [x['phase'] for x in io if x['method'] == 'write'] == ['open_A','open_A','open_B','open_B','external_touch_control']
    assert [x['db'] for x in r['close_receipts']] == DBS
    assert all(finite(x['elapsed_seconds']) and x['elapsed_seconds'] < 10 and x['worker_reference_cleared'] and x['pending_requests'] == 0 for x in r['close_receipts'])

    projection = {'selected_problem_ids': [1,1,2], 'problem_ids': {'A':1,'B':2},
                  'tick_states': [c['returned_node_state'] for c in r['cases']], 'all_ticks_preserve_rows': True,
                  'healthy_empty_tick_reads': True, 'initial_a_lt_b': True, 'touched_a_gt_b': True,
                  'source_profile_totals': totals, 'object_ownership': r['object_ownership'], 'restoration': r['restoration'],
                  'narrative_identities': [{k:n[k] for k in ('id','trigger','source_id','content')} for n in (na,nb)],
                  'post_close_store_equal': True, 'error_ring_empty': True}
    assert projection == r['semantic_comparison']['projection']
    assert sha(canonical(projection)) == r['semantic_comparison']['sha256'] == '875f431bc0ce7c63e25c0e404850a5e61999a14adbe2a3a1d1e5b150826578e7'
    assert inventory(runtime) == inv
    assert {db: {'bytes': (folder/'data'/(db+'.db')).stat().st_size, 'sha256': sha((folder/'data'/(db+'.db')).read_bytes())} for db in DBS} == r['closed_database_files_after_readback']
    return {'runtime_entries': len(inv), 'source_pins': 38, 'imported_python_pins': 36, 'profiled_original_methods': 38,
            'named_and_imported_source_union': 44,
            'additional_imports_verified_against_exact_git_blobs': {p:r['imported_runtime_python_sources'][p] for p in sorted(additional_imports)},
            'selected_problem_ids': [1,1,2], 'actual_healthy_tick_reads': 6, 'producer_writes': 5,
            'read_calls_profiled_before_close': {'total': 381, 'full_store_observers': 363, 'other_observers': 12, 'actual_tick_reads': 6},
            'actual_keyword_calls': {'tick_owned': 3, 'eligibility_observer': 2},
            'clock_values': {'problem_A_open': a['created_at'], 'narrative_A': na['created_at'],
                            'problem_B_open': b['created_at'], 'narrative_B': nb['created_at'], 'problem_A_touch': final_a['last_touched_at']},
            'strict_selection_order_reversal': True, 'all_repeated_problem_and_narrative_fields_checked': True,
            'source_counts': totals, 'closed_databases': db_receipt}, inv

def normalize(r):
    """Replace only checked role-bearing clocks and environment receipts."""
    n = remap(copy.deepcopy(r), r['runtime_path'])
    original_open = {x['id']: x for x in r['open_rows']}
    touch_time = r['touch_control']['rows_after'][0]['last_touched_at']

    def problem(row):
        ident = row['id']
        assert row['created_at'] == original_open[ident]['created_at']
        row['created_at'] = '<problem_' + str(ident) + '_open_clock>'
        if 'last_touched_at' in row:
            if row['last_touched_at'] == original_open[ident]['created_at']:
                row['last_touched_at'] = '<problem_' + str(ident) + '_open_clock>'
            else:
                assert ident == 1 and row['last_touched_at'] == touch_time
                row['last_touched_at'] = '<problem_1_explicit_touch_clock>'

    def narrative(row):
        assert row['created_at'] == r['open_narrative_rows'][row['id']-1]['created_at']
        row['created_at'] = '<narrative_' + str(row['id']) + '_clock>'

    def io(entry):
        if entry['db'] != 'conversations': return
        if entry['sql'] in (ROWS, SELECT):
            for row in entry['result']: problem(row)
        elif entry['sql'] == NARRATIVE_ROWS:
            for row in entry['result']: narrative(row)
        elif entry['sql'] == OPEN:
            ident = entry['result']
            assert entry['params'][2] == entry['params'][3] == original_open[ident]['created_at']
            entry['params'][2] = entry['params'][3] = '<problem_' + str(ident) + '_open_clock>'
        elif entry['sql'] == NARRATIVE:
            ident = entry['result']
            assert entry['params'][3] == r['open_narrative_rows'][ident-1]['created_at']
            entry['params'][3] = '<narrative_' + str(ident) + '_clock>'
        elif entry['sql'] == TOUCH:
            assert entry['params'] == [touch_time, 1]
            entry['params'][0] = '<problem_1_explicit_touch_clock>'
        else: raise AssertionError(entry)

    def call(entry):
        if entry['method'] == '_constraint_from_problem': problem(entry['arguments']['problem'])

    for row in n['open_rows']: problem(row)
    for row in n['open_narrative_rows']: narrative(row)
    for case in n['cases']:
        for side in ('rows_before','rows_after'):
            for row in case[side]: problem(row)
        for entry in case['production_io']: io(entry)
        for entry in case['production_calls']: call(entry)
    for side in ('rows_before','rows_after'):
        for row in n['touch_control'][side]: problem(row)
    for entry in n['touch_control']['production_io']: io(entry)
    for entry in n['all_measured_io']: io(entry)
    for entry in n['all_source_call_records']: call(entry)
    for key in ('canonical_logical_store_initial','canonical_logical_store_after_open','canonical_logical_store_final','closed_store_readback'):
        store = n[key]
        for row in store['beliefs']['beliefs']:
            row['created_at'] = '<keystone_seed_clock>' if row['source'] in ('keystone_seed','heart_sutra','reification_recognition') else '<koan_seed_clock>'
        for row in store['beliefs']['belief_blacklist']: row['added_at'] = '<blacklist_seed_clock>'
        store['beliefs']['undo_log_meta'][0]['installed_at'] = '<sqlite_julianday_install_clock>'
        for row in store['conversations']['open_problems']: problem(row)
        for row in store['conversations']['narrative_log']: narrative(row)
    for close in n['close_receipts']: close['elapsed_seconds'] = '<real_close_elapsed>'
    for key in ('closed_database_files_before_readback','closed_database_files_after_readback'):
        n[key]['beliefs']['sha256'] = '<validated_closed_beliefs_bytes_with_real_seed_clocks>'
        n[key]['conversations']['sha256'] = '<validated_closed_conversations_bytes_with_real_open_narrative_touch_clocks>'
    for key in ('runtime_before_sha256','runtime_after_sha256'):
        n['integrity'][key] = '<recomputed_runtime_inventory_with_worktree_git_file>'
    return n

receipts, checks, inventories, original_receipt_hashes = {}, {}, {}, {}
for label, (path, folder) in CONFIG.items():
    original_receipt_hashes[label] = sha(path.read_bytes())
    receipts[label] = json.loads(path.read_text())
    checks[label], inventories[label] = validate(label, receipts[label], folder)
for label in ('independent','root'):
    a, b = inventories['author'], inventories[label]
    assert a.keys() == b.keys() and all(a[k] == b[k] for k in a if k != '.git')
    assert (Path(receipts[label]['runtime_path'])/'.git').read_text().startswith('gitdir: ')
normal = {label: normalize(r) for label,r in receipts.items()}
for label in ('independent','root'):
    assert normal['author'] == normal[label], differences(normal['author'], normal[label])[:20]
comparisons = {}
for label in ('independent','root'):
    raw = differences(receipts['author'], receipts[label])
    mapped = differences(remap(receipts['author'], receipts['author']['runtime_path']), remap(receipts[label], receipts[label]['runtime_path']))
    path = OUT / ('raw-diff-author-' + label + '.json')
    write(path, raw)
    comparisons[label] = {'raw_different_leaves': len(raw), 'different_leaves_after_literal_runtime_remap': len(mapped),
                         'raw_diff_file': path.name, 'raw_diff_sha256': sha(path.read_bytes()),
                         'remaining_stable_differences': 0, 'normalized_full_sha256': sha(canonical(normal[label])),
                         'raw_difference_top_level_counts': dict(Counter(x['path'].split('/')[1] for x in raw))}

guards = json.loads((OUT/'output-guards.results.json').read_text())
assert guards['script_sha256'] == SCRIPT_SHA and guards['all_passed'] and len(guards['cases']) == 3
failed = BASE/'counterfactual-selection-evidence/author_attempt_1.execution.json'
passed = BASE/'counterfactual-selection-evidence/author_attempt_2.execution.json'
report = {
    'status': 'independent_source_reproduction_full_raw_and_closed_store_review_passed',
    'script_sha256': SCRIPT_SHA, 'runtime_head': HEAD, 'canonical_reader_source_pins': reader_pins,
    'validator_sha256': sha(Path(__file__).read_bytes()),
    'receipt_files': {label:{'path':str(path),'sha256':original_receipt_hashes[label]} for label,(path,_) in CONFIG.items()},
    'checks': checks, 'comparisons': comparisons,
    'projection_sha256': receipts['author']['semantic_comparison']['sha256'],
    'full_normalized_sha256': sha(canonical(normal['author'])),
    'output_refusal_controls': {'path':str(OUT/'output-guards.results.json'), 'sha256':sha((OUT/'output-guards.results.json').read_bytes()), 'cases':3},
    'author_execution_history': {
        'failed_attempt': {'path':str(failed),'sha256':sha(failed.read_bytes()),'scope':'Failed cleanup observer accessed _thread on TaggingBeliefWriter. Retained separately and excluded from passed-run comparison.'},
        'passed_attempt': {'path':str(passed),'sha256':sha(passed.read_bytes()),'scope':'Frozen instrument retains canonical Writers separately; observes their actual close state and attempts every close even if cleanup observation fails.'}},
    'normalization_rules': [
        'Literal runtime-root prefix only; driver/helper paths agree exactly and remain unchanged.',
        'Every problem, selected projection, narrative, SQL write parameter, source-call argument and duplicate case receipt is validated against its original role before only the five named problem/narrative/touch clocks are replaced.',
        'Each run proves actual A.created=A.initial_touched < B.created=B.touched < A.after_touch_touched; narrative clocks and their write parameters also match actual persisted rows. Row effects are checked before normalization.',
        'All four complete logical-store images retain every row/field. Only 76 belief creation times, 20 blacklist added times and one SQLite installation time per image are replaced after validating seed source groups and unchanged belief stores.',
        'Only beliefs and conversations DB hashes in the before/after readback receipts are replaced after all six actual DB files are hashed, every table is independently read through pinned canonical Reader.connection, and unchanged main DB bytes are verified. All sizes and four remaining DB hashes stay exact.',
        'Six finite nonnegative close durations and two recomputed worktree inventory digests are replaced. Complete runtime maps match except their literal worktree Git linkage file.',
        'No SQL, parameters other than explicitly validated real write clocks, return value, tag order, row ordering, selection ID, source count, state counter, error value or policy statement is normalized.'],
    'scope': [
        'Two original ProblemMemory opens, two original SelfNarrative hooks, three direct original CounterfactualNode ticks and one original explicit ProblemMemory.touch over real canonical shared owners.',
        'The six tick-owned Reader calls succeed and return actual selected problem rows plus genuinely empty belief rows; two additional eligibility reads and complete closed beliefs store independently corroborate healthy emptiness.',
        '381 profiled Reader.read entries include 363 full-store observers, 12 other observers and six tick-owned reads; closed-store readback occurs after profiling is restored and is separate.',
        'The actual belief Writer wrapper is constructed but receives no writes. Gate is explicitly None and remains unexecuted on this branch. No background loop, HTTP/model, Fountain, refinement, candidate insertion or promotion path executes.',
        'Writer.write returns cursor.lastrowid: touch returns 2 at that layer, not a two-row mutation count. ProblemMemory.touch returns None; complete before/after stores prove only A.last_touched_at changes.',
        'Named Python profiling and socket guards are scoped instrumentation, not universal native I/O monitoring. A profile return flag alone is not a success oracle; complete expected results, actual canonical I/O exception fields, persisted rows and empty error/stderr channels are checked outside source catches.',
        '38 named preflight source pins and 36 imported Python files overlap in 30 files, for a union of 44. The six additional imports are independently verified against the exact runtime Git blobs and complete inventories. Gate package imports define holding/resolver/transformer classes without constructing them; the world package initializer is empty, while frozen_at_made defines helpers used by original canonical schema initialization.',
        'Repeated A then explicit-touch B establishes this bounded selection path. It does not choose a fairness policy, prove host starvation frequency, execute an alternate caller or authorize a production repair or Gate0 advance.',
        'This historical validator requires the original runtimes and closed stores. Portable reproduction uses the frozen driver. Raw receipts and failed-attempt evidence remain unchanged.']}
for label,(path,_) in CONFIG.items():
    assert sha(path.read_bytes()) == original_receipt_hashes[label]
    assert inventory(Path(receipts[label]['runtime_path'])) == inventories[label]
assert sha(SCRIPT.read_bytes()) == SCRIPT_SHA
path = OUT/'independent-review.results.json'
write(path,report)
print(json.dumps({'output':str(path),'sha256':sha(path.read_bytes()),'comparisons':comparisons,'normalized_full_sha256':report['full_normalized_sha256']},sort_keys=True))
