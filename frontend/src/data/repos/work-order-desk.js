// Work Order Desk — full-stack bug-fix challenge (Express-style backend + React frontend).
// Authored for the in-browser CommonJS runtime + @test harness.

export default {
  id: 'work-order-desk',
  n: 0,
  emoji: '🛠️',
  title: 'Work Order Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A full-stack maintenance work-order app with role-based permissions: an Express-style backend (model, repository, service, controller, routes) and a React frontend (api client, lib, store). 11 bugs are planted across BOTH sides — the edit/assign permission rules, a mis-mapped permission status code, a wrong route method, and the client/format/store. Fix them all so every test passes; do not edit the tests.',
  readme: `# Work Order Desk (Full Stack)

A maintenance work-order desk with role-based permissions. Bugs are planted in BOTH
the backend and the frontend. Fix them all; do not edit the tests.

## Entities
  order { id, title, status, assignee }
  statuses: open, in_progress, done
  roles: manager, technician

## Backend — backend/
  src/app.js                                builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/order.js                       validateTitle / validateRole / validateStatus + OrderError
  src/repositories/orderRepository.js       in-memory orders (read-only)
  src/services/orderService.js              the permission RULES (canEdit, canAssign) + order operations
  src/controllers/orderController.js        maps results/errors to status codes
  src/routes/orderRoutes.js                 [{ method, path, handler }]

## Frontend — frontend/
  src/api/client.js                         createClient(transport)
  src/lib/format.js                         formatStatus display helper
  src/store/orderStore.js                   selectCounts (derived counts by status)

## HTTP contract
  POST  /orders            { title }            -> 201, a new order with status open
  GET   /orders/:id                             -> the order (404 if unknown)
  GET   /orders                                 -> list of all orders
  POST  /orders/:id/assign { role, assignee }   -> 200; 403 if the role is not a manager
  PATCH /orders/:id        { role, status?, title? } -> 200; 403 if the role may not edit

## rules
  canEdit(role, status): a manager may edit in ANY status; a technician may edit ONLY
    when status is in_progress; otherwise false.
  canAssign(role): ONLY a manager may assign.
  validate: a known role and a known status, else an OrderError (-> 400).
  A permission failure is a 403; a validation failure is a 400.`,
  tests: [
    'backend/tests/permissions.test.js',
    'backend/tests/orders.test.js',
    'frontend/tests/frontend.test.js',
  ],
  files: [
    // ───────────────────────── backend (read-only wiring) ─────────────────────
    {
      path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "work-order-desk-backend",
  "version": "1.0.0",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}`,
    },
    {
      path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createOrderRepository } = require('./repositories/orderRepository');
const { createOrderService } = require('./services/orderService');
const { createOrderController } = require('./controllers/orderController');
const { orderRoutes } = require('./routes/orderRoutes');

function createApp() {
  const repo = createOrderRepository();
  const service = createOrderService(repo);
  const controller = createOrderController(service);
  const routes = orderRoutes(controller);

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

module.exports = { createApp };`,
    },
    {
      path: 'backend/src/repositories/orderRepository.js', kind: 'read', lang: 'js', content: `function createOrderRepository() {
  const orders = [];
  let nextId = 1;
  return {
    addOrder(o) {
      const order = Object.assign({ id: nextId++ }, o);
      orders.push(order);
      return order;
    },
    findOrder(id) { return orders.find((o) => String(o.id) === String(id)); },
    allOrders() { return orders.slice(); },
    updateOrder(id, changes) {
      const order = orders.find((o) => String(o.id) === String(id));
      if (!order) return null;
      Object.assign(order, changes);
      return order;
    },
  };
}

module.exports = { createOrderRepository };`,
    },

    // ───────────────────────── backend (editable) ─────────────────────────────
    {
      path: 'backend/src/models/order.js', kind: 'edit', lang: 'js',
      starter: `class OrderError extends Error {
  constructor(message) { super(message); this.name = 'OrderError'; }
}

const ROLES = ['manager', 'technician'];
const STATUSES = ['open', 'in_progress'];

function validateRole(role) {
  if (!ROLES.includes(role)) throw new OrderError('unknown role: ' + role);
  return role;
}

function validateStatus(status) {
  if (!STATUSES.includes(status)) throw new OrderError('unknown status: ' + status);
  return status;
}

function validateTitle(title) {
  return title;
}

module.exports = { OrderError, ROLES, STATUSES, validateRole, validateStatus, validateTitle };`,
      solution: `class OrderError extends Error {
  constructor(message) { super(message); this.name = 'OrderError'; }
}

const ROLES = ['manager', 'technician'];
const STATUSES = ['open', 'in_progress', 'done'];

function validateRole(role) {
  if (!ROLES.includes(role)) throw new OrderError('unknown role: ' + role);
  return role;
}

function validateStatus(status) {
  if (!STATUSES.includes(status)) throw new OrderError('unknown status: ' + status);
  return status;
}

function validateTitle(title) {
  const t = typeof title === 'string' ? title.trim() : '';
  if (!t) throw new OrderError('title is required');
  return t;
}

module.exports = { OrderError, ROLES, STATUSES, validateRole, validateStatus, validateTitle };`,
    },
    {
      path: 'backend/src/services/orderService.js', kind: 'edit', lang: 'js',
      starter: `const { validateTitle, validateRole, validateStatus, OrderError } = require('../models/order');

class PermissionError extends Error {
  constructor(message) { super(message); this.name = 'PermissionError'; }
}

function canEdit(role, status) {
  if (role === 'manager') return true;
  if (role === 'technician') return status !== 'done';
  return false;
}

function canAssign(role) {
  return role === 'manager' || role === 'technician';
}

function createOrderService(repo) {
  return {
    canEdit: canEdit,
    canAssign: canAssign,
    addOrder(input) {
      const title = validateTitle(input.title);
      return repo.addOrder({ title: title, status: 'open', assignee: null });
    },
    getOrder(id) { return repo.findOrder(id); },
    list() { return repo.allOrders(); },
    assign(id, input) {
      const role = validateRole(input.role);
      if (!canAssign(role)) throw new PermissionError('only a manager may assign');
      const order = repo.findOrder(id);
      if (!order) throw new OrderError('order not found');
      return repo.updateOrder(id, { assignee: input.assignee });
    },
    patch(id, input) {
      const role = validateRole(input.role);
      const order = repo.findOrder(id);
      if (!order) throw new OrderError('order not found');
      if (!canEdit(role, order.status)) throw new PermissionError('not allowed to edit');
      const changes = {};
      if (input.title != null) changes.title = validateTitle(input.title);
      if (input.status != null) changes.status = validateStatus(input.status);
      return repo.updateOrder(id, changes);
    },
  };
}

module.exports = { createOrderService, PermissionError, canEdit, canAssign };`,
      solution: `const { validateTitle, validateRole, validateStatus, OrderError } = require('../models/order');

class PermissionError extends Error {
  constructor(message) { super(message); this.name = 'PermissionError'; }
}

function canEdit(role, status) {
  if (role === 'manager') return true;
  if (role === 'technician') return status === 'in_progress';
  return false;
}

function canAssign(role) {
  return role === 'manager';
}

function createOrderService(repo) {
  return {
    canEdit: canEdit,
    canAssign: canAssign,
    addOrder(input) {
      const title = validateTitle(input.title);
      return repo.addOrder({ title: title, status: 'open', assignee: null });
    },
    getOrder(id) { return repo.findOrder(id); },
    list() { return repo.allOrders(); },
    assign(id, input) {
      const role = validateRole(input.role);
      if (!canAssign(role)) throw new PermissionError('only a manager may assign');
      const order = repo.findOrder(id);
      if (!order) throw new OrderError('order not found');
      return repo.updateOrder(id, { assignee: input.assignee });
    },
    patch(id, input) {
      const role = validateRole(input.role);
      const order = repo.findOrder(id);
      if (!order) throw new OrderError('order not found');
      if (!canEdit(role, order.status)) throw new PermissionError('not allowed to edit');
      const changes = {};
      if (input.title != null) changes.title = validateTitle(input.title);
      if (input.status != null) changes.status = validateStatus(input.status);
      return repo.updateOrder(id, changes);
    },
  };
}

module.exports = { createOrderService, PermissionError, canEdit, canAssign };`,
    },
    {
      path: 'backend/src/controllers/orderController.js', kind: 'edit', lang: 'js',
      starter: `function createOrderController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try { return ok(service.addOrder(body)); }
      catch (e) { if (e.name === 'OrderError') return fail(400, e.message); return fail(500, e.message); }
    },
    get({ params }) {
      const order = service.getOrder(params.id);
      if (!order) return fail(404, 'not found');
      return ok(order);
    },
    assign({ params, body }) {
      try { return ok(service.assign(params.id, body)); }
      catch (e) { if (e.name === 'OrderError') return fail(400, e.message); return fail(500, e.message); }
    },
    patch({ params, body }) {
      try { return ok(service.patch(params.id, body)); }
      catch (e) { if (e.name === 'OrderError') return fail(400, e.message); return fail(500, e.message); }
    },
    list() { return ok(service.list()); },
  };
}

module.exports = { createOrderController };`,
      solution: `function createOrderController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  const map = (e) => {
    if (e.name === 'PermissionError') return fail(403, e.message);
    if (e.name === 'OrderError') return fail(400, e.message);
    return fail(500, e.message);
  };
  return {
    create({ body }) {
      try { return ok(service.addOrder(body), 201); }
      catch (e) { return map(e); }
    },
    get({ params }) {
      const order = service.getOrder(params.id);
      if (!order) return fail(404, 'not found');
      return ok(order);
    },
    assign({ params, body }) {
      try { return ok(service.assign(params.id, body)); }
      catch (e) { return map(e); }
    },
    patch({ params, body }) {
      try { return ok(service.patch(params.id, body)); }
      catch (e) { return map(e); }
    },
    list() { return ok(service.list()); },
  };
}

module.exports = { createOrderController };`,
    },
    {
      path: 'backend/src/routes/orderRoutes.js', kind: 'edit', lang: 'js',
      starter: `function orderRoutes(c) {
  return [
    { method: 'POST', path: '/orders', handler: c.create },
    { method: 'GET', path: '/orders', handler: c.list },
    { method: 'GET', path: '/orders/:id', handler: c.get },
    { method: 'POST', path: '/orders/:id/assign', handler: c.assign },
    { method: 'POST', path: '/orders/:id', handler: c.patch },
  ];
}

module.exports = { orderRoutes };`,
      solution: `function orderRoutes(c) {
  return [
    { method: 'POST', path: '/orders', handler: c.create },
    { method: 'GET', path: '/orders', handler: c.list },
    { method: 'GET', path: '/orders/:id', handler: c.get },
    { method: 'POST', path: '/orders/:id/assign', handler: c.assign },
    { method: 'PATCH', path: '/orders/:id', handler: c.patch },
  ];
}

module.exports = { orderRoutes };`,
    },

    // ───────────────────────── backend tests (read-only) ──────────────────────
    {
      path: 'backend/tests/permissions.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function seed() {
  const app = createApp();
  const order = app.handle('POST', '/orders', { title: 'Fix pump' }).body;
  return { app: app, order: order };
}

test('POST /orders creates an open order (201)', () => {
  const app = createApp();
  const res = app.handle('POST', '/orders', { title: 'Replace filter' });
  assertEqual(res.status, 201);
  assertEqual(res.body.status, 'open');
});

test('a manager may assign an order (200)', () => {
  const s = seed();
  const res = s.app.handle('POST', '/orders/' + s.order.id + '/assign', { role: 'manager', assignee: 'Sam' });
  assertEqual(res.status, 200);
  assertEqual(res.body.assignee, 'Sam');
});

test('a technician may NOT assign (403)', () => {
  const s = seed();
  const res = s.app.handle('POST', '/orders/' + s.order.id + '/assign', { role: 'technician', assignee: 'Sam' });
  assertEqual(res.status, 403);
});

test('a manager may edit an open order via PATCH (200)', () => {
  const s = seed();
  const res = s.app.handle('PATCH', '/orders/' + s.order.id, { role: 'manager', title: 'Fix the pump' });
  assertEqual(res.status, 200);
  assertEqual(res.body.title, 'Fix the pump');
});

test('a technician may NOT edit an open order (403)', () => {
  const s = seed();
  const res = s.app.handle('PATCH', '/orders/' + s.order.id, { role: 'technician', title: 'nope' });
  assertEqual(res.status, 403);
});

test('a technician MAY edit an in_progress order (200)', () => {
  const s = seed();
  s.app.handle('PATCH', '/orders/' + s.order.id, { role: 'manager', status: 'in_progress' });
  const res = s.app.handle('PATCH', '/orders/' + s.order.id, { role: 'technician', title: 'working' });
  assertEqual(res.status, 200);
  assertEqual(res.body.title, 'working');
});

test('a manager may move an order to done (200)', () => {
  const s = seed();
  const res = s.app.handle('PATCH', '/orders/' + s.order.id, { role: 'manager', status: 'done' });
  assertEqual(res.status, 200);
  assertEqual(res.body.status, 'done');
});`,
    },
    {
      path: 'backend/tests/orders.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

const valid = { title: 'Fix pump' };

test('a blank title is rejected with 400 (not 500)', () => {
  const res = createApp().handle('POST', '/orders', { title: '   ' });
  assertEqual(res.status, 400);
});

test('GET /orders/:id returns the order', () => {
  const app = createApp();
  const o = app.handle('POST', '/orders', valid).body;
  const res = app.handle('GET', '/orders/' + o.id);
  assertEqual(res.status, 200);
  assertEqual(res.body.title, 'Fix pump');
});

test('GET /orders/:id for an unknown id is 404', () => {
  assertEqual(createApp().handle('GET', '/orders/999').status, 404);
});

test('an unknown status is rejected with 400', () => {
  const app = createApp();
  const o = app.handle('POST', '/orders', valid).body;
  const res = app.handle('PATCH', '/orders/' + o.id, { role: 'manager', status: 'archived' });
  assertEqual(res.status, 400);
});

test('GET /orders lists all orders', () => {
  const app = createApp();
  app.handle('POST', '/orders', { title: 'A' });
  app.handle('POST', '/orders', { title: 'B' });
  assertEqual(app.handle('GET', '/orders').body.length, 2);
});`,
    },

    // ───────────────────────── frontend (editable) ────────────────────────────
    {
      path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "work-order-desk-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}`,
    },
    {
      path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    createOrder(data) { return transport('POST', '/orders', data); },
    getOrder(id) { return transport('GET', '/orders/' + id); },
    listOrders() { return transport('GET', '/orders'); },
    assign(id, data) { return transport('POST', '/orders/' + id + '/assign'); },
    updateOrder(id, data) { return transport('PUT', '/orders/' + id, data); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    createOrder(data) { return transport('POST', '/orders', data); },
    getOrder(id) { return transport('GET', '/orders/' + id); },
    listOrders() { return transport('GET', '/orders'); },
    assign(id, data) { return transport('POST', '/orders/' + id + '/assign', data); },
    updateOrder(id, data) { return transport('PATCH', '/orders/' + id, data); },
  };
}

