// Leave Desk — full-stack bug-fix challenge (time-off requests).
// In-browser coding assessment module. Mirrors the shared repo object shape.

export default {
  id: 'leave-desk',
  n: 0,
  emoji: '🏖️',
  title: 'Leave Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A full-stack time-off service: an Express-style backend (model, repository, service, controller, routes) and a React frontend (api client, lib, store). 11 bugs are planted across BOTH sides — business-day counting, a balance guard, a lost write, a wrong status, routing, and the client/formatting. Fix them all so every test passes.',
  readme: `# Leave Desk (Full Stack)

Bugs are planted in BOTH the backend and the frontend. Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                               builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/leave.js                      validateLeave + LeaveError
  src/repositories/leaveRepository.js      in-memory employees + leaves
  src/services/leaveService.js             business-day counting + approval rules
  src/controllers/leaveController.js       request handlers -> { status, body }
  src/routes/leaveRoutes.js                method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting
  src/store/leaveStore.js      derived remaining balance
  src/components/*.jsx          React UI (reference only, not tested)

## Entities
  employee  { id, name, balanceDays }
  leave     { id, employeeId, startISO, endISO, status }

## HTTP contract
  POST  /employees               create an employee { name, balanceDays } (201)
  POST  /leaves                  create a leave { employeeId, startISO, endISO } (201); invalid -> 400
  GET   /employees/:id           fetch an employee
  GET   /leaves/:id              fetch a leave
  POST  /leaves/:id/approve      approve a leave (200); insufficient balance -> 400

## rules
  - businessDays(startISO, endISO): count Mon-Fri INCLUSIVE of both ends.
    Dates are ISO 'YYYY-MM-DD' and are treated as UTC.
  - validateLeave: start must be on or before end; the employee must be known; else LeaveError.
  - approve: days = businessDays(start, end); require employee.balanceDays >= days (equal allowed),
    else LeaveError. On success: deduct days from the STORED employee and set the leave status to 'approved'.`,
  tests: ['backend/tests/approve.test.js', 'backend/tests/validation.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "leave-desk-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createLeaveRepository } = require('./repositories/leaveRepository');
const { createLeaveService } = require('./services/leaveService');
const { createLeaveController } = require('./controllers/leaveController');
const { leaveRoutes } = require('./routes/leaveRoutes');

function createApp() {
  const repo = createLeaveRepository();
  const service = createLeaveService(repo);
  const controller = createLeaveController(service);
  const routes = leaveRoutes(controller);

  function match(method, path) {
    for (const r of routes) {
      if (r.method !== method) continue;
      const rp = r.path.split('/');
      const pp = path.split('/');
      if (rp.length !== pp.length) continue;
      const params = {};
      let ok = true;
      for (let i = 0; i < rp.length; i++) {
        if (rp[i].charAt(0) === ':') params[rp[i].slice(1)] = pp[i];
        else if (rp[i] !== pp[i]) { ok = false; break; }
      }
      if (ok) return { handler: r.handler, params };
    }
    return null;
  }

  function handle(method, path, body) {
    const m = match(method, path);
    if (!m) return { status: 404, body: { error: 'not found' } };
    return m.handler({ params: m.params, body: body || {} });
  }

  return { handle };
}

module.exports = { createApp };` },
    { path: 'backend/src/models/leave.js', kind: 'edit', lang: 'js',
      starter: `class LeaveError extends Error {
  constructor(message) { super(message); this.name = 'LeaveError'; }
}

function validateLeave(input) {
  if (!input.startISO || !input.endISO) throw new LeaveError('start and end are required');
  if (input.startISO >= input.endISO) throw new LeaveError('start must be on or before end');
  return { employeeId: input.employeeId, startISO: input.startISO, endISO: input.endISO, status: 'pending' };
}

module.exports = { LeaveError, validateLeave };`,
      solution: `class LeaveError extends Error {
  constructor(message) { super(message); this.name = 'LeaveError'; }
}

function validateLeave(input) {
  if (!input.startISO || !input.endISO) throw new LeaveError('start and end are required');
  if (input.startISO > input.endISO) throw new LeaveError('start must be on or before end');
  return { employeeId: input.employeeId, startISO: input.startISO, endISO: input.endISO, status: 'pending' };
}

module.exports = { LeaveError, validateLeave };` },
    { path: 'backend/src/repositories/leaveRepository.js', kind: 'read', lang: 'js', content: `function createLeaveRepository() {
  const employees = [];
  const leaves = [];
  let nextEmp = 1;
  let nextLeave = 1;
  return {
    addEmployee(d) { const e = { id: nextEmp++, name: d.name, balanceDays: d.balanceDays }; employees.push(e); return e; },
    addLeave(d) { const l = { id: nextLeave++, employeeId: d.employeeId, startISO: d.startISO, endISO: d.endISO, status: d.status }; leaves.push(l); return l; },
    findEmployee(id) { return employees.find((e) => e.id === id); },
    findLeave(id) { return leaves.find((l) => l.id === id); },
  };
}

module.exports = { createLeaveRepository };` },
    { path: 'backend/src/services/leaveService.js', kind: 'edit', lang: 'js',
      starter: `const { LeaveError, validateLeave } = require('../models/leave');

function businessDays(startISO, endISO) {
  const start = new Date(startISO + 'T00:00:00Z');
  const end = new Date(endISO + 'T00:00:00Z');
  let count = 0;
  for (const d = new Date(start); d < end; d.setUTCDate(d.getUTCDate() + 1)) {
    const dow = d.getUTCDay();
    if (dow !== 0 && dow !== 6) count++;
  }
  return count;
}

function createLeaveService(repo) {
  return {
    addEmployee(d) { return repo.addEmployee(d); },
    addLeave(input) {
      const emp = repo.findEmployee(input.employeeId);
      if (!emp) throw new LeaveError('unknown employee');
      const clean = validateLeave(input);
      return repo.addLeave(clean);
    },
    getLeave(id) { return repo.findLeave(id); },
    getEmployee(id) { return repo.findEmployee(id); },
    approve(id) {
      const leave = repo.findLeave(id);
      if (!leave) throw new LeaveError('leave not found');
      const emp = repo.findEmployee(leave.employeeId);
      if (!emp) throw new LeaveError('unknown employee');
      const days = businessDays(leave.startISO, leave.endISO);
      if (emp.balanceDays <= days) throw new LeaveError('insufficient balance');
      const copy = Object.assign({}, emp);
      copy.balanceDays -= days;
      leave.status = 'approve';
      return { leaveStatus: leave.status, days: days, balanceDays: copy.balanceDays };
    },
  };
}

module.exports = { createLeaveService, businessDays };`,
      solution: `const { LeaveError, validateLeave } = require('../models/leave');

function businessDays(startISO, endISO) {
  const start = new Date(startISO + 'T00:00:00Z');
  const end = new Date(endISO + 'T00:00:00Z');
  let count = 0;
  for (const d = new Date(start); d <= end; d.setUTCDate(d.getUTCDate() + 1)) {
    const dow = d.getUTCDay();
    if (dow !== 0 && dow !== 6) count++;
  }
  return count;
}

function createLeaveService(repo) {
  return {
    addEmployee(d) { return repo.addEmployee(d); },
    addLeave(input) {
      const emp = repo.findEmployee(input.employeeId);
      if (!emp) throw new LeaveError('unknown employee');
      const clean = validateLeave(input);
      return repo.addLeave(clean);
    },
    getLeave(id) { return repo.findLeave(id); },
    getEmployee(id) { return repo.findEmployee(id); },
    approve(id) {
      const leave = repo.findLeave(id);
      if (!leave) throw new LeaveError('leave not found');
      const emp = repo.findEmployee(leave.employeeId);
      if (!emp) throw new LeaveError('unknown employee');
      const days = businessDays(leave.startISO, leave.endISO);
      if (emp.balanceDays < days) throw new LeaveError('insufficient balance');
      emp.balanceDays -= days;
      leave.status = 'approved';
      return { leaveStatus: leave.status, days: days, balanceDays: emp.balanceDays };
    },
  };
}

module.exports = { createLeaveService, businessDays };` },
    { path: 'backend/src/controllers/leaveController.js', kind: 'edit', lang: 'js',
      starter: `function createLeaveController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    createEmployee({ body }) {
      try { return ok(service.addEmployee(body), 201); }
      catch (e) { if (e.name === 'LeaveError') return fail(400, e.message); return fail(500, e.message); }
    },
    createLeave({ body }) {
      try { return ok(service.addLeave(body), 201); }
      catch (e) { if (e.name === 'LeaveError') return fail(400, e.message); return fail(500, e.message); }
    },
    getEmployee({ params }) { const e = service.getEmployee(Number(params.id)); return e ? ok(e) : fail(404, 'employee not found'); },
    getLeave({ params }) { const l = service.getLeave(Number(params.id)); return l ? ok(l) : fail(404, 'leave not found'); },
    approve({ params }) {
      try { return ok(service.approve(Number(params.id))); }
      catch (e) { return fail(500, e.message); }
    },
  };
}

