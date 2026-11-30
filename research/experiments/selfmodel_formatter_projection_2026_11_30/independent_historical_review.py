"""Independent follow-through of the frozen offline formatter publication."""
from __future__ import annotations
import ast
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess

REPO = Path('/workspace/scratch/2c1bbb32384d/nex-limit50-docs')
OUT = Path('/workspace/scratch/2c1bbb32384d/formatter-independent')
HEAD = 'eed83ec4f879293af9e3b7330216df6203677f4a'
PARENT = '29d0d31c16132c1e9aa839176b7cb75ad6c7f1b4'
RUNTIME = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
PREFIX = 'research/experiments/selfmodel_formatter_projection_2026_11_30/'
PYTHON = '/workspace/scratch/1b942bb52323/nex-test-venv/bin/python'

def git(*args):
    return subprocess.check_output(['git', *args], cwd=REPO)

def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def tree(ref):
    result = {}
    for line in git('ls-tree', '-r', '-z', ref).split(b'\0'):
        if line:
            meta, name = line.split(b'\t', 1)
            mode, kind, object_id = meta.decode().split()
            result[name.decode()] = {'mode':mode,'kind':kind,'blob':object_id}
    return result

def difference(a, b, path='$'):
    if type(a) is not type(b):
        return [{'path':path,'published':a,'independent':b}]
    if isinstance(a, dict):
        assert a.keys() == b.keys(), (path, a.keys(), b.keys())
        return [d for k in a for d in difference(a[k], b[k], path+'.'+k)]
    if isinstance(a, list):
        assert len(a)==len(b),(path,len(a),len(b))
        return [d for i,(x,y) in enumerate(zip(a,b)) for d in difference(x,y,f'{path}[{i}]')]
    return [] if a==b else [{'path':path,'published':a,'independent':b}]

