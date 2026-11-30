// Separate receipt qualification; reads two JSON files, writes no files.
'use strict';
const fs=require('node:fs');const [raw,old]=process.argv.slice(2).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));const prior=old;
function audit(r){
  const fail=m=>{throw Error(m)}, check=(x,m)=>{if(!x)fail(m)}, eq=(x,y,m)=>check(JSON.stringify(x)===JSON.stringify(y),m);
  const base=prior.cases.find(c=>c.case==="successful_baseline");
  eq(r.recorded_polls,base.polls.map(p=>({url:p.source_request.url,status:p.status,body:p.actual_response_body,sha:p.actual_response_body_sha256,clock:p.virtual_clock_epoch_seconds})),"historical input identity");
  eq(r.historical_database_rows,base.database_rows_final,"historical rows");
  eq([r.actual_new_GETs,r.actual_new_database_writes,r.native_browser],[0,0,false],"boundary");
  eq(r.cases.map(c=>c.mode),["normal","before_second","after_second"],"case inventory");
  for(const c of r.cases){
    const expected=c.mode==="normal"?[5,4,3]:c.mode==="before_second"?[5]:[5,4];
    eq(c.violations,[],"unexpected errors");
    eq(c.elements.map(e=>e.id),expected,"element IDs");
    eq(c.snapshots.map(s=>s.new_ids),[expected,[]],"new vs cumulative");
    eq(c.snapshots.map(s=>s.cumulative_ids),[expected,expected],"cumulative");
    eq(c.snapshots.map(s=>s.cursor),[1700000074,1700000074],"cursor");
    eq(c.events.filter(e=>e.kind==="callback_completed").map(e=>e.poll),[1,2],"completed callbacks");
    for(const n of [1,2]){
      const ev=c.events.filter(e=>e.poll===n),k=ev.map(e=>e.kind);
      eq(k.slice(0,3),["response_available","json_requested","body_consumed"],"transport order");
      eq(k.at(-1),"callback_completed","completion");
      eq(ev.filter(e=>e.kind==="body_consumed").map(e=>e.ids),[n===1?[5,4,3]:[]],"consumed IDs");
      if(n===2)eq(k,["response_available","json_requested","body_consumed","callback_completed"],"empty second response");
      if(n===1){
        const firstAttempt=ev.findIndex(e=>e.kind==="append_attempt");check(firstAttempt===3,"first attempt order");
        eq(ev.filter(e=>e.kind==="append_attempt").map(e=>[e.id,e.cursor]),(c.mode==="normal"?[5,4,3]:[5,4]).map(id=>[id,1700000074]),"attempts");
        const throws=ev.filter(e=>e.kind==="injected_throw");eq(throws.map(e=>[e.site,e.id]),c.mode==="normal"?[]:[[c.mode==="before_second"?"appendChild":"scrollTop",4]],"fault identity");
        if(throws.length){eq(k.at(-2),"injected_throw","fault terminates batch");eq(ev.slice(3,7).map(e=>e.kind),["append_attempt","inserted","scroll_attempt","scroll_completed"],"first insertion finishes");}
      }
    }
  }
}
audit(raw);console.log('PASS');