module.exports = { createLeaveController };`,
      solution: `function createLeaveController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    createEmployee({ body }) {
      try { return ok(service.addEmployee(body), 201); }
      catch (e) { if (e.name === 'LeaveError') return fail(400, e.message); return fail(500, e.message); }
    },
    createLeave({ body }) {
      try { return ok(service.addLeave(body), 201); }
      catch (e) { if (e.name === 'LeaveError') return fail(400, e.message); return fail(500, e.message); }
    },
    getEmployee({ params }) { const e = service.getEmployee(Number(params.id)); return e ? ok(e) : fail(404, 'employee not found'); },
    getLeave({ params }) { const l = service.getLeave(Number(params.id)); return l ? ok(l) : fail(404, 'leave not found'); },
    approve({ params }) {
      try { return ok(service.approve(Number(params.id))); }
      catch (e) { if (e.name === 'LeaveError') return fail(400, e.message); return fail(500, e.message); }
    },
  };
}

module.exports = { createLeaveController };` },
    { path: 'backend/src/routes/leaveRoutes.js', kind: 'edit', lang: 'js',
      starter: `function leaveRoutes(c) {
  return [
    { method: 'POST', path: '/employees', handler: c.createEmployee },
    { method: 'POST', path: '/leaves', handler: c.createLeave },
    { method: 'GET', path: '/employees/:id', handler: c.getEmployee },
    { method: 'GET', path: '/leaves/:id', handler: c.getLeave },
    { method: 'GET', path: '/leaves/:id/approve', handler: c.approve },
  ];
}