def main():
    assert not OUT.exists(), OUT
    OUT.mkdir()
    instrument = OUT/'instrument'
    instrument.mkdir()
    previous, current = tree(PARENT), tree(HEAD)
    assert git('rev-parse', HEAD+'^').decode().strip()==PARENT
    assert len(previous)==1190 and len(current)==1197
    assert previous.keys() <= current.keys()
    changed = sorted(p for p in previous if previous[p] != current[p])
    assert changed == sorted(['INDEX.md','NEX_5.0_DEVELOPMENT_MANUAL_CLAUDE_HANDOFF_2026-11-27.txt','NEX_PHASE0_VERIFIED_DEFECT_BACKLOG_2026-11-27.md','PHASE0_HANDOFF.md','docs/nex manual.txt'])
    assert all(previous[p]['mode']==current[p]['mode'] for p in previous)
    research = [p for p in previous if p.startswith('research/')]
    assert len(research)==218 and all(previous[p]==current[p] for p in research)
    assert current['INDEX.md']==current['NEX_5.0_DEVELOPMENT_MANUAL_CLAUDE_HANDOFF_2026-11-27.txt']

    files = {}
    for path, meta in current.items():
        if path.startswith(PREFIX):
            data=git('show', HEAD+':'+path)
            assert blob(data)==meta['blob']
            target=instrument/Path(path).name
            with target.open('xb') as f:
                f.write(data)
            files[path]={'git_blob':meta['blob'],'sha256':sha(data),'bytes':len(data)}
    assert len(files)==6
    pinned_before = {p:sha((REPO/p).read_bytes()) for p in files}
    assert all(pinned_before[p]==v['sha256'] for p,v in files.items())

    runtime_source = git('show', RUNTIME+':theory_x/stage4_membrane/self_model.py')
    nodes = [n for n in ast.parse(runtime_source).body if isinstance(n,ast.FunctionDef) and n.name=='format_self_state']
    assert len(nodes)==1
    exact_excerpt = b''.join(runtime_source.splitlines(keepends=True)[nodes[0].lineno-1:])
    assert exact_excerpt==(instrument/'formatter.source.txt').read_bytes()
    excerpt_ast=ast.parse(exact_excerpt)
    assert len(excerpt_ast.body)==1 and isinstance(excerpt_ast.body[0],ast.FunctionDef)
    fixture=json.loads((instrument/'captured_snapshots.json').read_text())
    historical_path='research/experiments/exp_interoception_sample_age_2026_11_30.results.json'
    historical_bytes=git('show', PARENT+':'+historical_path)
    historical=json.loads(historical_bytes)
    projected=[{'case':c['case'],'snapshot':c['actual_snapshot'],'expected_text':c['self_model_text']} for c in historical['cases']]
    assert fixture['cases']==projected
    assert fixture['runtime']==RUNTIME
    assert fixture['source_blob']==blob(runtime_source)
    assert fixture['receipt_head']==PARENT
    assert fixture['receipt_blob']==blob(historical_bytes)

    published_bytes=(instrument/'first.results.json').read_bytes()
    assert published_bytes==(instrument/'second.results.json').read_bytes()
    published=json.loads(published_bytes)
    assert published['passed']==12
    env=os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE']='1'
    target=OUT/'independent.results.json'
    command=[PYTHON,str(instrument/'projection.py'),str(target)]
    before=dt.datetime.now(dt.timezone.utc).isoformat()
    run=subprocess.run(command,cwd=instrument,env=env,text=True,capture_output=True)
    after=dt.datetime.now(dt.timezone.utc).isoformat()
    assert run.returncode==0,(run.returncode,run.stdout,run.stderr)
    assert run.stdout.strip()=='12 observations passed'
    independent_bytes=target.read_bytes()
    independent=json.loads(independent_bytes)
    diff=difference(published,independent)
    assert diff==[{'path':'$.python','published':'3.13.5','independent':'3.12.14'}],diff
    left,right=copy.deepcopy(published),copy.deepcopy(independent)
    del left['python'];del right['python']
    assert left==right
    normalized=json.dumps(left,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    assert all(sha((instrument/Path(p).name).read_bytes())==v['sha256'] for p,v in files.items())
    assert pinned_before=={p:sha((REPO/p).read_bytes()) for p in files}
    assert set(p.name for p in instrument.iterdir())=={Path(p).name for p in files}

    observations=independent['observations']
    assert len(observations)==12
    assert sum(c['kind']=='historical captured snapshot' for c in observations)==3
    assert sum(c['kind']=='synthetic field perturbation of historical snapshot' for c in observations)==9
    byname={c['name']:c for c in observations}
    assert byname['mixed_counts']['snapshot']['meta_awareness']['active_branches']==0
    assert byname['matched_counts']['snapshot']['meta_awareness']['active_branches']==1
    assert byname['mixed_counts']['formatted']==byname['matched_counts']['formatted']
    assert byname['hottest_focus_control']['formatted']!=byname['matched_counts']['formatted']
    assert all(c['formatted']==c['expected'] for c in observations)

    review={'status':'independent_replay_passed','reviewer':'/root/formatter_followthrough','checked_utc':after,'publication_head':HEAD,'publication_parent':PARENT,'publication_tree':git('rev-parse',HEAD+'^{tree}').decode().strip(),'runtime_pin':RUNTIME,'source_verification':{'complete_formatter_exact_to_runtime':True,'runtime_source_git_blob':blob(runtime_source),'formatter_excerpt_git_blob':blob(exact_excerpt),'captured_input_exact_projection_of_three_historical_cases':True,'historical_receipt_git_blob':blob(historical_bytes)},'preservation':{'parent_paths_retained':1190,'current_paths':1197,'missing_paths':[],'prior_research_byte_identical':218,'only_existing_changed':changed,'parent_modes_unchanged':True,'added_paths':sorted(current.keys()-previous.keys()),'index_mirror_same_blob':current['INDEX.md']['blob'],'published_replay_artifacts_unchanged_by_execution':True,'private_copied_artifacts_unchanged':True,'unexpected_private_instrument_files':[]},'published_files':files,'execution':{'command':command,'cwd':str(instrument),'started_utc':before,'finished_utc':after,'returncode':run.returncode,'stdout':run.stdout,'stderr':run.stderr,'bytecode_disabled':True,'destination':str(target),'new_exclusive_destination_outside_instrument_and_runtime':True},'result':{'passed':12,'historical_observations':3,'synthetic_observations':9,'published_receipt_sha256':sha(published_bytes),'independent_receipt_sha256':sha(independent_bytes),'raw_receipts_byte_identical':False,'complete_raw_differences':diff,'comparison_after_removing_only_python_version':{'equal':True,'canonical_json_sha256':sha(normalized),'no_other_fields_removed':True}},'scope':['One independent execution of the unchanged portable formatter wrapper and unchanged pinned inputs.','Real source formatter only, three historical captured snapshots and nine explicitly synthetic field perturbations.','No real Bonsai/DynamicState/status/snapshot/canonical storage/HTTP/model/native GUI execution.','The original three output refusal controls were inspected in the saved execution record but not independently rerun.','The original docstring phrase no host activity must be read narrowly: this CLI does ordinary local Python/file I/O; no runtime-host sensing or activity is established.','The original receipt scope says no SelfModel.status; the relevant unexecuted production method is SelfModel.snapshot. No result is changed by this naming imprecision.','The actual queued two-status protocol remains separate; this replay cannot establish that a mixed dictionary occurs.']}
    out=OUT/'independent-review.results.json'
    out.write_text(json.dumps(review,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'review_path':str(out),'review_sha256':sha(out.read_bytes()),'independent_receipt':str(target),'independent_receipt_sha256':sha(independent_bytes),'passed':12,'differences':diff,'normalized_sha256':sha(normalized)},indent=2))

if __name__=='__main__':
    main()
