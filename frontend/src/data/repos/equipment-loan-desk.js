// Equipment Loan Desk — in-browser full-stack bug-fix challenge.
// Express-style backend (hand-rolled router) + React frontend. ~11 planted bugs
// across BOTH sides. The user edits source files in the IDE, runs the suite
// (it really executes via the repo engine), and an AI assistant gives per-file
// hints (never the exact fix).

export default {
  id: 'equipment-loan-desk',
  n: 0,
  emoji: '🎒',
  title: 'Equipment Loan Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A desk for lending out gear and charging late fees when it comes back past due. Borrowers open loans, and returns compute how many days late (rounding partial days up) and a per-day fee. The suite is failing: 11 bugs are spread across both the backend (validation, fee rules, status codes, routing) and the frontend (API client, money formatting, store selectors). Fix them all without touching the tests.',
  readme: `# Equipment Loan Desk (Full Stack)

A tiny in-memory gear-lending service plus a React front end.

## Backend files
- backend/src/app.js — createApp() + router (read-only).
- backend/src/repositories/loanRepository.js — in-memory data access (read-only).
- backend/src/models/loan.js — validation + LoanError (fix).
- backend/src/services/loanService.js — fee rules (fix).
- backend/src/controllers/loanController.js — handlers + status codes (fix).
- backend/src/routes/loanRoutes.js — route table (fix).

## Frontend files
- frontend/src/api/client.js — API client (fix).
- frontend/src/lib/format.js — money formatting (fix).
- frontend/src/store/loanStore.js — derived selectors (fix).
- frontend/src/components/*.jsx — reference UI (read-only, never executed).

## HTTP contract
- POST /loans { item, dueMs, perDayCents } -> 201 with the stored loan; invalid input -> 400.
- GET /loans/:id -> 200 the loan, or 404 if unknown.
- POST /loans/:id/return { returnedMs } -> 200 { daysLate, fee }, or 404 if unknown.
- GET /loans -> 200 list of all loans.

## rules
- DAY = 86400000 ms.
- daysLate(dueMs, returnedMs): 0 when returnedMs <= dueMs; otherwise round the partial day UP, i.e. Math.ceil((returnedMs - dueMs) / DAY).
- lateFee = daysLate * perDayCents.
- validate: perDayCents must be a positive integer; dueMs must be a number; item is a non-empty string. Otherwise throw LoanError (mapped to 400).
- formatCents(cents): dollars like '$1.50' (cents / 100, two decimals).
- store.totalOutstandingFees(loans): sum of fee over returned loans.
- store.countOverdue(loans, nowMs): count of not-yet-returned loans whose dueMs is before nowMs.`,
  tests: [
    'backend/tests/loans.test.js',
    'backend/tests/validation.test.js',
    'frontend/tests/frontend.test.js',
  ],
  files: [
    // ----------------------------------------------------------------- backend
    {
      path: 'backend/package.json',
      kind: 'read',
      lang: 'json',
      content: `{
  "name": "equipment-loan-desk-backend",
  "version": "1.0.0",
  "private": true,
  "main": "src/app.js"
}`,
    },
    {
      path: 'backend/src/app.js',
      kind: 'read',
      lang: 'js',
      content: `const { createLoanRepository } = require('./repositories/loanRepository');
const { createLoanService } = require('./services/loanService');
const { createLoanController } = require('./controllers/loanController');
const { loanRoutes } = require('./routes/loanRoutes');

function createApp() {
  const repo = createLoanRepository();
  const service = createLoanService(repo);
  const controller = createLoanController(service);
  const routes = loanRoutes(controller);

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
      path: 'backend/src/repositories/loanRepository.js',
      kind: 'read',
      lang: 'js',
      content: `function createLoanRepository() {
  const loans = [];
  let nextId = 1;
  return {
    add(data) {
      const loan = Object.assign({ id: nextId++ }, data);
      loans.push(loan);
      return loan;
    },
    find(id) {
      for (let i = 0; i < loans.length; i++) {
        if (String(loans[i].id) === String(id)) return loans[i];
      }
      return null;
    },
    all() {
      return loans.slice();
    },
  };
}

module.exports = { createLoanRepository };`,
    },
    {
      path: 'backend/src/models/loan.js',
      kind: 'edit',
      lang: 'js',
      starter: `class LoanError extends Error {
  constructor(message) {
    super(message);
    this.name = 'LoanError';
  }
}

function validateLoan(input) {
  const item = input.item;
  if (typeof item !== 'string' || item.trim() === '') {
    throw new LoanError('item is required');
  }

  const dueMs = input.dueMs;

  const perDayCents = input.perDayCents;

  return { item: item.trim(), dueMs: dueMs, perDayCents: perDayCents };
}

module.exports = { validateLoan, LoanError };`,
      solution: `class LoanError extends Error {
  constructor(message) {
    super(message);
    this.name = 'LoanError';
  }
}

function validateLoan(input) {
  const item = input.item;
  if (typeof item !== 'string' || item.trim() === '') {
    throw new LoanError('item is required');
  }

  const dueMs = input.dueMs;
  if (typeof dueMs !== 'number' || Number.isNaN(dueMs)) {
    throw new LoanError('dueMs must be a number');
  }

  const perDayCents = input.perDayCents;
  if (!Number.isInteger(perDayCents) || perDayCents <= 0) {
    throw new LoanError('perDayCents must be a positive integer');
  }

  return { item: item.trim(), dueMs: dueMs, perDayCents: perDayCents };
}

module.exports = { validateLoan, LoanError };`,
    },
    {
      path: 'backend/src/services/loanService.js',
      kind: 'edit',
      lang: 'js',
      starter: `const { validateLoan } = require('../models/loan');

const DAY = 86400000;

function daysLate(dueMs, returnedMs) {
  if (returnedMs <= dueMs) { return 0; }
  return Math.floor((returnedMs - dueMs) / DAY);
}

function lateFee(dueMs, returnedMs, perDayCents) {
  return daysLate(dueMs, returnedMs) + perDayCents;
}

function createLoanService(repo) {
  return {
    addLoan(input) {
      const clean = validateLoan(input);
      return repo.add({
        item: clean.item,
        dueMs: clean.dueMs,
        perDayCents: clean.perDayCents,
        returnedMs: null,
        status: 'open',
      });
    },
    getLoan(id) {
      return repo.find(id);
    },
    listLoans() {
      return repo.all();
    },
    returnLoan(id, returnedMs) {
      const loan = repo.find(id);
      if (!loan) { return null; }
      loan.returnedMs = returnedMs;
      loan.status = 'returned';
      const d = daysLate(loan.dueMs, returnedMs);
      const fee = lateFee(loan.dueMs, returnedMs, loan.perDayCents);
      return { daysLate: d, fee: fee };
    },
  };
}

module.exports = { createLoanService, daysLate, lateFee, DAY };`,
      solution: `const { validateLoan } = require('../models/loan');

const DAY = 86400000;

function daysLate(dueMs, returnedMs) {
  if (returnedMs <= dueMs) { return 0; }
  return Math.ceil((returnedMs - dueMs) / DAY);
}

function lateFee(dueMs, returnedMs, perDayCents) {
  return daysLate(dueMs, returnedMs) * perDayCents;
}

function createLoanService(repo) {
  return {
    addLoan(input) {
      const clean = validateLoan(input);
      return repo.add({
        item: clean.item,
        dueMs: clean.dueMs,
        perDayCents: clean.perDayCents,
        returnedMs: null,
        status: 'open',
      });
    },
    getLoan(id) {
      return repo.find(id);
    },
    listLoans() {
      return repo.all();
    },
    returnLoan(id, returnedMs) {
      const loan = repo.find(id);
      if (!loan) { return null; }
      loan.returnedMs = returnedMs;
      loan.status = 'returned';
      const d = daysLate(loan.dueMs, returnedMs);
      const fee = lateFee(loan.dueMs, returnedMs, loan.perDayCents);
      return { daysLate: d, fee: fee };
    },
  };
}

module.exports = { createLoanService, daysLate, lateFee, DAY };`,
    },
    {
      path: 'backend/src/controllers/loanController.js',
      kind: 'edit',
      lang: 'js',
      starter: `function createLoanController(service) {
  const ok = function (body, status) { return { status: status || 200, body: body }; };
  const fail = function (status, error) { return { status: status, body: { error: error } }; };
  return {
    create: function (req) {
      try {
        return ok(service.addLoan(req.body), 201);
      } catch (e) {
        if (e.name === 'ValidationError') { return fail(400, e.message); }
        return fail(500, e.message);
      }
    },
    getOne: function (req) {
      const loan = service.getLoan(req.params.id);
      if (!loan) { return fail(404, 'not found'); }
      return ok(loan);
    },
    returnItem: function (req) {
      const result = service.returnLoan(req.params.id, req.body.returnedMs);
      if (!result) { return fail(404, 'not found'); }
      return ok(result);
    },
    list: function (req) {
      return ok(service.listLoans());
    },
  };
}

module.exports = { createLoanController };`,
      solution: `function createLoanController(service) {
  const ok = function (body, status) { return { status: status || 200, body: body }; };
  const fail = function (status, error) { return { status: status, body: { error: error } }; };
  return {
    create: function (req) {
      try {
        return ok(service.addLoan(req.body), 201);
      } catch (e) {
        if (e.name === 'LoanError') { return fail(400, e.message); }
        return fail(500, e.message);
      }
    },
    getOne: function (req) {
      const loan = service.getLoan(req.params.id);
      if (!loan) { return fail(404, 'not found'); }
      return ok(loan);
    },
    returnItem: function (req) {
      const result = service.returnLoan(req.params.id, req.body.returnedMs);
      if (!result) { return fail(404, 'not found'); }
      return ok(result);
    },
    list: function (req) {
      return ok(service.listLoans());
    },
  };
}

module.exports = { createLoanController };`,
    },
    {
      path: 'backend/src/routes/loanRoutes.js',
      kind: 'edit',
      lang: 'js',
      starter: `function loanRoutes(controller) {
  return [
    { method: 'POST', path: '/loans', handler: controller.create },
    { method: 'GET', path: '/loans', handler: controller.list },
    { method: 'GET', path: '/loans/:id', handler: controller.getOne },
    { method: 'GET', path: '/loans/:id/return', handler: controller.returnItem },
  ];
}

module.exports = { loanRoutes };`,
      solution: `function loanRoutes(controller) {
  return [
    { method: 'POST', path: '/loans', handler: controller.create },
    { method: 'GET', path: '/loans', handler: controller.list },
    { method: 'GET', path: '/loans/:id', handler: controller.getOne },
    { method: 'POST', path: '/loans/:id/return', handler: controller.returnItem },
  ];
}

module.exports = { loanRoutes };`,
    },
    {
      path: 'backend/tests/loans.test.js',
      kind: 'read',
      lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function create(app, data) {
  return app.handle('POST', '/loans', data);
}

test('creates a loan with 201', function () {
  const app = createApp();
  const res = create(app, { item: 'drill', dueMs: 1000, perDayCents: 50 });
  assertEqual(res.status, 201, 'should be 201');
  assert(res.body.id != null, 'should have an id');
});

test('on-time return has zero fee', function () {
  const app = createApp();
  const c = create(app, { item: 'drill', dueMs: 10000, perDayCents: 50 });
  const res = app.handle('POST', '/loans/' + c.body.id + '/return', { returnedMs: 5000 });
  assertEqual(res.status, 200, 'should be 200');
  assertEqual(res.body, { daysLate: 0, fee: 0 }, 'no fee when returned on time');
});

test('partial day late rounds up', function () {
  const app = createApp();
  const due = 1000000;
  const c = create(app, { item: 'drill', dueMs: due, perDayCents: 50 });
  const returnedMs = due + 86400000 + 1;
  const res = app.handle('POST', '/loans/' + c.body.id + '/return', { returnedMs: returnedMs });
  assertEqual(res.body, { daysLate: 2, fee: 100 }, 'a partial second day rounds up to 2');
});

test('whole days late charge per day', function () {
  const app = createApp();
  const c = create(app, { item: 'camera', dueMs: 0, perDayCents: 50 });
  const returnedMs = 3 * 86400000;
  const res = app.handle('POST', '/loans/' + c.body.id + '/return', { returnedMs: returnedMs });
  assertEqual(res.body, { daysLate: 3, fee: 150 }, 'three days late is 3 * 50 cents');
});

test('the return endpoint is POST', function () {
  const app = createApp();
  const c = create(app, { item: 'drill', dueMs: 0, perDayCents: 50 });
  const res = app.handle('POST', '/loans/' + c.body.id + '/return', { returnedMs: 86400000 });
  assertEqual(res.status, 200, 'POST to the return endpoint should work');
});

test('get and list loans', function () {
  const app = createApp();
  const c = create(app, { item: 'drill', dueMs: 0, perDayCents: 50 });
  const one = app.handle('GET', '/loans/' + c.body.id, null);
  assertEqual(one.status, 200, 'get should be 200');
  assertEqual(one.body.item, 'drill', 'item matches');
  const list = app.handle('GET', '/loans', null);
  assertEqual(list.body.length, 1, 'one loan in the list');
});`,
    },
    {
      path: 'backend/tests/validation.test.js',
      kind: 'read',
      lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

test('missing item is rejected with 400', function () {
  const app = createApp();
  const res = app.handle('POST', '/loans', { dueMs: 1000, perDayCents: 50 });
  assertEqual(res.status, 400, 'missing item should be 400');
});

test('non-number dueMs is rejected with 400', function () {
  const app = createApp();
  const res = app.handle('POST', '/loans', { item: 'drill', dueMs: 'soon', perDayCents: 50 });
  assertEqual(res.status, 400, 'bad dueMs should be 400');
});

test('zero perDayCents is rejected with 400', function () {
  const app = createApp();
  const res = app.handle('POST', '/loans', { item: 'drill', dueMs: 1000, perDayCents: 0 });
  assertEqual(res.status, 400, 'a zero rate should be 400');
});

test('fractional perDayCents is rejected with 400', function () {
  const app = createApp();
  const res = app.handle('POST', '/loans', { item: 'drill', dueMs: 1000, perDayCents: 2.5 });
  assertEqual(res.status, 400, 'a fractional rate should be 400');
});

test('a valid loan is accepted with 201', function () {
  const app = createApp();
  const res = app.handle('POST', '/loans', { item: 'drill', dueMs: 1000, perDayCents: 50 });
  assertEqual(res.status, 201, 'a valid loan should be 201');
});

test('unknown loan returns 404', function () {
  const app = createApp();
  const res = app.handle('GET', '/loans/999', null);
  assertEqual(res.status, 404, 'unknown loan should be 404');
});`,
    },
    // ---------------------------------------------------------------- frontend
    {
      path: 'frontend/package.json',
      kind: 'read',
      lang: 'json',
      content: `{
  "name": "equipment-loan-desk-frontend",
  "version": "1.0.0",
  "private": true
}`,
    },
    {
      path: 'frontend/src/api/client.js',
      kind: 'edit',
      lang: 'js',
      starter: `function createClient(transport) {
  return {
    createLoan: function (data) {
      return transport('POST', '/loan', data);
    },
    getLoan: function (id) {
      return transport('GET', '/loans/' + id, null);
    },
    returnLoan: function (id, returnedMs) {
      return transport('POST', '/loans/' + id + '/return', null);
    },
    listLoans: function () {
      return transport('GET', '/loans', null);
    },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    createLoan: function (data) {
      return transport('POST', '/loans', data);
    },
    getLoan: function (id) {
      return transport('GET', '/loans/' + id, null);
    },
    returnLoan: function (id, returnedMs) {
      return transport('POST', '/loans/' + id + '/return', { returnedMs: returnedMs });
    },
    listLoans: function () {
      return transport('GET', '/loans', null);
    },
  };
}

module.exports = { createClient };`,
    },
    {
      path: 'frontend/src/lib/format.js',
      kind: 'edit',
      lang: 'js',
      starter: `function formatCents(cents) {
  return '$' + (cents / 10).toFixed(2);
}

module.exports = { formatCents };`,
      solution: `function formatCents(cents) {
  return '$' + (cents / 100).toFixed(2);
}

module.exports = { formatCents };`,
    },
    {
      path: 'frontend/src/store/loanStore.js',
      kind: 'edit',
      lang: 'js',
      starter: `function totalOutstandingFees(loans) {
  var total = 0;
  for (var i = 0; i < loans.length; i++) {
    if (loans[i].status === 'returned') {
      total += loans[i].perDayCents;
    }
  }
  return total;
}

function countOverdue(loans, nowMs) {
  var count = 0;
  for (var i = 0; i < loans.length; i++) {
    if (loans[i].dueMs < nowMs) {
      count += 1;
    }
  }
  return count;
}

module.exports = { totalOutstandingFees, countOverdue };`,
      solution: `function totalOutstandingFees(loans) {
  var total = 0;
  for (var i = 0; i < loans.length; i++) {
    if (loans[i].status === 'returned') {
      total += loans[i].fee;
    }
  }
  return total;
}

function countOverdue(loans, nowMs) {
  var count = 0;
  for (var i = 0; i < loans.length; i++) {
    if (loans[i].status !== 'returned' && loans[i].dueMs < nowMs) {
      count += 1;
    }
  }
  return count;
}

module.exports = { totalOutstandingFees, countOverdue };`,
    },
    {
      path: 'frontend/src/components/App.jsx',
      kind: 'read',
      lang: 'jsx',
      content: `import React, { useState, useEffect } from 'react';
import { createClient } from '../api/client';
import { formatCents } from '../lib/format';
import { totalOutstandingFees, countOverdue } from '../store/loanStore';
import { LoanList } from './LoanList';

export function App({ transport }) {
  const client = createClient(transport);
  const [loans, setLoans] = useState([]);

  function refresh() {
    const res = client.listLoans();
    setLoans(res.body || []);
  }

  useEffect(function () { refresh(); }, []);

  const outstanding = totalOutstandingFees(loans);
  const overdue = countOverdue(loans, Date.now());

  return (
    <div className="loan-desk">
      <header>
        <h1>Equipment Loan Desk</h1>
        <div className="stats">
          <span className="stat">Outstanding fees: {formatCents(outstanding)}</span>
          <span className="stat">Overdue: {overdue}</span>
        </div>
      </header>
      <LoanList loans={loans} onReturn={function (id, ms) { client.returnLoan(id, ms); refresh(); }} />
    </div>
  );
}

export default App;`,
    },
    {
      path: 'frontend/src/components/LoanList.jsx',
      kind: 'read',
      lang: 'jsx',
      content: `import React from 'react';
import { formatCents } from '../lib/format';

export function LoanList({ loans, onReturn }) {
  if (!loans || loans.length === 0) {
    return <p className="empty">No loans yet.</p>;
  }
  return (
    <table className="loans">
      <thead>
        <tr><th>Item</th><th>Status</th><th>Rate</th><th></th></tr>
      </thead>
      <tbody>
        {loans.map(function (loan) {
          return (
            <tr key={loan.id}>
              <td>{loan.item}</td>
              <td>{loan.status}</td>
              <td>{formatCents(loan.perDayCents)}/day</td>
              <td>
                {loan.status !== 'returned'
                  ? <button onClick={function () { onReturn(loan.id, Date.now()); }}>Return</button>
                  : null}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

export default LoanList;`,
    },
    {
      path: 'frontend/tests/frontend.test.js',
      kind: 'read',
      lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatCents } = require('../src/lib/format');
const { totalOutstandingFees, countOverdue } = require('../src/store/loanStore');

function setup() {
  const app = createApp();
  const client = createClient(function (method, path, body) {
    return app.handle(method, path, body);
  });
  return { app: app, client: client };
}

test('client.createLoan posts to /loans', function () {
  const s = setup();
  const res = s.client.createLoan({ item: 'drill', dueMs: 1000, perDayCents: 50 });
  assertEqual(res.status, 201, 'createLoan should hit POST /loans');
});

test('client.returnLoan sends the returnedMs body', function () {
  const s = setup();
  const created = s.app.handle('POST', '/loans', { item: 'drill', dueMs: 0, perDayCents: 100 });
  const id = created.body.id;
  const res = s.client.returnLoan(id, 86400000);
  assertEqual(res.body, { daysLate: 1, fee: 100 }, 'returnLoan must forward returnedMs');
});

test('client.getLoan and listLoans use correct paths', function () {
  const s = setup();
  const created = s.app.handle('POST', '/loans', { item: 'camera', dueMs: 0, perDayCents: 50 });
  const one = s.client.getLoan(created.body.id);
  assertEqual(one.body.item, 'camera', 'getLoan returns the loan');
  const list = s.client.listLoans();
  assertEqual(list.body.length, 1, 'listLoans returns all loans');
});

test('formatCents renders dollars', function () {
  assertEqual(formatCents(150), '$1.50', '150 cents is $1.50');
  assertEqual(formatCents(0), '$0.00', '0 cents is $0.00');
});

test('totalOutstandingFees sums returned-loan fees', function () {
  const loans = [
    { id: 1, status: 'returned', fee: 150, perDayCents: 50 },
    { id: 2, status: 'returned', fee: 300, perDayCents: 100 },
    { id: 3, status: 'open', fee: 0, perDayCents: 50 },
  ];
  assertEqual(totalOutstandingFees(loans), 450, 'sum of returned fees');
});

test('countOverdue counts only open loans past due', function () {
  const now = 5000;
  const loans = [
    { id: 1, status: 'open', dueMs: 1000 },
    { id: 2, status: 'returned', dueMs: 2000 },
    { id: 3, status: 'open', dueMs: 9000 },
  ];
  assertEqual(countOverdue(loans, now), 1, 'only the open, past-due loan counts');
});`,
    },
  ],
  ai: [
    'backend/src/models/loan.js — perDayCents is stored without checking that it is a positive integer, so invalid rates slip through.',
    'backend/src/models/loan.js — dueMs is never checked to be a number before the loan is accepted.',
    'backend/src/services/loanService.js — daysLate rounds the partial day in the wrong direction, so a part-day of lateness is undercounted.',
    'backend/src/services/loanService.js — lateFee combines the number of days and the per-day rate with the wrong arithmetic operation.',
    'backend/src/controllers/loanController.js — the create handler checks for the wrong error name, so domain validation errors miss the 400 branch and fall through.',
    'backend/src/routes/loanRoutes.js — the return endpoint is registered under the wrong HTTP method.',
    'frontend/src/api/client.js — createLoan sends to the wrong path.',
    'frontend/src/api/client.js — returnLoan does not forward the returnedMs payload to the transport.',
    'frontend/src/lib/format.js — formatCents scales the cents value by the wrong factor.',
    'frontend/src/store/loanStore.js — totalOutstandingFees adds the wrong field from each returned loan.',
    'frontend/src/store/loanStore.js — countOverdue does not exclude loans that have already been returned.',
  ],
};
