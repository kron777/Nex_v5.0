#!/usr/bin/env node
/* Actual successful GETs with modeled display-operation faults, one VM per case.
 * Python services source-generated URLs through a real Flask test client.
 * Fetch availability and JSON body delivery are distinct request-owned gates.
 * No native browser, DOM parser, network transport, or 15-second wait runs.
 */
'use strict';
const assert = require('node:assert/strict');
const {AsyncLocalStorage} = require('node:async_hooks');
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
  'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824',
  'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0',
  'substrate/init_db.py': '6bd64d631f22c6a71a771a420cc9b8efdcc7ea3ff570ae1a53a85eff9196067d',
  'substrate/schema/conversations.sql': 'e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b',
  'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b',
  'errors.py': '86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf',
};
const root = path.resolve(process.argv[2]);
const caseName = process.argv[3];
let clock = Number(process.argv[4]);
const initialClock = clock;
assert(/^[a-z_]+$/.test(caseName) && Number.isSafeInteger(clock));
assert(['normal', 'throw_before_first_insertion', 'throw_after_first_insertion'].includes(caseName));
const T = initialClock - 60;
const instrumentHash = sha(fs.readFileSync(__filename));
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
const ownership = new AsyncLocalStorage();
const callbacks = new Map(), pendingFetch = new Map(), pendingBody = new Map();
const starts = [], completions = [], requests = [], releases = [], bodyReleases = [], jsonRequests = [];
const consumed = [], created = [], appended = [], lookups = [], intervals = [];
const appendAttempts = [], scrollAttempts = [], scrollEffects = [], plannedFaults = [];
const apiCalls = [], apiSettlements = [], observerChildren = [], responseStatus = new Map();
const okReads = [], statusReads = [], clockChanges = [];
const events = [], violations = [];
let context, vmContextsCreated = 0, scrollTop = 0, lastCompletionAppendCount = 0, failed = false, finished = false;
function violate(message) {
  violations.push(message);
  throw Error(message);
}
function owner() {
  const id = ownership.getStore();
  if (!callbacks.has(id) || callbacks.get(id).completed)
    violate('operation outside an active callback: ' + String(id));
  return id;
}
function state() {
  return {
    cursor: vm.runInContext('lastChatTs', context),
    virtual_clock_epoch_seconds: clock,
    api_call_count: apiCalls.length, api_settlement_count: apiSettlements.length,
    source_ok_reads: okReads.map(item => ({...item})),
    source_status_reads: statusReads.map(item => ({...item})),
    callback_start_order: [...starts], callback_completion_order: [...completions],
    active_callback_ids: starts.filter(id => !callbacks.get(id).completed),
    pending_fetch_request_ids: [...pendingFetch.keys()],
    pending_json_request_ids: [...pendingBody.keys()],
    fetch_request_ids: requests.map(r => r.request_id),
    released_response_ids: [...releases],
    released_body_request_ids: [...bodyReleases],
    json_request_ids: [...jsonRequests],
    consumed_body_request_ids: consumed.map(r => r.request_id),
    callback_count: starts.length, fetch_count: requests.length,
    json_call_count: jsonRequests.length, json_consumption_count: consumed.length,
    completed_callback_count: completions.length,
    append_count: appended.length, created_element_count: created.length,
    append_attempt_count: appendAttempts.length, scroll_attempt_count: scrollAttempts.length,
    scroll_effect_count: scrollEffects.length, planned_fault_count: plannedFaults.length,
  };
}
function snapshot() {
  return {...state(), appended_elements: appended.map(e => ({...e})),
    created_elements: created.map(e => ({...e.value})),
    document_lookups: lookups.map(e => ({...e})), scroll_top: scrollTop};
}
function record(kind, fields = {}) {
  const event = {event_seq: events.length + 1, kind, ...fields, state: state()};
  events.push(event);
  return event;
}
function boundaryItem(element) {
  return {callback_id: owner(), model_element_allocation_id: element.model_element_allocation_id,
    fixture_row_label: element.fixture_row_label,
    fixture_associated_database_id: element.fixture_associated_database_id,
    source_cursor_at_boundary: vm.runInContext('lastChatTs', context)};
}
function plannedThrow(site, element, insertionAlreadyOccurred) {
  const fields = boundaryItem(element);
  assert.equal(fields.callback_id, 1);
  assert.equal(fields.fixture_associated_database_id, 2);
  assert.equal(fields.source_cursor_at_boundary, T + 2);
  assert.equal(plannedFaults.length, 0);
  assert.equal(consumed.length, 1);
  assert.equal(jsonRequests.length, 1);
  const error = new Error('Deliberate modeled display fault: ' + site);
  const fault = {...fields, site, insertion_already_occurred: insertionAlreadyOccurred,
    modeled_exception_name: error.name, modeled_exception_message: error.message,
    scope: 'Host instrument Error thrown by a modeled element operation; no native DOM fault or catch-variable identity observation'};
  plannedFaults.push(fault);
  const event = record('planned_display_fault', {...fault});
  fault.event_seq = event.event_seq;
  fault.snapshot_at_throw = snapshot();
  throw error;
}
const log = new Proxy({}, {
  get(_target, key) {
    if (key === 'scrollHeight') return appended.length;
    if (key === 'appendChild') return element => {
      const id = owner();
      const found = created.find(entry => entry.element === element);
      if (!found || found.value.created_by_callback !== id)
        violate('append ownership mismatch');
      if (appended.some(e => e.model_element_allocation_id === found.value.model_element_allocation_id))
        violate('same modeled element appended twice');
      if (found.value.fixture_associated_database_id === null)
        violate('append before unique fixture-content association');
      const attempt = boundaryItem(found.value);
      appendAttempts.push(attempt);
      const attemptEvent = record('append_attempt', attempt);
      attempt.event_seq = attemptEvent.event_seq;
      if (caseName === 'throw_before_first_insertion' && id === 1 && !plannedFaults.length)
        plannedThrow('appendChild_before_first_insertion', found.value, false);
      appended.push({...found.value});
      record('element_appended', boundaryItem(found.value));
    };
    violate('unexpected log property read: ' + String(key));
  },
  set(_target, key, value) {
    if (key !== 'scrollTop' || !Number.isFinite(value))
      violate('unexpected log property write: ' + String(key));
    const element = appended.at(-1);
    if (!element || element.created_by_callback !== owner())
      violate('scroll setter without the current callback insertion');
    const attempt = {...boundaryItem(element), value};
    scrollAttempts.push(attempt);
    const attemptEvent = record('scroll_attempt', attempt);
    attempt.event_seq = attemptEvent.event_seq;
    if (caseName === 'throw_after_first_insertion' && owner() === 1 && !plannedFaults.length)
      plannedThrow('scrollTop_after_first_insertion', element, true);
    scrollTop = value;
    const effect = {...boundaryItem(element), value};
    scrollEffects.push(effect);
    const event = record('scroll_effect', effect);
    effect.event_seq = event.event_seq;
    return true;
  },
});
const document = new Proxy({}, {
  get(_target, key) {
    if (key === 'getElementById') return id => {
      const callback = owner();
      lookups.push({callback_id: callback, id});
      if (id !== 'chat-log') violate('unexpected element lookup: ' + id);
      return log;
    };
    if (key === 'createElement') return tag => {
      const callback = owner();
      if (tag !== 'div') violate('unexpected element tag: ' + tag);
      const value = {model_element_allocation_id: created.length + 1, created_by_callback: callback,
        tag, class_name: '', inner_html: '', fixture_row_label: null,
        fixture_associated_database_id: null};
      const element = new Proxy({}, {
        get(_object, property) {
          if (property === 'className') return value.class_name;
          if (property === 'innerHTML') return value.inner_html;
          violate('unexpected element property read: ' + String(property));
        },
        set(_object, property, text) {
          if (owner() !== callback || typeof text !== 'string')
            violate('unexpected element write ownership/type');
          if (property === 'className') value.class_name = text;
          else if (property === 'innerHTML') {
            value.inner_html = text;
            const match = /^<div class="who">nex<\/div><div class="text">(row-([123]))<\/div><div class="chat-meta">\(unprompted: \)<\/div>$/.exec(text);
            if (!match) violate('rendered text does not uniquely identify a fixture row');
            value.fixture_row_label = match[1];
            value.fixture_associated_database_id = Number(match[2]);
          }
          else violate('unexpected element property write: ' + String(property));
          return true;
        },
      });
      created.push({element, value});
      record('element_created', {callback_id: callback, model_element_allocation_id: value.model_element_allocation_id});
      return element;
    };
    violate('unexpected document property: ' + String(key));
  },
});
const fetch = (url, options = {}) => {
  const callback = owner();
  if (Object.keys(options).length || !/^\/api\/chat\/recent\?since=\d+$/.test(url))
    violate('unexpected fetch options or URL');
  if (requests.some(r => r.callback_id === callback))
    violate('more than one fetch for one callback');
  const request = {request_id: requests.length + 1, callback_id: callback, method: 'GET', url};
  requests.push(request);
  return new Promise(resolve => {
    pendingFetch.set(request.request_id, {resolve, callback_id: callback});
    const event = record('fetch_requested', request);
    emit({kind: 'get_request', case: caseName, ...request, event_seq: event.event_seq,
      snapshot: snapshot()});
  });
};
context = vm.createContext({document, fetch, Date: {now: () => clock * 1000},
  setInterval(callback, milliseconds) {
    if (intervals.length || typeof callback !== 'function' || milliseconds !== 15000)
      violate('unexpected interval registration');
    intervals.push({callback, milliseconds});
    return intervals.length;
  },
}, {codeGeneration: {strings: false, wasm: false}});
vmContextsCreated += 1;
for (const part of excerpts)
  new vm.Script(part.text, {filename: 'app.js:verbatim:' + part.start_line})
    .runInContext(context, {timeout: 1000});
