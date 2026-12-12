// Returns Desk — in-browser full-stack bug-fix challenge.
// Single default-exported repo object. Backend: hand-rolled Express-style router
// with repository/service/controller/routes. Frontend: client + format + store.
// 11 planted bugs across BOTH sides; solution is fully green, starter fails.

export default {
  id: 'returns-desk',
  n: 0,
  emoji: '📦',
  title: 'Returns Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A retailer returns desk: shoppers open a return, it moves through an approval workflow, and a refund (minus a restock fee for change-of-mind returns) is computed. The suite is red — 11 bugs are spread across BOTH the backend (validation, refund math, the transition table, status codes, a route method) and the frontend (client paths/body, money formatting, a store selector). Fix them all without touching the tests.',

  readme: `# Returns Desk (Full Stack)

An in-memory returns service plus a small React frontend.

## Entities
A return: { id, reason, items: [{ quantity, unit_price_cents }], status }.

## Backend files
- backend/src/app.js — router wiring (read-only).
- backend/src/repositories/returnRepository.js — in-memory store (read-only).
- backend/src/models/returnModel.js — input validation + ReturnError (fix).
- backend/src/services/returnService.js — refund math + transition rules (fix).
- backend/src/controllers/returnController.js — status-code mapping (fix).
- backend/src/routes/returnRoutes.js — route table (fix).

## Frontend files
- frontend/src/api/client.js — HTTP client (fix).
- frontend/src/lib/format.js — money formatting (fix).
- frontend/src/store/returnStore.js — derived selectors (fix).
- frontend/src/components/*.jsx — reference UI (read-only).

## HTTP contract
- POST /returns { reason, items } -> 201 with the created return; invalid input -> 400.
- GET /returns/:id -> 200 with the return; unknown id -> 404.
- POST /returns/:id/transition { to } -> 200 with the updated return; illegal transition -> 409.
- GET /returns -> 200 with the list of all returns.

## Rules
- refundTotal(items, reason): subtotal = sum(quantity * unit_price_cents).
  If reason is 'not_needed', withhold a restock fee of 10% of subtotal ROUNDED HALF UP
  (Math.round), refund = subtotal - fee. Otherwise refund = subtotal.
- canTransition(from, to): requested -> [approved, rejected, cancelled];
  approved -> [received, cancelled]; received -> [refunded];
  refunded / rejected / cancelled are terminal.
- Valid reasons: damaged, wrong_item, not_needed, defective. items must be non-empty.
  Otherwise a ReturnError is raised (mapped to 400).`,

  tests: [
    'backend/tests/returns-core.test.js',
    'backend/tests/returns-validation.test.js',
    'frontend/tests/frontend.test.js',
  ],

  files: [
    // ───────────────────────── backend: read-only wiring ─────────────────────
    {
      path: 'backend/package.json', kind: 'read', lang: 'json',
      content: `{
  "name": "returns-desk-backend",
  "version": "1.0.0",
  "private": true,
  "main": "src/app.js"
}`,
    },
    {
      path: 'backend/src/app.js', kind: 'read', lang: 'js',
      content: `const { createReturnRepository } = require('./repositories/returnRepository');
const { createReturnService } = require('./services/returnService');
const { createReturnController } = require('./controllers/returnController');
const { returnRoutes } = require('./routes/returnRoutes');

function createApp() {
  const repo = createReturnRepository();
  const service = createReturnService(repo);
  const controller = createReturnController(service);
  const routes = returnRoutes(controller);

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
      path: 'backend/src/repositories/returnRepository.js', kind: 'read', lang: 'js',
      content: `function createReturnRepository() {
  const rows = [];
  let nextId = 1;
  return {
    add(record) {
      const row = Object.assign({ id: nextId++ }, record);
      rows.push(row);
      return row;
    },
    find(id) {
      return rows.find(function (r) { return String(r.id) === String(id); }) || null;
    },
    all() {
      return rows.slice();
    },
  };
}

module.exports = { createReturnRepository };`,
    },

    // ───────────────────────── backend: editable logic ───────────────────────
    {
      path: 'backend/src/models/returnModel.js', kind: 'edit', lang: 'js',
      starter: `class ReturnError extends Error {
  constructor(message) { super(message); this.name = 'ReturnError'; }
}

// BUG: 'defective' is a valid reason per the spec but is missing here.
const VALID_REASONS = ['damaged', 'wrong_item', 'not_needed'];

function validateReturnInput(input) {
  const reason = input.reason;
  if (!VALID_REASONS.includes(reason)) throw new ReturnError('invalid reason');

  const items = input.items;
  // BUG: an empty array passes this check; emptiness is never rejected.
  if (!Array.isArray(items)) throw new ReturnError('items must be a non-empty array');

  for (const it of items) {
    if (!Number.isInteger(it.quantity) || it.quantity <= 0) {
      throw new ReturnError('quantity must be a positive integer');
    }
    if (!Number.isInteger(it.unit_price_cents) || it.unit_price_cents < 0) {
      throw new ReturnError('unit_price_cents must be a non-negative integer');
    }
  }

  return { reason: reason, items: items };
}

module.exports = { validateReturnInput, ReturnError, VALID_REASONS };`,
      solution: `class ReturnError extends Error {
  constructor(message) { super(message); this.name = 'ReturnError'; }
}

const VALID_REASONS = ['damaged', 'wrong_item', 'not_needed', 'defective'];

function validateReturnInput(input) {
  const reason = input.reason;
  if (!VALID_REASONS.includes(reason)) throw new ReturnError('invalid reason');

  const items = input.items;
  if (!Array.isArray(items) || items.length === 0) {
    throw new ReturnError('items must be a non-empty array');
  }

  for (const it of items) {
    if (!Number.isInteger(it.quantity) || it.quantity <= 0) {
      throw new ReturnError('quantity must be a positive integer');
    }
    if (!Number.isInteger(it.unit_price_cents) || it.unit_price_cents < 0) {
      throw new ReturnError('unit_price_cents must be a non-negative integer');
    }
  }

  return { reason: reason, items: items };
}

module.exports = { validateReturnInput, ReturnError, VALID_REASONS };`,
    },
    {
      path: 'backend/src/services/returnService.js', kind: 'edit', lang: 'js',
      starter: `const { validateReturnInput } = require('../models/returnModel');

class TransitionError extends Error {
  constructor(message) { super(message); this.name = 'TransitionError'; }
}

function refundTotal(items, reason) {
  const subtotal = items.reduce(function (sum, it) {
    return sum + it.quantity * it.unit_price_cents;
  }, 0);
  if (reason === 'not_needed') {
    // BUG: spec says round HALF UP (Math.round); this floors the fee.
    const fee = Math.floor(subtotal * 0.1);
    return subtotal - fee;
  }
  return subtotal;
}

const TRANSITIONS = {
  requested: ['approved', 'rejected', 'cancelled'],
  // BUG: approved should also be able to go to 'cancelled'.
  approved: ['received'],
  received: ['refunded'],
  refunded: [],
  rejected: [],
  cancelled: [],
};

function canTransition(from, to) {
  const allowed = TRANSITIONS[from] || [];
  return allowed.includes(to);
}

function createReturnService(repo) {
  return {
    refundTotal: refundTotal,
    canTransition: canTransition,
    create(input) {
      const clean = validateReturnInput(input);
      const refund_total_cents = refundTotal(clean.items, clean.reason);
      return repo.add({
        reason: clean.reason,
        items: clean.items,
        status: 'requested',
        refund_total_cents: refund_total_cents,
      });
    },
    get(id) {
      return repo.find(id);
    },
    list() {
      return repo.all();
    },
    transition(id, to) {
      const r = repo.find(id);
      if (!r) return null;
      if (!canTransition(r.status, to)) {
        throw new TransitionError('illegal transition ' + r.status + ' -> ' + to);
      }
      r.status = to;
      return r;
    },
  };
}

module.exports = { createReturnService, refundTotal, canTransition, TransitionError };`,
      solution: `const { validateReturnInput } = require('../models/returnModel');

class TransitionError extends Error {
  constructor(message) { super(message); this.name = 'TransitionError'; }
}

function refundTotal(items, reason) {
  const subtotal = items.reduce(function (sum, it) {
    return sum + it.quantity * it.unit_price_cents;
  }, 0);
  if (reason === 'not_needed') {
    const fee = Math.round(subtotal * 0.1);
    return subtotal - fee;
  }
  return subtotal;
}

const TRANSITIONS = {
  requested: ['approved', 'rejected', 'cancelled'],
  approved: ['received', 'cancelled'],
  received: ['refunded'],
  refunded: [],
  rejected: [],
  cancelled: [],
};

function canTransition(from, to) {
  const allowed = TRANSITIONS[from] || [];
  return allowed.includes(to);
}

function createReturnService(repo) {
  return {
    refundTotal: refundTotal,
    canTransition: canTransition,
    create(input) {
      const clean = validateReturnInput(input);
      const refund_total_cents = refundTotal(clean.items, clean.reason);
      return repo.add({
        reason: clean.reason,
        items: clean.items,
        status: 'requested',
        refund_total_cents: refund_total_cents,
      });
    },
    get(id) {
      return repo.find(id);
    },
    list() {
      return repo.all();
    },
    transition(id, to) {
      const r = repo.find(id);
      if (!r) return null;
      if (!canTransition(r.status, to)) {
        throw new TransitionError('illegal transition ' + r.status + ' -> ' + to);
      }
      r.status = to;
      return r;
    },
  };
}

module.exports = { createReturnService, refundTotal, canTransition, TransitionError };`,
    },
    {
      path: 'backend/src/controllers/returnController.js', kind: 'edit', lang: 'js',
      starter: `function createReturnController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try {
        return ok(service.create(body), 201);
      } catch (e) {
        // BUG: a ReturnError (bad input) should map to 400, not 500.
        return fail(500, e.message);
      }
    },
    get({ params }) {
      const r = service.get(params.id);
      if (!r) return fail(404, 'not found');
      return ok(r);
    },
    transition({ params, body }) {
      try {
        const r = service.transition(params.id, body.to);
        if (!r) return fail(404, 'not found');
        return ok(r);
      } catch (e) {
        if (e.name === 'ReturnError') return fail(400, e.message);
        // BUG: a TransitionError (illegal transition) should map to 409, not 500.
        return fail(500, e.message);
      }
    },
    list() {
      return ok(service.list());
    },
  };
}

