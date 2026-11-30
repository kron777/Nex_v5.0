'use strict';
// Source/SQL model only; no Flask, canonical storage, browser or live runtime.
const assert = require('node:assert/strict');
const fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const vm = require('node:vm'), crypto = require('node:crypto');
const {DatabaseSync} = require('node:sqlite');
const sha = x => crypto.createHash('sha256').update(x).digest('hex');
const root = process.argv[2];
const source = fs.readFileSync(path.join(root,'poll-source.js'),'utf8');
const handler = fs.readFileSync(path.join(root,'handler-source.py'),'utf8');
assert.equal(sha(source),'d5586bfd51a099a2d0187eb0660ff83174e6ea54ffec48566a21d9fb4e506dcb');
assert.equal(sha(handler),'dcc646d8e9f2cf186af9b09713634055b1ac40619c933794be9100806886b050');
const matches = [...handler.matchAll(/rows = reader\.read\(\s*"([^"]+)"\s*"([^"]+)"\s*"([^"]+)"/g)];
assert.equal(matches.length,1);
const sql = matches[0].slice(1).join('');
const T=1700000000;
async function run(start, expected) {
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'nex-initial-'));
  const db=new DatabaseSync(path.join(tmp,'fixture.sqlite'));
  try {
    db.exec('CREATE TABLE messages(id INTEGER PRIMARY KEY, session_id TEXT, role TEXT, content TEXT, register TEXT, timestamp INTEGER)');
    let clock=(T+start)*1000, next=null;
    const add=(id,offset)=>db.prepare('INSERT INTO messages VALUES (?,?,?,?,?,?)').run(id,'internal_fixture','nex',`row-${id}`,'fixture',T+offset);
    add(1,-1);add(2,0);add(3,1);add(4,60);
    if(start===75)add(5,74);
    const rows=()=>db.prepare('SELECT id,timestamp FROM messages ORDER BY id').all().map(r=>[r.id,r.timestamp]);
    const calls=[], consumed=[], elements=[], intervals=[], errors=[];
    const log={appendChild(e){elements.push(e)},get scrollHeight(){return elements.length}};
    const context=vm.createContext({Date:{now:()=>clock},setInterval(fn,ms){intervals.push({fn,ms});next=clock+ms;},document:{getElementById(id){if(id!=='chat-log'){errors.push(id);throw Error(id)}return log},createElement(tag){return {tag}}},fetch:async(url,options={})=>{
      try {
        assert.equal(options.method||'GET','GET');
        const match=/^\/api\/chat\/recent\?since=(\d+)$/.exec(url);assert(match);
        const since=Number(match[1]);
        const selected=db.prepare(sql).all(since);
        const body=JSON.stringify({messages:selected});
        calls.push({at_ms:clock,url,ids:selected.map(r=>r.id),body_sha256:sha(body)});
        return {ok:true,json:async()=>{consumed.push(sha(body));return JSON.parse(body)}};
      }catch(e){errors.push(String(e));throw e}
    }},{codeGeneration:{strings:false,wasm:false}});
    new vm.Script(source).runInContext(context);
    const cursor=()=>vm.runInContext('lastChatTs',context);
    const initial=cursor();assert.equal(initial,T+start-60);
    assert.equal(intervals.length,1);assert.equal(intervals[0].ms,15000);
    assert.equal(calls.length,0);
    clock=next-1;
    if(start===60)add(5,74);
    assert.equal(calls.length,0);assert.equal(cursor(),initial);
    const before={at_ms:clock,requests:0,cursor:initial,stored:rows()};
    const polls=[];
    for(let i=0;i<2;i++){
      clock=next;next+=intervals[0].ms;
      const prior=elements.length;
      await intervals[0].fn();
      assert.deepEqual(errors,[]);assert.equal(calls.length,i+1);assert.equal(consumed.length,i+1);
      assert.equal(consumed[i],calls[i].body_sha256);
      const ids=elements.map(e=>Number(/row-(\d+)/.exec(e.innerHTML)[1]));
      assert.deepEqual(calls[i].ids,i===0?expected:[]);
      assert.deepEqual(ids,expected);assert.equal(elements.length-prior,i===0?expected.length:0);
      assert.equal(cursor(),T+74);
      polls.push({request:calls[i],cursor:cursor(),appended_ids:ids,new_appends:elements.length-prior,stored:rows()});
    }
    assert.equal(calls[0].url,`/api/chat/recent?since=${initial}`);
    assert.equal(calls[1].url,`/api/chat/recent?since=${T+74}`);
    return {start_offset:start,initial_cursor:initial,interval_ms:15000,before_first_tick:before,polls};
  }finally{db.close();fs.rmSync(tmp,{recursive:true,force:true})}
}
(async()=>{const result={scope:'unchanged extracted JS, extracted SQL, Node SQLite, virtual clock and minimal element model; not actual GET or canonical storage',source_sha256:sha(source),handler_sha256:sha(handler),sql,node:process.version,sqlite:new DatabaseSync(':memory:').prepare('select sqlite_version() v').get().v,native_browser:false,cases:[await run(60,[5,4,3]),await run(75,[5,4])]};console.log(JSON.stringify(result));})().catch(e=>{console.error(e);process.exitCode=1});
