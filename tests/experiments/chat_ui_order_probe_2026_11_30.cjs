#!/usr/bin/env node
/*
 * Phase 0 offline observer of NEX's verbatim chat/read-aloud JavaScript.
 *
 * This is NOT a browser or a full-app integration test. Node's VM executes the
 * original source excerpts against the small DOM/timer model below. The model
 * has no networking, layout, native input dispatch, accessibility tree or audio.
 * It characterizes source control flow under explicit DOM assumptions only.
 *
 * Usage: node chat_ui_order_probe_2026_11_30.cjs /path/to/Nex_v5.0
 * The inspected app.js and template bytes are pinned; changed sources fail.
 */
'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const PIN = {
  source_commit: 'b0b1171dce7757daa20ce1f417de2530b789b6cc',
  app_sha256: '8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768',
  template_sha256: 'd5860e0fc9f6d05ef8244f34de37bb1468e210acec8fac7436c525f3bd9bf8d3',
};
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const root = path.resolve(process.argv[2] || '.');
const appBytes = fs.readFileSync(path.join(root, 'gui/static/app.js'));
const templateBytes = fs.readFileSync(path.join(root, 'gui/templates/index.html'));
assert.equal(sha(appBytes), PIN.app_sha256, 'app.js differs from inspected source');
assert.equal(sha(templateBytes), PIN.template_sha256, 'template differs from inspected source');
const source = appBytes.toString('utf8');
const template = templateBytes.toString('utf8');

function excerpt(start, end) {
  const a = source.indexOf(start), b = source.indexOf(end, a + start.length);
  assert(a >= 0 && b > a, `missing source boundary ${start}`);
  assert.equal(source.indexOf(start, a + start.length), -1, `ambiguous boundary ${start}`);
  const text = source.slice(a, b);
  return {
    text, sha256: sha(text),
    start_line: source.slice(0, a).split('\n').length,
    end_line: source.slice(0, b).split('\n').length - 1,
  };
}
const escapeSource = excerpt('function esc(s) {', 'function fmtTs(sec) {');
const chatSource = excerpt('let ttsBtn = null;', '// ── Strike modal');
const chatStart = template.indexOf('    <div id="chat-pane"');
const chatEnd = template.indexOf('    </div>', template.indexOf('<button id="chat-send"', chatStart));
assert(chatStart >= 0 && chatEnd > chatStart, 'chat template boundaries missing');
const chatMarkup = template.slice(chatStart, chatEnd + '    </div>'.length) + '</div>';
const membraneMarkup = template.match(/<span class="sb-seg" id="sb-membrane">.*?<\/span><\/span>/)?.[0];
assert(membraneMarkup, 'membrane fixture markup missing');