module.exports = { createReturnController };`,
      solution: `function createReturnController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try {
        return ok(service.create(body), 201);
      } catch (e) {
        if (e.name === 'ReturnError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    get({ params }) {
      const r = service.get(params.id);
      if (!r) return fail(404, 'not found');
      return ok(r);
    },
    transition({ params, body }) {
      try {
        const r = service.transition(params.id, body.to);
        if (!r) return fail(404, 'not found');
        return ok(r);
      } catch (e) {
        if (e.name === 'ReturnError') return fail(400, e.message);
        if (e.name === 'TransitionError') return fail(409, e.message);
        return fail(500, e.message);
      }
    },
    list() {
      return ok(service.list());
    },
  };
}

module.exports = { createReturnController };`,
    },
    {
      path: 'backend/src/routes/returnRoutes.js', kind: 'edit', lang: 'js',
      starter: `function returnRoutes(controller) {
  return [
    { method: 'POST', path: '/returns', handler: controller.create },
    { method: 'GET', path: '/returns', handler: controller.list },
    { method: 'GET', path: '/returns/:id', handler: controller.get },
    // BUG: transitions are triggered with POST, but this is registered as PUT.
    { method: 'PUT', path: '/returns/:id/transition', handler: controller.transition },
  ];
}

module.exports = { returnRoutes };`,
      solution: `function returnRoutes(controller) {
  return [
    { method: 'POST', path: '/returns', handler: controller.create },
    { method: 'GET', path: '/returns', handler: controller.list },
    { method: 'GET', path: '/returns/:id', handler: controller.get },
    { method: 'POST', path: '/returns/:id/transition', handler: controller.transition },
  ];
}

