// Phase 0 research only. Reads pinned app.js; writes no files (stdout receipt).
const fs = require("node:fs");
const crypto = require("node:crypto");
function check(b,m){if(!b)throw Error(m)}
function equal(a,b,m){check(JSON.stringify(a)===JSON.stringify(b),m+": "+JSON.stringify(a))}
async function run(mode){
  const T=1700000000;
  const rows=[1,2].map(id=>({id,session_id:"internal_focus_loop",role:"assistant",content:"row-"+id,register:"",timestamp:T+id}));
  const Date={now:()=> (T+60)*1000};
  const events=[], elements=[], polls=[];
  let callback, delay, poll=0, fired=false, registered=0;
  function setInterval(fn,ms){registered++;callback=fn;delay=ms;return 1;}
  async function fetch(url,options){
    check(/^\/api\/chat\/recent\?since=\d+$/.test(url),"unexpected request");
    const since=Number(url.split("=")[1]);
    const messages=rows.filter(r=>r.timestamp>since).sort((a,b)=>b.timestamp-a.timestamp).slice(0,50);
    const raw=JSON.stringify({messages});
    events.push({poll,event:"fetch",url,returned:messages.map(r=>r.id),status:200,raw});
    return {ok:true,status:200,json:async()=>{events.push({poll,event:"json",ids:messages.map(r=>r.id)});return JSON.parse(raw)}};
  }
  const log={
    appendChild(div){
      const ids=rows.filter(r=>div.innerHTML.includes(`<div class="text">${r.content}</div>`)).map(r=>r.id);
      check(ids.length===1,"element identity");
      events.push({poll,event:"append_attempt",id:ids[0],cursor:lastChatTs});
      if(mode==="before_append"&&!fired){fired=true;events.push({poll,event:"injected_throw",site:"appendChild",cursor:lastChatTs});throw Error("injected before append")}
      elements.push({id:ids[0],className:div.className,innerHTML:div.innerHTML});
      events.push({poll,event:"append_complete",id:ids[0],cursor:lastChatTs});
    },
    get scrollHeight(){return elements.length},
    set scrollTop(v){
      events.push({poll,event:"scroll_attempt",value:v,cursor:lastChatTs});
      if(mode==="after_append"&&!fired){fired=true;events.push({poll,event:"injected_throw",site:"scrollTop",cursor:lastChatTs});throw Error("injected after append")}
      events.push({poll,event:"scroll_complete",value:v});
    }
  };
  const document={
    getElementById(id){check(id==="chat-log","unexpected element");events.push({poll,event:"get_log"});return log},
    createElement(tag){check(tag==="div","unexpected tag");events.push({poll,event:"create_div"});return {}}
  };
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
  equal([registered,delay,lastChatTs,events.length],[1,15000,T,0],"initialization");
  for(poll=1;poll<=2;poll++){
    if(poll===2)rows.push({id:3,session_id:"internal_focus_loop",role:"assistant",content:"row-3",register:"",timestamp:T+3});
    const before=elements.length, start=events.length;
    await callback();
    events.push({poll,event:"callback_complete",cursor:lastChatTs});
    const ev=events.slice(start);
    const requests=ev.filter(e=>e.event==="fetch"),consumes=ev.filter(e=>e.event==="json");
    equal(requests.length,1,"request count");equal(consumes.length,1,"json count");
    equal(requests[0].returned,consumes[0].ids,"body consumption");
    const attempts=ev.filter(e=>e.event==="append_attempt").map(e=>e.id);
    const appends=ev.filter(e=>e.event==="append_complete").map(e=>e.id);
    const throws=ev.filter(e=>e.event==="injected_throw").map(e=>e.site);
    const expectedAttempts=poll===2?[3]:mode==="normal"?[2,1]:[2];
    const expectedAppends=poll===2?[3]:mode==="normal"?[2,1]:mode==="before_append"?[]:[2];
    equal(attempts,expectedAttempts,"attempts");equal(appends,expectedAppends,"appends");
    equal(throws,poll===1&&mode!=="normal"?[mode==="before_append"?"appendChild":"scrollTop"]:[],"injected fault");
    equal(ev.filter(e=>e.event==="create_div").length,expectedAttempts.length,"creation count");
    equal(ev.filter(e=>e.event==="get_log").length,expectedAttempts.length,"log count");
    equal(ev.filter(e=>e.event==="scroll_attempt").length,expectedAppends.length,"scroll count");
    equal(ev.filter(e=>e.event==="scroll_complete").length,expectedAppends.length-(poll===1&&mode==="after_append"?1:0),"scroll completion");
    equal(lastChatTs,T+poll+1,"cursor");
    equal(requests[0].url,`/api/chat/recent?since=${poll===1?T:T+2}`,"source URL");
    equal(requests[0].returned,poll===1?[2,1]:[3],"selected IDs");
    equal(elements.length-before,expectedAppends.length,"new elements");
    polls.push({poll,url:requests[0].url,returned:requests[0].returned,attempts,appends,throws,cursor:lastChatTs,cumulative:elements.map(e=>e.id),new_appends:elements.length-before});
  }
  equal(rows.map(r=>r.id),[1,2,3],"row retention");
  equal(elements.map(e=>e.id),mode==="normal"?[2,1,3]:mode==="before_append"?[3]:[2,3],"final elements");
  return {mode,T,interval_registered_ms:delay,polls,rows,elements,events};
}
async function makeReceipt(){
  const cases=[];
  for(const mode of ["normal","before_append","after_append"])cases.push(await run(mode));
  return {source_commit:"0bed696e9d35ac165f1829f650eef9d1a8a5fe91",app_js_git_blob:"d31f136b582b4166c77a66456aedf9b132f7096f",server_py_git_blob:"ecaa6982544e883a50dbf85c5de1e10f74180c67",exact_frontend_line_ranges:[[38,42],[44,52],[531,547],[650,659]],execution_boundary:"unchanged source functions in JavaScript lexical fixture; in-memory row array and fetch/element adapters, not SQLite/Flask/native browser",actual_http_requests:0,actual_db_writes:0,native_browser:false,cases};
}
(async()=>{
  const raw=fs.readFileSync(process.argv[2]);
  const blob=crypto.createHash("sha1").update("blob "+raw.length+"\0").update(raw).digest("hex");
  check(blob==="d31f136b582b4166c77a66456aedf9b132f7096f","frontend Git blob");
  const lines=raw.toString("utf8").split("\n");
  for(const [a,b] of [[38,42],[44,52],[531,547],[650,659]])check(run.toString().includes(lines.slice(a-1,b).join("\n")),"source mismatch "+a);
  const first=await makeReceipt(), second=await makeReceipt();equal(first,second,"repeated receipt");
  console.log(JSON.stringify(first,null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
