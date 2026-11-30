// Phase 0 offline replay only. Reads two pinned files; outputs JSON to stdout.
'use strict';
function same(a,b,label){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+": "+JSON.stringify(a)+" != "+JSON.stringify(b))}
async function run(mode,polls,T){
  let clock=T+60,callback,interval,poll=0,attempt=0,fired=false;
  const events=[],elements=[],violations=[],snapshots=[];
  function bad(m){violations.push(m);throw Error(m)}
  function event(kind,fields={}){events.push({poll,kind,cursor:lastChatTs,...fields})}
  const Date={now:()=>clock*1000};
  function setInterval(fn,ms){if(callback)bad("duplicate interval");callback=fn;interval=ms;return 1}
  async function fetch(url,options){
    const p=polls[poll-1];
    if(!p||url!==p.url||Object.keys(options).length)bad("unexpected request URL/options");
    event("response_available",{url,status:p.status,recorded_body_sha256:p.sha});
    return {ok:p.status===200,status:p.status,json:async()=>{
      event("json_requested");
      const body=JSON.parse(p.body);
      event("body_consumed",{ids:body.messages.map(m=>m.id)});
      return body;
    }};
  }
  const log={
    appendChild(div){
      const p=polls[poll-1], matches=JSON.parse(p.body).messages.filter(m=>div.innerHTML.includes(`<div class="text">${m.content}</div>`));
      if(matches.length!==1)bad("element identity");
      const id=matches[0].id;
      attempt++;event("append_attempt",{id,attempt});
      if(poll===1&&attempt===2&&mode==="before_second"&&!fired){fired=true;event("injected_throw",{site:"appendChild",id});throw Error("declared second insertion fault")}
      elements.push({id,className:div.className,innerHTML:div.innerHTML});
      event("inserted",{id});
    },
    get scrollHeight(){return elements.length},
    set scrollTop(v){
      const id=elements.at(-1)?.id;
      event("scroll_attempt",{id,value:v});
      if(poll===1&&attempt===2&&mode==="after_second"&&!fired){fired=true;event("injected_throw",{site:"scrollTop",id});throw Error("declared second scroll fault")}
      event("scroll_completed",{id,value:v});
    }
  };
  const document={getElementById(id){if(id!=="chat-log")bad("lookup");return log},createElement(tag){if(tag!=="div")bad("tag");return {}}};
async function apiFetch(url, options = {}) {
  const r = await fetch(url, options);
  if (!r.ok) throw new Error(`${url} → ${r.status}`);
  return r.json();
}
function esc(s) {
  // Escapes for BOTH HTML body and quoted-attribute contexts. Many sinks
  // interpolate esc(...) inside title="..."/data-*="..." attributes, where an
  // unescaped " would break out and inject an event handler; escaping quotes
  // too closes that with no visible change in body text (C4 hardening).
  return String(s ?? "")
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}
let lastChatTs = Math.floor(Date.now() / 1000) - 60;  // start 1 min ago
async function refreshChatRecent() {
  try {
    const data = await apiFetch(`/api/chat/recent?since=${lastChatTs}`);
    if (!data || !data.messages) return;
    for (const m of data.messages) {
      if (m.timestamp > lastChatTs) lastChatTs = m.timestamp;
      // Skip messages from session_id we already rendered via sendChat
      // (those came from a direct user prompt; auto-pulled ones come from
      // session_id 'internal_focus_loop' or similar daemon-written rows)
      if (m.session_id && m.session_id.startsWith("internal_")) {
        appendChat(m.role, m.content, "(unprompted: " + (m.register || "") + ")");
      }
    }
  } catch (e) { /* silent */ }
}
setInterval(refreshChatRecent, 15000);  // every 15s
function appendChat(role, text, meta) {
  const log = document.getElementById("chat-log");
  const div = document.createElement("div");
  div.className = "chat-msg " + (role === "user" ? "user-msg" : "nex-msg");
  div.innerHTML = `<div class="who">${role === "user" ? "you" : "nex"}</div>`
    + `<div class="text">${esc(text)}</div>`
    + (meta ? `<div class="chat-meta">${esc(meta)}</div>` : "");
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
}
  same([lastChatTs,interval,events.length],[T,15000,0],"initialization");
  for(poll=1;poll<=2;poll++){
    clock=polls[poll-1].clock;
    const before=elements.length,start=events.length;
    await callback();
    event("callback_completed",{clock});
    const ev=events.slice(start);
    const select=k=>ev.filter(e=>e.kind===k);
    same(violations,[],"unexpected adapter failures");
    same([select("response_available").length,select("json_requested").length,select("body_consumed").length,select("callback_completed").length],[1,1,1,1],"owned callback evidence");
    same(select("body_consumed")[0].ids,poll===1?[5,4,3]:[],"body IDs");
    const ids=poll===2?[]:mode==="normal"?[5,4,3]:mode==="before_second"?[5]:[5,4];
    same(select("inserted").map(e=>e.id),ids,"insertions");
    same(select("append_attempt").map(e=>e.id),poll===2?[]:mode==="normal"?[5,4,3]:[5,4],"attempts");
    same(select("scroll_completed").map(e=>e.id),poll===2?[]:mode==="normal"?[5,4,3]:[5],"scroll completions");
    same(select("injected_throw").map(e=>[e.site,e.id]),poll===1&&mode!=="normal"?[[mode==="before_second"?"appendChild":"scrollTop",4]]:[],"fault boundary");
    same(select("append_attempt").map(e=>e.cursor),select("append_attempt").map(()=>T+74),"cursor at every attempt");
    same(lastChatTs,T+74,"cursor");
    same(elements.length-before,ids.length,"append delta");
    snapshots.push({poll,clock,cursor:lastChatTs,new_ids:ids,cumulative_ids:elements.map(e=>e.id)});
  }
  same(fired,mode!=="normal","one-time fault");
  return {mode,events,snapshots,elements,violations};
}
async function replay(source,receipt){
  const ranges=[[38,42],[44,52],[531,547],[650,659]];
  for(const [a,b] of ranges)if(!run.toString().includes(source.split("\n").slice(a-1,b).join("\n")))throw Error("source mismatch "+a);
  const baseline=receipt.cases.find(c=>c.case==="successful_baseline");
  const T=receipt.T;
  const polls=baseline.polls.map(p=>({url:p.source_request.url,status:p.status,body:p.actual_response_body,sha:p.actual_response_body_sha256,clock:p.virtual_clock_epoch_seconds}));
  same(polls.map(p=>p.status),[200,200],"recorded statuses");
  same(polls.map(p=>p.url),[`/api/chat/recent?since=${T}`,`/api/chat/recent?since=${T+74}`],"recorded URLs");
  same(baseline.database_rows_final.map(r=>r.id),[1,2,3,4,5],"historical DB rows");
  const cases=[];
  for(const mode of ["normal","before_second","after_second"])cases.push(await run(mode,polls,T));
  return {runtime_source_commit:"997d8dac1a2272ba2a8219f2a966a1bda84abba8",source_blob:"d31f136b582b4166c77a66456aedf9b132f7096f",historical_receipt_blob:"9f41483884a68bc723ce49dc5baced68237bf580",historical_receipt_commit:"586abfa7c78e91c6f071cbef327e16825c893785",exact_source_ranges:ranges,execution_boundary:"offline replay of historical Flask bodies, unchanged source excerpts with lexical per-case state; modeled fetch and elements, no new DB/HTTP, native browser or runtime checkout",actual_new_GETs:0,actual_new_database_writes:0,native_browser:false,historical_database_rows:baseline.database_rows_final,recorded_polls:polls,cases};
}
(async()=>{const fs=require('node:fs'),crypto=require('node:crypto');const sha=b=>crypto.createHash('sha256').update(b).digest('hex');const blob=b=>crypto.createHash('sha1').update('blob '+b.length).update(Buffer.from([0])).update(b).digest('hex');const [src,raw]=process.argv.slice(2).map(p=>fs.readFileSync(p));same(blob(src),'d31f136b582b4166c77a66456aedf9b132f7096f','source blob');same(blob(raw),'9f41483884a68bc723ce49dc5baced68237bf580','receipt blob');const j=JSON.parse(raw);for(const p of j.cases.find(c=>c.case==='successful_baseline').polls)same(sha(p.actual_response_body),p.actual_response_body_sha256,'recorded body sha');const a=await replay(src.toString('utf8'),j),b=await replay(src.toString('utf8'),j);same(a,b,'repeat');console.log(JSON.stringify(a,null,2));})().catch(e=>{console.error(e);process.exitCode=1});