module.exports = { returnRoutes };`,
    },

    // ───────────────────────── backend: tests (read-only) ────────────────────
    {
      path: 'backend/tests/returns-core.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function open(app, reason, items) {
  return app.handle('POST', '/returns', { reason: reason, items: items });
}

test('create return starts requested with full refund for damaged', () => {
  const app = createApp();
  const res = open(app, 'damaged', [{ quantity: 2, unit_price_cents: 500 }]);
  assertEqual(res.status, 201, 'status 201');
  assertEqual(res.body.status, 'requested', 'starts requested');
  assertEqual(res.body.refund_total_cents, 1000, 'full refund');
});

test('not_needed withholds a 10% restock fee rounded half up', () => {
  const app = createApp();
  // subtotal 999, fee = round(99.9) = 100, refund = 899
  const a = open(app, 'not_needed', [{ quantity: 3, unit_price_cents: 333 }]);
  assertEqual(a.body.refund_total_cents, 899, 'refund after rounded fee');
  // subtotal 5, fee = round(0.5) = 1, refund = 4
  const b = open(app, 'not_needed', [{ quantity: 1, unit_price_cents: 5 }]);
  assertEqual(b.body.refund_total_cents, 4, 'half rounds up');
});

test('full workflow requested -> approved -> received -> refunded', () => {
  const app = createApp();
  const id = open(app, 'damaged', [{ quantity: 1, unit_price_cents: 100 }]).body.id;
  assertEqual(app.handle('POST', '/returns/' + id + '/transition', { to: 'approved' }).status, 200, 'approve');
  assertEqual(app.handle('POST', '/returns/' + id + '/transition', { to: 'received' }).status, 200, 'receive');
  const r = app.handle('POST', '/returns/' + id + '/transition', { to: 'refunded' });
  assertEqual(r.status, 200, 'refund');
  assertEqual(r.body.status, 'refunded', 'status refunded');
});

test('approved can be cancelled', () => {
  const app = createApp();
  const id = open(app, 'damaged', [{ quantity: 1, unit_price_cents: 100 }]).body.id;
  app.handle('POST', '/returns/' + id + '/transition', { to: 'approved' });
  const res = app.handle('POST', '/returns/' + id + '/transition', { to: 'cancelled' });
  assertEqual(res.status, 200, 'approved -> cancelled allowed');
  assertEqual(res.body.status, 'cancelled', 'status cancelled');
});

test('an illegal transition returns 409', () => {
  const app = createApp();
  const id = open(app, 'damaged', [{ quantity: 1, unit_price_cents: 100 }]).body.id;
  const res = app.handle('POST', '/returns/' + id + '/transition', { to: 'refunded' });
  assertEqual(res.status, 409, 'requested -> refunded is illegal');
});`,
    },
    {
      path: 'backend/tests/returns-validation.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function open(app, reason, items) {
  return app.handle('POST', '/returns', { reason: reason, items: items });
}