module.exports = { createClient };`,
    },
    {
      path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatStatus(status) {
  const labels = { open: 'Open', done: 'Done' };
  return labels[status] || status;
}

module.exports = { formatStatus };`,
      solution: `function formatStatus(status) {
  const labels = { open: 'Open', in_progress: 'In Progress', done: 'Done' };
  return labels[status] || status;
}

module.exports = { formatStatus };`,
    },
    {
      path: 'frontend/src/store/orderStore.js', kind: 'edit', lang: 'js',
      starter: `function selectCounts(orders) {
  const counts = { open: 0, in_progress: 0, done: 0 };
  for (const o of orders) {
    const key = o.status === 'done' ? 'in_progress' : o.status;
    if (counts[key] != null) counts[key] += 1;
  }
  return counts;
}

module.exports = { selectCounts };`,
      solution: `function selectCounts(orders) {
  const counts = { open: 0, in_progress: 0, done: 0 };
  for (const o of orders) {
    if (counts[o.status] != null) counts[o.status] += 1;
  }
  return counts;
}

module.exports = { selectCounts };`,
    },

    // ───────────────────────── frontend reference UI (read-only) ──────────────
    {
      path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import OrderList from './OrderList';

export default function App({ transport }) {
  const client = createClient(transport);
  const [title, setTitle] = useState('');
  const [orders, setOrders] = useState([]);

  const refresh = () => setOrders(client.listOrders().body || []);
  const add = () => { client.createOrder({ title }); setTitle(''); refresh(); };

  return (
    <div className="app">
      <h1>Work Order Desk</h1>
      <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="New work order" />
      <button onClick={add}>Create</button>
      <OrderList orders={orders} client={client} onChange={refresh} />
    </div>
  );
}`,
    },
    {
      path: 'frontend/src/components/OrderList.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatStatus } from '../lib/format';
import { selectCounts } from '../store/orderStore';

export default function OrderList({ orders, client, onChange }) {
  const counts = selectCounts(orders);
  const start = (id) => { client.updateOrder(id, { role: 'manager', status: 'in_progress' }); onChange(); };

  return (
    <div className="orders">
      <div className="summary">
        open {counts.open} · in progress {counts.in_progress} · done {counts.done}
      </div>
      <ul>
        {orders.map((o) => (
          <li key={o.id}>
            <span className="title">{o.title}</span>
            <span className="status">{formatStatus(o.status)}</span>
            <span className="assignee">{o.assignee || 'unassigned'}</span>
            <button onClick={() => start(o.id)}>Start</button>
          </li>
        ))}
      </ul>
    </div>
  );
}`,
    },
    {
      path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatStatus } = require('../src/lib/format');
