// Room Booking Desk — in-browser full-stack bug-fix challenge
export default {
  id: 'room-booking-desk',
  n: 0,
  emoji: '🏢',
  title: 'Room Booking Desk — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 11,
  description:
    'A full-stack meeting-room booking desk: an Express-style backend (model, repository, service, controller, routes) and a React frontend (api client, lib, store). It books rooms with half-open overlap checks and computes cancellation fees by lead time. 11 bugs are planted across BOTH sides — overlap math, cancel-fee tiers and rounding, time validation, a status code, routing, and the client/formatting/store. Fix them all; do not edit the tests.',
  readme: `# Room Booking Desk (Full Stack)

Bugs are planted in BOTH the backend and the frontend. Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                                  builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/booking.js                       validateTimes + BookingError/OverlapError + DAY/HOUR constants
  src/repositories/roomRepository.js          in-memory rooms + bookings
  src/services/roomService.js                 overlaps, cancelFee, booking rules
  src/controllers/roomController.js           request handlers -> { status, body }
  src/routes/roomRoutes.js                    method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting (cents -> $X.XX)
  src/store/roomStore.js       derived booking count per room
  src/components/*.jsx          React UI (reference only, not tested)

## HTTP contract
  POST  /rooms                   create a room { name } (201)
  POST  /rooms/:id/book          book a room { startMs, endMs } (201; overlap -> 409; bad times -> 400)
  POST  /bookings/:id/cancel     cancel a booking { cancelMs, priceCents } (200; returns { fee })
  GET   /rooms/:id/bookings      list bookings for a room

## rules
  - overlaps(aStart, aEnd, bStart, bEnd): intervals are HALF-OPEN. They overlap only when
    aStart < bEnd && bStart < aEnd. Touching ends (a ends exactly when b starts) do NOT overlap.
  - validateTimes: endMs must be strictly greater than startMs, else a BookingError (400).
  - cancelFee(startMs, cancelMs, priceCents): lead = startMs - cancelMs.
      lead >= 24h  -> fee 0
      lead >= 1h   -> 50% of price, rounded HALF UP
      otherwise (under 1h, or cancelling after the start) -> full price
  - DAY = 86400000, HOUR = 3600000.`,
  tests: ['backend/tests/booking.test.js', 'backend/tests/fees.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "room-booking-desk-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createRoomRepository } = require('./repositories/roomRepository');
const { createRoomService } = require('./services/roomService');
const { createRoomController } = require('./controllers/roomController');
const { roomRoutes } = require('./routes/roomRoutes');

function createApp() {
  const repo = createRoomRepository();
  const service = createRoomService(repo);
  const controller = createRoomController(service);
  const routes = roomRoutes(controller);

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
    { path: 'backend/src/models/booking.js', kind: 'edit', lang: 'js',
      starter: `const DAY = 86400000;
const HOUR = 3600000;

class BookingError extends Error {
  constructor(message) { super(message); this.name = 'BookingError'; }
}

class OverlapError extends Error {
  constructor(message) { super(message); this.name = 'OverlapError'; }
}

function validateTimes(startMs, endMs) {
  return;
}

module.exports = { DAY, HOUR, BookingError, OverlapError, validateTimes };`,
      solution: `const DAY = 86400000;
const HOUR = 3600000;

class BookingError extends Error {
  constructor(message) { super(message); this.name = 'BookingError'; }
}

class OverlapError extends Error {
  constructor(message) { super(message); this.name = 'OverlapError'; }
}

function validateTimes(startMs, endMs) {
  if (!(endMs > startMs)) throw new BookingError('endMs must be greater than startMs');
}

module.exports = { DAY, HOUR, BookingError, OverlapError, validateTimes };` },
    { path: 'backend/src/repositories/roomRepository.js', kind: 'read', lang: 'js', content: `function createRoomRepository() {
  const rooms = [];
  const bookings = [];
  let nextRoomId = 1;
  let nextBookingId = 1;
  return {
    addRoom(d) { const r = { id: nextRoomId++, name: d.name }; rooms.push(r); return r; },
    findRoom(id) { return rooms.find((r) => r.id === id); },
    addBooking(d) {
      const b = { id: nextBookingId++, roomId: d.roomId, startMs: d.startMs, endMs: d.endMs };
      bookings.push(b);
      return b;
    },
    findBooking(id) { return bookings.find((b) => b.id === id); },
    bookingsForRoom(roomId) { return bookings.filter((b) => b.roomId === roomId); },
  };
}

module.exports = { createRoomRepository };` },
    { path: 'backend/src/services/roomService.js', kind: 'edit', lang: 'js',
      starter: `const { BookingError, OverlapError, validateTimes, DAY, HOUR } = require('../models/booking');

function overlaps(aStart, aEnd, bStart, bEnd) {
  return aStart <= bEnd && bStart <= aEnd;
}

function cancelFee(startMs, cancelMs, priceCents) {
  const lead = startMs - cancelMs;
  if (lead > DAY) return 0;
  if (lead > HOUR) return Math.floor(priceCents / 2);
  return priceCents;
}

function createRoomService(repo) {
  return {
    addRoom(d) { return repo.addRoom(d); },
    getRoom(id) { return repo.findRoom(id); },
    listBookings(roomId) { return repo.bookingsForRoom(roomId); },
    book(roomId, startMs, endMs) {
      validateTimes(startMs, endMs);
      const existing = repo.bookingsForRoom(roomId);
      for (const b of existing) {
        if (overlaps(startMs, endMs, b.startMs, b.endMs)) throw new OverlapError('overlaps an existing booking');
      }
      return repo.addBooking({ roomId: roomId, startMs: startMs, endMs: endMs });
    },
    cancel(bookingId, cancelMs, priceCents) {
      const b = repo.findBooking(bookingId);
      if (!b) throw new BookingError('booking not found');
      return { fee: cancelFee(b.startMs, cancelMs, priceCents) };
    },
  };
}

module.exports = { createRoomService, overlaps, cancelFee };`,
      solution: `const { BookingError, OverlapError, validateTimes, DAY, HOUR } = require('../models/booking');

function overlaps(aStart, aEnd, bStart, bEnd) {
  return aStart < bEnd && bStart < aEnd;
}

function cancelFee(startMs, cancelMs, priceCents) {
  const lead = startMs - cancelMs;
  if (lead >= DAY) return 0;
  if (lead >= HOUR) return Math.round(priceCents / 2);
  return priceCents;
}

function createRoomService(repo) {
  return {
    addRoom(d) { return repo.addRoom(d); },
    getRoom(id) { return repo.findRoom(id); },
    listBookings(roomId) { return repo.bookingsForRoom(roomId); },
    book(roomId, startMs, endMs) {
      validateTimes(startMs, endMs);
      const existing = repo.bookingsForRoom(roomId);
      for (const b of existing) {
        if (overlaps(startMs, endMs, b.startMs, b.endMs)) throw new OverlapError('overlaps an existing booking');
      }
      return repo.addBooking({ roomId: roomId, startMs: startMs, endMs: endMs });
    },
    cancel(bookingId, cancelMs, priceCents) {
      const b = repo.findBooking(bookingId);
      if (!b) throw new BookingError('booking not found');
      return { fee: cancelFee(b.startMs, cancelMs, priceCents) };
    },
  };
}

module.exports = { createRoomService, overlaps, cancelFee };` },
    { path: 'backend/src/controllers/roomController.js', kind: 'edit', lang: 'js',
      starter: `function createRoomController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    createRoom({ body }) { return ok(service.addRoom(body), 201); },
    book({ params, body }) {
      try {
        return ok(service.book(Number(params.id), body.startMs, body.endMs), 201);
      } catch (e) {
        if (e.name === 'OverlapError') return fail(400, e.message);
        if (e.name === 'BookingError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    cancel({ params, body }) {
      try {
        return ok(service.cancel(Number(params.id), body.cancelMs, body.priceCents));
      } catch (e) {
        if (e.name === 'BookingError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    listBookings({ params }) { return ok(service.listBookings(Number(params.id))); },
  };
}

module.exports = { createRoomController };`,
      solution: `function createRoomController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    createRoom({ body }) { return ok(service.addRoom(body), 201); },
    book({ params, body }) {
      try {
        return ok(service.book(Number(params.id), body.startMs, body.endMs), 201);
      } catch (e) {
        if (e.name === 'OverlapError') return fail(409, e.message);
        if (e.name === 'BookingError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    cancel({ params, body }) {
      try {
        return ok(service.cancel(Number(params.id), body.cancelMs, body.priceCents));
      } catch (e) {
        if (e.name === 'BookingError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    listBookings({ params }) { return ok(service.listBookings(Number(params.id))); },
  };
}

module.exports = { createRoomController };` },
    { path: 'backend/src/routes/roomRoutes.js', kind: 'edit', lang: 'js',
      starter: `function roomRoutes(c) {
  return [
    { method: 'POST', path: '/rooms', handler: c.createRoom },
    { method: 'POST', path: '/rooms/:id/book', handler: c.book },
    { method: 'PUT', path: '/bookings/:id/cancel', handler: c.cancel },
    { method: 'GET', path: '/rooms/:id/bookings', handler: c.listBookings },
  ];
}

module.exports = { roomRoutes };`,
      solution: `function roomRoutes(c) {
  return [
    { method: 'POST', path: '/rooms', handler: c.createRoom },
    { method: 'POST', path: '/rooms/:id/book', handler: c.book },
    { method: 'POST', path: '/bookings/:id/cancel', handler: c.cancel },
    { method: 'GET', path: '/rooms/:id/bookings', handler: c.listBookings },
  ];
}

module.exports = { roomRoutes };` },
    { path: 'backend/tests/booking.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function setup() {
  const app = createApp();
  const room = app.handle('POST', '/rooms', { name: 'Alpha' }).body;
  const book = (startMs, endMs) => app.handle('POST', '/rooms/' + room.id + '/book', { startMs: startMs, endMs: endMs });
  return { app, room, book };
}

test('creates a room (201)', () => {
  const app = createApp();
  assertEqual(app.handle('POST', '/rooms', { name: 'Alpha' }).status, 201);
});

test('books a room on the happy path (201)', () => {
  const { book } = setup();
  const r = book(0, 100);
  assertEqual(r.status, 201);
  assertEqual(r.body.startMs, 0);
  assertEqual(r.body.endMs, 100);
});

test('touching ends do not overlap (201)', () => {
  const { book } = setup();
  assertEqual(book(0, 100).status, 201);
  assertEqual(book(100, 200).status, 201);
});

test('a real overlap is rejected with 409', () => {
  const { book } = setup();
  book(0, 100);
  assertEqual(book(50, 150).status, 409);
});

test('a booking that fully contains another is 409', () => {
  const { book } = setup();
  book(100, 200);
  assertEqual(book(0, 300).status, 409);
});

test('rejects endMs <= startMs with 400', () => {
  const { book } = setup();
  assertEqual(book(200, 100).status, 400);
  assertEqual(book(100, 100).status, 400);
});

test('lists bookings for a room', () => {
  const { app, room, book } = setup();
  book(0, 100);
  book(100, 200);
  assertEqual(app.handle('GET', '/rooms/' + room.id + '/bookings').body.length, 2);
});` },
    { path: 'backend/tests/fees.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

const DAY = 86400000;
const HOUR = 3600000;

function setupBooking(startMs, endMs) {
  const app = createApp();
  const room = app.handle('POST', '/rooms', { name: 'Alpha' }).body;
  const b = app.handle('POST', '/rooms/' + room.id + '/book', { startMs: startMs, endMs: endMs }).body;
  const cancel = (cancelMs, priceCents) => app.handle('POST', '/bookings/' + b.id + '/cancel', { cancelMs: cancelMs, priceCents: priceCents });
  return { app, room, b, cancel };
}

test('the cancel route responds (not 404)', () => {
  const { cancel } = setupBooking(2 * DAY, 2 * DAY + 100);
  assertEqual(cancel(0, 1000).status, 200);
});

test('no fee when cancelling at least 24h ahead', () => {
  const { cancel } = setupBooking(DAY, DAY + 100);
  assertEqual(cancel(0, 1000).body.fee, 0);
});

test('half fee between 1h and 24h, rounded half up', () => {
  const { cancel } = setupBooking(2 * HOUR, 2 * HOUR + 100);
  assertEqual(cancel(0, 999).body.fee, 500);
});

test('half fee exactly at the 1h boundary', () => {
  const { cancel } = setupBooking(HOUR, HOUR + 100);
  assertEqual(cancel(0, 1000).body.fee, 500);
});

test('full fee under 1h of lead', () => {
  const { cancel } = setupBooking(HOUR, HOUR + 100);
  assertEqual(cancel(HOUR - 1, 1000).body.fee, 1000);
});

test('full fee when cancelling after the start', () => {
  const { cancel } = setupBooking(1000, 2000);
  assertEqual(cancel(5000, 1000).body.fee, 1000);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "room-booking-desk-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    addRoom(data) { return transport('POST', '/rooms', data); },
    book(roomId, body) { return transport('POST', '/rooms/' + roomId + '/bookings', body); },
    cancel(bookingId, body) { return transport('POST', '/bookings/' + bookingId + '/cancel'); },
    listBookings(roomId) { return transport('GET', '/rooms/' + roomId + '/bookings'); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    addRoom(data) { return transport('POST', '/rooms', data); },
    book(roomId, body) { return transport('POST', '/rooms/' + roomId + '/book', body); },
    cancel(bookingId, body) { return transport('POST', '/bookings/' + bookingId + '/cancel', body); },
    listBookings(roomId) { return transport('GET', '/rooms/' + roomId + '/bookings'); },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatCents(cents) {
  return '$' + cents;
}

module.exports = { formatCents };`,
      solution: `function formatCents(cents) {
  return '$' + (cents / 100).toFixed(2);
}

module.exports = { formatCents };` },
    { path: 'frontend/src/store/roomStore.js', kind: 'edit', lang: 'js',
      starter: `function selectBookingCount(bookings, roomId) {
  return bookings.length;
}

module.exports = { selectBookingCount };`,
      solution: `function selectBookingCount(bookings, roomId) {
  return bookings.filter((b) => b.roomId === roomId).length;
}

module.exports = { selectBookingCount };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import RoomList from './RoomList';

export default function App({ transport }) {
  const client = createClient(transport);
  const [rooms, setRooms] = useState([]);

  const addRoom = () => {
    const r = client.addRoom({ name: 'Room ' + (rooms.length + 1) }).body;
    setRooms(rooms.concat(Object.assign({ bookings: [] }, r)));
  };

  return (
    <div className="app">
      <h1>Room Booking Desk</h1>
      <button onClick={addRoom}>Add room</button>
      <RoomList rooms={rooms} />
    </div>
  );
}` },
    { path: 'frontend/src/components/RoomList.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatCents } from '../lib/format';
import { selectBookingCount } from '../store/roomStore';

export default function RoomList({ rooms }) {
  return (
    <ul className="room-list">
      {rooms.map((room) => (
        <li key={room.id} className="room-row">
          <span className="name">{room.name}</span>
          <span className="count">{selectBookingCount(room.bookings || [], room.id)} booked</span>
          <span className="rate">{formatCents(room.priceCents || 0)}</span>
        </li>
      ))}
    </ul>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatCents } = require('../src/lib/format');
const { selectBookingCount } = require('../src/store/roomStore');

const HOUR = 3600000;

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('addRoom hits the right route (201)', () => {
  assertEqual(client().addRoom({ name: 'Alpha' }).status, 201);
});

test('book posts to the right route (201)', () => {
  const c = client();
  const room = c.addRoom({ name: 'Alpha' }).body;
  assertEqual(c.book(room.id, { startMs: 0, endMs: 100 }).status, 201);
});

test('cancel posts its body and returns a fee', () => {
  const c = client();
  const room = c.addRoom({ name: 'Alpha' }).body;
  const b = c.book(room.id, { startMs: 10 * HOUR, endMs: 10 * HOUR + 100 }).body;
  assertEqual(c.cancel(b.id, { cancelMs: 0, priceCents: 1000 }).body.fee, 500);
});

test('formatCents renders dollars and cents', () => {
  assertEqual(formatCents(1999), '$19.99');
  assertEqual(formatCents(500), '$5.00');
});

test('selectBookingCount counts only the given room', () => {
  const bookings = [{ roomId: 1 }, { roomId: 1 }, { roomId: 2 }];
  assertEqual(selectBookingCount(bookings, 1), 2);
});` },
  ],
  ai: [
    'backend/src/models/booking.js: validateTimes never throws — it must reject endMs <= startMs with a BookingError.',
    'backend/src/services/roomService.js: overlaps uses <= on both ends, so bookings that merely touch (one ends exactly when the next starts) are treated as a clash; half-open intervals overlap only on strict <.',
    'backend/src/services/roomService.js: cancelFee uses lead > DAY for the free tier, so a cancel exactly 24h ahead is charged instead of being free (boundary should be >=).',
    'backend/src/services/roomService.js: cancelFee uses lead > HOUR for the half tier, so a cancel exactly 1h ahead falls through to full price instead of half (boundary should be >=).',
    'backend/src/services/roomService.js: the half fee uses Math.floor, so an odd price rounds down; it should round HALF UP.',
    'backend/src/controllers/roomController.js: an OverlapError is returned as 400 — an overlap should be 409.',
    'backend/src/routes/roomRoutes.js: the cancel route is registered with the wrong HTTP method, so POST to it 404s.',
    'frontend/src/api/client.js: book posts to the wrong path (/bookings instead of /book), so the request 404s.',
    'frontend/src/api/client.js: cancel never forwards its body, so cancelMs and priceCents are lost and the fee is wrong.',
    'frontend/src/lib/format.js: formatCents does not divide cents by 100 or show two decimals.',
    'frontend/src/store/roomStore.js: selectBookingCount returns the length of all bookings instead of only those for the given room.',
  ],
};
