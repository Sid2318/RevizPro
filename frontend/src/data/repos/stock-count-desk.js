// Stock Count Desk — in-browser full-stack bug-fix challenge.
// Warehouse cycle counts: open a count session, add counted lines, submit, then
// approve (which applies the counts to stock levels). ~11 bugs across backend
// (validation, service rules, controller status codes, routes) and frontend
// (client paths/body, a format helper, a store selector).

export default {
  id: 'stock-count-desk',
  n: 0,
  emoji: '📊',
  title: 'Stock Count Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A warehouse cycle-count desk: open a count session for a location, add counted lines, submit it, then approve it to apply counts to stock. The suite is failing — 11 bugs are spread across BOTH the backend (model validation, service shortage rules, controller status codes, routes) and the frontend (API client, a format helper, a store selector). Fix them all without touching the tests.',
  readme:
    '# Stock Count Desk (Full Stack)\n\n' +
    'An in-memory warehouse cycle-count service plus a small React front end.\n\n' +
    '## Entities\n' +
    '- session: { id, location, status, lines: [{ productId, expected, counted }] }\n' +
    '- status is one of: open -> submitted -> approved.\n\n' +
    '## Backend files\n' +
    '- src/app.js, src/repositories/sessionRepository.js — wiring / data access (read-only).\n' +
    '- src/models/session.js — line validation + CountError / WorkflowError (fix).\n' +
    '- src/services/sessionService.js — shortage rules + workflow (fix).\n' +
    '- src/controllers/sessionController.js — status-code mapping (fix).\n' +
    '- src/routes/sessionRoutes.js — route table (fix).\n' +
    '- tests/ — the suite (read-only).\n\n' +
    '## Frontend files\n' +
    '- src/api/client.js — HTTP client (fix).\n' +
    '- src/lib/format.js — display formatting (fix).\n' +
    '- src/store/sessionStore.js — derived selector (fix).\n' +
    '- src/components/*.jsx — reference UI (read-only).\n\n' +
    '## HTTP contract\n' +
    '- POST /sessions { location } -> 201 the new open session.\n' +
    '- POST /sessions/:id/lines { productId, expected, counted } -> 201; invalid line -> 400.\n' +
    '- POST /sessions/:id/submit -> 200 session now submitted.\n' +
    '- POST /sessions/:id/approve -> 200 session now approved; 409 if not submitted.\n' +
    '- GET /sessions/:id -> 200 the session.\n' +
    '- GET /sessions/:id/shortage -> 200 { total }.\n\n' +
    '## Rules\n' +
    '- lineShortage(expected, counted): a SHORTAGE only -> expected > counted ? expected - counted : 0.\n' +
    '  An overage (counted > expected) contributes 0. Never negative.\n' +
    '- totalShortage(lines): the sum of lineShortage over all lines.\n' +
    '- counted must be an integer >= 0, else a CountError (mapped to 400).\n' +
    '- Workflow: open -> submit -> approve. Approving a session that is not submitted is a 409.\n' +
    '  Approving applies each line counted value to the stock level for its product.',

  tests: [
    'backend/tests/sessions.test.js',
    'backend/tests/shortage.test.js',
    'frontend/tests/frontend.test.js',
  ],

  files: [
    // ───────────────────────── backend: read-only wiring ─────────────────────
    {
      path: 'backend/package.json', kind: 'read', lang: 'json',
      content: '{\n' +
        '  "name": "stock-count-desk-backend",\n' +
        '  "version": "1.0.0",\n' +
        '  "private": true,\n' +
        '  "main": "src/app.js"\n' +
        '}',
    },
    {
      path: 'backend/src/app.js', kind: 'read', lang: 'js',
      content:
        "const { createSessionRepository } = require('./repositories/sessionRepository');\n" +
        "const { createSessionService } = require('./services/sessionService');\n" +
        "const { createSessionController } = require('./controllers/sessionController');\n" +
        "const { sessionRoutes } = require('./routes/sessionRoutes');\n" +
        '\n' +
        'function createApp() {\n' +
        '  const repo = createSessionRepository();\n' +
        '  const service = createSessionService(repo);\n' +
        '  const controller = createSessionController(service);\n' +
        '  const routes = sessionRoutes(controller);\n' +
        '\n' +
        '  function match(method, path) {\n' +
        '    for (const r of routes) {\n' +
        '      if (r.method !== method) continue;\n' +
        "      const rp = r.path.split('/');\n" +
        "      const pp = path.split('/');\n" +
        '      if (rp.length !== pp.length) continue;\n' +
        '      const params = {};\n' +
        '      let ok = true;\n' +
        '      for (let i = 0; i < rp.length; i++) {\n' +
        "        if (rp[i].charAt(0) === ':') params[rp[i].slice(1)] = pp[i];\n" +
        '        else if (rp[i] !== pp[i]) { ok = false; break; }\n' +
        '      }\n' +
        '      if (ok) return { handler: r.handler, params };\n' +
        '    }\n' +
        '    return null;\n' +
        '  }\n' +
        '\n' +
        '  function handle(method, path, body) {\n' +
        '    const m = match(method, path);\n' +
        "    if (!m) return { status: 404, body: { error: 'not found' } };\n" +
        '    return m.handler({ params: m.params, body: body || {} });\n' +
        '  }\n' +
        '\n' +
        '  return { handle };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createApp };',
    },
    {
      path: 'backend/src/repositories/sessionRepository.js', kind: 'read', lang: 'js',
      content:
        'function createSessionRepository() {\n' +
        '  const sessions = [];\n' +
        '  const stock = {};\n' +
        '  let nextId = 1;\n' +
        '  return {\n' +
        '    create(location) {\n' +
        "      const s = { id: String(nextId++), location, status: 'open', lines: [] };\n" +
        '      sessions.push(s);\n' +
        '      return s;\n' +
        '    },\n' +
        '    find(id) { return sessions.find(function (s) { return s.id === id; }); },\n' +
        '    all() { return sessions.slice(); },\n' +
        '    setStock(productId, qty) { stock[productId] = qty; },\n' +
        '    getStock(productId) { return stock[productId] || 0; },\n' +
        '  };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createSessionRepository };',
    },

    // ───────────────────────── backend: editable logic ───────────────────────
    {
      path: 'backend/src/models/session.js', kind: 'edit', lang: 'js',
      starter:
        'function CountError(message) { this.name = \'CountError\'; this.message = message; }\n' +
        'CountError.prototype = Object.create(Error.prototype);\n' +
        '\n' +
        'function WorkflowError(message) { this.name = \'WorkflowError\'; this.message = message; }\n' +
        'WorkflowError.prototype = Object.create(Error.prototype);\n' +
        '\n' +
        'function validateLine(line) {\n' +
        "  if (!line || typeof line.productId !== 'string' || line.productId.trim() === '') {\n" +
        "    throw new CountError('productId is required');\n" +
        '  }\n' +
        '  if (!Number.isInteger(line.expected) || line.expected < 0) {\n' +
        "    throw new CountError('expected must be a non-negative integer');\n" +
        '  }\n' +
        '  // BUG: a loose type test accepts fractional counts like 3.5\n' +
        "  if (typeof line.counted !== 'number') {\n" +
        "    throw new CountError('counted must be a number');\n" +
        '  }\n' +
        '  // BUG: counted is never checked for being negative\n' +
        '  return { productId: line.productId, expected: line.expected, counted: line.counted };\n' +
        '}\n' +
        '\n' +
        'module.exports = { CountError, WorkflowError, validateLine };',
      solution:
        'function CountError(message) { this.name = \'CountError\'; this.message = message; }\n' +
        'CountError.prototype = Object.create(Error.prototype);\n' +
        '\n' +
        'function WorkflowError(message) { this.name = \'WorkflowError\'; this.message = message; }\n' +
        'WorkflowError.prototype = Object.create(Error.prototype);\n' +
        '\n' +
        'function validateLine(line) {\n' +
        "  if (!line || typeof line.productId !== 'string' || line.productId.trim() === '') {\n" +
        "    throw new CountError('productId is required');\n" +
        '  }\n' +
        '  if (!Number.isInteger(line.expected) || line.expected < 0) {\n' +
        "    throw new CountError('expected must be a non-negative integer');\n" +
        '  }\n' +
        '  if (!Number.isInteger(line.counted)) {\n' +
        "    throw new CountError('counted must be an integer');\n" +
        '  }\n' +
        '  if (line.counted < 0) {\n' +
        "    throw new CountError('counted must be >= 0');\n" +
        '  }\n' +
        '  return { productId: line.productId, expected: line.expected, counted: line.counted };\n' +
        '}\n' +
        '\n' +
        'module.exports = { CountError, WorkflowError, validateLine };',
    },
    {
      path: 'backend/src/services/sessionService.js', kind: 'edit', lang: 'js',
      starter:
        "const { validateLine, CountError, WorkflowError } = require('../models/session');\n" +
        '\n' +
        '// BUG: Math.abs turns an overage into a (fake) shortage\n' +
        'function lineShortage(expected, counted) {\n' +
        '  return Math.abs(expected - counted);\n' +
        '}\n' +
        '\n' +
        '// BUG: sums the raw difference per line instead of the clamped shortage\n' +
        'function totalShortage(lines) {\n' +
        '  return lines.reduce(function (sum, l) { return sum + (l.expected - l.counted); }, 0);\n' +
        '}\n' +
        '\n' +
        'function createSessionService(repo) {\n' +
        '  return {\n' +
        '    createSession(body) {\n' +
        "      if (!body || typeof body.location !== 'string' || body.location.trim() === '') {\n" +
        "        throw new CountError('location is required');\n" +
        '      }\n' +
        '      return repo.create(body.location);\n' +
        '    },\n' +
        '    addLine(id, body) {\n' +
        '      const s = repo.find(id);\n' +
        "      if (!s) throw new WorkflowError('session not found');\n" +
        "      if (s.status !== 'open') throw new WorkflowError('session is not open');\n" +
        '      const line = validateLine(body);\n' +
        '      s.lines.push(line);\n' +
        '      return line;\n' +
        '    },\n' +
        '    submit(id) {\n' +
        '      const s = repo.find(id);\n' +
        "      if (!s) throw new WorkflowError('session not found');\n" +
        "      if (s.status !== 'open') throw new WorkflowError('can only submit an open session');\n" +
        "      s.status = 'submitted';\n" +
        '      return s;\n' +
        '    },\n' +
        '    approve(id) {\n' +
        '      const s = repo.find(id);\n' +
        "      if (!s) throw new WorkflowError('session not found');\n" +
        '      // BUG: missing check that the session was submitted first\n' +
        '      s.lines.forEach(function (l) { repo.setStock(l.productId, l.counted); });\n' +
        "      s.status = 'approved';\n" +
        '      return s;\n' +
        '    },\n' +
        '    getSession(id) { return repo.find(id); },\n' +
        '    getShortage(id) {\n' +
        '      const s = repo.find(id);\n' +
        '      if (!s) return null;\n' +
        '      return { total: totalShortage(s.lines) };\n' +
        '    },\n' +
        '  };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createSessionService, lineShortage, totalShortage };',
      solution:
        "const { validateLine, CountError, WorkflowError } = require('../models/session');\n" +
        '\n' +
        'function lineShortage(expected, counted) {\n' +
        '  return expected > counted ? expected - counted : 0;\n' +
        '}\n' +
        '\n' +
        'function totalShortage(lines) {\n' +
        '  return lines.reduce(function (sum, l) { return sum + lineShortage(l.expected, l.counted); }, 0);\n' +
        '}\n' +
        '\n' +
        'function createSessionService(repo) {\n' +
        '  return {\n' +
        '    createSession(body) {\n' +
        "      if (!body || typeof body.location !== 'string' || body.location.trim() === '') {\n" +
        "        throw new CountError('location is required');\n" +
        '      }\n' +
        '      return repo.create(body.location);\n' +
        '    },\n' +
        '    addLine(id, body) {\n' +
        '      const s = repo.find(id);\n' +
        "      if (!s) throw new WorkflowError('session not found');\n" +
        "      if (s.status !== 'open') throw new WorkflowError('session is not open');\n" +
        '      const line = validateLine(body);\n' +
        '      s.lines.push(line);\n' +
        '      return line;\n' +
        '    },\n' +
        '    submit(id) {\n' +
        '      const s = repo.find(id);\n' +
        "      if (!s) throw new WorkflowError('session not found');\n" +
        "      if (s.status !== 'open') throw new WorkflowError('can only submit an open session');\n" +
        "      s.status = 'submitted';\n" +
        '      return s;\n' +
        '    },\n' +
        '    approve(id) {\n' +
        '      const s = repo.find(id);\n' +
        "      if (!s) throw new WorkflowError('session not found');\n" +
        "      if (s.status !== 'submitted') throw new WorkflowError('can only approve a submitted session');\n" +
        '      s.lines.forEach(function (l) { repo.setStock(l.productId, l.counted); });\n' +
        "      s.status = 'approved';\n" +
        '      return s;\n' +
        '    },\n' +
        '    getSession(id) { return repo.find(id); },\n' +
        '    getShortage(id) {\n' +
        '      const s = repo.find(id);\n' +
        '      if (!s) return null;\n' +
        '      return { total: totalShortage(s.lines) };\n' +
        '    },\n' +
        '  };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createSessionService, lineShortage, totalShortage };',
    },
    {
      path: 'backend/src/controllers/sessionController.js', kind: 'edit', lang: 'js',
      starter:
        'function createSessionController(service) {\n' +
        '  const ok = function (body, status) { return { status: status || 200, body: body }; };\n' +
        '  const fail = function (status, error) { return { status: status, body: { error: error } }; };\n' +
        '  const mapError = function (e) {\n' +
        '    // BUG: a CountError should be a 400, not a 500\n' +
        "    if (e.name === 'CountError') return fail(500, e.message);\n" +
        "    if (e.name === 'WorkflowError') return fail(409, e.message);\n" +
        '    return fail(500, e.message);\n' +
        '  };\n' +
        '  return {\n' +
        '    create: function (req) {\n' +
        '      try { return ok(service.createSession(req.body), 201); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    addLine: function (req) {\n' +
        '      try { return ok(service.addLine(req.params.id, req.body), 201); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    submit: function (req) {\n' +
        '      try { return ok(service.submit(req.params.id)); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    approve: function (req) {\n' +
        '      try { return ok(service.approve(req.params.id)); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    get: function (req) {\n' +
        '      const s = service.getSession(req.params.id);\n' +
        "      if (!s) return fail(404, 'not found');\n" +
        '      return ok(s);\n' +
        '    },\n' +
        '    shortage: function (req) {\n' +
        '      const s = service.getShortage(req.params.id);\n' +
        "      if (!s) return fail(404, 'not found');\n" +
        '      return ok(s);\n' +
        '    },\n' +
        '  };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createSessionController };',
      solution:
        'function createSessionController(service) {\n' +
        '  const ok = function (body, status) { return { status: status || 200, body: body }; };\n' +
        '  const fail = function (status, error) { return { status: status, body: { error: error } }; };\n' +
        '  const mapError = function (e) {\n' +
        "    if (e.name === 'CountError') return fail(400, e.message);\n" +
        "    if (e.name === 'WorkflowError') return fail(409, e.message);\n" +
        '    return fail(500, e.message);\n' +
        '  };\n' +
        '  return {\n' +
        '    create: function (req) {\n' +
        '      try { return ok(service.createSession(req.body), 201); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    addLine: function (req) {\n' +
        '      try { return ok(service.addLine(req.params.id, req.body), 201); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    submit: function (req) {\n' +
        '      try { return ok(service.submit(req.params.id)); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    approve: function (req) {\n' +
        '      try { return ok(service.approve(req.params.id)); } catch (e) { return mapError(e); }\n' +
        '    },\n' +
        '    get: function (req) {\n' +
        '      const s = service.getSession(req.params.id);\n' +
        "      if (!s) return fail(404, 'not found');\n" +
        '      return ok(s);\n' +
        '    },\n' +
        '    shortage: function (req) {\n' +
        '      const s = service.getShortage(req.params.id);\n' +
        "      if (!s) return fail(404, 'not found');\n" +
        '      return ok(s);\n' +
        '    },\n' +
        '  };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createSessionController };',
    },
    {
      path: 'backend/src/routes/sessionRoutes.js', kind: 'edit', lang: 'js',
      starter:
        'function sessionRoutes(controller) {\n' +
        '  return [\n' +
        "    { method: 'POST', path: '/sessions', handler: controller.create },\n" +
        "    { method: 'POST', path: '/sessions/:id/lines', handler: controller.addLine },\n" +
        '    // BUG: submit must be a POST, not a GET\n' +
        "    { method: 'GET', path: '/sessions/:id/submit', handler: controller.submit },\n" +
        "    { method: 'POST', path: '/sessions/:id/approve', handler: controller.approve },\n" +
        "    { method: 'GET', path: '/sessions/:id/shortage', handler: controller.shortage },\n" +
        "    { method: 'GET', path: '/sessions/:id', handler: controller.get },\n" +
        '  ];\n' +
        '}\n' +
        '\n' +
        'module.exports = { sessionRoutes };',
      solution:
        'function sessionRoutes(controller) {\n' +
        '  return [\n' +
        "    { method: 'POST', path: '/sessions', handler: controller.create },\n" +
        "    { method: 'POST', path: '/sessions/:id/lines', handler: controller.addLine },\n" +
        "    { method: 'POST', path: '/sessions/:id/submit', handler: controller.submit },\n" +
        "    { method: 'POST', path: '/sessions/:id/approve', handler: controller.approve },\n" +
        "    { method: 'GET', path: '/sessions/:id/shortage', handler: controller.shortage },\n" +
        "    { method: 'GET', path: '/sessions/:id', handler: controller.get },\n" +
        '  ];\n' +
        '}\n' +
        '\n' +
        'module.exports = { sessionRoutes };',
    },

    // ───────────────────────── backend: tests (read-only) ────────────────────
    {
      path: 'backend/tests/sessions.test.js', kind: 'read', lang: 'js',
      content:
        "const { test, assert, assertEqual } = require('@test');\n" +
        "const { createApp } = require('../src/app');\n" +
        '\n' +
        'function open(app, location) {\n' +
        "  const r = app.handle('POST', '/sessions', { location: location || 'A1' });\n" +
        '  return r.body.id;\n' +
        '}\n' +
        '\n' +
        "test('POST /sessions creates an open session (201)', function () {\n" +
        "  const app = createApp();\n" +
        "  const r = app.handle('POST', '/sessions', { location: 'A1' });\n" +
        "  assertEqual(r.status, 201, 'status');\n" +
        "  assertEqual(r.body.status, 'open', 'status field');\n" +
        "  assertEqual(r.body.location, 'A1', 'location');\n" +
        '});\n' +
        '\n' +
        "test('POST /sessions/:id/lines adds a line (201)', function () {\n" +
        '  const app = createApp();\n' +
        '  const id = open(app);\n' +
        "  const r = app.handle('POST', '/sessions/' + id + '/lines', { productId: 'p1', expected: 10, counted: 7 });\n" +
        "  assertEqual(r.status, 201, 'status');\n" +
        "  assertEqual(r.body.counted, 7, 'counted stored');\n" +
        '});\n' +
        '\n' +
        "test('negative counted is rejected with 400', function () {\n" +
        '  const app = createApp();\n' +
        '  const id = open(app);\n' +
        "  const r = app.handle('POST', '/sessions/' + id + '/lines', { productId: 'p1', expected: 10, counted: -2 });\n" +
        "  assertEqual(r.status, 400, 'negative counted should be a 400');\n" +
        '});\n' +
        '\n' +
        "test('non-integer counted is rejected with 400', function () {\n" +
        '  const app = createApp();\n' +
        '  const id = open(app);\n' +
        "  const r = app.handle('POST', '/sessions/' + id + '/lines', { productId: 'p1', expected: 10, counted: 3.5 });\n" +
        "  assertEqual(r.status, 400, 'fractional counted should be a 400');\n" +
        '});\n' +
        '\n' +
        "test('approve before submit is a 409', function () {\n" +
        '  const app = createApp();\n' +
        '  const id = open(app);\n' +
        "  app.handle('POST', '/sessions/' + id + '/lines', { productId: 'p1', expected: 10, counted: 7 });\n" +
        "  const r = app.handle('POST', '/sessions/' + id + '/approve');\n" +
        "  assertEqual(r.status, 409, 'cannot approve an open session');\n" +
        '});\n' +
        '\n' +
        "test('full workflow: open -> submit -> approve', function () {\n" +
        '  const app = createApp();\n' +
        '  const id = open(app);\n' +
        "  app.handle('POST', '/sessions/' + id + '/lines', { productId: 'p1', expected: 10, counted: 7 });\n" +
        "  const s = app.handle('POST', '/sessions/' + id + '/submit');\n" +
        "  assertEqual(s.status, 200, 'submit status');\n" +
        "  assertEqual(s.body.status, 'submitted', 'submitted');\n" +
        "  const a = app.handle('POST', '/sessions/' + id + '/approve');\n" +
        "  assertEqual(a.status, 200, 'approve status');\n" +
        "  assertEqual(a.body.status, 'approved', 'approved');\n" +
        '});\n',
    },
    {
      path: 'backend/tests/shortage.test.js', kind: 'read', lang: 'js',
      content:
        "const { test, assert, assertEqual } = require('@test');\n" +
        "const { createApp } = require('../src/app');\n" +
        "const { lineShortage, totalShortage } = require('../src/services/sessionService');\n" +
        '\n' +
        "test('lineShortage: shortage is expected minus counted', function () {\n" +
        '  assertEqual(lineShortage(10, 7), 3);\n' +
        '});\n' +
        '\n' +
        "test('lineShortage: an overage contributes 0', function () {\n" +
        '  assertEqual(lineShortage(5, 8), 0);\n' +
        '});\n' +
        '\n' +
        "test('totalShortage sums only shortages', function () {\n" +
        '  const lines = [\n' +
        '    { productId: \'a\', expected: 10, counted: 7 },\n' +
        '    { productId: \'b\', expected: 5, counted: 8 },\n' +
        '  ];\n' +
        '  assertEqual(totalShortage(lines), 3);\n' +
        '});\n' +
        '\n' +
        "test('GET /sessions/:id/shortage returns the total', function () {\n" +
        '  const app = createApp();\n' +
        "  const id = app.handle('POST', '/sessions', { location: 'A1' }).body.id;\n" +
        "  app.handle('POST', '/sessions/' + id + '/lines', { productId: 'p1', expected: 10, counted: 7 });\n" +
        "  app.handle('POST', '/sessions/' + id + '/lines', { productId: 'p2', expected: 5, counted: 8 });\n" +
        "  const r = app.handle('GET', '/sessions/' + id + '/shortage');\n" +
        "  assertEqual(r.body.total, 3, 'overage must not add to the shortage');\n" +
        '});\n',
    },

    // ───────────────────────── frontend: package + logic ─────────────────────
    {
      path: 'frontend/package.json', kind: 'read', lang: 'json',
      content: '{\n' +
        '  "name": "stock-count-desk-frontend",\n' +
        '  "version": "1.0.0",\n' +
        '  "private": true\n' +
        '}',
    },
    {
      path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter:
        'function createClient(transport) {\n' +
        '  return {\n' +
        "    createSession: function (location) { return transport('POST', '/sessions', { location: location }); },\n" +
        '    // BUG: the counted line body is dropped\n' +
        "    addLine: function (id, line) { return transport('POST', '/sessions/' + id + '/lines'); },\n" +
        "    submit: function (id) { return transport('POST', '/sessions/' + id + '/submit'); },\n" +
        "    approve: function (id) { return transport('POST', '/sessions/' + id + '/approve'); },\n" +
        "    getSession: function (id) { return transport('GET', '/sessions/' + id); },\n" +
        '    // BUG: wrong path, missing the /shortage segment\n' +
        "    getShortage: function (id) { return transport('GET', '/sessions/' + id); },\n" +
        '  };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createClient };',
      solution:
        'function createClient(transport) {\n' +
        '  return {\n' +
        "    createSession: function (location) { return transport('POST', '/sessions', { location: location }); },\n" +
        "    addLine: function (id, line) { return transport('POST', '/sessions/' + id + '/lines', line); },\n" +
        "    submit: function (id) { return transport('POST', '/sessions/' + id + '/submit'); },\n" +
        "    approve: function (id) { return transport('POST', '/sessions/' + id + '/approve'); },\n" +
        "    getSession: function (id) { return transport('GET', '/sessions/' + id); },\n" +
        "    getShortage: function (id) { return transport('GET', '/sessions/' + id + '/shortage'); },\n" +
        '  };\n' +
        '}\n' +
        '\n' +
        'module.exports = { createClient };',
    },
    {
      path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter:
        '// BUG: the shortage label text is wrong (should read "N short")\n' +
        'function formatShortage(n) {\n' +
        "  return n + ' shortages';\n" +
        '}\n' +
        '\n' +
        'module.exports = { formatShortage };',
      solution:
        'function formatShortage(n) {\n' +
        "  return n + ' short';\n" +
        '}\n' +
        '\n' +
        'module.exports = { formatShortage };',
    },
    {
      path: 'frontend/src/store/sessionStore.js', kind: 'edit', lang: 'js',
      starter:
        '// Derived selector: how many lines are SHORT (expected > counted).\n' +
        'function countShortLines(session) {\n' +
        '  const lines = (session && session.lines) || [];\n' +
        '  // BUG: this counts overages (the wrong group), not shortages\n' +
        '  return lines.filter(function (l) { return l.counted > l.expected; }).length;\n' +
        '}\n' +
        '\n' +
        'module.exports = { countShortLines };',
      solution:
        '// Derived selector: how many lines are SHORT (expected > counted).\n' +
        'function countShortLines(session) {\n' +
        '  const lines = (session && session.lines) || [];\n' +
        '  return lines.filter(function (l) { return l.expected > l.counted; }).length;\n' +
        '}\n' +
        '\n' +
        'module.exports = { countShortLines };',
    },

    // ───────────────────────── frontend: reference UI (read-only) ────────────
    {
      path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx',
      content:
        "import React, { useState } from 'react';\n" +
        "import { createClient } from '../api/client';\n" +
        "import { formatShortage } from '../lib/format';\n" +
        "import { countShortLines } from '../store/sessionStore';\n" +
        "import SessionPanel from './SessionPanel';\n" +
        '\n' +
        'export default function App({ transport }) {\n' +
        '  const client = createClient(transport);\n' +
        '  const [session, setSession] = useState(null);\n' +
        '  const [total, setTotal] = useState(0);\n' +
        '\n' +
        '  function refresh(id) {\n' +
        '    setSession(client.getSession(id).body);\n' +
        '    setTotal(client.getShortage(id).body.total);\n' +
        '  }\n' +
        '\n' +
        '  return (\n' +
        '    <div className="desk">\n' +
        '      <h1>Stock Count Desk</h1>\n' +
        '      <SessionPanel session={session} client={client} onChange={refresh} />\n' +
        '      <footer>\n' +
        '        <span>{countShortLines(session || { lines: [] })} short lines</span>\n' +
        '        <span>{formatShortage(total)}</span>\n' +
        '      </footer>\n' +
        '    </div>\n' +
        '  );\n' +
        '}\n',
    },
    {
      path: 'frontend/src/components/SessionPanel.jsx', kind: 'read', lang: 'jsx',
      content:
        "import React from 'react';\n" +
        "import { formatShortage } from '../lib/format';\n" +
        '\n' +
        'export default function SessionPanel({ session, client, onChange }) {\n' +
        '  if (!session) return <p>No session open.</p>;\n' +
        '  return (\n' +
        '    <div className="panel">\n' +
        '      <h2>{session.location} — {session.status}</h2>\n' +
        '      <ul>\n' +
        '        {session.lines.map(function (l) {\n' +
        '          const short = l.expected > l.counted ? l.expected - l.counted : 0;\n' +
        '          return (\n' +
        '            <li key={l.productId}>\n' +
        '              {l.productId}: counted {l.counted} of {l.expected} — {formatShortage(short)}\n' +
        '            </li>\n' +
        '          );\n' +
        '        })}\n' +
        '      </ul>\n' +
        '      <button onClick={function () { client.submit(session.id); onChange(session.id); }}>Submit</button>\n' +
        '      <button onClick={function () { client.approve(session.id); onChange(session.id); }}>Approve</button>\n' +
        '    </div>\n' +
        '  );\n' +
        '}\n',
    },

    // ───────────────────────── frontend: tests (read-only) ───────────────────
    {
      path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js',
      content:
        "const { test, assert, assertEqual } = require('@test');\n" +
        "const { createApp } = require('../../backend/src/app');\n" +
        "const { createClient } = require('../src/api/client');\n" +
        "const { formatShortage } = require('../src/lib/format');\n" +
        "const { countShortLines } = require('../src/store/sessionStore');\n" +
        '\n' +
        'function client() {\n' +
        '  const app = createApp();\n' +
        '  return createClient(function (method, path, body) { return app.handle(method, path, body); });\n' +
        '}\n' +
        '\n' +
        "test('client.addLine forwards the body', function () {\n" +
        '  const c = client();\n' +
        "  const id = c.createSession('A1').body.id;\n" +
        "  const r = c.addLine(id, { productId: 'p1', expected: 10, counted: 7 });\n" +
        "  assertEqual(r.status, 201, 'add line should succeed');\n" +
        "  assertEqual(r.body.counted, 7, 'counted round-trips');\n" +
        '});\n' +
        '\n' +
        "test('client.getShortage hits the shortage path', function () {\n" +
        '  const c = client();\n' +
        "  const id = c.createSession('A1').body.id;\n" +
        "  c.addLine(id, { productId: 'p1', expected: 10, counted: 7 });\n" +
        '  const r = c.getShortage(id);\n' +
        "  assertEqual(r.body.total, 3, 'should return the shortage total');\n" +
        '});\n' +
        '\n' +
        "test('formatShortage renders N short', function () {\n" +
        "  assertEqual(formatShortage(3), '3 short');\n" +
        "  assertEqual(formatShortage(0), '0 short');\n" +
        '});\n' +
        '\n' +
        "test('countShortLines counts short lines only', function () {\n" +
        '  const session = { lines: [\n' +
        "    { productId: 'a', expected: 10, counted: 7 },\n" +
        "    { productId: 'b', expected: 6, counted: 2 },\n" +
        "    { productId: 'c', expected: 5, counted: 8 },\n" +
        '  ] };\n' +
        '  assertEqual(countShortLines(session), 2);\n' +
        '});\n',
    },
  ],

  ai: [
    'backend/src/models/session.js — the counted integer check uses a loose number test, so a fractional count like 3.5 slips through instead of being rejected.',
    'backend/src/models/session.js — counted is never checked for being negative, so a negative count is accepted when it should raise a CountError.',
    'backend/src/services/sessionService.js — lineShortage uses the magnitude of the difference, so an overage is reported as a shortage instead of 0.',
    'backend/src/services/sessionService.js — totalShortage adds the raw expected-minus-counted per line rather than the clamped per-line shortage.',
    'backend/src/services/sessionService.js — approve does not verify the session is in the submitted state before approving.',
    'backend/src/controllers/sessionController.js — a CountError is mapped to the wrong HTTP status instead of 400.',
    'backend/src/routes/sessionRoutes.js — the submit route is registered under the wrong HTTP method.',
    'frontend/src/api/client.js — getShortage requests a path that is missing the shortage segment.',
    'frontend/src/api/client.js — addLine does not pass the line body to the transport.',
    'frontend/src/lib/format.js — formatShortage produces the wrong label text.',
    'frontend/src/store/sessionStore.js — countShortLines filters for the wrong group of lines (overages rather than shortages).',
  ],
};
