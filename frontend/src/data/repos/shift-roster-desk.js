// Shift Roster Desk — in-browser full-stack bug-fix challenge.
// Express-style backend (hand-rolled router) + React frontend. ~11 planted bugs
// across BOTH sides. Fix the editable files until all tests pass.

export default {
  id: 'shift-roster-desk',
  n: 0,
  emoji: '🗓️',
  title: 'Shift Roster Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A staff shift roster with overtime pay: record shifts, compute each shift\'s pay (first 8 hours at base rate, hours beyond 8 at 1.5x), and total the roster. The suite is red — 11 bugs are spread across BOTH the backend (validation, the overtime rule, a controller status code, a route method) and the frontend (client paths, a missing body, money formatting, a store selector). Fix them all without editing the tests.',
  readme: '# Shift Roster Desk (Full Stack)\n\n' +
    'An in-memory shift roster. The backend exposes createApp() -> { handle(method, path, body) }.\n\n' +
    '## Backend files\n' +
    '- src/app.js, src/repositories/shiftRepository.js, src/package.json — wiring (read-only).\n' +
    '- src/models/shift.js — validation + ShiftError (edit).\n' +
    '- src/services/shiftService.js — the pay RULES (edit).\n' +
    '- src/controllers/shiftController.js — status-code mapping (edit).\n' +
    '- src/routes/shiftRoutes.js — route table (edit).\n\n' +
    '## Frontend files\n' +
    '- src/api/client.js — createClient(transport) (edit).\n' +
    '- src/lib/format.js — money formatting (edit).\n' +
    '- src/store/shiftStore.js — derived roster selectors (edit).\n' +
    '- src/components/*.jsx — reference UI (read-only).\n\n' +
    '## HTTP contract\n' +
    '- POST /shifts { staffId, hours, rateCents } -> 201 with the stored shift; invalid input -> 400.\n' +
    '- GET /shifts/:id -> 200 the shift, or 404.\n' +
    '- GET /shifts/:id/pay -> 200 { pay }, or 404.\n' +
    '- GET /roster/total -> 200 { totalPay }.\n\n' +
    '## Rules\n' +
    '- shiftPay(hours, rateCents): the first 8 hours are paid at rateCents; ONLY the hours beyond 8\n' +
    '  are overtime, paid at 1.5x rateCents. e.g. 10h -> 8*rate + 2*1.5*rate. Result in cents,\n' +
    '  rounded HALF UP with Math.round at the very end.\n' +
    '- validate: hours must be a number >= 0; rateCents must be an integer > 0; else ShiftError (-> 400).\n' +
    '- Money is displayed as \'$X.XX\'.',

  tests: ['backend/tests/pay.test.js', 'backend/tests/validation.test.js', 'frontend/tests/frontend.test.js'],

  files: [
    // ---------------------------------------------------------------- backend wiring (read)
    {
      path: 'backend/package.json', kind: 'read', lang: 'json',
      content: '{\n' +
        '  "name": "shift-roster-desk-backend",\n' +
        '  "version": "1.0.0",\n' +
        '  "private": true,\n' +
        '  "main": "src/app.js"\n' +
        '}\n',
    },
    {
      path: 'backend/src/app.js', kind: 'read', lang: 'js',
      content: 'const { createShiftRepository } = require(\'./repositories/shiftRepository\');\n' +
        'const { createShiftService } = require(\'./services/shiftService\');\n' +
        'const { createShiftController } = require(\'./controllers/shiftController\');\n' +
        'const { shiftRoutes } = require(\'./routes/shiftRoutes\');\n\n' +
        'function createApp() {\n' +
        '  const repo = createShiftRepository();\n' +
        '  const service = createShiftService(repo);\n' +
        '  const controller = createShiftController(service);\n' +
        '  const routes = shiftRoutes(controller);\n\n' +
        '  function match(method, path) {\n' +
        '    for (const r of routes) {\n' +
        '      if (r.method !== method) continue;\n' +
        '      const rp = r.path.split(\'/\');\n' +
        '      const pp = path.split(\'/\');\n' +
        '      if (rp.length !== pp.length) continue;\n' +
        '      const params = {};\n' +
        '      let ok = true;\n' +
        '      for (let i = 0; i < rp.length; i++) {\n' +
        '        if (rp[i].charAt(0) === \':\') params[rp[i].slice(1)] = pp[i];\n' +
        '        else if (rp[i] !== pp[i]) { ok = false; break; }\n' +
        '      }\n' +
        '      if (ok) return { handler: r.handler, params };\n' +
        '    }\n' +
        '    return null;\n' +
        '  }\n\n' +
        '  function handle(method, path, body) {\n' +
        '    const m = match(method, path);\n' +
        '    if (!m) return { status: 404, body: { error: \'not found\' } };\n' +
        '    return m.handler({ params: m.params, body: body || {} });\n' +
        '  }\n\n' +
        '  return { handle };\n' +
        '}\n\n' +
        'module.exports = { createApp };\n',
    },
    {
      path: 'backend/src/repositories/shiftRepository.js', kind: 'read', lang: 'js',
      content: 'function createShiftRepository() {\n' +
        '  var shifts = [];\n' +
        '  var nextId = 1;\n' +
        '  return {\n' +
        '    add: function (data) {\n' +
        '      var shift = { id: nextId++, staffId: data.staffId, hours: data.hours, rateCents: data.rateCents };\n' +
        '      shifts.push(shift);\n' +
        '      return shift;\n' +
        '    },\n' +
        '    find: function (id) {\n' +
        '      return shifts.find(function (s) { return String(s.id) === String(id); }) || null;\n' +
        '    },\n' +
        '    all: function () {\n' +
        '      return shifts.slice();\n' +
        '    },\n' +
        '  };\n' +
        '}\n\n' +
        'module.exports = { createShiftRepository };\n',
    },

    // ---------------------------------------------------------------- backend editable
    {
      path: 'backend/src/models/shift.js', kind: 'edit', lang: 'js',
      starter: 'function ShiftError(message) {\n' +
        '  var err = new Error(message);\n' +
        '  err.name = \'ShiftError\';\n' +
        '  return err;\n' +
        '}\n\n' +
        'function validateShift(input) {\n' +
        '  var hours = input.hours;\n' +
        '  var rateCents = input.rateCents;\n' +
        '  // BUG: does not reject negative hours.\n' +
        '  if (typeof hours !== \'number\') throw ShiftError(\'hours must be a number\');\n' +
        '  // BUG: allows a zero rate through.\n' +
        '  if (!Number.isInteger(rateCents) || rateCents < 0) throw ShiftError(\'rateCents must be a positive integer\');\n' +
        '  return { staffId: input.staffId, hours: hours, rateCents: rateCents };\n' +
        '}\n\n' +
        'module.exports = { ShiftError: ShiftError, validateShift: validateShift };\n',
      solution: 'function ShiftError(message) {\n' +
        '  var err = new Error(message);\n' +
        '  err.name = \'ShiftError\';\n' +
        '  return err;\n' +
        '}\n\n' +
        'function validateShift(input) {\n' +
        '  var hours = input.hours;\n' +
        '  var rateCents = input.rateCents;\n' +
        '  if (typeof hours !== \'number\' || hours < 0) throw ShiftError(\'hours must be >= 0\');\n' +
        '  if (!Number.isInteger(rateCents) || rateCents <= 0) throw ShiftError(\'rateCents must be a positive integer\');\n' +
        '  return { staffId: input.staffId, hours: hours, rateCents: rateCents };\n' +
        '}\n\n' +
        'module.exports = { ShiftError: ShiftError, validateShift: validateShift };\n',
    },
    {
      path: 'backend/src/services/shiftService.js', kind: 'edit', lang: 'js',
      starter: 'var model = require(\'../models/shift\');\n' +
        'var validateShift = model.validateShift;\n\n' +
        'function shiftPay(hours, rateCents) {\n' +
        '  if (hours <= 8) return Math.round(hours * rateCents);\n' +
        '  // BUG: 1.5x is applied to the WHOLE shift, not only the hours beyond 8.\n' +
        '  return Math.round(hours * 1.5 * rateCents);\n' +
        '}\n\n' +
        'function createShiftService(repo) {\n' +
        '  return {\n' +
        '    addShift: function (input) {\n' +
        '      var clean = validateShift(input);\n' +
        '      return repo.add(clean);\n' +
        '    },\n' +
        '    getShift: function (id) {\n' +
        '      return repo.find(id);\n' +
        '    },\n' +
        '    payFor: function (id) {\n' +
        '      var s = repo.find(id);\n' +
        '      if (!s) return null;\n' +
        '      return shiftPay(s.hours, s.rateCents);\n' +
        '    },\n' +
        '    rosterTotal: function () {\n' +
        '      // BUG: sums the raw rate rather than each shift\'s computed pay.\n' +
        '      return repo.all().reduce(function (sum, s) { return sum + s.rateCents; }, 0);\n' +
        '    },\n' +
        '  };\n' +
        '}\n\n' +
        'module.exports = { createShiftService: createShiftService, shiftPay: shiftPay };\n',
      solution: 'var model = require(\'../models/shift\');\n' +
        'var validateShift = model.validateShift;\n\n' +
        'function shiftPay(hours, rateCents) {\n' +
        '  if (hours <= 8) return Math.round(hours * rateCents);\n' +
        '  var regular = 8 * rateCents;\n' +
        '  var overtime = (hours - 8) * 1.5 * rateCents;\n' +
        '  return Math.round(regular + overtime);\n' +
        '}\n\n' +
        'function createShiftService(repo) {\n' +
        '  return {\n' +
        '    addShift: function (input) {\n' +
        '      var clean = validateShift(input);\n' +
        '      return repo.add(clean);\n' +
        '    },\n' +
        '    getShift: function (id) {\n' +
        '      return repo.find(id);\n' +
        '    },\n' +
        '    payFor: function (id) {\n' +
        '      var s = repo.find(id);\n' +
        '      if (!s) return null;\n' +
        '      return shiftPay(s.hours, s.rateCents);\n' +
        '    },\n' +
        '    rosterTotal: function () {\n' +
        '      return repo.all().reduce(function (sum, s) { return sum + shiftPay(s.hours, s.rateCents); }, 0);\n' +
        '    },\n' +
        '  };\n' +
        '}\n\n' +
        'module.exports = { createShiftService: createShiftService, shiftPay: shiftPay };\n',
    },
    {
      path: 'backend/src/controllers/shiftController.js', kind: 'edit', lang: 'js',
      starter: 'function createShiftController(service) {\n' +
        '  var ok = function (body, status) { return { status: status || 200, body: body }; };\n' +
        '  var fail = function (status, error) { return { status: status, body: { error: error } }; };\n' +
        '  return {\n' +
        '    create: function (req) {\n' +
        '      try { return ok(service.addShift(req.body), 201); }\n' +
        '      // BUG: a ShiftError should map to 400, not 500.\n' +
        '      catch (e) { return fail(500, e.message); }\n' +
        '    },\n' +
        '    getOne: function (req) {\n' +
        '      var s = service.getShift(req.params.id);\n' +
        '      if (!s) return fail(404, \'not found\');\n' +
        '      return ok(s);\n' +
        '    },\n' +
        '    pay: function (req) {\n' +
        '      var p = service.payFor(req.params.id);\n' +
        '      if (p === null) return fail(404, \'not found\');\n' +
        '      return ok({ pay: p });\n' +
        '    },\n' +
        '    rosterTotal: function () {\n' +
        '      return ok({ totalPay: service.rosterTotal() });\n' +
        '    },\n' +
        '  };\n' +
        '}\n\n' +
        'module.exports = { createShiftController: createShiftController };\n',
      solution: 'function createShiftController(service) {\n' +
        '  var ok = function (body, status) { return { status: status || 200, body: body }; };\n' +
        '  var fail = function (status, error) { return { status: status, body: { error: error } }; };\n' +
        '  return {\n' +
        '    create: function (req) {\n' +
        '      try { return ok(service.addShift(req.body), 201); }\n' +
        '      catch (e) { if (e.name === \'ShiftError\') return fail(400, e.message); return fail(500, e.message); }\n' +
        '    },\n' +
        '    getOne: function (req) {\n' +
        '      var s = service.getShift(req.params.id);\n' +
        '      if (!s) return fail(404, \'not found\');\n' +
        '      return ok(s);\n' +
        '    },\n' +
        '    pay: function (req) {\n' +
        '      var p = service.payFor(req.params.id);\n' +
        '      if (p === null) return fail(404, \'not found\');\n' +
        '      return ok({ pay: p });\n' +
        '    },\n' +
        '    rosterTotal: function () {\n' +
        '      return ok({ totalPay: service.rosterTotal() });\n' +
        '    },\n' +
        '  };\n' +
        '}\n\n' +
        'module.exports = { createShiftController: createShiftController };\n',
    },
    {
      path: 'backend/src/routes/shiftRoutes.js', kind: 'edit', lang: 'js',
      starter: 'function shiftRoutes(controller) {\n' +
        '  return [\n' +
        '    { method: \'POST\', path: \'/shifts\', handler: controller.create },\n' +
        '    { method: \'GET\', path: \'/shifts/:id\', handler: controller.getOne },\n' +
        '    // BUG: the pay endpoint is registered with the wrong HTTP method.\n' +
        '    { method: \'POST\', path: \'/shifts/:id/pay\', handler: controller.pay },\n' +
        '    { method: \'GET\', path: \'/roster/total\', handler: controller.rosterTotal },\n' +
        '  ];\n' +
        '}\n\n' +
        'module.exports = { shiftRoutes: shiftRoutes };\n',
      solution: 'function shiftRoutes(controller) {\n' +
        '  return [\n' +
        '    { method: \'POST\', path: \'/shifts\', handler: controller.create },\n' +
        '    { method: \'GET\', path: \'/shifts/:id\', handler: controller.getOne },\n' +
        '    { method: \'GET\', path: \'/shifts/:id/pay\', handler: controller.pay },\n' +
        '    { method: \'GET\', path: \'/roster/total\', handler: controller.rosterTotal },\n' +
        '  ];\n' +
        '}\n\n' +
        'module.exports = { shiftRoutes: shiftRoutes };\n',
    },

    // ---------------------------------------------------------------- backend tests (read)
    {
      path: 'backend/tests/pay.test.js', kind: 'read', lang: 'js',
      content: 'const { test, assert, assertEqual } = require(\'@test\');\n' +
        'const { createApp } = require(\'../src/app\');\n\n' +
        'test(\'POST /shifts creates a shift (201)\', function () {\n' +
        '  var app = createApp();\n' +
        '  var res = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 10, rateCents: 1000 });\n' +
        '  assertEqual(res.status, 201);\n' +
        '  assertEqual(res.body.staffId, \'s1\');\n' +
        '});\n\n' +
        'test(\'GET /shifts/:id/pay only overtimes hours beyond 8\', function () {\n' +
        '  var app = createApp();\n' +
        '  var created = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 10, rateCents: 1000 });\n' +
        '  var res = app.handle(\'GET\', \'/shifts/\' + created.body.id + \'/pay\');\n' +
        '  assertEqual(res.status, 200);\n' +
        '  assertEqual(res.body.pay, 11000);\n' +
        '});\n\n' +
        'test(\'pay for exactly 8 hours has no overtime\', function () {\n' +
        '  var app = createApp();\n' +
        '  var created = app.handle(\'POST\', \'/shifts\', { staffId: \'s2\', hours: 8, rateCents: 1250 });\n' +
        '  var res = app.handle(\'GET\', \'/shifts/\' + created.body.id + \'/pay\');\n' +
        '  assertEqual(res.body.pay, 10000);\n' +
        '});\n\n' +
        'test(\'pay rounds half up at the end\', function () {\n' +
        '  var app = createApp();\n' +
        '  var created = app.handle(\'POST\', \'/shifts\', { staffId: \'s4\', hours: 9, rateCents: 101 });\n' +
        '  var res = app.handle(\'GET\', \'/shifts/\' + created.body.id + \'/pay\');\n' +
        '  assertEqual(res.body.pay, 960);\n' +
        '});\n\n' +
        'test(\'GET /roster/total sums each shift\\\'s pay\', function () {\n' +
        '  var app = createApp();\n' +
        '  app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 10, rateCents: 1000 });\n' +
        '  app.handle(\'POST\', \'/shifts\', { staffId: \'s2\', hours: 8, rateCents: 1000 });\n' +
        '  var res = app.handle(\'GET\', \'/roster/total\');\n' +
        '  assertEqual(res.body.totalPay, 19000);\n' +
        '});\n\n' +
        'test(\'GET /shifts/:id returns the shift\', function () {\n' +
        '  var app = createApp();\n' +
        '  var created = app.handle(\'POST\', \'/shifts\', { staffId: \'s3\', hours: 5, rateCents: 2000 });\n' +
        '  var res = app.handle(\'GET\', \'/shifts/\' + created.body.id);\n' +
        '  assertEqual(res.status, 200);\n' +
        '  assertEqual(res.body.hours, 5);\n' +
        '});\n',
    },
    {
      path: 'backend/tests/validation.test.js', kind: 'read', lang: 'js',
      content: 'const { test, assert, assertEqual } = require(\'@test\');\n' +
        'const { createApp } = require(\'../src/app\');\n\n' +
        'test(\'rejects negative hours with 400\', function () {\n' +
        '  var app = createApp();\n' +
        '  var res = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: -2, rateCents: 1000 });\n' +
        '  assertEqual(res.status, 400);\n' +
        '});\n\n' +
        'test(\'rejects zero rate with 400\', function () {\n' +
        '  var app = createApp();\n' +
        '  var res = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 5, rateCents: 0 });\n' +
        '  assertEqual(res.status, 400);\n' +
        '});\n\n' +
        'test(\'rejects negative rate with 400\', function () {\n' +
        '  var app = createApp();\n' +
        '  var res = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 5, rateCents: -10 });\n' +
        '  assertEqual(res.status, 400);\n' +
        '});\n\n' +
        'test(\'rejects non-integer rate with 400\', function () {\n' +
        '  var app = createApp();\n' +
        '  var res = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 5, rateCents: 10.5 });\n' +
        '  assertEqual(res.status, 400);\n' +
        '});\n\n' +
        'test(\'accepts zero hours and pays zero\', function () {\n' +
        '  var app = createApp();\n' +
        '  var res = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 0, rateCents: 1000 });\n' +
        '  assertEqual(res.status, 201);\n' +
        '  var pay = app.handle(\'GET\', \'/shifts/\' + res.body.id + \'/pay\');\n' +
        '  assertEqual(pay.body.pay, 0);\n' +
        '});\n\n' +
        'test(\'accepts a valid shift with 201\', function () {\n' +
        '  var app = createApp();\n' +
        '  var res = app.handle(\'POST\', \'/shifts\', { staffId: \'s1\', hours: 8, rateCents: 1000 });\n' +
        '  assertEqual(res.status, 201);\n' +
        '});\n',
    },

    // ---------------------------------------------------------------- frontend
    {
      path: 'frontend/package.json', kind: 'read', lang: 'json',
      content: '{\n' +
        '  "name": "shift-roster-desk-frontend",\n' +
        '  "version": "1.0.0",\n' +
        '  "private": true\n' +
        '}\n',
    },
    {
      path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: 'function createClient(transport) {\n' +
        '  return {\n' +
        '    // BUG: createShift never forwards the request body.\n' +
        '    createShift: function (shift) { return transport(\'POST\', \'/shifts\'); },\n' +
        '    getShift: function (id) { return transport(\'GET\', \'/shifts/\' + id); },\n' +
        '    // BUG: getPay drops the /pay sub-resource.\n' +
        '    getPay: function (id) { return transport(\'GET\', \'/shifts/\' + id); },\n' +
        '    // BUG: getRosterTotal targets the wrong path.\n' +
        '    getRosterTotal: function () { return transport(\'GET\', \'/roster\'); },\n' +
        '  };\n' +
        '}\n\n' +
        'module.exports = { createClient: createClient };\n',
      solution: 'function createClient(transport) {\n' +
        '  return {\n' +
        '    createShift: function (shift) { return transport(\'POST\', \'/shifts\', shift); },\n' +
        '    getShift: function (id) { return transport(\'GET\', \'/shifts/\' + id); },\n' +
        '    getPay: function (id) { return transport(\'GET\', \'/shifts/\' + id + \'/pay\'); },\n' +
        '    getRosterTotal: function () { return transport(\'GET\', \'/roster/total\'); },\n' +
        '  };\n' +
        '}\n\n' +
        'module.exports = { createClient: createClient };\n',
    },
    {
      path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: 'function formatMoney(cents) {\n' +
        '  // BUG: no fixed two-decimal cents, e.g. 150 -> \'$1.5\'.\n' +
        '  return \'$\' + (cents / 100);\n' +
        '}\n\n' +
        'module.exports = { formatMoney: formatMoney };\n',
      solution: 'function formatMoney(cents) {\n' +
        '  return \'$\' + (cents / 100).toFixed(2);\n' +
        '}\n\n' +
        'module.exports = { formatMoney: formatMoney };\n',
    },
    {
      path: 'frontend/src/store/shiftStore.js', kind: 'edit', lang: 'js',
      starter: 'function totalRosterPay(shifts) {\n' +
        '  // BUG: sums the wrong property instead of each shift\'s pay.\n' +
        '  return shifts.reduce(function (sum, s) { return sum + s.hours; }, 0);\n' +
        '}\n\n' +
        'function shiftCount(shifts) {\n' +
        '  return shifts.length;\n' +
        '}\n\n' +
        'module.exports = { totalRosterPay: totalRosterPay, shiftCount: shiftCount };\n',
      solution: 'function totalRosterPay(shifts) {\n' +
        '  return shifts.reduce(function (sum, s) { return sum + s.pay; }, 0);\n' +
        '}\n\n' +
        'function shiftCount(shifts) {\n' +
        '  return shifts.length;\n' +
        '}\n\n' +
        'module.exports = { totalRosterPay: totalRosterPay, shiftCount: shiftCount };\n',
    },
    {
      path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx',
      content: 'import React, { useState } from \'react\';\n' +
        'import { createClient } from \'../api/client\';\n' +
        'import { formatMoney } from \'../lib/format\';\n' +
        'import { totalRosterPay, shiftCount } from \'../store/shiftStore\';\n' +
        'import ShiftList from \'./ShiftList\';\n\n' +
        'export default function App({ transport }) {\n' +
        '  const client = createClient(transport);\n' +
        '  const [shifts, setShifts] = useState([]);\n\n' +
        '  async function addShift(form) {\n' +
        '    const res = client.createShift(form);\n' +
        '    if (res.status === 201) {\n' +
        '      const pay = client.getPay(res.body.id).body.pay;\n' +
        '      setShifts(shifts.concat([Object.assign({}, res.body, { pay })]));\n' +
        '    }\n' +
        '  }\n\n' +
        '  return (\n' +
        '    <div className="roster-desk">\n' +
        '      <h1>Shift Roster Desk</h1>\n' +
        '      <p>{shiftCount(shifts)} shifts, total {formatMoney(totalRosterPay(shifts))}</p>\n' +
        '      <ShiftList shifts={shifts} />\n' +
        '    </div>\n' +
        '  );\n' +
        '}\n',
    },
    {
      path: 'frontend/src/components/ShiftList.jsx', kind: 'read', lang: 'jsx',
      content: 'import React from \'react\';\n' +
        'import { formatMoney } from \'../lib/format\';\n\n' +
        'export default function ShiftList({ shifts }) {\n' +
        '  return (\n' +
        '    <ul className="shift-list">\n' +
        '      {shifts.map(function (s) {\n' +
        '        return (\n' +
        '          <li key={s.id}>\n' +
        '            <span>{s.staffId}</span>\n' +
        '            <span>{s.hours}h</span>\n' +
        '            <span>{formatMoney(s.pay)}</span>\n' +
        '          </li>\n' +
        '        );\n' +
        '      })}\n' +
        '    </ul>\n' +
        '  );\n' +
        '}\n',
    },
    {
      path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js',
      content: 'const { test, assert, assertEqual } = require(\'@test\');\n' +
        'const { createApp } = require(\'../../backend/src/app\');\n' +
        'const { createClient } = require(\'../src/api/client\');\n' +
        'const { formatMoney } = require(\'../src/lib/format\');\n' +
        'const { totalRosterPay } = require(\'../src/store/shiftStore\');\n\n' +
        'function client() {\n' +
        '  var app = createApp();\n' +
        '  return createClient(function (method, path, body) { return app.handle(method, path, body); });\n' +
        '}\n\n' +
        'test(\'createShift forwards the body and returns 201\', function () {\n' +
        '  var c = client();\n' +
        '  var res = c.createShift({ staffId: \'s1\', hours: 10, rateCents: 1000 });\n' +
        '  assertEqual(res.status, 201);\n' +
        '  assertEqual(res.body.hours, 10);\n' +
        '});\n\n' +
        'test(\'getPay hits the pay sub-resource\', function () {\n' +
        '  var c = client();\n' +
        '  var created = c.createShift({ staffId: \'s1\', hours: 10, rateCents: 1000 });\n' +
        '  var res = c.getPay(created.body.id);\n' +
        '  assertEqual(res.body.pay, 11000);\n' +
        '});\n\n' +
        'test(\'getRosterTotal hits the roster total path\', function () {\n' +
        '  var c = client();\n' +
        '  c.createShift({ staffId: \'s1\', hours: 10, rateCents: 1000 });\n' +
        '  c.createShift({ staffId: \'s2\', hours: 8, rateCents: 1000 });\n' +
        '  var res = c.getRosterTotal();\n' +
        '  assertEqual(res.body.totalPay, 19000);\n' +
        '});\n\n' +
        'test(\'formatMoney renders dollars and cents\', function () {\n' +
        '  assertEqual(formatMoney(11000), \'$110.00\');\n' +
        '  assertEqual(formatMoney(150), \'$1.50\');\n' +
        '});\n\n' +
        'test(\'totalRosterPay sums each shift pay\', function () {\n' +
        '  assertEqual(totalRosterPay([{ pay: 11000 }, { pay: 8000 }]), 19000);\n' +
        '});\n',
    },
  ],

  ai: [
    'backend/src/models/shift.js — the hours check only verifies the type and never rejects negative values, though the spec requires hours >= 0.',
    'backend/src/models/shift.js — the rateCents boundary is off: a zero rate passes validation even though the spec requires a strictly positive integer.',
    'backend/src/services/shiftService.js — shiftPay multiplies the ENTIRE shift by 1.5 once hours exceed 8, instead of paying only the hours beyond 8 at the overtime rate.',
    'backend/src/services/shiftService.js — rosterTotal accumulates a raw field from each shift rather than each shift\'s computed pay.',
    'backend/src/controllers/shiftController.js — a validation failure (ShiftError) is not mapped to the 400 status the contract requires.',
    'backend/src/routes/shiftRoutes.js — the pay endpoint is registered under the wrong HTTP method, so the contract\'s GET never matches.',
    'frontend/src/api/client.js — createShift calls the transport without passing the request body along.',
    'frontend/src/api/client.js — getPay requests the shift path without the pay sub-resource, so it never returns a pay value.',
    'frontend/src/api/client.js — getRosterTotal requests the wrong roster path.',
    'frontend/src/lib/format.js — money formatting does not fix the output to two decimal places.',
    'frontend/src/store/shiftStore.js — totalRosterPay reduces over the wrong property instead of each shift\'s pay.',
  ],
};
