#!/usr/bin/env node
/* Research-only execution of pinned, unchanged source excerpts.
 * No browser, native DOM, HTML parser, full app, or real fetch transport runs.
 * The element model records createElement/className/innerHTML/appendChild only.
 * Inputs are actual Flask-test-client GET response bodies produced by the
 * adjacent Python fixture. One registered polling callback executes per case.
 * Usage: node this-file.cjs /path/to/exact505 /path/to/node-input.json
 */
'use strict';
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(process.argv[2]);
const input = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const sha = data => crypto.createHash('sha256').update(data).digest('hex');
const PINS = {
  'gui/server.py': '9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735',
  'gui/static/app.js': '8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768',
  'gui/templates/index.html': 'd5860e0fc9f6d05ef8244f34de37bb1468e210acec8fac7436c525f3bd9bf8d3',
};
for (const [file, expected] of Object.entries(PINS))
  assert.equal(sha(fs.readFileSync(path.join(root, file))), expected, file);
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

async function observe(fixture) {
  assert.deepEqual(fixture.initial_chat_log, {matching_elements: 1, child_elements: 0, text: ''});
  const log = {childNodes: [], scrollTop: 0,
    appendChild(element) { this.childNodes.push(element); },
    get scrollHeight() { return this.childNodes.length; }};
  const documentAccesses = [], created = [], intervals = [], requests = [], violations = [];
  const consumed = [];
  const document = {
    getElementById(id) {
      documentAccesses.push(id);
      if (id !== 'chat-log') { violations.push('unexpected document lookup: ' + id); throw Error(id); }
      return log;
    },
    createElement(tag) {
      const element = {tag, className: '', innerHTML: ''};
      created.push(element);
      return element;
    },
  };
  const fetch = async (url, options = {}) => {
    requests.push({url, method: options.method || 'GET'});
    if (url !== fixture.get_path || (options.method && options.method !== 'GET')) {
      violations.push('unexpected fetch: ' + url);
      throw Error('Unexpected mocked fetch');
    }
    return {ok: fixture.get_status === 200, status: fixture.get_status, json: async () => {
      consumed.push(sha(fixture.get_response_body));
      return JSON.parse(fixture.get_response_body);
    }};
  };
  const context = vm.createContext({document, fetch,
    Date: {now: () => fixture.clock_epoch_seconds * 1000},
    setInterval(callback, milliseconds) {
      intervals.push({callback, milliseconds});
      return intervals.length;
    },
  }, {codeGeneration: {strings: false, wasm: false}});
  for (const part of excerpts)
    new vm.Script(part.text, {filename: `app.js:verbatim:${part.start_line}`}).runInContext(context);
  const initialCursor = vm.runInContext('lastChatTs', context);
  assert.equal(initialCursor, fixture.expected_initial_cursor);
  assert.equal(intervals.length, 1);
  assert.equal(intervals[0].milliseconds, 15000);
  assert.equal(requests.length, 0, 'no initial immediate poll in this source excerpt');
  await intervals[0].callback();
  const cursor = vm.runInContext('lastChatTs', context);
  const appended = log.childNodes.map(element => ({tag: element.tag,
    class_name: element.className, inner_html: element.innerHTML}));
  assert.deepEqual(violations, [], 'silent catch must not hide harness violations');
  assert.deepEqual(requests, [{url: fixture.get_path, method: 'GET'}]);
  assert.deepEqual(consumed, [fixture.get_response_body_sha256]);
  assert.deepEqual(appended, fixture.expected_appended_elements);
  assert.equal(created.length, appended.length);
  assert.equal(cursor, fixture.expected_final_cursor);
  assert.equal(documentAccesses.length, appended.length);
  return {case: fixture.case, actual_fetches: requests,
    response_body_sha256_consumed: consumed[0], interval_ms: intervals[0].milliseconds,
    poll_callbacks_executed: 1, initial_cursor: initialCursor, final_cursor: cursor,
    appended_elements: appended, created_element_count: created.length,
    document_lookups: documentAccesses, harness_violations: violations,
    transport: 'mocked_fetch_using_actual_flask_GET_body', network_monitoring: false};
}

(async () => {
  assert.equal(input.cases.length, 3);
  const cases = [];
  for (const fixture of input.cases) cases.push(await observe(fixture));
  assert.equal(cases[2].appended_elements.length, 1, 'internal positive control must exercise appendChat');
  process.stdout.write(JSON.stringify({
    artifact: 'Pinned recent-chat JavaScript source consumer', node_version: process.version,
    browser_verified: false, full_app_executed: false, native_DOM_or_HTML_parser_executed: false,
    production_functions_reimplemented: false, source_sha256: PINS,
    executed_excerpts: excerpts.map(({text, ...receipt}) => receipt), cases,
    claim_boundary: 'Only source control flow and element-property assignments in an explicit minimal model are observed; no native reload, browser state restoration, layout, or audio is measured.',
  }, null, 2) + '\n');
})().catch(error => { process.stderr.write(error.stack + '\n'); process.exitCode = 1; });
