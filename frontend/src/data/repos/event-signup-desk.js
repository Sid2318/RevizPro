// Event Signup Desk — in-browser full-stack bug-fix challenge.
// Authored to the repos/_template.md shape. Single default export.

export default {
  id: 'event-signup-desk',
  n: 0,
  emoji: '🎟️',
  title: 'Event Signup Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A signup desk for events with limited seats: create events, register attendees (who may bring guests), and read how many seats are used vs. remaining. The suite is red — 11 bugs are planted across BOTH the backend (validation, seat math, status codes, routing) and the frontend (client paths, formatting, a store selector). Fix them all without touching the tests.',
  readme: `# Event Signup Desk (Full Stack)

An in-memory event registration desk. The backend exposes \`createApp()\` returning
\`{ handle(method, path, body) }\`. The frontend has a tested client, formatter, and store.

## Backend files
- backend/src/app.js — router wiring (read-only).
- backend/src/repositories/signupRepository.js — in-memory data (read-only).
- backend/src/models/signup.js — validation + error types (fix).
- backend/src/services/signupService.js — seat rules (fix).
- backend/src/controllers/signupController.js — status codes (fix).
- backend/src/routes/signupRoutes.js — method/path table (fix).

## Frontend files
- frontend/src/api/client.js — API client (fix).
- frontend/src/lib/format.js — display helpers (fix).
- frontend/src/store/signupStore.js — derived selectors (fix).
- frontend/src/components/*.jsx — reference UI (read-only).

## HTTP contract
- POST /events { name, capacity } -> 201 with the created event.
- POST /events/:id/register { attendee, guests } -> 201; over capacity -> 409; bad input -> 400.
- GET /events/:id/seats -> { used, remaining }.
- GET /events/:id -> the event.

## rules
- A registration occupies 1 + guests seats (the attendee plus their guests).
- seatsUsed(registrations) = sum of (1 + guests) over all registrations.
- canRegister(event, registrations, guests): seatsUsed + (1 + guests) <= capacity.
  Filling EXACTLY to capacity is allowed.
- Validation: guests must be a non-negative integer; the event must exist; capacity is a
  positive integer. Validation failures raise a SignupError (mapped to 400). Over-capacity
  raises a CapacityError (mapped to 409).`,
  tests: [
    'backend/tests/events.test.js',
    'backend/tests/registration.test.js',
    'frontend/tests/frontend.test.js',
  ],
  files: [
    // ---------------------------------------------------------------- backend
    {
      path: 'backend/package.json',
      kind: 'read',
      lang: 'json',
      content: `{
  "name": "event-signup-desk-backend",
  "version": "1.0.0",
  "private": true,
  "main": "src/app.js"
}`,
    },
    {
      path: 'backend/src/app.js',
      kind: 'read',
      lang: 'js',
      content: `const { createSignupRepository } = require('./repositories/signupRepository');
const { createSignupService } = require('./services/signupService');
const { createSignupController } = require('./controllers/signupController');
const { signupRoutes } = require('./routes/signupRoutes');

function createApp() {
  const repo = createSignupRepository();
  const service = createSignupService(repo);
  const controller = createSignupController(service);
  const routes = signupRoutes(controller);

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
      path: 'backend/src/repositories/signupRepository.js',
      kind: 'read',
      lang: 'js',
      content: `function createSignupRepository() {
  const events = [];
  const registrations = [];
  let nextEventId = 1;
  let nextRegistrationId = 1;

  return {
    addEvent(data) {
      const event = { id: nextEventId++, name: data.name, capacity: data.capacity };
      events.push(event);
      return event;
    },
    findEvent(id) {
      return events.find((e) => e.id === id) || null;
    },
    allEvents() {
      return events.slice();
    },
    addRegistration(data) {
      const reg = {
        id: nextRegistrationId++,
        eventId: data.eventId,
        attendee: data.attendee,
        guests: data.guests,
      };
      registrations.push(reg);
      return reg;
    },
    registrationsFor(eventId) {
      return registrations.filter((r) => r.eventId === eventId);
    },
  };
}

module.exports = { createSignupRepository };`,
    },
    {
      path: 'backend/src/models/signup.js',
      kind: 'edit',
      lang: 'js',
      starter: `class SignupError extends Error {
  constructor(message) {
    super(message);
    this.name = 'SignupError';
  }
}

class CapacityError extends Error {
  constructor(message) {
    super(message);
    this.name = 'CapacityError';
  }
}

function validateEvent(input) {
  const name = input.name;
  if (typeof name !== 'string' || name.trim() === '') {
    throw new SignupError('name is required');
  }
  const capacity = input.capacity;
  if (!Number.isInteger(capacity) || capacity < 0) {
    throw new SignupError('capacity must be a positive integer');
  }
  return { name: name.trim(), capacity: capacity };
}

function validateRegistration(input) {
  const attendee = input.attendee;
  if (typeof attendee !== 'string' || attendee.trim() === '') {
    throw new SignupError('attendee is required');
  }
  const guests = input.guests == null ? 0 : input.guests;
  if (!Number.isInteger(guests)) {
    throw new SignupError('guests must be a non-negative integer');
  }
  return { attendee: attendee.trim(), guests: guests };
}

module.exports = { SignupError, CapacityError, validateEvent, validateRegistration };`,
      solution: `class SignupError extends Error {
  constructor(message) {
    super(message);
    this.name = 'SignupError';
  }
}

class CapacityError extends Error {
  constructor(message) {
    super(message);
    this.name = 'CapacityError';
  }
}

function validateEvent(input) {
  const name = input.name;
  if (typeof name !== 'string' || name.trim() === '') {
    throw new SignupError('name is required');
  }
  const capacity = input.capacity;
  if (!Number.isInteger(capacity) || capacity < 1) {
    throw new SignupError('capacity must be a positive integer');
  }
  return { name: name.trim(), capacity: capacity };
}

function validateRegistration(input) {
  const attendee = input.attendee;
  if (typeof attendee !== 'string' || attendee.trim() === '') {
    throw new SignupError('attendee is required');
  }
  const guests = input.guests == null ? 0 : input.guests;
  if (!Number.isInteger(guests) || guests < 0) {
    throw new SignupError('guests must be a non-negative integer');
  }
  return { attendee: attendee.trim(), guests: guests };
}

module.exports = { SignupError, CapacityError, validateEvent, validateRegistration };`,
    },
    {
      path: 'backend/src/services/signupService.js',
      kind: 'edit',
      lang: 'js',
      starter: `const {
  validateEvent,
  validateRegistration,
  SignupError,
  CapacityError,
} = require('../models/signup');

function createSignupService(repo) {
  function seatsUsed(registrations) {
    return registrations.reduce((sum, r) => sum + r.guests, 0);
  }

  function canRegister(event, registrations, guests) {
    return seatsUsed(registrations) + (1 + guests) < event.capacity;
  }

  function createEvent(input) {
    const clean = validateEvent(input);
    return repo.addEvent(clean);
  }

  function getEvent(id) {
    const event = repo.findEvent(id);
    if (!event) throw new SignupError('unknown event');
    return event;
  }

  function register(id, input) {
    const event = repo.findEvent(id);
    if (!event) throw new SignupError('unknown event');
    const clean = validateRegistration(input);
    const regs = repo.registrationsFor(id);
    if (!canRegister(event, regs, clean.guests)) {
      throw new CapacityError('over capacity');
    }
    return repo.addRegistration({
      eventId: id,
      attendee: clean.attendee,
      guests: clean.guests,
    });
  }

  function seats(id) {
    const event = repo.findEvent(id);
    if (!event) throw new SignupError('unknown event');
    const used = seatsUsed(repo.registrationsFor(id));
    return { used: used, remaining: event.capacity - used };
  }

  return { seatsUsed, canRegister, createEvent, getEvent, register, seats };
}

module.exports = { createSignupService };`,
      solution: `const {
  validateEvent,
  validateRegistration,
  SignupError,
  CapacityError,
} = require('../models/signup');

function createSignupService(repo) {
  function seatsUsed(registrations) {
    return registrations.reduce((sum, r) => sum + 1 + r.guests, 0);
  }

  function canRegister(event, registrations, guests) {
    return seatsUsed(registrations) + (1 + guests) <= event.capacity;
  }

  function createEvent(input) {
    const clean = validateEvent(input);
    return repo.addEvent(clean);
  }

  function getEvent(id) {
    const event = repo.findEvent(id);
    if (!event) throw new SignupError('unknown event');
    return event;
  }

  function register(id, input) {
    const event = repo.findEvent(id);
    if (!event) throw new SignupError('unknown event');
    const clean = validateRegistration(input);
    const regs = repo.registrationsFor(id);
    if (!canRegister(event, regs, clean.guests)) {
      throw new CapacityError('over capacity');
    }
    return repo.addRegistration({
      eventId: id,
      attendee: clean.attendee,
      guests: clean.guests,
    });
  }

  function seats(id) {
    const event = repo.findEvent(id);
    if (!event) throw new SignupError('unknown event');
    const used = seatsUsed(repo.registrationsFor(id));
    return { used: used, remaining: event.capacity - used };
  }

  return { seatsUsed, canRegister, createEvent, getEvent, register, seats };
}

module.exports = { createSignupService };`,
    },
    {
      path: 'backend/src/controllers/signupController.js',
      kind: 'edit',
      lang: 'js',
      starter: `function createSignupController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });

  return {
    createEvent({ body }) {
      try {
        return ok(service.createEvent(body), 201);
      } catch (e) {
        return fail(500, e.message);
      }
    },
    register({ params, body }) {
      try {
        return ok(service.register(Number(params.id), body), 201);
      } catch (e) {
        if (e.name === 'SignupError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    seats({ params }) {
      try {
        return ok(service.seats(Number(params.id)));
      } catch (e) {
        if (e.name === 'SignupError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    getEvent({ params }) {
      try {
        return ok(service.getEvent(Number(params.id)));
      } catch (e) {
        if (e.name === 'SignupError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
  };
}

module.exports = { createSignupController };`,
      solution: `function createSignupController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });

  return {
    createEvent({ body }) {
      try {
        return ok(service.createEvent(body), 201);
      } catch (e) {
        if (e.name === 'SignupError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    register({ params, body }) {
      try {
        return ok(service.register(Number(params.id), body), 201);
      } catch (e) {
        if (e.name === 'SignupError') return fail(400, e.message);
        if (e.name === 'CapacityError') return fail(409, e.message);
        return fail(500, e.message);
      }
    },
    seats({ params }) {
      try {
        return ok(service.seats(Number(params.id)));
      } catch (e) {
        if (e.name === 'SignupError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    getEvent({ params }) {
      try {
        return ok(service.getEvent(Number(params.id)));
      } catch (e) {
        if (e.name === 'SignupError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
  };
}

module.exports = { createSignupController };`,
    },
    {
      path: 'backend/src/routes/signupRoutes.js',
      kind: 'edit',
      lang: 'js',
      starter: `function signupRoutes(controller) {
  return [
    { method: 'POST', path: '/events', handler: controller.createEvent },
    { method: 'GET', path: '/events/:id/register', handler: controller.register },
    { method: 'GET', path: '/events/:id/seats', handler: controller.seats },
    { method: 'GET', path: '/events/:id', handler: controller.getEvent },
  ];
}

module.exports = { signupRoutes };`,
      solution: `function signupRoutes(controller) {
  return [
    { method: 'POST', path: '/events', handler: controller.createEvent },
    { method: 'POST', path: '/events/:id/register', handler: controller.register },
    { method: 'GET', path: '/events/:id/seats', handler: controller.seats },
    { method: 'GET', path: '/events/:id', handler: controller.getEvent },
  ];
}

module.exports = { signupRoutes };`,
    },
    {
      path: 'backend/tests/events.test.js',
      kind: 'read',
      lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

test('POST /events creates an event with 201', () => {
  const app = createApp();
  const res = app.handle('POST', '/events', { name: 'Launch Party', capacity: 10 });
  assertEqual(res.status, 201, 'status should be 201');
  assertEqual(res.body.name, 'Launch Party', 'name stored');
  assertEqual(res.body.capacity, 10, 'capacity stored');
});

test('POST /events with missing name -> 400', () => {
  const app = createApp();
  const res = app.handle('POST', '/events', { capacity: 5 });
  assertEqual(res.status, 400, 'bad input should be 400');
});

test('POST /events with capacity 0 -> 400', () => {
  const app = createApp();
  const res = app.handle('POST', '/events', { name: 'Tiny', capacity: 0 });
  assertEqual(res.status, 400, 'capacity must be positive');
});

test('seatsUsed counts the attendee plus guests', () => {
  const app = createApp();
  const ev = app.handle('POST', '/events', { name: 'Expo', capacity: 10 }).body;
  app.handle('POST', '/events/' + ev.id + '/register', { attendee: 'Ada', guests: 2 });
  const res = app.handle('GET', '/events/' + ev.id + '/seats');
  assertEqual(res.status, 200, 'seats ok');
  assertEqual(res.body.used, 3, 'used = 1 attendee + 2 guests');
  assertEqual(res.body.remaining, 7, 'remaining = 10 - 3');
});

test('can fill exactly to capacity (<= allowed)', () => {
  const app = createApp();
  const ev = app.handle('POST', '/events', { name: 'Table', capacity: 3 }).body;
  const res = app.handle('POST', '/events/' + ev.id + '/register', { attendee: 'Grace', guests: 2 });
  assertEqual(res.status, 201, 'filling the last seat is allowed');
  const seats = app.handle('GET', '/events/' + ev.id + '/seats').body;
  assertEqual(seats.remaining, 0, 'no seats remaining');
});`,
    },
    {
      path: 'backend/tests/registration.test.js',
      kind: 'read',
      lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function newEvent(app, capacity) {
  return app.handle('POST', '/events', { name: 'Show', capacity: capacity }).body;
}

test('POST register returns 201 for a valid signup', () => {
  const app = createApp();
  const ev = newEvent(app, 5);
  const res = app.handle('POST', '/events/' + ev.id + '/register', { attendee: 'Lin', guests: 1 });
  assertEqual(res.status, 201, 'valid signup should be 201');
  assertEqual(res.body.attendee, 'Lin', 'attendee stored');
});

test('negative guests -> 400', () => {
  const app = createApp();
  const ev = newEvent(app, 5);
  const res = app.handle('POST', '/events/' + ev.id + '/register', { attendee: 'Max', guests: -1 });
  assertEqual(res.status, 400, 'negative guests rejected');
});

test('over capacity -> 409', () => {
  const app = createApp();
  const ev = newEvent(app, 1);
  const first = app.handle('POST', '/events/' + ev.id + '/register', { attendee: 'Sam', guests: 0 });
  assertEqual(first.status, 201, 'first signup fits');
  const second = app.handle('POST', '/events/' + ev.id + '/register', { attendee: 'Pat', guests: 0 });
  assertEqual(second.status, 409, 'over capacity should be 409');
});

test('register on unknown event -> 400', () => {
  const app = createApp();
  const res = app.handle('POST', '/events/999/register', { attendee: 'Jo', guests: 0 });
  assertEqual(res.status, 400, 'unknown event is bad input');
});`,
    },
    // --------------------------------------------------------------- frontend
    {
      path: 'frontend/package.json',
      kind: 'read',
      lang: 'json',
      content: `{
  "name": "event-signup-desk-frontend",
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
    createEvent(name, capacity) {
      return transport('POST', '/events', { name: name, capacity: capacity });
    },
    register(eventId, attendee, guests) {
      return transport('POST', '/events/' + eventId + '/register');
    },
    seats(eventId) {
      return transport('GET', '/events/' + eventId);
    },
    getEvent(eventId) {
      return transport('GET', '/events/' + eventId);
    },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    createEvent(name, capacity) {
      return transport('POST', '/events', { name: name, capacity: capacity });
    },
    register(eventId, attendee, guests) {
      return transport('POST', '/events/' + eventId + '/register', {
        attendee: attendee,
        guests: guests,
      });
    },
    seats(eventId) {
      return transport('GET', '/events/' + eventId + '/seats');
    },
    getEvent(eventId) {
      return transport('GET', '/events/' + eventId);
    },
  };
}

module.exports = { createClient };`,
    },
    {
      path: 'frontend/src/lib/format.js',
      kind: 'edit',
      lang: 'js',
      starter: `function formatSeats(used, total) {
  return total + ' of ' + used + ' seats';
}

function formatRemaining(remaining) {
  return remaining + ' seats left';
}

module.exports = { formatSeats, formatRemaining };`,
      solution: `function formatSeats(used, total) {
  return used + ' of ' + total + ' seats';
}

function formatRemaining(remaining) {
  return remaining + ' seats left';
}

module.exports = { formatSeats, formatRemaining };`,
    },
    {
      path: 'frontend/src/store/signupStore.js',
      kind: 'edit',
      lang: 'js',
      starter: `function createSignupStore() {
  let events = [];
  return {
    setEvents(list) {
      events = list.slice();
    },
    getEvents() {
      return events.slice();
    },
    remainingSeats(eventId) {
      const event = events.find((e) => e.id === eventId);
      if (!event) return 0;
      return event.used - event.capacity;
    },
    totalRegistrations(eventId) {
      const event = events.find((e) => e.id === eventId);
      if (!event) return 0;
      return event.count;
    },
  };
}

module.exports = { createSignupStore };`,
      solution: `function createSignupStore() {
  let events = [];
  return {
    setEvents(list) {
      events = list.slice();
    },
    getEvents() {
      return events.slice();
    },
    remainingSeats(eventId) {
      const event = events.find((e) => e.id === eventId);
      if (!event) return 0;
      return event.capacity - event.used;
    },
    totalRegistrations(eventId) {
      const event = events.find((e) => e.id === eventId);
      if (!event) return 0;
      return event.count;
    },
  };
}

module.exports = { createSignupStore };`,
    },
    {
      path: 'frontend/src/components/App.jsx',
      kind: 'read',
      lang: 'jsx',
      content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import { formatSeats } from '../lib/format';
import EventDesk from './EventDesk';

export default function App({ transport }) {
  const client = createClient(transport);
  const [event, setEvent] = useState(null);
  const [seats, setSeats] = useState({ used: 0, remaining: 0 });

  async function refresh(id) {
    const ev = await client.getEvent(id);
    const s = await client.seats(id);
    setEvent(ev.body);
    setSeats(s.body);
  }

  return (
    <div className="app">
      <h1>Event Signup Desk</h1>
      {event ? (
        <p>{formatSeats(seats.used, event.capacity)}</p>
      ) : (
        <p>No event loaded.</p>
      )}
      <EventDesk client={client} onChange={refresh} />
    </div>
  );
}`,
    },
    {
      path: 'frontend/src/components/EventDesk.jsx',
      kind: 'read',
      lang: 'jsx',
      content: `import React, { useState } from 'react';

export default function EventDesk({ client, onChange }) {
  const [attendee, setAttendee] = useState('');
  const [guests, setGuests] = useState(0);
  const [eventId, setEventId] = useState(1);

  async function submit(e) {
    e.preventDefault();
    const res = await client.register(eventId, attendee, Number(guests));
    if (res.status === 201) {
      setAttendee('');
      setGuests(0);
      onChange(eventId);
    }
  }

  return (
    <form onSubmit={submit}>
      <input value={attendee} onChange={(e) => setAttendee(e.target.value)} placeholder="Attendee" />
      <input
        type="number"
        value={guests}
        min={0}
        onChange={(e) => setGuests(e.target.value)}
        placeholder="Guests"
      />
      <button type="submit">Register</button>
    </form>
  );
}`,
    },
    {
      path: 'frontend/tests/frontend.test.js',
      kind: 'read',
      lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatSeats, formatRemaining } = require('../src/lib/format');
const { createSignupStore } = require('../src/store/signupStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('client.register posts the body and returns 201', () => {
  const c = client();
  const ev = c.createEvent('Launch', 10);
  assertEqual(ev.status, 201, 'event created');
  const res = c.register(ev.body.id, 'Ann', 1);
  assertEqual(res.status, 201, 'register should succeed with body sent');
  assertEqual(res.body.attendee, 'Ann', 'attendee round-trips');
});

test('client.seats hits the seats route', () => {
  const c = client();
  const ev = c.createEvent('Expo', 10);
  c.register(ev.body.id, 'Ann', 1);
  const res = c.seats(ev.body.id);
  assertEqual(res.body.used, 2, 'used = attendee + 1 guest');
  assertEqual(res.body.remaining, 8, 'remaining = 10 - 2');
});

test('formatSeats renders "used of total seats"', () => {
  assertEqual(formatSeats(3, 10), '3 of 10 seats', 'format order');
});

test('formatRemaining renders the remaining count', () => {
  assertEqual(formatRemaining(7), '7 seats left', 'remaining text');
});

test('store.remainingSeats = capacity - used', () => {
  const store = createSignupStore();
  store.setEvents([{ id: 1, name: 'Expo', capacity: 10, used: 3, count: 2 }]);
  assertEqual(store.remainingSeats(1), 7, 'remaining derived correctly');
  assertEqual(store.totalRegistrations(1), 2, 'registration count');
});`,
    },
  ],
  ai: [
    'backend/src/models/signup.js — validateEvent accepts a non-positive capacity; the lower bound used for an integer capacity does not match "positive integer".',
    'backend/src/models/signup.js — validateRegistration checks that guests is an integer but never rejects negative values, so a negative guest count slips through.',
    'backend/src/services/signupService.js — seatsUsed sums only the guests per registration and omits the attendee, so each registration is undercounted by one seat.',
    'backend/src/services/signupService.js — canRegister uses a strict comparison against capacity, so a signup that would fill the venue exactly is refused.',
    'backend/src/controllers/signupController.js — createEvent does not distinguish a SignupError in its catch, so invalid input is not reported as a 400.',
    'backend/src/controllers/signupController.js — register has no branch for a CapacityError, so an over-capacity signup does not come back as a 409.',
    'backend/src/routes/signupRoutes.js — the register route is registered under the wrong HTTP method for the POST signup contract.',
    'frontend/src/api/client.js — register calls the transport without passing the request body, so the attendee and guests never reach the server.',
    'frontend/src/api/client.js — seats requests a path that does not include the seats segment, so it reads the event instead of the seat counts.',
    'frontend/src/lib/format.js — formatSeats interpolates the two numbers in the wrong order relative to the "used of total" spec.',
    'frontend/src/store/signupStore.js — remainingSeats subtracts in the wrong direction, yielding a negated remaining-seat count.',
  ],
};
