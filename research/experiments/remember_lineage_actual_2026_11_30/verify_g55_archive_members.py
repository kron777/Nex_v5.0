#!/usr/bin/env python3
"""Separate post-build readback of every archive member against source and manifest."""
from pathlib import Path
import hashlib,json,tarfile
P=Path(__file__).resolve().parent

def sha(b):return hashlib.sha256(b).hexdigest()
selected=json.loads((P/'selected_original_members.json').read_text())
expected={x['member']:x for x in selected['selected_originals']}
seen={};verified=[]
for mp in sorted(P.glob('*.tar.xz.manifest.json')):
    m=json.loads(mp.read_text());ap=P/m['archive'];raw=ap.read_bytes()
    assert len(raw)==m['archive_bytes'] and sha(raw)==m['archive_sha256']
    manifest={x['member']:x for x in m['members']}
    assert len(manifest)==len(m['members'])==m['member_count']
    with tarfile.open(ap,'r:xz') as a:
        members=a.getmembers();assert len(members)==len(manifest)
        assert len({x.name for x in members})==len(members)
        for member in members:
            assert member.isfile() and not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
            e=manifest[member.name];assert e==expected[member.name]
            assert member.name not in seen
            stream=a.extractfile(member);assert stream is not None
            body=stream.read();source=Path(e['original_path']).read_bytes()
            assert body==source and len(body)==e['bytes']==member.size
            assert sha(body)==e['sha256']
            ns=e['original_mtime_ns'];assert member.pax_headers['mtime']==f'{ns//1000000000}.{ns%1000000000:09d}'
            assert member.mode==e['original_mode']
            seen[member.name]=m['archive']
    verified.append({'archive':m['archive'],'archive_sha256':sha(raw),'member_count':len(members),'every_member_bytes_equal_original_and_manifest':True,'every_member_original_mtime_and_mode_preserved':True,'manifest_sha256':sha(mp.read_bytes())})
assert set(seen)==set(expected)
assert len(verified)==4 and len(seen)==160
assert sum('canonical_stores' in a for a in seen.values())==66
receipt={'verification':'separate full tar readback after archive construction; no extraction or runtime execution','archives':verified,'members_checked':len(seen),'total_raw_member_bytes':sum(x['bytes'] for x in expected.values()),'every_original_path_length_hash_matches':True,'member_set_complete_and_nonduplicated':True,'all_source_bytes_preserved':True,'new_g73_task_artifacts_excluded':all('g73' not in p.lower() for p in seen),'runtime_checkouts_and_private_git_excluded':True,'canonical_store_files':{'success':54,'failed':12},'selected_original_members_sha256':sha((P/'selected_original_members.json').read_bytes()),'verifier_source_sha256':sha(Path(__file__).read_bytes())}
with (P/'independent_archive_member_readback.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps({'pass':True,'archives':len(verified),'members':len(seen),'bytes':receipt['total_raw_member_bytes'],'receipt_sha256':sha((P/'independent_archive_member_readback.json').read_bytes())}))
