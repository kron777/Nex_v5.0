"""Extracted handler + real temporary SQLite + unchanged polling excerpt model.
Not a Flask/NEX application run: request, jsonify, Reader and writer are adapters.
"""
import hashlib,json,sqlite3,subprocess,tempfile
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit,parse_qs
ROOT=Path(__file__).resolve().parent
T=1700000000
sha=lambda b:hashlib.sha256(b).hexdigest()
def run(case,delta,early=False):
    with tempfile.TemporaryDirectory() as tmp:
        db=sqlite3.connect(Path(tmp)/'fixture.sqlite');db.row_factory=sqlite3.Row
        db.execute('CREATE TABLE messages(id INTEGER PRIMARY KEY, session_id TEXT, role TEXT, content TEXT, register TEXT, timestamp INTEGER)')
        def insert(session,ts):
            cur=db.execute('INSERT INTO messages(session_id,role,content,register,timestamp) VALUES (?,?,?,?,?)',(session,'nex',session,'Analytical',ts));db.commit();return cur.lastrowid
        ordinary=insert('ordinary',T)
        late=insert('internal_fixture',T+delta) if early else None
        rows=lambda:[dict(r) for r in db.execute('SELECT * FROM messages ORDER BY id')]
        handlers={};queries=[]
        def get(path):
            def register(fn):handlers[path]=fn;return fn
            return register
        def read(sql,params):
            queries.append({'sql':sql,'params':list(params)});return db.execute(sql,params).fetchall()
        def error(**kw):raise AssertionError(kw)
        scope=dict(app=SimpleNamespace(get=get),state=SimpleNamespace(readers={'conversations':SimpleNamespace(read=read)}),jsonify=lambda obj:obj,error_channel=SimpleNamespace(record=error))
        exec(compile((ROOT/'handler-source.py').read_text(),'handler-source.py','exec'),scope)
        proc=subprocess.Popen(['node',str(ROOT/'observe.cjs'),str(ROOT/'poll-source.js')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        def recv(kind):
            r=json.loads(proc.stdout.readline());assert r['kind']==kind,r;return r
        def send(obj):proc.stdin.write(json.dumps(obj)+'\n');proc.stdin.flush()
        def poll(expected_since):
            send({'kind':'poll'});req=recv('request');assert req['method']=='GET';u=urlsplit(req['url']);assert u.path=='/api/chat/recent';args={k:v[0] for k,v in parse_qs(u.query).items()};assert int(args['since'])==expected_since
            scope['request']=SimpleNamespace(args=args);payload=handlers[u.path]();assert set(payload)=={'messages'}
            body=json.dumps(payload,separators=(',',':'));send({'kind':'response','status':200,'body':body});obs=recv('done');assert obs['consumed'][-1]==sha(body.encode());return {'db_rows':rows(),'request':req,'payload':payload,'body_sha256':sha(body.encode()),'source_observation':obs}
        try:
            assert recv('ready')['cursor']==T-50
            a=poll(T-50);assert a['source_observation']['cursor']==T
            assert len(a['source_observation']['appends'])==int(early)
            assert {r['id'] for r in a['payload']['messages']}==({ordinary,late} if early else {ordinary})
            if not early:late=insert('internal_fixture',T+delta)
            b=poll(T);assert {r['id'] for r in b['db_rows']}=={ordinary,late}
            assert {r['id'] for r in b['payload']['messages']}==({late} if delta else set())
            assert len(b['source_observation']['appends'])==int(early or bool(delta));assert b['source_observation']['cursor']==T+delta
            if early or delta:assert 'internal_fixture' in b['source_observation']['appends'][0]['innerHTML']
            send({'kind':'stop'});proc.stdin.close();assert proc.wait(timeout=5)==0
            return {'case':case,'late_id':late,'inserted_before_first_poll':early,'polls':[a,b],'queries':queries}
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
            db.close()
if __name__=='__main__':
    result={'evidence_scope':'extracted route handler and SQLite adapter; not real Flask or canonical NEX storage','browser_verified':False,'full_app_executed':False,'source_files':{n:sha((ROOT/n).read_bytes()) for n in ('handler-source.py','poll-source.js','observe.cjs','experiment.py')},'cases':[run('late_equal',0),run('late_plus_one',1),run('equal_already_in_batch',0,True)]}
    print(json.dumps(result,indent=2))
