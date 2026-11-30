#!/usr/bin/env node
'use strict';
// Exact pinned parsePreview only: no app initialization, DOM, fetch, or timers.
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const [code, inputPath] = process.argv.slice(2);
assert(code && inputPath && process.argv.length === 4, 'usage: observer.cjs CODE INPUT');
const sourcePath = path.join(code, 'gui/static/app.js');
const raw = fs.readFileSync(sourcePath);
assert.equal(sha(raw), '8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768');
const source = raw.toString('utf8');
const start = 'function parsePreview(payload, stream) {';
const end = 'async function refreshSense() {';
assert.equal(source.split(start).length, 2);
assert.equal(source.split(end).length, 2);
const a = source.indexOf(start);
const b = source.indexOf(end, a + start.length);
assert(b > a);
const excerpt = source.slice(a, b);
const context = vm.createContext({}, {codeGeneration: {strings: false, wasm: false}});
new vm.Script(excerpt, {filename: 'app.js:parsePreview'}).runInContext(context, {timeout: 1000});
const invocation = new vm.Script('parsePreview(__payload, __stream)', {filename: 'observer-invocation'});
const inputs = JSON.parse(fs.readFileSync(inputPath, 'utf8'));
assert.equal(inputs.length, 3);
let calls = 0;
const observations = inputs.map(input => {
  context.__payload = input.payload;
  context.__stream = input.stream;
  calls++;
  const preview = invocation.runInContext(context, {timeout: 1000});
  assert.equal(typeof preview, 'string');
  return {name: input.name, input_kind: input.input_kind, stream: input.stream,
    payload: input.payload, payload_sha256: sha(input.payload), preview};
});
process.stdout.write(JSON.stringify({
  node_version: process.version,
  app_js_sha256: sha(raw),
  excerpt: {sha256: sha(excerpt), start_line: source.slice(0, a).split('\n').length,
    end_line: source.slice(0, b).split('\n').length - 1, raw_source: excerpt},
  parse_preview_calls: calls,
  scope: 'Only the extracted parsePreview definition and three direct calls execute; no full app, DOM, HTTP, timers or display delivery are exercised.',
  observations,
}) + '\n');