const { selectCounts } = require('../src/store/orderStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('createOrder hits POST /orders (201)', () => {
  assertEqual(client().createOrder({ title: 'Fix pump' }).status, 201);
});

test('updateOrder uses PATCH so the edit succeeds (200)', () => {
  const c = client();
  const o = c.createOrder({ title: 'Fix pump' }).body;
  const res = c.updateOrder(o.id, { role: 'manager', title: 'Fix the pump' });
  assertEqual(res.status, 200);
  assertEqual(res.body.title, 'Fix the pump');
});

test('assign forwards the body so the assignee reaches the backend', () => {
  const c = client();
  const o = c.createOrder({ title: 'Fix pump' }).body;
  const res = c.assign(o.id, { role: 'manager', assignee: 'Sam' });
  assertEqual(res.body.assignee, 'Sam');
});

test('formatStatus labels in_progress as In Progress', () => {
  assertEqual(formatStatus('in_progress'), 'In Progress');
});

test('selectCounts counts orders by status', () => {
  const counts = selectCounts([
    { status: 'open' }, { status: 'open' }, { status: 'in_progress' }, { status: 'done' },
  ]);
  assertEqual(counts, { open: 2, in_progress: 1, done: 1 });
});`,
    },
  ],
  ai: [
    'backend/src/models/order.js: the list of known statuses is missing one valid status, so validating that status is rejected instead of accepted.',
    'backend/src/models/order.js: the title validator does not require a non-empty, trimmed title, so a blank title is accepted.',
    'backend/src/services/orderService.js: canEdit lets a technician edit statuses other than in_progress.',
    'backend/src/services/orderService.js: canAssign permits a role that is not allowed to assign.',
    'backend/src/controllers/orderController.js: a permission failure is not mapped to its own status code and falls through to the generic 500.',
    'backend/src/controllers/orderController.js: creating an order does not return the created status code.',
    'backend/src/routes/orderRoutes.js: the edit route is registered under the wrong HTTP method, so the PATCH request never matches.',
    'frontend/src/api/client.js: updateOrder sends the wrong HTTP method for an edit.',
    'frontend/src/api/client.js: assign does not forward the request body to the transport.',
    'frontend/src/lib/format.js: one status has no display label and is shown raw instead of a readable label.',
    'frontend/src/store/orderStore.js: the counts selector attributes one status to the wrong bucket.',
  ],
};