module.exports = { leaveRoutes };`,
      solution: `function leaveRoutes(c) {
  return [
    { method: 'POST', path: '/employees', handler: c.createEmployee },
    { method: 'POST', path: '/leaves', handler: c.createLeave },
    { method: 'GET', path: '/employees/:id', handler: c.getEmployee },
    { method: 'GET', path: '/leaves/:id', handler: c.getLeave },
    { method: 'POST', path: '/leaves/:id/approve', handler: c.approve },
  ];
}

module.exports = { leaveRoutes };` },
    { path: 'backend/tests/approve.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function setup(balanceDays, startISO, endISO) {
  const app = createApp();
  const emp = app.handle('POST', '/employees', { name: 'A', balanceDays: balanceDays }).body;
  const leave = app.handle('POST', '/leaves', { employeeId: emp.id, startISO: startISO, endISO: endISO }).body;
  const approve = () => app.handle('POST', '/leaves/' + leave.id + '/approve', {});
  return { app, emp, leave, approve };
}

test('the approve route responds (not 404)', () => {
  assertEqual(setup(10, '2024-01-01', '2024-01-05').approve().status, 200);
});

test('approve deducts the inclusive business-day count and marks the leave approved', () => {
  const r = setup(10, '2024-01-01', '2024-01-05').approve();
  assertEqual(r.status, 200);
  assertEqual(r.body.days, 5);
  assertEqual(r.body.leaveStatus, 'approved');
  assertEqual(r.body.balanceDays, 5);
});

test('business days include the end date (single weekday is 1 day)', () => {
  const r = setup(10, '2024-01-01', '2024-01-01').approve();
  assertEqual(r.body.days, 1);
  assertEqual(r.body.balanceDays, 9);
});

test('approve is allowed when the balance exactly equals the days used', () => {
  const r = setup(5, '2024-01-01', '2024-01-05').approve();
  assertEqual(r.status, 200);
  assertEqual(r.body.balanceDays, 0);
});

test('insufficient balance is rejected with 400 (not 500)', () => {
  assertEqual(setup(4, '2024-01-01', '2024-01-05').approve().status, 400);
});

test('the deducted balance is persisted on the stored employee', () => {
  const { app, emp, approve } = setup(10, '2024-01-01', '2024-01-05');
  approve();
  assertEqual(app.handle('GET', '/employees/' + emp.id).body.balanceDays, 5);
});` },
    { path: 'backend/tests/validation.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function appWithEmployee() {
  const app = createApp();
  const emp = app.handle('POST', '/employees', { name: 'A', balanceDays: 10 }).body;
  return { app, emp };
}

