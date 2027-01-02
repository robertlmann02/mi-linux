// Run with node --test quality.test.mjs alongside the v6 modules (no network).
import test from 'node:test';
import assert from 'node:assert/strict';
import { conversation } from './task.js';

function chat() {
  const task = conversation({names: []}, {restore() {}, snapshot() {}});
  return async question => {
    const reply = await task.route(question);
    assert.ok(reply, question);
    task.save(reply);
    return reply;
  };
}

test('first visit leads to a safe trial and optional details without losing the setup', async () => {
  const ask = chat();
  const start = await ask('I’m new. Where do I start?');
  assert.ok(start.buttons.includes('Can I try it first?'));
  const trial = await ask('Can I try it first?');
  assert.match(trial.answer, /Desktop.*without installing/);
  assert.ok(trial.buttons.includes('Virtual machine'));
  const vm = await ask('Virtual machine');
  assert.match(vm.answer, /Desktop on a VM.*blank virtual disk/);
  assert.ok(vm.buttons.includes('Show technical details'));
  const details = await ask('Show technical details');
  assert.match(details.answer, /Desktop on a VM.*Calamares/);
  assert.doesNotMatch(vm.answer, /Calamares/);
  assert.match((await ask('Walk me through it')).answer, /Desktop on a VM/);
});

test('information and file format are not disk operations', async () => {
  const ask = chat();
  for (const q of ['More information about Server in a VM', 'More information please', 'What file format is the download?']) {
    const r = await ask(q);
    assert.match(r.answer, /Server on a VM/);
    assert.doesNotMatch(r.answer, /erases|choose a drive/);
  }
  for (const q of ['Should I format my disk?', 'Formatting the drive', 'Can I wipe it?', 'Which disk?', '/dev/sda'])
    assert.match((await ask(q)).answer, /erases/);
});

test('verification asks for one missing detail at a time, in either order', async () => {
  const ask = chat();
  await ask('Desktop on my PC');
  const first = await ask('How do I verify it?');
  assert.equal(first.answer.split('?').length, 2);
  assert.match(first.answer, /ISO filename/);
  assert.deepEqual(first.buttons, ['Windows', 'macOS', 'Linux']);
  const second = await ask('Windows');
  assert.match(second.answer, /ISO filename\?/);
  assert.doesNotMatch(second.answer, /PowerShell/);
  const file = 'mi-linux-desktop-2027.1-alpha1-amd64.iso';
  assert.match((await ask(file)).answer, /PowerShell/);
  const other = chat();
  assert.match((await other(file)).answer, /Windows, macOS or Linux\?/);
  assert.match((await other('Linux')).answer, /fingerprint/);
});

test('technical Server guidance stays on topic and switches back', async () => {
  const ask = chat();
  await ask('Server in a VM');
  const plain = await ask('Yes');
  const advanced = await ask('Show technical details');
  assert.notEqual(advanced.answer, plain.answer);
  assert.match(advanced.answer, /Server on a VM.*115200/);
  assert.equal((await ask('Walk me through it')).answer, plain.answer);
});

test('manual updates offer commands on request and retain the safety checks', async () => {
  const ask = chat();
  const r = await ask('Desktop security updates');
  assert.match(r.answer, /manual/);
  assert.doesNotMatch(r.answer, /sudo apt/);
  assert.ok(r.buttons.includes('Show technical details'));
  const detail = await ask('Show technical details');
  assert.match(detail.answer, /Desktop.*sudo apt update.*Stop.*signature.*sudo apt upgrade.*restart/);
  assert.equal((await ask('Walk me through it')).answer, r.answer);
});

test('fresh disk questions still get a safety warning', async () => {
  for (const q of ['Format it?', 'Will the installer format my hard drive?', 'Which disk should I select?'])
    assert.match((await chat()(q)).answer, /erases/);
});

test('production retains edition, environment and workload until a new task', async () => {
  const ask = chat();
  await ask('Server in a VM');
  assert.match((await ask('Can I use this in production?')).answer, /Which services/);
  for (const service of ['Nginx', 'PostgreSQL', 'Nextcloud', 'Redis', 'Docker', 'Apache and MariaDB']) {
    const r = await ask(service);
    assert.match(r.answer, /Server on a VM/);
    assert.match(r.answer, /recovery/);
    assert.match(r.answer, new RegExp(service.split(' ')[0], 'i'));
    assert.doesNotMatch(r.answer, /Which services|Talk Hermes|is supported|will work/i);
    assert.equal(r.links[0], 'ServerInstall');
  }
  assert.match((await ask('More information')).answer, /Apache/);
  assert.match((await ask('Actually a physical computer')).answer, /Server on a physical computer.*recovery/);
  assert.match((await ask('How do I verify it?')).answer, /ISO filename/);
});

test('short follow-ups keep the current help topic and environment', async () => {
  const ask = chat();
  await ask('Desktop on a physical computer');
  for (const [topic, term] of [['Known issues', /firmware/], ['Security updates', /apt update/], ['Verify my ISO', /ISO filename/], ['USB', /selected drive/]]) {
    await ask(topic);
    const r = await ask('More information please');
    assert.match(r.answer, /Desktop on a physical computer/);
    assert.match(r.answer, term);
    assert.ok(!r.links.includes('help'));
  }
});

test('service names do not silently select Server or redirect to a project', async () => {
  const ask = chat();
  await ask('Desktop on a VM for production');
  for (const q of ['Nginx web server', 'I want to install Nextcloud', 'What about Postgres?']) {
    const r = await ask(q);
    assert.match(r.answer, /Desktop on a VM.*can’t confirm production compatibility/);
  }
});

for (const edition of ['', 'Desktop', 'Server']) test(`installation help: ${edition || 'unspecified'}`, async () => {
  const ask = chat();
  if (edition) await ask(edition);
  const r = await ask('Installation help');
  assert.equal(r.links[0], (edition || 'alpha') + 'Install');
  assert.ok(!r.links.includes('help'));
});