assert.equal(intervals.length, 1);
assert.equal(requests.length, 0);
const initialCursor = vm.runInContext('lastChatTs', context);
const originalApiFetch = vm.runInContext('apiFetch', context);
const originalApiFetchText = originalApiFetch.toString();
assert.equal(originalApiFetchText, excerpts[0].text.trim());
// Add settlement observers but return the ORIGINAL promise. The original source
// receives the same promise/result/error; the binding is explicitly interposed.
function observedApiFetch(...args) {
  const callback = owner();
  assert.equal(args.length, 1);
  const call = {callback_id: callback, url: args[0]};
  apiCalls.push(call);
  record('api_fetch_invoked', call);
  const originalPromise = originalApiFetch.apply(this, args);
  assert(originalPromise && typeof originalPromise.then === 'function');
  const child = originalPromise.then(value => {
    assert(value && Array.isArray(value.messages));
    const settlement = {callback_id: callback, outcome: 'fulfilled',
      returned_message_ids: value.messages.map(row => row.id)};
    apiSettlements.push(settlement);
    const event = record('api_fetch_fulfilled', settlement);
    emit({kind: 'api_fetch_settled', case: caseName, ...settlement,
      event_seq: event.event_seq, snapshot: snapshot()});
  }, error => {
    violate('Unexpected original apiFetch rejection: ' + String(error));
  });
  observerChildren.push(child.catch(fatal));
  const returnedPromise = originalPromise;
  assert.strictEqual(returnedPromise, originalPromise);
  return returnedPromise;
}
context.apiFetch = observedApiFetch;
assert.strictEqual(vm.runInContext('apiFetch', context), observedApiFetch);
assert.equal(originalApiFetch.toString(), originalApiFetchText);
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
process.on('unhandledRejection', fatal);
process.on('uncaughtException', fatal);
function complete(callback) {
  // The original polling catch remains unchanged. Validate intended faults,
  // complete body consumption, operation order and all violations outside it.
  assert.deepEqual(violations, []);
  const ownRequests = requests.filter(r => r.callback_id === callback);
  const ownConsumed = consumed.filter(r => r.callback_id === callback);
  const ownJsonCalls = jsonRequests.filter(id => id === ownRequests[0]?.request_id);
  const ownSettlement = apiSettlements.filter(s => s.callback_id === callback);
  const ownApiCalls = apiCalls.filter(s => s.callback_id === callback);
  assert.equal(ownRequests.length, 1);
  assert.equal(ownApiCalls.length, 1);
  assert.equal(ownSettlement.length, 1);
  const request = ownRequests[0], status = responseStatus.get(request.request_id);
  assert.equal(status, 200);
  const ownOk = okReads.filter(item => item.request_id === request.request_id);
  const ownStatus = statusReads.filter(item => item.request_id === request.request_id);
  assert.deepEqual(ownOk, [{request_id: request.request_id, callback_id: callback, value: true}]);
  assert.equal(ownConsumed.length, 1);
  assert.equal(ownJsonCalls.length, 1);
  assert.equal(ownConsumed[0].request_id, request.request_id);
  assert.equal(ownSettlement[0].outcome, 'fulfilled');
  assert.deepEqual(ownStatus, []);
  assert(!pendingFetch.has(request.request_id) && !pendingBody.has(request.request_id));
  const ownAppends = appended.filter(e => e.created_by_callback === callback);
  const ownAttempts = appendAttempts.filter(e => e.callback_id === callback);
  const ownScrollAttempts = scrollAttempts.filter(e => e.callback_id === callback);
  const ownScrollEffects = scrollEffects.filter(e => e.callback_id === callback);
  const ownFaults = plannedFaults.filter(e => e.callback_id === callback);
  const ownCreated = created.filter(e => e.value.created_by_callback === callback);
  const expectedAttempts = callback === 2 ? [3] : caseName === 'normal' ? [2, 1] : [2];
  const expectedAppends = callback === 2 ? [3] : caseName === 'normal' ? [2, 1] : caseName === 'throw_before_first_insertion' ? [] : [2];
  const expectedScrollEffects = callback === 1 && caseName === 'throw_after_first_insertion' ? [] : expectedAppends;
  const expectedSites = callback === 2 || caseName === 'normal' ? [] :
    [caseName === 'throw_before_first_insertion' ? 'appendChild_before_first_insertion' : 'scrollTop_after_first_insertion'];
  const associated = values => values.map(e => e.fixture_associated_database_id);
  assert.deepEqual(associated(ownAttempts), expectedAttempts);
  assert.deepEqual(associated(ownAppends), expectedAppends);
  assert.deepEqual(associated(ownCreated.map(e => e.value)), expectedAttempts);
  assert.deepEqual(associated(ownScrollAttempts), expectedAppends);
  assert.deepEqual(associated(ownScrollEffects), expectedScrollEffects);
  assert.deepEqual(ownFaults.map(e => e.site), expectedSites);
  assert.equal(lookups.filter(e => e.callback_id === callback).length, expectedAttempts.length);
  assert.equal(vm.runInContext('lastChatTs', context), T + callback + 1);
  assert(ownAttempts.every(e => e.source_cursor_at_boundary === T + callback + 1));
  assert.deepEqual(ownConsumed[0].returned_message_ids, callback === 1 ? [2, 1] : [3]);
  if (ownFaults.length) {
    const fault = ownFaults[0];
    assert.equal(fault.snapshot_at_throw.cursor, T + 2);
    assert.equal(fault.snapshot_at_throw.virtual_clock_epoch_seconds, T + 75);
    assert.equal(fault.snapshot_at_throw.json_consumption_count, 1);
    assert.equal(fault.snapshot_at_throw.created_element_count, 1);
    assert.equal(fault.snapshot_at_throw.append_count, caseName === 'throw_before_first_insertion' ? 0 : 1);
    assert.equal(fault.snapshot_at_throw.scroll_effect_count, 0);
  }
  const appendDelta = appended.length - lastCompletionAppendCount;
  lastCompletionAppendCount = appended.length;
  callbacks.get(callback).completed = true;
  completions.push(callback);
  const event = record('callback_completed', {callback_id: callback, request_id: request.request_id});
  emit({kind: 'callback_done', case: caseName, callback_id: callback,
    callback_completed: true, event_seq: event.event_seq, request: {...request},
    response_status: status, api_fetch_settlement: {...ownSettlement[0]},
    own_json_call_count: ownJsonCalls.length, own_json_consumption_count: ownConsumed.length,
    consumed_response: ownConsumed.length ? {...ownConsumed[0]} : null,
    own_appended_elements: ownAppends.map(e => ({...e})),
    own_append_attempts: ownAttempts, own_scroll_attempts: ownScrollAttempts,
    own_scroll_effects: ownScrollEffects, own_planned_faults: ownFaults,
    append_delta_since_previous_completion: appendDelta,
    snapshot: snapshot(), violations: [...violations]});
}
function start(callback) {
  assert.equal(callback, starts.length + 1);
  assert(callback <= 2 && !callbacks.has(callback));
  assert.equal(starts.length, completions.length, 'This fixture schedules sequential callbacks');
  assert.equal(clock, T + 60 + callback * 15);
  callbacks.set(callback, {completed: false});
  starts.push(callback);
  const event = record('callback_started', {callback_id: callback});
  emit({kind: 'callback_started', case: caseName, callback_id: callback,
    event_seq: event.event_seq, snapshot: snapshot()});
  const promise = ownership.run(callback, () => intervals[0].callback());
  assert(promise && typeof promise.then === 'function');
  const request = requests.find(r => r.callback_id === callback);
  assert(request && pendingFetch.has(request.request_id));
  const pendingEvent = record('callback_pending', {callback_id: callback, request_id: request.request_id});
  emit({kind: 'callback_pending', case: caseName, callback_id: callback,
    request_id: request.request_id, event_seq: pendingEvent.event_seq, snapshot: snapshot()});
  Promise.resolve(promise).then(() => complete(callback)).catch(fatal);
}
rl.on('line', line => {
  if (failed) return;
  try {
    assert(!finished, 'command after finish');
    const message = JSON.parse(line);
    if (message.kind === 'start') {
      start(message.callback_id);
    } else if (message.kind === 'clock') {
      assert(Number.isSafeInteger(message.epoch_seconds) && message.epoch_seconds >= clock);
      assert.equal(starts.length, completions.length);
      assert.equal(pendingFetch.size, 0);
      assert.equal(pendingBody.size, 0);
      const prior = clock;
      clock = message.epoch_seconds;
      clockChanges.push({before: prior, after: clock});
      const event = record('virtual_clock_set', {before: prior, after: clock});
      emit({kind: 'clock_set', case: caseName, before: prior, after: clock,
        event_seq: event.event_seq, snapshot: snapshot()});
    } else if (message.kind === 'checkpoint') {
      emit({kind: 'checkpoint', case: caseName, label: message.label, snapshot: snapshot(),
        event_seq: events.length, violations: [...violations]});
    } else if (message.kind === 'release_response') {
      const wait = pendingFetch.get(message.request_id);
      assert(wait && !releases.includes(message.request_id));
      assert.equal(message.status, 200);
      responseStatus.set(message.request_id, message.status);
      assert(/^[0-9a-f]{64}$/.test(message.body_sha256));
      assert(!Object.hasOwn(message, 'body'), 'body must remain behind its separate gate');
      pendingFetch.delete(message.request_id);
      releases.push(message.request_id);
      const releaseEvent = record('response_available', {request_id: message.request_id,
        callback_id: wait.callback_id, status: message.status, body_sha256: message.body_sha256});
      emit({kind: 'response_available', case: caseName, request_id: message.request_id,
        callback_id: wait.callback_id, event_seq: releaseEvent.event_seq, snapshot: snapshot()});
      wait.resolve({
        get ok() {
          assert.equal(owner(), wait.callback_id);
          const item = {request_id: message.request_id, callback_id: wait.callback_id, value: message.status === 200};
          okReads.push(item);
          record('source_response_ok_read', item);
          return item.value;
        },
        get status() {
          assert.equal(owner(), wait.callback_id);
          const item = {request_id: message.request_id, callback_id: wait.callback_id, value: message.status};
          statusReads.push(item);
          record('source_response_status_read', item);
          return item.value;
        },
        json: () => {
        if (owner() !== wait.callback_id || jsonRequests.includes(message.request_id))
          violate('JSON invocation ownership/count mismatch');
        jsonRequests.push(message.request_id);
        return new Promise(resolve => {
          pendingBody.set(message.request_id, {resolve, callback_id: wait.callback_id,
            body_sha256: message.body_sha256});
          const event = record('json_requested', {request_id: message.request_id, callback_id: wait.callback_id});
          emit({kind: 'json_requested', case: caseName, request_id: message.request_id,
            callback_id: wait.callback_id, event_seq: event.event_seq, snapshot: snapshot()});
        }).then(delivery => {
          if (owner() !== wait.callback_id) violate('JSON consumption callback ownership mismatch');
          const payload = JSON.parse(delivery.body);
          assert(payload && Array.isArray(payload.messages));
          assert.deepEqual(Object.keys(payload), ['messages']);
          const receipt = {request_id: message.request_id, callback_id: wait.callback_id,
            body_sha256: sha(delivery.body), returned_message_ids: payload.messages.map(r => r.id)};
          assert.equal(receipt.body_sha256, message.body_sha256);
          consumed.push(receipt);
          const event = record('body_consumed', receipt);
          emit({kind: 'body_consumed', case: caseName, ...receipt,
            event_seq: event.event_seq, snapshot: snapshot()});
          return payload;
        });
      }});
    } else if (message.kind === 'release_body') {
      const wait = pendingBody.get(message.request_id);
      assert(wait && !consumed.some(r => r.request_id === message.request_id));
      assert.equal(typeof message.body, 'string');
      assert.equal(sha(message.body), message.body_sha256);
      assert.equal(message.body_sha256, wait.body_sha256);
      pendingBody.delete(message.request_id);
      bodyReleases.push(message.request_id);
      const event = record('body_released', {request_id: message.request_id,
        callback_id: wait.callback_id, body_sha256: message.body_sha256});
      emit({kind: 'body_released', case: caseName, request_id: message.request_id,
        callback_id: wait.callback_id, body_sha256: message.body_sha256,
        event_seq: event.event_seq, snapshot: snapshot()});
      wait.resolve({body: message.body});
    } else if (message.kind === 'finish') {
      assert.deepEqual(starts, [1, 2]);
      assert.deepEqual([...completions].sort(), [1, 2]);
      assert.equal(callbacks.size, 2);
      assert.equal(requests.length, 2);
      assert.equal(releases.length, 2);
      const successCount = [...responseStatus.values()].filter(status => status === 200).length;
      assert.equal(successCount, 2);
      assert.equal(bodyReleases.length, successCount);
      assert.equal(jsonRequests.length, successCount);
      assert.equal(consumed.length, successCount);
      assert.equal(apiCalls.length, 2);
      assert.equal(apiSettlements.length, 2);
      assert.equal(apiSettlements.filter(s => s.outcome === 'rejected').length, 0);
      assert.equal(plannedFaults.length, caseName === 'normal' ? 0 : 1);
      assert.equal(originalApiFetch.toString(), originalApiFetchText);
      assert.equal(pendingFetch.size, 0);
      assert.equal(pendingBody.size, 0);
      assert.deepEqual(violations, []);
      checkPins();
      assert.equal(sha(fs.readFileSync(__filename)), instrumentHash);
      finished = true;
      emit({kind: 'finished', case: caseName, node_version: process.version,
        vm_contexts_created: vmContextsCreated, initial_cursor: initialCursor, interval_ms: intervals[0].milliseconds,
        node_instrument_sha256: instrumentHash, final_snapshot: snapshot(),
        requests, consumed_responses: consumed, api_fetch_calls: apiCalls, api_fetch_settlements: apiSettlements, events,
        append_attempts: appendAttempts, scroll_attempts: scrollAttempts, scroll_effects: scrollEffects,
        planned_faults: plannedFaults,
        element_association_scope: 'model_element_allocation_id is an instrument allocation label; fixture_associated_database_id is recovered from unique row-N rendered content, not a production trace ID passed to appendChat',
        initial_clock: initialClock, clock_changes: clockChanges,
        api_fetch_observer: {binding_rebound: true, original_body_unchanged: true,
          implementation: 'Settlement reactions attached to original promise; original promise returned to original polling source',
          extra_await_in_caller_path: false, original_catch_variable_directly_observed: false},
        source_sha256: PINS, executed_excerpts: excerpts.map(({text, ...receipt}) => receipt),
        callback_attribution: 'Instrument AsyncLocalStorage labels, not production trace or network IDs',
        browser_verified: false, full_app_executed: false, native_DOM_or_HTML_parser_executed: false,
        native_timer_waited: false, production_functions_reimplemented: false,
        network_monitoring: false, violations});
      rl.close();
      process.stdin.pause();
    } else {
      throw Error('Unexpected protocol command: ' + message.kind);
    }
  } catch (error) { fatal(error); }
});
rl.on('close', () => {
  if (!finished && !failed) fatal(Error('Input ended before a verified finish'));
});
emit({kind: 'ready', case: caseName, initial_cursor: initialCursor,
  interval_ms: intervals[0].milliseconds, vm_contexts_created: vmContextsCreated,
  api_fetch_observer_binding_rebound: true, initial_clock: initialClock,
  node_instrument_sha256: instrumentHash, source_sha256: PINS, initial_snapshot: snapshot()});
