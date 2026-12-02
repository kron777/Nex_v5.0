#!/usr/bin/env node
/* One persistent VM and lexical cursor per process/case; two source callbacks.
 * JSONL stdin commands: poll, get_response, finish. JSONL stdout receipts:
 * ready, get_request, poll_done, finished. Python performs every get_request
 * against the real Flask test client and returns the exact response body.
 * This is a minimal element-property model, not a browser or native DOM.
 */
'use strict';
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const vm = require('node:vm');
const sha = raw => crypto.createHash('sha256').update(raw).digest('hex');
const PINS = {
  'gui/server.py': '9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735',
  'gui/static/app.js': '8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768',
  'gui/templates/index.html': 'd5860e0fc9f6d05ef8244f34de37bb1468e210acec8fac7436c525f3bd9bf8d3',
};
const root = path.resolve(process.argv[2]);
const caseName = process.argv[3];
const clock = Number(process.argv[4]);
assert(/^[a-z_]+$/.test(caseName) && Number.isSafeInteger(clock));
function checkPins() {
  for (const [name, expected] of Object.entries(PINS))
    assert.equal(sha(fs.readFileSync(path.join(root, name))), expected, name);
}
checkPins();
const source = fs.readFileSync(path.join(root, 'gui/static/app.js'), 'utf8');
function excerpt(start, end) {
  const a = source.indexOf(start), b = source.indexOf(end, a + start.length);
  assert(a >= 0 && b > a && source.indexOf(start, a + start.length) === -1);
  const text = source.slice(a, b);
  return {text, sha256: sha(text), start_line: source.slice(0, a).split('\n').length,
    end_line: source.slice(0, b).split('\n').length - 1};
}
const excerpts = [
  excerpt('async function apiFetch(url, options = {}) {', 'function esc(s) {'),
  excerpt('function esc(s) {', 'function fmtTs(sec) {'),
  excerpt('function appendChat(role, text, meta) {', 'function streamIntoDiv('),
  excerpt('let lastChatTs = ', '// ── Read aloud'),
];
const emit = value => process.stdout.write(JSON.stringify(value) + '\n');
const log = {childNodes: [], scrollTop: 0,
  appendChild(element) { this.childNodes.push(element); },
  get scrollHeight() { return this.childNodes.length; }};
const created = [], lookups = [], intervals = [], requests = [], consumed = [], violations = [], polls = [];
const pending = new Map();
let activePoll = 0, callbackCount = 0, lastCompletedPoll = 0, failed = false;
const document = {
  getElementById(id) {
    lookups.push(id);
    if (id !== 'chat-log') { violations.push('unexpected element lookup: ' + id); throw Error(id); }
    return log;
  },
  createElement(tag) {
    const element = {model_element_id: created.length + 1, tag, className: '', innerHTML: ''};
    created.push(element);
    return element;
  },
};
const fetch = (url, options = {}) => {
  const method = options.method || 'GET';
  if (!activePoll || method !== 'GET' || !/^\/api\/chat\/recent\?since=\d+$/.test(url)) {
    violations.push('unexpected fetch: ' + method + ' ' + url);
    throw Error('Unexpected source-generated fetch');
  }
  const request = {kind: 'get_request', request_id: requests.length + 1,
    case: caseName, poll: activePoll, method, url};
  requests.push(request);
  return new Promise(resolve => {
    pending.set(request.request_id, {resolve, poll: activePoll});
    emit(request);
  });
};
let vmContextsCreated = 0;
const context = vm.createContext({document, fetch,
  Date: {now: () => clock * 1000},
  setInterval(callback, milliseconds) {
    intervals.push({callback, milliseconds});
    return intervals.length;
  },
}, {codeGeneration: {strings: false, wasm: false}});
vmContextsCreated += 1;
for (const part of excerpts)
  new vm.Script(part.text, {filename: `app.js:verbatim:${part.start_line}`}).runInContext(context);