// Deliberately small DOM model. Only the operations needed by the unchanged
// chat excerpt are provided. Unsupported selectors fail rather than guessing.
function decode(text) {
  return text.replace(/&quot;/g, '"').replace(/&#39;/g, "'")
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
}
class TextNode {
  constructor(text) { this.nodeType = 3; this.textContent = text; this.parentNode = null; }
}
class Element {
  constructor(tag) {
    this.nodeType = 1; this.tagName = tag.toLowerCase(); this.attributes = {};
    this.childNodes = []; this.parentNode = null; this.style = {color: ''};
    this.listeners = new Map(); this.value = ''; this.scrollTop = 0;
  }
  get id() { return this.attributes.id || ''; }
  set id(v) { this.attributes.id = v; }
  get className() { return this.attributes.class || ''; }
  set className(v) { this.attributes.class = v; }
  get classList() {
    const el = this;
    return {
      contains(token) { return el.className.split(/\s+/).includes(token); },
      toggle(token, force) {
        const words = new Set(el.className.split(/\s+/).filter(Boolean));
        const on = force === undefined ? !words.has(token) : !!force;
        if (on) words.add(token); else words.delete(token);
        el.className = [...words].join(' '); return on;
      },
    };
  }
  get children() { return this.childNodes.filter(n => n.nodeType === 1); }
  get nextSibling() {
    const nodes = this.parentNode?.childNodes || [];
    return nodes[nodes.indexOf(this) + 1] || null;
  }
  get scrollHeight() { return this.childNodes.length; }
  get textContent() { return this.childNodes.map(n => n.textContent).join(''); }
  set textContent(v) {
    for (const node of this.childNodes) node.parentNode = null;
    this.childNodes = [];
    if (String(v)) this.appendChild(new TextNode(String(v)));
  }
  set innerHTML(html) {
    this.textContent = '';
    parseFragment(html, this);
  }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return this.attributes[name] ?? null; }
  appendChild(node) {
    assert.equal(node.parentNode, null, 'fixture does not model moving attached nodes');
    node.parentNode = this; this.childNodes.push(node); return node;
  }
  insertBefore(node, next) {
    if (!next) return this.appendChild(node);
    const i = this.childNodes.indexOf(next); assert(i >= 0);
    assert.equal(node.parentNode, null);
    node.parentNode = this; this.childNodes.splice(i, 0, node); return node;
  }
  addEventListener(type, callback) {
    const callbacks = this.listeners.get(type) || [];
    callbacks.push(callback); this.listeners.set(type, callbacks);
  }
  dispatch(type, fields, tasks) {
    const event = {type, target: this, defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; }, ...fields};
    for (const callback of this.listeners.get(type) || []) {
      const result = callback(event);
      if (result?.then) tasks.push(result);
    }
    return event;
  }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  querySelectorAll(selector) {
    assert(/^[A-Za-z0-9_#.\s-]+$/.test(selector), `unsupported selector ${selector}`);
    const parts = selector.trim().split(/\s+/);
    const matches = (node, token) => {
      if (node.nodeType !== 1) return false;
      const tag = token.match(/^[A-Za-z][\w-]*/)?.[0];
      const id = token.match(/#([\w-]+)/)?.[1];
      const classes = [...token.matchAll(/\.([\w-]+)/g)].map(x => x[1]);
      return (!tag || node.tagName === tag.toLowerCase()) && (!id || node.id === id)
        && classes.every(c => node.classList.contains(c));
    };
    const matchChain = node => {
      let i = parts.length - 1;
      if (!matches(node, parts[i--])) return false;
      for (let p = node.parentNode; p && i >= 0; p = p.parentNode)
        if (matches(p, parts[i])) i--;
      return i < 0;
    };
    const out = [];
    const visit = node => {
      for (const child of node.childNodes || []) {
        if (matchChain(child)) out.push(child);
        visit(child);
      }
    };
    visit(this); return out;
  }
}
function parseFragment(html, rootNode) {
  const stack = [rootNode];
  const voids = new Set(['input', 'br', 'hr', 'img', 'meta', 'link']);
  for (const token of html.match(/<!--[\s\S]*?-->|<[^>]+>|[^<]+/g) || []) {
    if (token.startsWith('<!--')) continue;
    if (token.startsWith('</')) {
      const tag = token.slice(2, -1).trim().toLowerCase();
      assert.equal(stack.at(-1).tagName, tag, `fixture closing tag ${tag}`);
      stack.pop(); continue;
    }
    if (token.startsWith('<')) {
      const tag = token.match(/^<([\w-]+)/)?.[1]; assert(tag, token);
      const node = new Element(tag);
      const attrs = token.slice(tag.length + 1).replace(/\/?\s*>$/, '');
      for (const m of attrs.matchAll(/([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g))
        node.setAttribute(m[1], decode(m[2] ?? m[3] ?? m[4] ?? ''));
      if (node.attributes.value !== undefined) node.value = node.attributes.value;
      stack.at(-1).appendChild(node);
      if (!voids.has(tag) && !token.endsWith('/>')) stack.push(node);
    } else stack.at(-1).appendChild(new TextNode(decode(token)));
  }
  assert.equal(stack.length, 1, 'fixture HTML is unbalanced');
}
class Clock {
  constructor() { this.now = 0; this.nextId = 1; this.jobs = new Map(); }
  add(callback, delay, repeat) {
    assert.equal(typeof callback, 'function');
    const id = this.nextId++;
    this.jobs.set(id, {id, callback, delay, repeat, at: this.now + delay}); return id;
  }
  async tick(milliseconds) {
    const end = this.now + milliseconds;
    let calls = 0;
    while (true) {
      const job = [...this.jobs.values()].filter(j => j.at <= end)
        .sort((a, b) => a.at - b.at || a.id - b.id)[0];
      if (!job) break;
      assert(++calls < 2000, 'timer loop exceeded bounded fixture');
      this.now = job.at;
      if (job.repeat) job.at += job.delay; else this.jobs.delete(job.id);
      await job.callback(); await drainMicrotasks();
    }
    this.now = end; await drainMicrotasks(); return calls;
  }
}
async function drainMicrotasks() { for (let i = 0; i < 8; i++) await Promise.resolve(); }

function setup() {
  const documentRoot = new Element('document');
  parseFragment(chatMarkup + membraneMarkup, documentRoot);
  const document = {
    createElement: tag => new Element(tag),
    getElementById: id => documentRoot.querySelector('#' + id),
    querySelectorAll: selector => documentRoot.querySelectorAll(selector),
  };
  for (const id of ['chat-log','chat-input-row','chat-register','chat-input','chat-send','sb-membrane'])
    assert(document.getElementById(id), `missing fixture node ${id}`);
  const clock = new Clock(), tasks = [], requests = [], speech = [], pending = new Map();
  const suppliedResponses = [], consumedResponses = [];
  const mockFetch = (url, options = {}) => {
    const body = options.body ? JSON.parse(options.body) : null;
    requests.push({url, method: options.method || 'GET', body, at: clock.now});
    if (url === '/api/chat') {
      assert.equal(options.method, 'POST'); assert(!pending.has(body.prompt));
      return new Promise(resolve => pending.set(body.prompt, resolve));
    }
    if (url === '/api/speech/say') {
      assert.equal(options.method, 'POST'); speech.push(body.text);
      return Promise.resolve({ok: true, status: 200, json: async () => ({ok: true})});
    }
    if (url === '/api/speech/status')
      return Promise.resolve({ok: true, status: 200, json: async () => ({saying: false})});
    if (url === '/api/speech/stop')
      return Promise.resolve({ok: true, status: 200, json: async () => ({ok: true})});
    throw new Error(`Unexpected mocked endpoint ${url}`);
  };
  const context = vm.createContext({document, fetch: mockFetch,
    setInterval: (fn, ms) => clock.add(fn, ms, true),
    clearInterval: id => clock.jobs.delete(id),
    setTimeout: (fn, ms) => clock.add(fn, ms, false),
  }, {codeGeneration: {strings: false, wasm: false}});
  new vm.Script(escapeSource.text, {filename: 'app.js:verbatim-esc'}).runInContext(context);
  new vm.Script(chatSource.text, {filename: 'app.js:verbatim-chat-section'}).runInContext(context);
  const latest = () => vm.runInContext('latestNexText()', context);
  const snapshot = () => ({
    transcript: documentRoot.querySelectorAll('#chat-log .chat-msg').map(el => ({
      role: el.classList.contains('user-msg') ? 'user' : 'nex',
      text: el.querySelector('.text').textContent,
      meta: el.querySelector('.chat-meta')?.textContent || null,
    })),
    latest: latest(), speech: [...speech],
    read_aloud_label: document.getElementById('chat-speak').getAttribute('aria-label'),
  });
  const submit = async (prompt, viaEnter = false) => {
    document.getElementById('chat-input').value = prompt;
    if (viaEnter) {
      const event = document.getElementById('chat-input').dispatch('keydown',
        {key: 'Enter', shiftKey: false}, tasks);
      assert.equal(event.defaultPrevented, true);
    } else document.getElementById('chat-send').dispatch('click', {}, tasks);
    await drainMicrotasks(); assert(pending.has(prompt));
  };
  // Deliver the complete JSON response separately from advancing the original
  // streamIntoDiv timers. This lets the observer distinguish response receipt
  // from how much of that response has become visible in the DOM model.
  const receive = async (prompt, text, tool) => {
    const callback = pending.get(prompt); assert(callback, `unknown pending ${prompt}`);
    pending.delete(prompt);
    const body = {
      text, register: 'Philosophical', voice_ok: true, tool_used: tool,
    };
    suppliedResponses.push({prompt, body: {...body}, at: clock.now});
    callback({ok: true, status: 200, json: async () => {
      consumedResponses.push({prompt, body: {...body}, at: clock.now});
      return {...body};
    }});
    await drainMicrotasks();
  };
  const resolve = async (prompt, text, tool) => {
    await receive(prompt, text, tool); await clock.tick(500);
  };
  const speak = async () => {
    document.getElementById('chat-speak').dispatch('click', {}, tasks);
    await drainMicrotasks();
  };
  return {submit, receive, resolve, speak, snapshot, pending, requests, tasks, clock,
    suppliedResponses, consumedResponses};
}

const A = 'calculate 15 * 37', B = 'describe the nearby river';
const A_TEXT = 'RESULT: 554', B_TEXT = 'RESULT: 555';
const finalTranscript = [
  {role: 'user', text: A, meta: null},
  {role: 'nex', text: A_TEXT, meta: '[Philosophical] [python_exec]'},
  {role: 'user', text: B, meta: null},
  {role: 'nex', text: B_TEXT, meta: '[Philosophical]'},
];
async function runCase(name) {
  const h = setup(), checkpoints = [];
  await h.submit(A);
  if (name === 'sequential') {
    await h.resolve(A, A_TEXT, 'python_exec');
    assert.equal(h.snapshot().latest, A_TEXT);
    await h.speak();
    assert.deepEqual(h.snapshot().speech, [A_TEXT]);
    checkpoints.push({stage: 'A completed before B submission; read aloud clicked', ...h.snapshot()});
    await h.clock.tick(1500); // original ttsWatch observes mocked playback complete
    await h.submit(B, true);
    await h.resolve(B, B_TEXT, null);
  } else {
    await h.submit(B, true);
    const initial = h.snapshot();
    assert.deepEqual(initial.transcript.map(x => x.text), [A, '', B, '']);
    assert.equal(initial.latest, '');
    checkpoints.push({stage: 'both requests pending', ...initial});
    if (name === 'reverse_completion') {
      await h.resolve(B, B_TEXT, null);
      const middle = h.snapshot();
      assert.deepEqual(middle.transcript.map(x => x.text), [A, '', B, B_TEXT]);
      assert.equal(middle.latest, B_TEXT);
      checkpoints.push({stage: 'B completed, A pending', ...middle});
      await h.resolve(A, A_TEXT, 'python_exec');
    } else {
      assert.equal(name, 'newest_placeholder_empty');
      await h.resolve(A, A_TEXT, 'python_exec');
      await h.speak();
      const middle = h.snapshot();
      assert.deepEqual(middle.transcript.map(x => x.text), [A, A_TEXT, B, '']);
      assert.equal(middle.latest, '');
      assert.deepEqual(middle.speech, []);
      assert.equal(middle.read_aloud_label, 'No reply to read yet');
      checkpoints.push({stage: 'A complete, B empty; read aloud clicked', ...middle});
      await h.resolve(B, B_TEXT, null);
    }
  }
  assert.deepEqual(h.snapshot().transcript, finalTranscript);
  assert.equal(h.snapshot().latest, B_TEXT);
  await h.speak();
  assert.deepEqual(h.snapshot().speech, name === 'sequential' ? [A_TEXT, B_TEXT] : [B_TEXT]);
  assert.equal(h.snapshot().read_aloud_label, 'Read the latest reply aloud');
  assert.equal(h.pending.size, 0);
  await Promise.all(h.tasks);
  checkpoints.push({stage: 'both complete; read aloud clicked', ...h.snapshot()});
  return {name, passed: true, checkpoints,
    mocked_requests: h.requests, transport: 'mocked_fetch', network_monitoring: false};
}

async function runRenderCase(name) {
  const partial = name === 'read_aloud_during_partial_render';
  assert(partial || name === 'read_aloud_after_completed_render');
  const h = setup(), checkpoints = [];
  await h.submit(A);
  await h.receive(A, 'RESULT: 555', 'python_exec');
  assert.equal(h.pending.size, 0, 'the full response must already be delivered');
  assert.equal(h.suppliedResponses.length, 1);
  assert.deepEqual(h.consumedResponses, h.suppliedResponses,
    'the original sendChat must have consumed the full response JSON');
  checkpoints.push({stage: 'full response JSON consumed; no clock advance', ...h.snapshot()});

  // Only the original streamIntoDiv interval is active at this point. Nine
  // 14 ms callbacks expose "RESULT: 5" from the already received "RESULT: 555".
  const callbacksBeforeClick = await h.clock.tick(partial ? 126 : 500);
  const visibleAtClick = h.snapshot();
  assert.equal(visibleAtClick.latest, partial ? 'RESULT: 5' : 'RESULT: 555');
  assert.equal(visibleAtClick.transcript[1].meta,
    partial ? null : '[Philosophical] [python_exec]');
  if (partial) assert.equal(callbacksBeforeClick, 9);
  checkpoints.push({stage: partial ? 'nine original stream callbacks; before click'
    : 'render complete; before click', ...visibleAtClick});

  await h.speak(); // invokes the unchanged listener installed by initSpeakButton
  const afterClick = h.snapshot();
  const expectedSpeech = partial ? 'RESULT: 5' : 'RESULT: 555';
  assert.deepEqual(afterClick.speech, [expectedSpeech]);
  const postedAtClick = h.requests.filter(r => r.url === '/api/speech/say');
  assert.equal(postedAtClick.length, 1);
  assert.deepEqual(postedAtClick[0].body, {text: expectedSpeech});
  checkpoints.push({stage: 'read-aloud handler posted current visible text', ...afterClick});

  // For the partial case, the next three original callbacks append the final
  // two characters and call onDone, which appends the tool badge. The source
  // does not replace the already-posted speech text when rendering completes.
  const callbacksAfterClick = await h.clock.tick(partial ? 42 : 0);
  const afterFinish = h.snapshot();
  assert.equal(afterFinish.latest, 'RESULT: 555');
  assert.equal(afterFinish.transcript[1].meta, '[Philosophical] [python_exec]');
  assert.deepEqual(afterFinish.speech, [expectedSpeech]);
  if (partial) assert.equal(callbacksAfterClick, 3);
  checkpoints.push({stage: 'render complete; no automatic speech replacement', ...afterFinish});

  await h.clock.tick(1500); // original ttsWatch sees the mocked playback complete
  const afterStatus = h.snapshot();
  assert.deepEqual(afterStatus.speech, [expectedSpeech]);
  const finalPosts = h.requests.filter(r => r.url === '/api/speech/say');
  assert.equal(finalPosts.length, 1);
  assert.deepEqual(finalPosts[0].body, {text: expectedSpeech});
  await Promise.all(h.tasks);
  return {
    name, passed: true, checkpoints,
    supplied_response: h.suppliedResponses[0],
    consumed_response: h.consumedResponses[0],
    stream_callbacks_before_click: callbacksBeforeClick,
    stream_callbacks_after_click: callbacksAfterClick,
    visible_at_click: visibleAtClick.transcript[1],
    after_render_finish: afterFinish.transcript[1],
    speech_payload_at_click: postedAtClick[0].body,
    speech_post_count_after_render: finalPosts.length,
    speech_payload_after_render: finalPosts[0].body,
    speech_after_playback_status: afterStatus.speech,
    mocked_requests: h.requests, transport: 'mocked_fetch', network_monitoring: false,
  };
}

(async () => {
  const cases = [];
  for (const name of ['reverse_completion','newest_placeholder_empty','sequential'])
    cases.push(await runCase(name));
  for (const name of ['read_aloud_during_partial_render','read_aloud_after_completed_render'])
    cases.push(await runRenderCase(name));
  process.stdout.write(JSON.stringify({
    probe: 'NEX chat display and read-aloud ordering',
    evidence_level: 'offline Node VM control-flow characterization with minimal DOM model',
    browser_verified: false, full_app_executed: false,
    node_version: process.version, source: PIN,
    executed_excerpts: [escapeSource, chatSource].map(({text, ...metadata}) => metadata),
    fixture_markup_sha256: sha(chatMarkup + membraneMarkup),
    production_functions_reimplemented: false,
    cases,
    limits: [
      'The DOM and timers are explicit fixture models, not a browser engine.',
      'Only the pinned esc() helper and complete chat/read-aloud excerpt execute.',
      'The HTML fixture uses the pinned chat pane and membrane markup only.',
      'Controlled fetch response bodies are supplied; Flask, databases and tool execution are not run.',
      'No live model, host, network, speech synthesis or acoustic output is exercised.',
      'No expected concurrent-ordering or meaning-of-latest contract is selected.',
    ],
  }, null, 2) + '\n');
})().catch(error => { console.error(error.stack); process.exitCode = 1; });
