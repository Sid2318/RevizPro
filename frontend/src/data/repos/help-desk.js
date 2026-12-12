// Help Desk — in-browser full-stack bug-fix challenge.
// Authored to the repos/_template.md contract. One default-exported repo object.
// 11 bugs planted across BOTH the Express-style backend and the React frontend.

export default {
  id: 'help-desk',
  n: 0,
  emoji: '🎫',
  title: 'Help Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A full-stack help desk: an Express-style backend (model, repository, service, controller, routes) and a React frontend (api client, lib, store). Tickets get an SLA deadline from their priority, and resolving a ticket after that deadline counts as a breach. 11 bugs are planted across BOTH sides — the deadline math, the breach comparison, priority validation, a status code, a route, plus client paths, formatting, and a store selector. Fix them all; do not edit the tests.',
  readme: `# Help Desk (Full Stack)

Bugs are planted in BOTH the backend and the frontend. Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                             builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/ticket.js                   validatePriority + TicketError + PRIORITY_HOURS
  src/repositories/ticketRepository.js   in-memory data access
  src/services/ticketService.js          SLA + breach business logic
  src/controllers/ticketController.js    request handlers -> { status, body }
  src/routes/ticketRoutes.js             method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting
  src/store/ticketStore.js     derived count of breached tickets
  src/components/*.jsx          React UI (reference only, not tested)

## HTTP contract
  POST  /tickets                 create a ticket { priority, createdAtMs } (201); invalid priority -> 400
  GET   /tickets/:id             fetch a ticket
  GET   /tickets/:id/sla         the SLA deadline, as { deadline }
  POST  /tickets/:id/resolve     resolve { resolvedMs } (200); returns { breached }

## rules
  - slaDeadline(createdAtMs, priority) = createdAtMs + hours * 60 * 60 * 1000.
    hours by priority: urgent 4, high 8, normal 24, low 72.
  - isBreached(deadlineMs, resolvedMs): true only when resolved is STRICTLY AFTER the deadline
    (resolvedMs > deadlineMs). Resolving exactly on the deadline is NOT a breach.
  - validatePriority: the priority must be one of the four known values, otherwise a TicketError.`,
  tests: ['backend/tests/sla.test.js', 'backend/tests/tickets.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "help-desk-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createTicketRepository } = require('./repositories/ticketRepository');
const { createTicketService } = require('./services/ticketService');
const { createTicketController } = require('./controllers/ticketController');
const { ticketRoutes } = require('./routes/ticketRoutes');

function createApp() {
  const repo = createTicketRepository();
  const service = createTicketService(repo);
  const controller = createTicketController(service);
  const routes = ticketRoutes(controller);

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
    { path: 'backend/src/models/ticket.js', kind: 'edit', lang: 'js',
      starter: `class TicketError extends Error {
  constructor(message) { super(message); this.name = 'TicketError'; }
}

const PRIORITY_HOURS = { urgent: 4, high: 12, normal: 24, low: 72 };

function validatePriority(priority) {
  return priority;
}

module.exports = { TicketError, validatePriority, PRIORITY_HOURS };`,
      solution: `class TicketError extends Error {
  constructor(message) { super(message); this.name = 'TicketError'; }
}

const PRIORITY_HOURS = { urgent: 4, high: 8, normal: 24, low: 72 };

function validatePriority(priority) {
  if (!Object.prototype.hasOwnProperty.call(PRIORITY_HOURS, priority)) {
    throw new TicketError('invalid priority');
  }
  return priority;
}

module.exports = { TicketError, validatePriority, PRIORITY_HOURS };` },
    { path: 'backend/src/repositories/ticketRepository.js', kind: 'read', lang: 'js', content: `function createTicketRepository() {
  const tickets = [];
  let nextId = 1;
  return {
    add(d) {
      const t = { id: nextId++, priority: d.priority, createdAtMs: d.createdAtMs, status: d.status, resolvedMs: d.resolvedMs };
      tickets.push(t);
      return t;
    },
    find(id) { return tickets.find((t) => t.id === id); },
    all() { return tickets.slice(); },
  };
}

module.exports = { createTicketRepository };` },
    { path: 'backend/src/services/ticketService.js', kind: 'edit', lang: 'js',
      starter: `const { TicketError, validatePriority, PRIORITY_HOURS } = require('../models/ticket');

function slaDeadline(createdAtMs, priority) {
  const hours = PRIORITY_HOURS[priority];
  return createdAtMs + hours * 60 * 1000;
}

function isBreached(deadlineMs, resolvedMs) {
  return resolvedMs >= deadlineMs;
}

function createTicketService(repo) {
  return {
    slaDeadline: slaDeadline,
    addTicket(d) {
      validatePriority(d.priority);
      return repo.add({ priority: d.priority, createdAtMs: d.createdAtMs, status: 'open', resolvedMs: null });
    },
    getTicket(id) { return repo.find(id); },
    resolveTicket(id, resolvedMs) {
      const t = repo.find(id);
      if (!t) return null;
      const deadline = slaDeadline(t.createdAtMs, t.priority);
      t.status = 'resolved';
      return { breached: isBreached(deadline, resolvedMs) };
    },
  };
}

module.exports = { createTicketService, slaDeadline, isBreached };`,
      solution: `const { TicketError, validatePriority, PRIORITY_HOURS } = require('../models/ticket');

function slaDeadline(createdAtMs, priority) {
  const hours = PRIORITY_HOURS[priority];
  return createdAtMs + hours * 60 * 60 * 1000;
}

function isBreached(deadlineMs, resolvedMs) {
  return resolvedMs > deadlineMs;
}

function createTicketService(repo) {
  return {
    slaDeadline: slaDeadline,
    addTicket(d) {
      validatePriority(d.priority);
      return repo.add({ priority: d.priority, createdAtMs: d.createdAtMs, status: 'open', resolvedMs: null });
    },
    getTicket(id) { return repo.find(id); },
    resolveTicket(id, resolvedMs) {
      const t = repo.find(id);
      if (!t) return null;
      const deadline = slaDeadline(t.createdAtMs, t.priority);
      t.status = 'resolved';
      t.resolvedMs = resolvedMs;
      return { breached: isBreached(deadline, resolvedMs) };
    },
  };
}

module.exports = { createTicketService, slaDeadline, isBreached };` },
    { path: 'backend/src/controllers/ticketController.js', kind: 'edit', lang: 'js',
      starter: `function createTicketController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try { return ok(service.addTicket(body), 201); }
      catch (e) { return fail(500, e.message); }
    },
    get({ params }) { const t = service.getTicket(Number(params.id)); return t ? ok(t) : fail(404, 'ticket not found'); },
    sla({ params }) {
      const t = service.getTicket(Number(params.id));
      if (!t) return fail(404, 'ticket not found');
      return ok({ deadline: service.slaDeadline(t.createdAtMs, t.priority) });
    },
    resolve({ params, body }) {
      const r = service.resolveTicket(Number(params.id), body.resolvedMs);
      if (!r) return fail(404, 'ticket not found');
      return ok(r);
    },
  };
}

module.exports = { createTicketController };`,
      solution: `function createTicketController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try { return ok(service.addTicket(body), 201); }
      catch (e) { if (e.name === 'TicketError') return fail(400, e.message); return fail(500, e.message); }
    },
    get({ params }) { const t = service.getTicket(Number(params.id)); return t ? ok(t) : fail(404, 'ticket not found'); },
    sla({ params }) {
      const t = service.getTicket(Number(params.id));
      if (!t) return fail(404, 'ticket not found');
      return ok({ deadline: service.slaDeadline(t.createdAtMs, t.priority) });
    },
    resolve({ params, body }) {
      const r = service.resolveTicket(Number(params.id), body.resolvedMs);
      if (!r) return fail(404, 'ticket not found');
      return ok(r);
    },
  };
}

module.exports = { createTicketController };` },
    { path: 'backend/src/routes/ticketRoutes.js', kind: 'edit', lang: 'js',
      starter: `function ticketRoutes(c) {
  return [
    { method: 'POST', path: '/tickets', handler: c.create },
    { method: 'GET', path: '/tickets/:id', handler: c.get },
    { method: 'POST', path: '/tickets/:id/sla', handler: c.sla },
    { method: 'POST', path: '/tickets/:id/resolve', handler: c.resolve },
  ];
}

module.exports = { ticketRoutes };`,
      solution: `function ticketRoutes(c) {
  return [
    { method: 'POST', path: '/tickets', handler: c.create },
    { method: 'GET', path: '/tickets/:id', handler: c.get },
    { method: 'GET', path: '/tickets/:id/sla', handler: c.sla },
    { method: 'POST', path: '/tickets/:id/resolve', handler: c.resolve },
  ];
}

module.exports = { ticketRoutes };` },
    { path: 'backend/tests/sla.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');
const HOUR = 3600000;

function make(priority, createdAtMs) {
  const app = createApp();
  const t = app.handle('POST', '/tickets', { priority: priority, createdAtMs: createdAtMs }).body;
  return { app: app, t: t };
}

test('urgent deadline is created time plus 4 hours', () => {
  const s = make('urgent', 0);
  assertEqual(s.app.handle('GET', '/tickets/' + s.t.id + '/sla').body.deadline, 4 * HOUR);
});

test('high deadline is created time plus 8 hours', () => {
  const s = make('high', 0);
  assertEqual(s.app.handle('GET', '/tickets/' + s.t.id + '/sla').body.deadline, 8 * HOUR);
});

test('normal deadline is created time plus 24 hours', () => {
  const s = make('normal', 1000);
  assertEqual(s.app.handle('GET', '/tickets/' + s.t.id + '/sla').body.deadline, 1000 + 24 * HOUR);
});

test('low deadline is created time plus 72 hours', () => {
  const s = make('low', 0);
  assertEqual(s.app.handle('GET', '/tickets/' + s.t.id + '/sla').body.deadline, 72 * HOUR);
});

test('the sla route responds to GET (not 404)', () => {
  const s = make('normal', 0);
  assertEqual(s.app.handle('GET', '/tickets/' + s.t.id + '/sla').status, 200);
});

test('resolving after the deadline is a breach', () => {
  const s = make('normal', 0);
  const r = s.app.handle('POST', '/tickets/' + s.t.id + '/resolve', { resolvedMs: 24 * HOUR + 1 });
  assertEqual(r.status, 200);
  assertEqual(r.body.breached, true);
});

test('resolving before the deadline is not a breach', () => {
  const s = make('normal', 0);
  assertEqual(s.app.handle('POST', '/tickets/' + s.t.id + '/resolve', { resolvedMs: HOUR }).body.breached, false);
});

test('resolving exactly on the deadline is not a breach', () => {
  const s = make('normal', 0);
  assertEqual(s.app.handle('POST', '/tickets/' + s.t.id + '/resolve', { resolvedMs: 24 * HOUR }).body.breached, false);
});` },
    { path: 'backend/tests/tickets.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');
const HOUR = 3600000;

test('creates a ticket with 201 and an id', () => {
  const app = createApp();
  const r = app.handle('POST', '/tickets', { priority: 'high', createdAtMs: 0 });
  assertEqual(r.status, 201);
  assert(r.body.id != null, 'expected an id');
});

test('rejects an unknown priority with 400', () => {
  const app = createApp();
  assertEqual(app.handle('POST', '/tickets', { priority: 'whenever', createdAtMs: 0 }).status, 400);
});

test('accepts every known priority', () => {
  const app = createApp();
  ['urgent', 'high', 'normal', 'low'].forEach((p) => {
    assertEqual(app.handle('POST', '/tickets', { priority: p, createdAtMs: 0 }).status, 201);
  });
});

test('fetches a ticket by id', () => {
  const app = createApp();
  const t = app.handle('POST', '/tickets', { priority: 'low', createdAtMs: 5 }).body;
  const got = app.handle('GET', '/tickets/' + t.id);
  assertEqual(got.status, 200);
  assertEqual(got.body.priority, 'low');
});

test('resolve persists resolvedMs on the ticket', () => {
  const app = createApp();
  const t = app.handle('POST', '/tickets', { priority: 'normal', createdAtMs: 0 }).body;
  app.handle('POST', '/tickets/' + t.id + '/resolve', { resolvedMs: 5 * HOUR });
  assertEqual(app.handle('GET', '/tickets/' + t.id).body.resolvedMs, 5 * HOUR);
});

test('resolve returns 200', () => {
  const app = createApp();
  const t = app.handle('POST', '/tickets', { priority: 'normal', createdAtMs: 0 }).body;
  assertEqual(app.handle('POST', '/tickets/' + t.id + '/resolve', { resolvedMs: HOUR }).status, 200);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "help-desk-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    createTicket(data) { return transport('POST', '/ticket', data); },
    getTicket(id) { return transport('GET', '/tickets/' + id); },
    getSla(id) { return transport('GET', '/tickets/' + id + '/sla'); },
    resolveTicket(id, body) { return transport('POST', '/tickets/' + id + '/resolve'); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    createTicket(data) { return transport('POST', '/tickets', data); },
    getTicket(id) { return transport('GET', '/tickets/' + id); },
    getSla(id) { return transport('GET', '/tickets/' + id + '/sla'); },
    resolveTicket(id, body) { return transport('POST', '/tickets/' + id + '/resolve', body); },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatPriority(p) {
  return p;
}

function msToHours(ms) {
  return ms / (60 * 60 * 1000);
}

module.exports = { formatPriority, msToHours };`,
      solution: `function formatPriority(p) {
  return p.charAt(0).toUpperCase() + p.slice(1);
}

function msToHours(ms) {
  return ms / (60 * 60 * 1000);
}

module.exports = { formatPriority, msToHours };` },
    { path: 'frontend/src/store/ticketStore.js', kind: 'edit', lang: 'js',
      starter: `function selectBreachedCount(tickets) {
  return tickets.length;
}

module.exports = { selectBreachedCount };`,
      solution: `function selectBreachedCount(tickets) {
  return tickets.filter((t) => t.breached).length;
}

module.exports = { selectBreachedCount };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import TicketCard from './TicketCard';

export default function App({ transport }) {
  const client = createClient(transport);
  const [ticket, setTicket] = useState(null);

  const create = () => setTicket(client.createTicket({ priority: 'urgent', createdAtMs: Date.now() }).body);

  return (
    <div className="app">
      <h1>Help Desk</h1>
      <button onClick={create}>New ticket</button>
      {ticket && <TicketCard ticket={ticket} client={client} />}
    </div>
  );
}` },
    { path: 'frontend/src/components/TicketCard.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatPriority, msToHours } from '../lib/format';

export default function TicketCard({ ticket, client }) {
  const sla = client.getSla(ticket.id).body;
  return (
    <div className="ticket-card">
      <div className="priority">{formatPriority(ticket.priority)}</div>
      <div className="sla">{msToHours(sla.deadline - ticket.createdAtMs)} hours to resolve</div>
      <div className="status">{ticket.status}</div>
    </div>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatPriority, msToHours } = require('../src/lib/format');
const { selectBreachedCount } = require('../src/store/ticketStore');
const HOUR = 3600000;

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('createTicket hits the right route (201)', () => {
  assertEqual(client().createTicket({ priority: 'high', createdAtMs: 0 }).status, 201);
});

test('getSla hits the right route and returns the deadline', () => {
  const c = client();
  const t = c.createTicket({ priority: 'normal', createdAtMs: 0 }).body;
  const r = c.getSla(t.id);
  assertEqual(r.status, 200);
  assertEqual(r.body.deadline, 24 * HOUR);
});

test('resolveTicket sends the body so the breach is computed', () => {
  const c = client();
  const t = c.createTicket({ priority: 'normal', createdAtMs: 0 }).body;
  const r = c.resolveTicket(t.id, { resolvedMs: 24 * HOUR + 1 });
  assertEqual(r.status, 200);
  assertEqual(r.body.breached, true);
});

test('formatPriority capitalizes the label', () => {
  assertEqual(formatPriority('urgent'), 'Urgent');
});

test('msToHours converts milliseconds to hours', () => {
  assertEqual(msToHours(4 * HOUR), 4);
});

test('selectBreachedCount counts only breached tickets', () => {
  assertEqual(selectBreachedCount([{ breached: true }, { breached: false }, { breached: true }]), 2);
});` },
  ],
  ai: [
    'backend/src/models/ticket.js: validatePriority never rejects anything — an unknown priority should throw a TicketError.',
    'backend/src/models/ticket.js: the PRIORITY_HOURS table has the wrong number of hours for one priority — check it against the contract (urgent 4, high 8, normal 24, low 72).',
    'backend/src/services/ticketService.js: slaDeadline multiplies the hours into minutes, not hours — the ms conversion is missing a factor of 60.',
    'backend/src/services/ticketService.js: isBreached uses >= so a ticket resolved exactly on the deadline is flagged — only STRICTLY after the deadline is a breach.',
    'backend/src/services/ticketService.js: resolveTicket never writes resolvedMs onto the ticket, so the resolution time is lost.',
    'backend/src/controllers/ticketController.js: a TicketError from create is returned as 500 — a validation error should be a 400.',
    'backend/src/routes/ticketRoutes.js: the sla route is registered with the wrong HTTP method, so GET /tickets/:id/sla 404s.',
    'frontend/src/api/client.js: createTicket posts to the wrong path (/ticket), so the request 404s.',
    'frontend/src/api/client.js: resolveTicket forwards no body, so resolvedMs never reaches the backend.',
    'frontend/src/lib/format.js: formatPriority returns the label unchanged instead of capitalizing the first letter.',
    'frontend/src/store/ticketStore.js: selectBreachedCount returns the total number of tickets instead of only the breached ones.',
  ],
};