test('an unknown reason is rejected with 400', () => {
  const app = createApp();
  const res = open(app, 'bored', [{ quantity: 1, unit_price_cents: 100 }]);
  assertEqual(res.status, 400, 'bad reason -> 400');
});

test('an empty items array is rejected with 400', () => {
  const app = createApp();
  const res = open(app, 'damaged', []);
  assertEqual(res.status, 400, 'empty items -> 400');
});

test('defective is accepted as a valid reason', () => {
  const app = createApp();
  const res = open(app, 'defective', [{ quantity: 1, unit_price_cents: 100 }]);
  assertEqual(res.status, 201, 'defective -> 201');
});

test('getting an unknown id returns 404', () => {
  const app = createApp();
  const res = app.handle('GET', '/returns/999');
  assertEqual(res.status, 404, 'unknown id -> 404');
});

test('list returns every created return', () => {
  const app = createApp();
  open(app, 'damaged', [{ quantity: 1, unit_price_cents: 100 }]);
  open(app, 'wrong_item', [{ quantity: 1, unit_price_cents: 200 }]);
  const res = app.handle('GET', '/returns');
  assertEqual(res.status, 200, 'list -> 200');
  assertEqual(res.body.length, 2, 'two returns');
});`,
    },

    // ───────────────────────── frontend: package + logic ─────────────────────
    {
      path: 'frontend/package.json', kind: 'read', lang: 'json',
      content: `{
  "name": "returns-desk-frontend",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "react": "^18.0.0"
  }
}`,
    },
    {
      path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    createReturn(input) {
      // BUG: the backend route is '/returns' (plural), not '/return'.
      return transport('POST', '/return', input);
    },
    getReturn(id) {
      return transport('GET', '/returns/' + id);
    },
    listReturns() {
      return transport('GET', '/returns');
    },
    transition(id, to) {
      // BUG: the { to } body is never sent, so the backend sees no target status.
      return transport('POST', '/returns/' + id + '/transition');
    },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    createReturn(input) {
      return transport('POST', '/returns', input);
    },
    getReturn(id) {
      return transport('GET', '/returns/' + id);
    },
    listReturns() {
      return transport('GET', '/returns');
    },
    transition(id, to) {
      return transport('POST', '/returns/' + id + '/transition', { to: to });
    },
  };
}

module.exports = { createClient };`,
    },
    {
      path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatCents(cents) {
  const sign = cents < 0 ? '-' : '';
  const abs = Math.abs(cents);
  const dollars = Math.floor(abs / 100);
  const rem = abs % 100;
  // BUG: the cents portion is not padded, so 5 renders as '.5' instead of '.05'.
  return sign + '$' + dollars + '.' + rem;
}

module.exports = { formatCents };`,
      solution: `function formatCents(cents) {
  const sign = cents < 0 ? '-' : '';
  const abs = Math.abs(cents);
  const dollars = Math.floor(abs / 100);
  const rem = abs % 100;
  const padded = rem < 10 ? '0' + rem : '' + rem;
  return sign + '$' + dollars + '.' + padded;
}

module.exports = { formatCents };`,
    },
    {
      path: 'frontend/src/store/returnStore.js', kind: 'edit', lang: 'js',
      starter: `function summarizeByStatus(returns) {
  const counts = {};
  for (const r of returns) {
    // BUG: the summary should group by status, not by reason.
    counts[r.reason] = (counts[r.reason] || 0) + 1;
  }
  return counts;
}

function totalRefundCents(returns) {
  return returns.reduce(function (sum, r) {
    return sum + (r.refund_total_cents || 0);
  }, 0);
}

module.exports = { summarizeByStatus, totalRefundCents };`,
      solution: `function summarizeByStatus(returns) {
  const counts = {};
  for (const r of returns) {
    counts[r.status] = (counts[r.status] || 0) + 1;
  }
  return counts;
}

function totalRefundCents(returns) {
  return returns.reduce(function (sum, r) {
    return sum + (r.refund_total_cents || 0);
  }, 0);
}

module.exports = { summarizeByStatus, totalRefundCents };`,
    },

    // ───────────────────────── frontend: reference UI ────────────────────────
    {
      path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx',
      content: `const React = require('react');
const { createClient } = require('../api/client');
const { formatCents } = require('../lib/format');
const { summarizeByStatus } = require('../store/returnStore');
const ReturnsList = require('./ReturnsList');

function App(props) {
  const client = createClient(props.transport);
  const returns = props.returns || [];
  const counts = summarizeByStatus(returns);
  return React.createElement(
    'div',
    { className: 'returns-desk' },
    React.createElement('h1', null, 'Returns Desk'),
    React.createElement('p', null, 'Open: ' + (counts.requested || 0)),
    React.createElement(ReturnsList, { returns: returns, format: formatCents })
  );
}

module.exports = App;`,
    },
    {
      path: 'frontend/src/components/ReturnsList.jsx', kind: 'read', lang: 'jsx',
      content: `const React = require('react');

function ReturnsList(props) {
  const format = props.format;
  const items = (props.returns || []).map(function (r) {
    return React.createElement(
      'li',
      { key: r.id },
      '#' + r.id + ' ' + r.reason + ' [' + r.status + '] ' + format(r.refund_total_cents)
    );
  });
  return React.createElement('ul', { className: 'returns-list' }, items);
}

module.exports = ReturnsList;`,
    },

    // ───────────────────────── frontend: tests (read-only) ───────────────────
    {
      path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatCents } = require('../src/lib/format');
const { summarizeByStatus, totalRefundCents } = require('../src/store/returnStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('client.createReturn posts to /returns and gets 201', () => {
  const c = client();
  const res = c.createReturn({ reason: 'damaged', items: [{ quantity: 1, unit_price_cents: 100 }] });
  assertEqual(res.status, 201, 'created via client');
  assertEqual(res.body.status, 'requested', 'requested');
});

test('client.transition sends the body and succeeds', () => {
  const c = client();
  const created = c.createReturn({ reason: 'damaged', items: [{ quantity: 1, unit_price_cents: 100 }] });
  const id = created.body.id;
  const res = c.transition(id, 'approved');
  assertEqual(res.status, 200, 'transition ok');
  assertEqual(res.body.status, 'approved', 'moved to approved');
});

test('formatCents pads the cents to two digits', () => {
  assertEqual(formatCents(5), '$0.05', 'single cent digit padded');
  assertEqual(formatCents(1205), '$12.05', 'dollars and cents');
  assertEqual(formatCents(100), '$1.00', 'whole dollar');
});

test('summarizeByStatus groups by status', () => {
  const returns = [
    { status: 'requested', reason: 'damaged' },
    { status: 'requested', reason: 'defective' },
    { status: 'approved', reason: 'wrong_item' },
  ];
  const counts = summarizeByStatus(returns);
  assertEqual(counts.requested, 2, 'two requested');
  assertEqual(counts.approved, 1, 'one approved');
});

test('totalRefundCents sums refund totals', () => {
  const returns = [
    { status: 'refunded', refund_total_cents: 500 },
    { status: 'refunded', refund_total_cents: 250 },
  ];
  assertEqual(totalRefundCents(returns), 750, 'summed refunds');
});`,
    },
  ],

  ai: [
    'backend/src/models/returnModel.js — one of the four reasons the spec calls valid is absent from the accepted set, so a legitimate return is turned away.',
    'backend/src/models/returnModel.js — the items check confirms it is an array but never rejects an empty one, so a return with no items slips through.',
    'backend/src/services/returnService.js — the restock fee for not_needed is not rounded the way the spec requires; it discards the fractional cent downward instead of rounding half up.',
    'backend/src/services/returnService.js — the transition table does not list every destination allowed out of approved.',
    'backend/src/controllers/returnController.js — when create catches a validation error it reports a server-error status instead of the client-error status the contract specifies.',
    'backend/src/controllers/returnController.js — the transition handler has no branch for an illegal-transition error, so it falls through to the generic server-error status rather than the conflict status.',
    'backend/src/routes/returnRoutes.js — the transition endpoint is registered under a method that does not match how it is called.',
    'frontend/src/api/client.js — createReturn targets a path that does not line up with the backend route.',
    'frontend/src/api/client.js — transition forwards no request body, so the target status never reaches the backend.',
    'frontend/src/lib/format.js — the cents portion is emitted without being padded to two digits.',
    'frontend/src/store/returnStore.js — the summary tallies returns by the wrong field rather than by status.',
  ],
};