test('POST /leaves creates a leave (201)', () => {
  const { app, emp } = appWithEmployee();
  assertEqual(app.handle('POST', '/leaves', { employeeId: emp.id, startISO: '2024-01-01', endISO: '2024-01-05' }).status, 201);
});

test('POST /leaves rejects start after end with 400', () => {
  const { app, emp } = appWithEmployee();
  assertEqual(app.handle('POST', '/leaves', { employeeId: emp.id, startISO: '2024-01-10', endISO: '2024-01-05' }).status, 400);
});

test('POST /leaves allows start equal to end (same-day)', () => {
  const { app, emp } = appWithEmployee();
  assertEqual(app.handle('POST', '/leaves', { employeeId: emp.id, startISO: '2024-01-01', endISO: '2024-01-01' }).status, 201);
});

test('POST /leaves rejects an unknown employee with 400', () => {
  const { app } = appWithEmployee();
  assertEqual(app.handle('POST', '/leaves', { employeeId: 999, startISO: '2024-01-01', endISO: '2024-01-05' }).status, 400);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "leave-desk-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    addEmployee(data) { return transport('POST', '/employees', data); },
    addLeave(data) { return transport('POST', '/leaves', { employeeId: data.employeeId, startISO: data.startISO }); },
    getEmployee(id) { return transport('GET', '/employees/' + id); },
    getLeave(id) { return transport('GET', '/leaves/' + id); },
    approve(id) { return transport('POST', '/leaves/' + id + '/approved'); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    addEmployee(data) { return transport('POST', '/employees', data); },
    addLeave(data) { return transport('POST', '/leaves', { employeeId: data.employeeId, startISO: data.startISO, endISO: data.endISO }); },
    getEmployee(id) { return transport('GET', '/employees/' + id); },
    getLeave(id) { return transport('GET', '/leaves/' + id); },
    approve(id) { return transport('POST', '/leaves/' + id + '/approve'); },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatDays(n) {
  return n + ' days';
}

module.exports = { formatDays };`,
      solution: `function formatDays(n) {
  return n + (n === 1 ? ' day' : ' days');
}

module.exports = { formatDays };` },
    { path: 'frontend/src/store/leaveStore.js', kind: 'edit', lang: 'js',
      starter: `function selectRemaining(employee, usedDays) {
  return { total: employee.balanceDays, used: usedDays, remaining: employee.balanceDays };
}

module.exports = { selectRemaining };`,
      solution: `function selectRemaining(employee, usedDays) {
  return { total: employee.balanceDays, used: usedDays, remaining: employee.balanceDays - usedDays };
}

module.exports = { selectRemaining };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import LeaveList from './LeaveList';

export default function App({ transport }) {
  const client = createClient(transport);
  const [employee, setEmployee] = useState(null);
  const [leaves, setLeaves] = useState([]);

  const addEmployee = () => setEmployee(client.addEmployee({ name: 'Sam', balanceDays: 10 }).body);

  return (
    <div className="app">
      <h1>Leave Desk</h1>
      <button onClick={addEmployee}>New employee</button>
      {employee && <LeaveList employee={employee} leaves={leaves} />}
    </div>
  );
}` },
    { path: 'frontend/src/components/LeaveList.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatDays } from '../lib/format';
import { selectRemaining } from '../store/leaveStore';

export default function LeaveList({ employee, leaves }) {
  const used = leaves.reduce((sum, l) => sum + (l.days || 0), 0);
  const balance = selectRemaining(employee, used);
  return (
    <div className="leave-list">
      <div className="balance">{formatDays(balance.remaining)} remaining</div>
      <ul>
        {leaves.map((l) => (
          <li key={l.id}>
            <span className="range">{l.startISO} to {l.endISO}</span>
            <span className="days">{formatDays(l.days || 0)}</span>
            <span className="status">{l.status}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatDays } = require('../src/lib/format');
const { selectRemaining } = require('../src/store/leaveStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('addEmployee and addLeave hit the right routes (201)', () => {
  const c = client();
  const emp = c.addEmployee({ name: 'A', balanceDays: 10 });
  assertEqual(emp.status, 201);
  assertEqual(c.addLeave({ employeeId: emp.body.id, startISO: '2024-01-01', endISO: '2024-01-05' }).status, 201);
});

test('approve posts to the right route (200)', () => {
  const c = client();
  const emp = c.addEmployee({ name: 'A', balanceDays: 10 }).body;
  const lv = c.addLeave({ employeeId: emp.id, startISO: '2024-01-01', endISO: '2024-01-05' }).body;
  assertEqual(c.approve(lv.id).status, 200);
});

test('formatDays pluralizes correctly', () => {
  assertEqual(formatDays(1), '1 day');
  assertEqual(formatDays(3), '3 days');
});

test('selectRemaining subtracts used days from the balance', () => {
  assertEqual(selectRemaining({ balanceDays: 10 }, 3), { total: 10, used: 3, remaining: 7 });
});` },
  ],
  ai: [
    'backend/src/models/leave.js: validateLeave rejects a leave whose start equals its end — the rule is start must be on or before end, so a same-day leave is valid.',
    'backend/src/services/leaveService.js: businessDays stops before the end date, so the final day is never counted — the count must be inclusive of both ends.',
    'backend/src/services/leaveService.js: the balance guard on approve rejects a leave when the balance exactly equals the days used — equal should be allowed.',
    'backend/src/services/leaveService.js: approve deducts the days from a copy of the employee, so the stored balance never changes.',
    'backend/src/services/leaveService.js: approve sets the leave status to the wrong value — it should become "approved".',
    'backend/src/controllers/leaveController.js: the approve handler returns a LeaveError as 500 — a LeaveError should map to 400.',
    'backend/src/routes/leaveRoutes.js: the approve route is registered with the wrong HTTP method, so POST .../approve 404s.',
    'frontend/src/api/client.js: approve posts to the wrong path, so the request 404s.',
    'frontend/src/api/client.js: addLeave drops the endISO field instead of forwarding it.',
    'frontend/src/lib/format.js: formatDays always uses the plural, so a count of 1 reads "1 days".',
    'frontend/src/store/leaveStore.js: selectRemaining returns the full balance instead of the balance minus the days used.',
  ],
};
