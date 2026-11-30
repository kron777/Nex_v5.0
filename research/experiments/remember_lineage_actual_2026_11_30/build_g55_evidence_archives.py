#!/usr/bin/env python3
"""Snapshot and package existing G55 evidence; no runtime/source execution."""
from pathlib import Path
import hashlib,io,json,os,stat,tarfile,time
ROOT=Path('/workspace/scratch/25c5ad78cfdc')
OUT=ROOT/'g55-package'
GROUPS=['source-history','actual-complete-evidence','canonical-stores','final-review-and-prior-model-ci']
EXCLUDES={'g55-author':{'runtime','runtime.git'},'g55-root':{'runtime'},'g55-scope-review':{'runtime','runtime-git-metadata'},'g55-evidence-review':set()}
entries=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def write(path,obj):
    with path.open('x') as f:json.dump(obj,f,indent=2,ensure_ascii=False);f.write('\n')
def classify(member):
    p=Path(member);role=p.parts[0];rel=Path(*p.parts[1:]);bits=rel.parts
    if len(bits)>1 and bits[1]=='data' and ((role=='g55-author' and bits[0] in ['evidence','evidence_v3']) or (role=='g55-root' and bits[0] in ['run','run-v3']) or (role=='g55-scope-review' and bits[0]=='independent-case')):
        return 'canonical-stores'
    if role=='g55-evidence-review':return 'final-review-and-prior-model-ci'
    if p.suffix=='.py':return 'source-history'
    if role=='g55-author' and (p.name.startswith('pre_execution_freeze') or bits[0]=='historical_source'):
        return 'source-history'
    if role=='g55-scope-review' and (p.name in ['G55_CANONICAL_LINEAGE_SCOPE_REVIEW_2026-11-30.md','g55_scope_source_pins_2026_11_30.json','g55_independent_pre_run_approval_2026_11_30.json','g55_corrected_source_pre_run_approval_v3.json']):
        return 'source-history'
    if role=='g55-root':return 'actual-complete-evidence'
    if role=='g55-author' and (bits[0] in ['evidence','evidence_v3'] or p.name in ['execution_v3.json','failed_attempt_07ab0ff5.execution.json','result_v3.json']):
        return 'actual-complete-evidence'
    if role=='g55-scope-review' and (bits[0]=='independent-case' or p.name in ['independent.execution.json','independent.result.json','independent.stderr.txt','independent.stdout.txt','first_instrument_failure_independent_check.json']):
        return 'actual-complete-evidence'
    if role=='starting-state' and p.name in ['g55-root-preexecution-review.json','g55-root-source-review.json']:
        return 'source-history'
    return 'final-review-and-prior-model-ci'
def add(original,member,group=None):
    assert original.is_file() and not original.is_symlink(),original
    assert not Path(member).is_absolute() and '..' not in Path(member).parts
    st=original.stat();raw=original.read_bytes()
    entries.append({'member':member,'original_path':str(original),'bytes':len(raw),'sha256':sha(raw),'original_mtime_ns':st.st_mtime_ns,'original_mode':stat.S_IMODE(st.st_mode),'group':group or classify(member)})
for role,skip in EXCLUDES.items():
    base=ROOT/role
    for directory,dirs,files in os.walk(base):
        here=Path(directory)
        if here==base:dirs[:]=[d for d in dirs if d not in skip]
        for filename in sorted(files):
            path=here/filename
            add(path,path.relative_to(ROOT).as_posix())
for path in sorted((ROOT/'starting-state').rglob('*')):
    if path.is_file() and path.name!='a509-g73-source-audit.md':add(path,path.relative_to(ROOT).as_posix())
helper=ROOT/'nex-g55-docs/research/experiments/exp_chat_recent_query_failure_2026_11_30.py'
assert sha(helper.read_bytes())=='1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7'
add(helper,'dependencies/exp_chat_recent_query_failure_2026_11_30.py','source-history')
entries.sort(key=lambda e:e['member'])
assert len({e['member'] for e in entries})==len(entries)
assert all('g73' not in e['member'].lower() for e in entries)
assert sum(e['group']=='canonical-stores' for e in entries)==66
write(OUT/'selected_original_members.json',{'snapshot_time_unix':time.time(),'runtime_pin':'997d8dac1a2272ba2a8219f2a966a1bda84abba8','excluded_source_directories':{k:sorted(v) for k,v in EXCLUDES.items()},'excluded_starting_state_file':'a509-g73-source-audit.md','selected_originals':entries,'member_count':len(entries),'contains_live_runtime_checkouts':False,'contains_new_g73_task_artifacts':False})
archives=[]
for group in GROUPS:
    members=[e for e in entries if e['group']==group]
    name='nex_g55_'+group.replace('-','_')+'_2026_11_30.tar.xz'
    target=OUT/name
    with target.open('xb') as stream:
        with tarfile.open(fileobj=stream,mode='w:xz',format=tarfile.PAX_FORMAT) as archive:
            for item in members:
                src=Path(item['original_path']);raw=src.read_bytes()
                assert len(raw)==item['bytes'] and sha(raw)==item['sha256']
                info=archive.gettarinfo(str(src),arcname=item['member'])
                ns=item['original_mtime_ns'];info.pax_headers['mtime']=f'{ns//1000000000}.{ns%1000000000:09d}'
                archive.addfile(info,io.BytesIO(raw))
    manifest={'archive':name,'archive_bytes':target.stat().st_size,'archive_sha256':sha(target.read_bytes()),'member_count':len(members),'uncompressed_member_bytes':sum(x['bytes'] for x in members),'members':members,'raw_bytes_unchanged':True,'original_timestamps_preserved_in_file_contents':True,'tar_member_mtime_from_original_ns':True}
    write(OUT/(name+'.manifest.json'),manifest)
    archives.append({k:manifest[k] for k in ['archive','archive_bytes','archive_sha256','member_count','uncompressed_member_bytes']})
for item in entries:
    raw=Path(item['original_path']).read_bytes()
    assert len(raw)==item['bytes'] and sha(raw)==item['sha256']
summary={'archives':archives,'total_members':len(entries),'total_original_bytes':sum(e['bytes'] for e in entries),'all_original_bytes_unchanged_after_packaging':True,'canonical_store_files':66,'successful_store_files':54,'failed_store_files':12,'new_g73_report_excluded':True,'runtime_and_private_git_excluded':True}
write(OUT/'archive_build_receipt.json',summary)
print(json.dumps(summary))