assert.equal(intervals.length, 1);
assert.equal(intervals[0].milliseconds, 15000);
assert.equal(requests.length, 0);
const initialCursor = vm.runInContext('lastChatTs', context);
const snapshot = () => ({
  cursor: vm.runInContext('lastChatTs', context),
  appended_elements: log.childNodes.map(element => ({model_element_id: element.model_element_id,
    tag: element.tag, class_name: element.className, inner_html: element.innerHTML})),
  created_element_count: created.length, document_lookups: [...lookups],
});
const rl = readline.createInterface({input: process.stdin, crlfDelay: Infinity});
function fatal(error) {
  if (failed) return;
  failed = true;
  emit({kind: 'fatal', case: caseName, message: String(error), violations});
  process.stderr.write((error.stack || String(error)) + '\n');
  process.exitCode = 1;
  rl.close();
  process.stdin.pause();
}
async function poll(index) {
  assert.equal(activePoll, 0);
  assert.equal(index, lastCompletedPoll + 1);
  assert(index <= 2);
  activePoll = index;
  const requestBefore = requests.length, jsonBefore = consumed.length;
  callbackCount += 1;
  await intervals[0].callback();
  // These assertions are outside refreshChatRecent's silent catch.
  assert.deepEqual(violations, []);
  assert.equal(requests.length, requestBefore + 1);
  assert.equal(consumed.length, jsonBefore + 1);
  assert.equal(pending.size, 0);
  assert.equal(created.length, log.childNodes.length);
  const receipt = {kind: 'poll_done', case: caseName, poll: index,
    callback_completed: true, vm_contexts_created: vmContextsCreated,
    callback_count: callbackCount, fetch_count: requests.length, json_count: consumed.length,
    request: requests[requests.length - 1], consumed_response: consumed[consumed.length - 1],
    snapshot: snapshot(), violations: [...violations]};
  lastCompletedPoll = index;
  activePoll = 0;
  polls.push(receipt);
  // Python may insert the late row only after this completed-callback checkpoint.
  emit(receipt);
}
rl.on('line', line => {
  if (failed) return;
  try {
    const message = JSON.parse(line);
    if (message.kind === 'poll') {
      poll(message.poll).catch(fatal);
    } else if (message.kind === 'get_response') {
      const wait = pending.get(message.request_id);
      assert(wait && wait.poll === activePoll);
      assert.equal(sha(message.body), message.body_sha256);
      pending.delete(message.request_id);
      wait.resolve({ok: message.status >= 200 && message.status < 300, status: message.status,
        json: async () => {
          let payload;
          try { payload = JSON.parse(message.body); }
          catch (error) { violations.push('response JSON parse failed'); throw error; }
          consumed.push({request_id: message.request_id, poll: wait.poll,
            body_sha256: sha(message.body), returned_message_ids: payload.messages.map(row => row.id)});
          return payload;
        }});
    } else if (message.kind === 'finish') {
      assert.equal(activePoll, 0);
      assert.equal(lastCompletedPoll, 2);
      assert.equal(vmContextsCreated, 1);
      assert.equal(callbackCount, 2);
      assert.equal(requests.length, 2);
      assert.equal(consumed.length, 2);
      assert.equal(pending.size, 0);
      assert.deepEqual(violations, []);
      checkPins();
      emit({kind: 'finished', case: caseName, node_version: process.version,
        vm_contexts_created: vmContextsCreated, initial_cursor: initialCursor,
        callback_count: callbackCount, fetch_count: requests.length, json_count: consumed.length,
        final_snapshot: snapshot(), polls, source_sha256: PINS,
        executed_excerpts: excerpts.map(({text, ...receipt}) => receipt),
        browser_verified: false, full_app_executed: false, native_DOM_or_HTML_parser_executed: false,
        transport: 'JSONL pipes to actual in-process Flask test-client GET', network_monitoring: false,
        production_functions_reimplemented: false, violations});
      rl.close();
      process.stdin.pause();
    } else {
      throw Error('Unexpected protocol command: ' + message.kind);
    }
  } catch (error) { fatal(error); }
});
emit({kind: 'ready', case: caseName, initial_cursor: initialCursor,
  interval_ms: intervals[0].milliseconds, vm_contexts_created: vmContextsCreated,
  source_sha256: PINS, initial_snapshot: snapshot()});
