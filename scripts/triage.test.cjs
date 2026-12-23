'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { classify, plan, triage } = require('./triage.cjs');

const body = (impact, station = 'roof-east') =>
  `### Station\n\n${station}\n\n### Impact\n\n${impact}\n\n### Details\n\nSynthetic incident\n`;

test('unavailable report is urgent', () => {
  assert.equal(classify(body('Report unavailable')), 'triage:urgent');
});
test('suspicious reading is standard', () => {
  assert.equal(classify(body('Suspicious reading')), 'triage:standard');
});
test('missing, unknown or duplicate fields need information', () => {
  assert.equal(classify(null), 'triage:needs-info');
  assert.equal(classify(body('Other')), 'triage:needs-info');
  assert.equal(classify(body('Report unavailable', 'unknown')), 'triage:needs-info');
  assert.equal(classify(body('Suspicious reading') + '\n### Impact\n\nReport unavailable'), 'triage:needs-info');
});
test('arbitrary issue text cannot select an arbitrary label', () => {
  assert.equal(classify(body('"; throw Error("injected"); //')), 'triage:needs-info');
});
test('label plan keeps unrelated labels and removes stale managed labels', () => {
  assert.deepEqual(plan(['telemetry', 'bug', 'triage:standard'], 'triage:urgent'),
    { add: ['triage:urgent'], remove: ['triage:standard'] });
});
test('already-correct managed label is a no-op', () => {
  assert.deepEqual(plan(['telemetry', 'triage:urgent'], 'triage:urgent'), { add: [], remove: [] });
});

function mock(labels, impact = 'Report unavailable') {
  const calls = [], logs = [];
  return {
    calls, logs,
    args: {
      github: { rest: { issues: {
        get: async key => {
          calls.push(['get', key.issue_number]);
          return {data: {body: body(impact), labels: labels.map(name=>({name}))}};
        },
        addLabels: async x => calls.push(['add', x.labels]),
        removeLabel: async x => calls.push(['remove', x.name]),
      }}},
      context: {repo: {owner:'fixture', repo:'telemetry'}, issue: {number:7}},
      core: { info: x => logs.push(x) }
    }
  };
}
test('dry-run reads latest issue and does not write', async () => {
  const f = mock(['telemetry', 'triage:standard']);
  await triage({...f.args, apply:false});
  assert.deepEqual(f.calls, [['get',7]]);
  assert.match(f.logs[0], /TRIAGE PLAN desired=triage:urgent/);
});
test('apply mode reconciles only the managed labels', async () => {
  const f = mock(['telemetry','bug','triage:standard']);
  await triage({...f.args, apply:true});
  assert.deepEqual(f.calls, [['get',7],['add',['triage:urgent']],['remove','triage:standard']]);
  assert.equal(f.logs.at(-1), 'TRIAGE COMPLETE');
});
test('non-telemetry issues are left alone', async () => {
  const f = mock(['bug']);
  await triage({...f.args, apply:true});
  assert.deepEqual(f.calls, [['get',7]]);
  assert.match(f.logs[0], /TRIAGE SKIP/);
});
test('apply mode is idempotent when desired label already exists', async () => {
  const f = mock(['telemetry','triage:urgent']);
  await triage({...f.args, apply:true});
  assert.deepEqual(f.calls, [['get',7]]);
});
