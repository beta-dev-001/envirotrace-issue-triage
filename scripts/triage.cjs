'use strict';

// The managed namespace is fixed; arbitrary issue text never becomes a label.
const MANAGED = ['triage:urgent', 'triage:standard', 'triage:needs-info'];
const STATIONS = new Set(['park-north', 'roof-east', 'greenhouse']);

function field(body, name) {
  if (typeof body !== 'string') return null;
  const sections = body.replace(/\r\n/g, '\n').split(/^###\s+/m).slice(1);
  const matches = sections.map(section => {
    const [heading, ...lines] = section.split('\n');
    return { heading: heading.trim(), value: lines.join('\n').trim() };
  }).filter(section => section.heading === name);
  return matches.length === 1 ? matches[0].value : null;
}

function classify(body) {
  const station = field(body, 'Station');
  const impact = field(body, 'Impact');
  if (!STATIONS.has(station)) return MANAGED[2];
  if (impact === 'Report unavailable') return MANAGED[0];
  if (impact === 'Suspicious reading') return MANAGED[1];
  return MANAGED[2];
}

function plan(labels, desired) {
  if (!MANAGED.includes(desired)) throw new Error('Unknown managed label');
  return {
    add: labels.includes(desired) ? [] : [desired],
    remove: MANAGED.filter(label => label !== desired && labels.includes(label)),
  };
}

async function triage({ github, context, core, apply = false }) {
  const key = { ...context.repo, issue_number: context.issue.number };
  // Read fresh state rather than mutating labels from a stale event payload.
  const { data: issue } = await github.rest.issues.get(key);
  const labels = issue.labels.map(label => typeof label === 'string' ? label : label.name);
  if (!labels.includes('telemetry')) {
    core.info('TRIAGE SKIP: not a telemetry incident');
    return;
  }
  const desired = classify(issue.body);
  const change = plan(labels, desired);
  core.info(`TRIAGE ${apply ? 'APPLY' : 'PLAN'} desired=${desired}`);
  core.info(`add=${JSON.stringify(change.add)} remove=${JSON.stringify(change.remove)}`);
  if (!apply) return;
  if (change.add.length) {
    await github.rest.issues.addLabels({ ...key, labels: change.add });
  }
  for (const name of change.remove) {
    try {
      await github.rest.issues.removeLabel({ ...key, name });
    } catch (err) {
      // A label already removed by another actor is already reconciled.
      if (err.status !== 404) throw err;
    }
  }
  core.info('TRIAGE COMPLETE');
}

module.exports = { classify, plan, triage };
