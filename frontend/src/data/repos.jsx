// Ai Coding — full multi-file repo challenges (Amazon AI-assisted OA style).
// Each project is a small app with ~10 planted bugs across several files and a
// failing test suite. The user edits the source files in a VS Code-style IDE,
// runs the suite (it really executes via repoengine), and an AI assistant gives
// hints by file (never the fix). Reuse the shared meta/rules from aicoding.js.

import { AI_META, RULES, HOW_TO } from './aicoding.js';
import returnsDesk from './repos/returns-desk.js';
import leaveDesk from './repos/leave-desk.js';
import stockCountDesk from './repos/stock-count-desk.js';
import helpDesk from './repos/help-desk.js';
import equipmentLoanDesk from './repos/equipment-loan-desk.js';
import shiftRosterDesk from './repos/shift-roster-desk.js';
import eventSignupDesk from './repos/event-signup-desk.js';
import workOrderDesk from './repos/work-order-desk.js';
import roomBookingDesk from './repos/room-booking-desk.js';

export { AI_META };

// ── Movie Watchlist API ─────────────────────────────────────────────────────
const movieWatchlist = {
  id: 'movie-watchlist',
  n: 1,
  emoji: '🎬',
  title: 'Movie Watchlist API',
  domain: 'Movies, search, and a personal watchlist',
  stack: 'Node.js',
  bugCount: 10,
  description:
    'A small movie service: add movies, search and list them, and manage a personal watchlist. The test suite is failing — 10 bugs are spread across the source files. Fix them all without touching the tests.',
  readme: `# Movie Watchlist API

A tiny in-memory movie service. \`createApp()\` returns the API below.

## Movies
- addMovie({ title, year, rating, genre })
  - title: required, non-empty, stored TRIMMED.
  - year: integer >= 1888.
  - rating: a number from 0 to 10 INCLUSIVE.
  - genre: one of action, comedy, drama, horror, sci-fi — CASE-INSENSITIVE, stored lowercase.
  - Invalid input throws; a valid call returns the stored movie with a new id.
- searchMovies(query): titles that CONTAIN query, CASE-INSENSITIVE, sorted by title (A→Z).
- listMovies({ sort }): sort "title" (A→Z, default) or "rating" (HIGHEST first, ties A→Z).

## Watchlist
- addToWatchlist(movieId): adds the movie; IDEMPOTENT (adding twice keeps one entry); unknown id throws.
- removeFromWatchlist(movieId): removes ONLY that movie.
- markWatched(movieId): marks the STORED entry as watched.
- watchlistSummary(): { total, watched, unwatched }.

## Files
- src/app.js, src/store.js — wiring (read-only).
- src/validators.js, src/movies.js, src/watchlist.js — logic (fix these).
- tests/ — the suite (read-only).`,

  tests: ['tests/movies.test.js', 'tests/watchlist.test.js'],

  files: [
    // ---- read-only wiring ----
    {
      path: 'src/store.js', kind: 'read', lang: 'js',
      content: `function createStore() {
  return { movies: [], watchlist: [], nextId: 1 };
}

module.exports = { createStore };`,
    },
    {
      path: 'src/app.js', kind: 'read', lang: 'js',
      content: `const { createStore } = require('./store');
const { validateMovie } = require('./validators');
const createMovies = require('./movies');
const createWatchlist = require('./watchlist');

function createApp() {
  const store = createStore();
  const movies = createMovies(store);
  const watchlist = createWatchlist(store);

  return {
    addMovie(input) {
      const clean = validateMovie(input);
      const movie = Object.assign({ id: store.nextId++ }, clean);
      store.movies.push(movie);
      return movie;
    },
    getMovies: () => store.movies.slice(),
    searchMovies: (q) => movies.searchMovies(q),
    listMovies: (opts) => movies.listMovies(opts),
    addToWatchlist: (id) => watchlist.addToWatchlist(id),
    removeFromWatchlist: (id) => watchlist.removeFromWatchlist(id),
    markWatched: (id) => watchlist.markWatched(id),
    watchlistSummary: () => watchlist.summary(),
    getWatchlist: () => store.watchlist.slice(),
  };
}

module.exports = { createApp };`,
    },

    // ---- editable logic (buggy) ----
    {
      path: 'src/validators.js', kind: 'edit', lang: 'js',
      starter: `class ValidationError extends Error {}

const GENRES = ['action', 'comedy', 'drama', 'horror', 'sci-fi'];

function validateMovie(input) {
  const title = input.title;
  if (title == null) throw new ValidationError('title is required');

  const year = input.year;
  if (!Number.isInteger(year) || year < 1888) throw new ValidationError('year must be an integer >= 1888');

  const rating = input.rating;
  if (typeof rating !== 'number' || rating < 0 || rating >= 10) throw new ValidationError('rating must be 0..10');

  const genre = input.genre;
  if (!GENRES.includes(genre)) throw new ValidationError('unknown genre');

  return { title, year, rating, genre };
}

module.exports = { validateMovie, ValidationError, GENRES };`,
      solution: `class ValidationError extends Error {}

const GENRES = ['action', 'comedy', 'drama', 'horror', 'sci-fi'];

function validateMovie(input) {
  const title = typeof input.title === 'string' ? input.title.trim() : '';
  if (!title) throw new ValidationError('title is required');

  const year = input.year;
  if (!Number.isInteger(year) || year < 1888) throw new ValidationError('year must be an integer >= 1888');

  const rating = input.rating;
  if (typeof rating !== 'number' || rating < 0 || rating > 10) throw new ValidationError('rating must be 0..10');

  const genre = typeof input.genre === 'string' ? input.genre.toLowerCase() : '';
  if (!GENRES.includes(genre)) throw new ValidationError('unknown genre');

  return { title, year, rating, genre };
}

module.exports = { validateMovie, ValidationError, GENRES };`,
    },
    {
      path: 'src/movies.js', kind: 'edit', lang: 'js',
      starter: `module.exports = function createMovies(store) {
  return {
    searchMovies(query) {
      const q = String(query == null ? '' : query);
      return store.movies.filter((m) => m.title.includes(q));
    },
    listMovies(options) {
      const sort = (options && options.sort) || 'title';
      const list = store.movies.slice();
      if (sort === 'rating') list.sort((a, b) => a.rating - b.rating || a.title.localeCompare(b.title));
      else list.sort((a, b) => a.title.localeCompare(b.title));
      return list;
    },
  };
};`,
      solution: `module.exports = function createMovies(store) {
  return {
    searchMovies(query) {
      const q = String(query == null ? '' : query).toLowerCase();
      return store.movies
        .filter((m) => m.title.toLowerCase().includes(q))
        .sort((a, b) => a.title.localeCompare(b.title));
    },
    listMovies(options) {
      const sort = (options && options.sort) || 'title';
      const list = store.movies.slice();
      if (sort === 'rating') list.sort((a, b) => b.rating - a.rating || a.title.localeCompare(b.title));
      else list.sort((a, b) => a.title.localeCompare(b.title));
      return list;
    },
  };
};`,
    },
    {
      path: 'src/watchlist.js', kind: 'edit', lang: 'js',
      starter: `module.exports = function createWatchlist(store) {
  function requireMovie(movieId) {
    if (!store.movies.some((m) => m.id === movieId)) throw new Error('movie not found');
  }
  return {
    addToWatchlist(movieId) {
      requireMovie(movieId);
      store.watchlist.push({ movieId, watched: false });
    },
    removeFromWatchlist(movieId) {
      store.watchlist = store.watchlist.filter((w) => w.movieId === movieId);
    },
    markWatched(movieId) {
      const entry = Object.assign({}, store.watchlist.find((w) => w.movieId === movieId));
      entry.watched = true;
    },
    summary() {
      const watched = store.watchlist.filter((w) => !w.watched).length;
      const total = store.watchlist.length;
      return { total, watched, unwatched: total - watched };
    },
  };
};`,
      solution: `module.exports = function createWatchlist(store) {
  function requireMovie(movieId) {
    if (!store.movies.some((m) => m.id === movieId)) throw new Error('movie not found');
  }
  return {
    addToWatchlist(movieId) {
      requireMovie(movieId);
      if (store.watchlist.some((w) => w.movieId === movieId)) return;
      store.watchlist.push({ movieId, watched: false });
    },
    removeFromWatchlist(movieId) {
      store.watchlist = store.watchlist.filter((w) => w.movieId !== movieId);
    },
    markWatched(movieId) {
      const entry = store.watchlist.find((w) => w.movieId === movieId);
      if (!entry) throw new Error('not in watchlist');
      entry.watched = true;
    },
    summary() {
      const watched = store.watchlist.filter((w) => w.watched).length;
      const total = store.watchlist.length;
      return { total, watched, unwatched: total - watched };
    },
  };
};`,
    },

    // ---- read-only tests ----
    {
      path: 'tests/movies.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual, assertThrows } = require('@test');
const { createApp } = require('../src/app');

test('addMovie stores a valid movie with an id', () => {
  const app = createApp();
  const m = app.addMovie({ title: 'Up', year: 2009, rating: 8.3, genre: 'drama' });
  assert(m.id === 1, 'first movie should get id 1');
  assertEqual(app.getMovies().length, 1);
});

test('addMovie trims the title', () => {
  const app = createApp();
  const m = app.addMovie({ title: '  Up  ', year: 2009, rating: 8.3, genre: 'drama' });
  assertEqual(m.title, 'Up');
});

test('addMovie rejects a blank title', () => {
  const app = createApp();
  assertThrows(() => app.addMovie({ title: '   ', year: 2009, rating: 8.3, genre: 'drama' }));
});

test('addMovie accepts a rating of exactly 10', () => {
  const app = createApp();
  const m = app.addMovie({ title: 'Perfect', year: 2001, rating: 10, genre: 'drama' });
  assertEqual(m.rating, 10);
});

test('addMovie accepts a genre in any case', () => {
  const app = createApp();
  const m = app.addMovie({ title: 'Funny', year: 2010, rating: 7, genre: 'Comedy' });
  assertEqual(m.genre, 'comedy');
});

test('searchMovies is case-insensitive', () => {
  const app = createApp();
  app.addMovie({ title: 'Up', year: 2009, rating: 8, genre: 'drama' });
  assertEqual(app.searchMovies('up').length, 1);
});

test('searchMovies returns results sorted by title', () => {
  const app = createApp();
  app.addMovie({ title: 'Zing', year: 2009, rating: 8, genre: 'drama' });
  app.addMovie({ title: 'Alpha', year: 2009, rating: 8, genre: 'drama' });
  assertEqual(app.searchMovies('').map((m) => m.title), ['Alpha', 'Zing']);
});

test('listMovies by rating is highest first', () => {
  const app = createApp();
  app.addMovie({ title: 'Low', year: 2009, rating: 5, genre: 'drama' });
  app.addMovie({ title: 'High', year: 2009, rating: 9, genre: 'drama' });
  assertEqual(app.listMovies({ sort: 'rating' })[0].title, 'High');
});`,
    },
    {
      path: 'tests/watchlist.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function seed(app, n) {
  const ids = [];
  for (let i = 0; i < n; i++) ids.push(app.addMovie({ title: 'M' + i, year: 2009, rating: 7, genre: 'drama' }).id);
  return ids;
}

test('addToWatchlist is idempotent', () => {
  const app = createApp();
  const [id] = seed(app, 1);
  app.addToWatchlist(id);
  app.addToWatchlist(id);
  assertEqual(app.getWatchlist().length, 1);
});

test('removeFromWatchlist removes only the given movie', () => {
  const app = createApp();
  const [a, b] = seed(app, 2);
  app.addToWatchlist(a);
  app.addToWatchlist(b);
  app.removeFromWatchlist(a);
  const left = app.getWatchlist();
  assertEqual(left.length, 1);
  assertEqual(left[0].movieId, b);
});

test('markWatched persists on the stored entry', () => {
  const app = createApp();
  const [id] = seed(app, 1);
  app.addToWatchlist(id);
  app.markWatched(id);
  assertEqual(app.getWatchlist()[0].watched, true);
});

test('watchlistSummary counts watched and unwatched', () => {
  const app = createApp();
  const [a, b, c] = seed(app, 3);
  app.addToWatchlist(a); app.addToWatchlist(b); app.addToWatchlist(c);
  app.markWatched(a); app.markWatched(b);
  assertEqual(app.watchlistSummary(), { total: 3, watched: 2, unwatched: 1 });
});`,
    },
  ],

  ai: [
    'src/validators.js: the title is stored as-is and a blank title is accepted — the README says title is required, non-empty, and stored trimmed.',
    'src/validators.js: the rating check rejects a valid value — compare the comparison operator against "rating 0 to 10 inclusive".',
    'src/validators.js: genre is compared without normalising case — the README says genre is case-insensitive and stored lowercase.',
    'src/movies.js: searchMovies compares titles without lowercasing — the README says search is case-insensitive.',
    'src/movies.js: searchMovies returns matches in insertion order — the README says results are sorted by title.',
    'src/movies.js: listMovies({ sort: "rating" }) orders the wrong way — the README says highest rating first.',
    'src/watchlist.js: addToWatchlist can add the same movie twice — the README says it is idempotent.',
    'src/watchlist.js: removeFromWatchlist keeps the wrong entries — read the filter condition carefully.',
    'src/watchlist.js: markWatched updates a copy of the entry, so the change is lost — it must update the stored entry.',
    'src/watchlist.js: summary counts the wrong group as "watched".',
  ],
};

// ── Movie Search API ────────────────────────────────────────────────────────
const movieSearch = {
  id: 'movie-search',
  n: 2,
  emoji: '🔎',
  title: 'Movie Catalog Search — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 13,
  description:
    'A full-stack movie catalog with search: an Express-style backend (model, repository, service, controller, routes) and a React frontend (api client, lib, store). 13 bugs are planted across BOTH sides — the five search rules, validation, routing, and the client/formatting. Fix them all so every test passes.',
  readme: `# Movie Catalog Search (Full Stack)

Bugs are planted in BOTH the backend and the frontend. Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                               builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/movie.js                      validateMovie + ValidationError
  src/repositories/movieRepository.js      in-memory data access
  src/services/searchService.js            the five search rules
  src/controllers/searchController.js      request handlers -> { status, body }
  src/routes/searchRoutes.js               method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting
  src/store/resultsStore.js    derived summary over results
  src/components/*.jsx          React UI (reference only, not tested)

## HTTP contract
  POST   /movies            create a movie (201); invalid input -> 400
  GET    /movies            list movies
  GET    /movies/search     search; body { q, genre?, minRating? }

## search — five rules
  1. Title CONTAINS q, CASE-INSENSITIVE.
  2. q is TRIMMED; empty/all-spaces returns everything.
  3. genre (optional): keep that genre, CASE-INSENSITIVE.
  4. minRating (optional): keep rating >= minRating (INCLUSIVE).
  5. Sort by rating HIGHEST first, ties by title A to Z.`,
  tests: ['backend/tests/search.test.js', 'backend/tests/catalog.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "movie-catalog-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createMovieRepository } = require('./repositories/movieRepository');
const { createSearchService } = require('./services/searchService');
const { createSearchController } = require('./controllers/searchController');
const { searchRoutes } = require('./routes/searchRoutes');

function createApp() {
  const repo = createMovieRepository();
  const service = createSearchService(repo);
  const controller = createSearchController(service);
  const routes = searchRoutes(controller);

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
    { path: 'backend/src/models/movie.js', kind: 'edit', lang: 'js',
      starter: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

const GENRES = ['action', 'comedy', 'drama', 'horror', 'sci-fi'];

function validateMovie(input) {
  const title = input.title;
  if (title == null) throw new ValidationError('title is required');

  const rating = input.rating;
  if (typeof rating !== 'number' || rating < 0 || rating >= 10) throw new ValidationError('rating must be 0..10');

  const genre = typeof input.genre === 'string' ? input.genre.toLowerCase() : '';
  if (!GENRES.includes(genre)) throw new ValidationError('unknown genre');

  return { title, rating, genre };
}

module.exports = { validateMovie, ValidationError, GENRES };`,
      solution: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

const GENRES = ['action', 'comedy', 'drama', 'horror', 'sci-fi'];

function validateMovie(input) {
  const title = typeof input.title === 'string' ? input.title.trim() : '';
  if (!title) throw new ValidationError('title is required');

  const rating = input.rating;
  if (typeof rating !== 'number' || rating < 0 || rating > 10) throw new ValidationError('rating must be 0..10');

  const genre = typeof input.genre === 'string' ? input.genre.toLowerCase() : '';
  if (!GENRES.includes(genre)) throw new ValidationError('unknown genre');

  return { title, rating, genre };
}

module.exports = { validateMovie, ValidationError, GENRES };` },
    { path: 'backend/src/repositories/movieRepository.js', kind: 'read', lang: 'js', content: `function createMovieRepository() {
  const movies = [];
  let nextId = 1;
  return {
    addMovie(m) { const movie = Object.assign({ id: nextId++ }, m); movies.push(movie); return movie; },
    allMovies() { return movies.slice(); },
  };
}

module.exports = { createMovieRepository };` },
    { path: 'backend/src/services/searchService.js', kind: 'edit', lang: 'js',
      starter: `const { validateMovie } = require('../models/movie');

function createSearchService(repo) {
  return {
    addMovie(input) { return repo.addMovie(validateMovie(input)); },
    all() { return repo.allMovies(); },
    search(query, options) {
      const opts = options || {};
      const q = String(query == null ? '' : query);
      let list = repo.allMovies().filter((m) => m.title.includes(q));
      if (opts.genre != null) {
        list = list.filter((m) => m.genre === opts.genre);
      }
      if (opts.minRating != null) {
        list = list.filter((m) => m.rating > opts.minRating);
      }
      return list.sort((a, b) => a.rating - b.rating);
    },
  };
}

module.exports = { createSearchService };`,
      solution: `const { validateMovie } = require('../models/movie');

function createSearchService(repo) {
  return {
    addMovie(input) { return repo.addMovie(validateMovie(input)); },
    all() { return repo.allMovies(); },
    search(query, options) {
      const opts = options || {};
      const q = String(query == null ? '' : query).trim().toLowerCase();
      let list = repo.allMovies().filter((m) => m.title.toLowerCase().includes(q));
      if (opts.genre != null) {
        const g = String(opts.genre).toLowerCase();
        list = list.filter((m) => m.genre.toLowerCase() === g);
      }
      if (opts.minRating != null) {
        list = list.filter((m) => m.rating >= opts.minRating);
      }
      return list.sort((a, b) => b.rating - a.rating || a.title.localeCompare(b.title));
    },
  };
}

module.exports = { createSearchService };` },
    { path: 'backend/src/controllers/searchController.js', kind: 'edit', lang: 'js',
      starter: `function createSearchController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try {
        return ok(service.addMovie(body), 201);
      } catch (e) {
        return fail(500, e.message);
      }
    },
    list() { return ok(service.all()); },
    search({ body }) { return ok(service.search(body.q, { genre: body.genre, minRating: body.minRating })); },
  };
}

module.exports = { createSearchController };`,
      solution: `function createSearchController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try {
        return ok(service.addMovie(body), 201);
      } catch (e) {
        if (e.name === 'ValidationError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    list() { return ok(service.all()); },
    search({ body }) { return ok(service.search(body.q, { genre: body.genre, minRating: body.minRating })); },
  };
}

module.exports = { createSearchController };` },
    { path: 'backend/src/routes/searchRoutes.js', kind: 'edit', lang: 'js',
      starter: `function searchRoutes(c) {
  return [
    { method: 'POST', path: '/movies', handler: c.create },
    { method: 'GET', path: '/movies', handler: c.list },
    { method: 'POST', path: '/movies/search', handler: c.search },
  ];
}

module.exports = { searchRoutes };`,
      solution: `function searchRoutes(c) {
  return [
    { method: 'POST', path: '/movies', handler: c.create },
    { method: 'GET', path: '/movies', handler: c.list },
    { method: 'GET', path: '/movies/search', handler: c.search },
  ];
}

module.exports = { searchRoutes };` },
    { path: 'backend/tests/search.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function seed() {
  const app = createApp();
  app.handle('POST', '/movies', { title: 'Alpha', genre: 'drama', rating: 8 });
  app.handle('POST', '/movies', { title: 'Bravo', genre: 'comedy', rating: 8 });
  app.handle('POST', '/movies', { title: 'Crawl', genre: 'horror', rating: 6 });
  return app;
}
const titles = (res) => res.body.map((m) => m.title);

test('the search route responds (not 404)', () => {
  assertEqual(seed().handle('GET', '/movies/search', { q: '' }).status, 200);
});

test('empty query returns all', () => {
  assertEqual(seed().handle('GET', '/movies/search', { q: '' }).body.length, 3);
});

test('an all-spaces query is trimmed and returns all', () => {
  assertEqual(seed().handle('GET', '/movies/search', { q: '   ' }).body.length, 3);
});

test('search is case-insensitive', () => {
  assertEqual(titles(seed().handle('GET', '/movies/search', { q: 'ALPHA' })), ['Alpha']);
});

test('genre filter is case-insensitive', () => {
  assertEqual(titles(seed().handle('GET', '/movies/search', { q: '', genre: 'Drama' })), ['Alpha']);
});

test('minRating is inclusive', () => {
  assertEqual(titles(seed().handle('GET', '/movies/search', { q: '', minRating: 8 })).sort(), ['Alpha', 'Bravo']);
});

test('results sort by rating desc then title', () => {
  assertEqual(titles(seed().handle('GET', '/movies/search', { q: '' })), ['Alpha', 'Bravo', 'Crawl']);
});` },
    { path: 'backend/tests/catalog.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

const valid = { title: 'Alpha', genre: 'drama', rating: 8 };

test('POST /movies creates a movie (201)', () => {
  assertEqual(createApp().handle('POST', '/movies', valid).status, 201);
});

test('a rating of exactly 10 is accepted', () => {
  assertEqual(createApp().handle('POST', '/movies', Object.assign({}, valid, { rating: 10 })).status, 201);
});

test('a blank (whitespace) title is rejected with 400', () => {
  assertEqual(createApp().handle('POST', '/movies', Object.assign({}, valid, { title: '   ' })).status, 400);
});

test('an unknown genre returns 400 (not 500)', () => {
  assertEqual(createApp().handle('POST', '/movies', Object.assign({}, valid, { genre: 'western' })).status, 400);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "movie-catalog-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    createMovie(data) { return transport('POST', '/movie', data); },
    listMovies() { return transport('GET', '/movies'); },
    search(q, options) {
      const opts = options || {};
      return transport('GET', '/movies/search', { q: q });
    },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    createMovie(data) { return transport('POST', '/movies', data); },
    listMovies() { return transport('GET', '/movies'); },
    search(q, options) {
      const opts = options || {};
      return transport('GET', '/movies/search', { q: q, genre: opts.genre, minRating: opts.minRating });
    },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatRating(rating) {
  return rating.toFixed(0) + '/10';
}

function formatGenre(genre) {
  return genre.charAt(0).toUpperCase() + genre.slice(1);
}

module.exports = { formatRating, formatGenre };`,
      solution: `function formatRating(rating) {
  return rating.toFixed(1) + '/10';
}

function formatGenre(genre) {
  return genre.charAt(0).toUpperCase() + genre.slice(1);
}

module.exports = { formatRating, formatGenre };` },
    { path: 'frontend/src/store/resultsStore.js', kind: 'edit', lang: 'js',
      starter: `function selectSummary(results) {
  const top = results.length ? results[0].rating : 0;
  return { count: results.length, topRating: top };
}

module.exports = { selectSummary };`,
      solution: `function selectSummary(results) {
  const top = results.reduce((mx, m) => Math.max(mx, m.rating), 0);
  return { count: results.length, topRating: top };
}

module.exports = { selectSummary };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import ResultsList from './ResultsList';

export default function App({ transport }) {
  const client = createClient(transport);
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);

  const run = () => setResults(client.search(query, {}).body || []);

  return (
    <div className="app">
      <h1>Movie Catalog</h1>
      <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search titles" />
      <button onClick={run}>Search</button>
      <ResultsList results={results} />
    </div>
  );
}` },
    { path: 'frontend/src/components/ResultsList.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatRating, formatGenre } from '../lib/format';
import { selectSummary } from '../store/resultsStore';

export default function ResultsList({ results }) {
  const summary = selectSummary(results);
  return (
    <div className="results">
      <div className="summary">{summary.count} results · top {summary.topRating}</div>
      <ul>
        {results.map((m) => (
          <li key={m.id}>
            <span className="title">{m.title}</span>
            <span className="genre">{formatGenre(m.genre)}</span>
            <span className="rating">{formatRating(m.rating)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatRating, formatGenre } = require('../src/lib/format');
const { selectSummary } = require('../src/store/resultsStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('createMovie hits the right backend route (201)', () => {
  assertEqual(client().createMovie({ title: 'Alpha', genre: 'drama', rating: 8 }).status, 201);
});

test('search forwards the minRating option to the backend', () => {
  const c = client();
  c.createMovie({ title: 'Alpha', genre: 'drama', rating: 8 });
  c.createMovie({ title: 'Crawl', genre: 'horror', rating: 6 });
  assertEqual(c.search('', { minRating: 8 }).body.map((m) => m.title), ['Alpha']);
});

test('formatRating keeps one decimal place', () => {
  assertEqual(formatRating(8.3), '8.3/10');
});

test('formatGenre capitalizes the genre', () => {
  assertEqual(formatGenre('drama'), 'Drama');
});

test('selectSummary finds the top rating in any order', () => {
  assertEqual(selectSummary([{ rating: 6 }, { rating: 9 }, { rating: 7 }]), { count: 3, topRating: 9 });
});` },
  ],
  ai: [
    'backend/src/models/movie.js: the title is not trimmed and a blank title is accepted — title is required and should be trimmed.',
    'backend/src/models/movie.js: the rating bound rejects a valid value — the range is 0 to 10 inclusive.',
    'backend/src/services/searchService.js: the query is not trimmed/lowercased, so an all-spaces query and different cases fail rules 1 and 2.',
    'backend/src/services/searchService.js: title matching is case-sensitive — rule 1 says case-insensitive.',
    'backend/src/services/searchService.js: the genre filter compares raw values — rule 3 is case-insensitive.',
    'backend/src/services/searchService.js: the minRating filter excludes an equal rating — rule 4 is inclusive.',
    'backend/src/services/searchService.js: results are sorted ascending with no tie-break — rule 5 is rating descending, then title A to Z.',
    'backend/src/controllers/searchController.js: a validation error is returned as 500 — a ValidationError should be a 400.',
    'backend/src/routes/searchRoutes.js: the search route is registered with the wrong HTTP method, so GET /movies/search 404s.',
    'frontend/src/api/client.js: createMovie posts to the wrong path, so the request 404s.',
    'frontend/src/api/client.js: search drops the genre and minRating options instead of forwarding them.',
    'frontend/src/lib/format.js: formatRating drops the decimal place.',
    'frontend/src/store/resultsStore.js: selectSummary assumes the first result is the highest-rated instead of scanning them all.',
  ],
};

// ── Loan Funding API ────────────────────────────────────────────────────────
const loanFunding = {
  id: 'loan-funding',
  n: 3,
  emoji: '💸',
  title: 'Loan Funding — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 12,
  description:
    'A full-stack loan funding app: an Express-style backend (model, repository, service, controller, routes) and a React frontend (api client, lib, store). 12 bugs are planted across BOTH sides — amount validation, an overfunding guard, a boundary, a lost write, routing, and the client/formatting. Fix them all.',
  readme: `# Loan Funding (Full Stack)

Bugs are planted in BOTH the backend and the frontend. Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                                builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/funding.js                     validateAmount + FundingError
  src/repositories/ledgerRepository.js      in-memory users + loans
  src/services/fundingService.js            funding business logic
  src/controllers/fundingController.js      request handlers -> { status, body }
  src/routes/fundingRoutes.js               method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting
  src/store/fundingStore.js    derived loan progress
  src/components/*.jsx          React UI (reference only, not tested)

## HTTP contract
  POST  /users                   create a user { name, balance } (201)
  POST  /loans                   create a loan { amount } (201)
  GET   /users/:id               fetch a user
  GET   /loans/:id               fetch a loan
  POST  /loans/:loanId/fund      fund a loan { userId, amount }

## fundLoan rules
  - amount must be a POSITIVE INTEGER, else 400.
  - may not fund more than the loan's remaining amount, else 400.
  - the user's balance must be >= amount (equal allowed), else 400.
  - on success: debit the user's balance and increase loan.funded (both persisted).
  - returns { userBalance, loanFunded, loanRemaining }.`,
  tests: ['backend/tests/funding.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "loan-funding-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createLedgerRepository } = require('./repositories/ledgerRepository');
const { createFundingService } = require('./services/fundingService');
const { createFundingController } = require('./controllers/fundingController');
const { fundingRoutes } = require('./routes/fundingRoutes');

function createApp() {
  const repo = createLedgerRepository();
  const service = createFundingService(repo);
  const controller = createFundingController(service);
  const routes = fundingRoutes(controller);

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
    { path: 'backend/src/models/funding.js', kind: 'edit', lang: 'js',
      starter: `class FundingError extends Error {
  constructor(message) { super(message); this.name = 'FundingError'; }
}

function validateAmount(amount) {
  if (amount < 0) throw new FundingError('amount must be a positive integer');
}

module.exports = { FundingError, validateAmount };`,
      solution: `class FundingError extends Error {
  constructor(message) { super(message); this.name = 'FundingError'; }
}

function validateAmount(amount) {
  if (!Number.isInteger(amount) || amount <= 0) throw new FundingError('amount must be a positive integer');
}

module.exports = { FundingError, validateAmount };` },
    { path: 'backend/src/repositories/ledgerRepository.js', kind: 'read', lang: 'js', content: `function createLedgerRepository() {
  const users = [];
  const loans = [];
  let nextUserId = 1;
  let nextLoanId = 1;
  return {
    addUser(d) { const u = { id: nextUserId++, name: d.name, balance: d.balance }; users.push(u); return u; },
    addLoan(d) { const l = { id: nextLoanId++, amount: d.amount, funded: 0 }; loans.push(l); return l; },
    findUser(id) { return users.find((u) => u.id === id); },
    findLoan(id) { return loans.find((l) => l.id === id); },
  };
}

module.exports = { createLedgerRepository };` },
    { path: 'backend/src/services/fundingService.js', kind: 'edit', lang: 'js',
      starter: `const { FundingError, validateAmount } = require('../models/funding');

function createFundingService(repo) {
  return {
    addUser(d) { return repo.addUser(d); },
    addLoan(d) { return repo.addLoan(d); },
    getUser(id) { return repo.findUser(id); },
    getLoan(id) { return repo.findLoan(id); },
    fundLoan(userId, loanId, amount) {
      validateAmount(amount);
      const user = repo.findUser(userId);
      const loan = repo.findLoan(loanId);
      if (!user) throw new FundingError('user not found');
      if (!loan) throw new FundingError('loan not found');
      const remaining = loan.amount - loan.funded;
      if (user.balance <= amount) throw new FundingError('insufficient balance');
      const u = Object.assign({}, user);
      u.balance -= amount;
      loan.funded += amount;
      return { userBalance: u.balance, loanFunded: loan.funded, loanRemaining: loan.amount };
    },
  };
}

module.exports = { createFundingService };`,
      solution: `const { FundingError, validateAmount } = require('../models/funding');

function createFundingService(repo) {
  return {
    addUser(d) { return repo.addUser(d); },
    addLoan(d) { return repo.addLoan(d); },
    getUser(id) { return repo.findUser(id); },
    getLoan(id) { return repo.findLoan(id); },
    fundLoan(userId, loanId, amount) {
      validateAmount(amount);
      const user = repo.findUser(userId);
      const loan = repo.findLoan(loanId);
      if (!user) throw new FundingError('user not found');
      if (!loan) throw new FundingError('loan not found');
      const remaining = loan.amount - loan.funded;
      if (amount > remaining) throw new FundingError('overfunding');
      if (user.balance < amount) throw new FundingError('insufficient balance');
      user.balance -= amount;
      loan.funded += amount;
      return { userBalance: user.balance, loanFunded: loan.funded, loanRemaining: loan.amount - loan.funded };
    },
  };
}

module.exports = { createFundingService };` },
    { path: 'backend/src/controllers/fundingController.js', kind: 'edit', lang: 'js',
      starter: `function createFundingController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    createUser({ body }) { return ok(service.addUser(body), 201); },
    createLoan({ body }) { return ok(service.addLoan(body), 201); },
    getUser({ params }) { const u = service.getUser(Number(params.id)); return u ? ok(u) : fail(404, 'user not found'); },
    getLoan({ params }) { const l = service.getLoan(Number(params.id)); return l ? ok(l) : fail(404, 'loan not found'); },
    fund({ params, body }) {
      try {
        return ok(service.fundLoan(Number(body.userId), Number(params.loanId), body.amount));
      } catch (e) {
        return fail(500, e.message);
      }
    },
  };
}

module.exports = { createFundingController };`,
      solution: `function createFundingController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    createUser({ body }) { return ok(service.addUser(body), 201); },
    createLoan({ body }) { return ok(service.addLoan(body), 201); },
    getUser({ params }) { const u = service.getUser(Number(params.id)); return u ? ok(u) : fail(404, 'user not found'); },
    getLoan({ params }) { const l = service.getLoan(Number(params.id)); return l ? ok(l) : fail(404, 'loan not found'); },
    fund({ params, body }) {
      try {
        return ok(service.fundLoan(Number(body.userId), Number(params.loanId), body.amount));
      } catch (e) {
        if (e.name === 'FundingError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
  };
}

module.exports = { createFundingController };` },
    { path: 'backend/src/routes/fundingRoutes.js', kind: 'edit', lang: 'js',
      starter: `function fundingRoutes(c) {
  return [
    { method: 'POST', path: '/users', handler: c.createUser },
    { method: 'POST', path: '/loans', handler: c.createLoan },
    { method: 'GET', path: '/users/:id', handler: c.getUser },
    { method: 'GET', path: '/loans/:id', handler: c.getLoan },
    { method: 'PUT', path: '/loans/:loanId/fund', handler: c.fund },
  ];
}

module.exports = { fundingRoutes };`,
      solution: `function fundingRoutes(c) {
  return [
    { method: 'POST', path: '/users', handler: c.createUser },
    { method: 'POST', path: '/loans', handler: c.createLoan },
    { method: 'GET', path: '/users/:id', handler: c.getUser },
    { method: 'GET', path: '/loans/:id', handler: c.getLoan },
    { method: 'POST', path: '/loans/:loanId/fund', handler: c.fund },
  ];
}

module.exports = { fundingRoutes };` },
    { path: 'backend/tests/funding.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function setup(balance, loanAmount) {
  const app = createApp();
  const u = app.handle('POST', '/users', { name: 'A', balance }).body;
  const l = app.handle('POST', '/loans', { amount: loanAmount }).body;
  const fund = (amount, userId) => app.handle('POST', '/loans/' + l.id + '/fund', { userId: userId == null ? u.id : userId, amount });
  return { app, u, l, fund };
}

test('the fund route responds (not 404)', () => {
  assertEqual(setup(10000, 5000).fund(1000).status, 200);
});

test('funds a loan on the happy path', () => {
  const r = setup(10000, 5000).fund(3000);
  assertEqual(r.status, 200);
  assertEqual(r.body.userBalance, 7000);
  assertEqual(r.body.loanFunded, 3000);
  assertEqual(r.body.loanRemaining, 2000);
});

test('rejects a non-positive amount with 400', () => {
  const { fund } = setup(10000, 5000);
  assertEqual(fund(0).status, 400);
  assertEqual(fund(-100).status, 400);
});

test('rejects a non-integer amount with 400', () => {
  assertEqual(setup(10000, 5000).fund(10.5).status, 400);
});

test('rejects funding beyond the remaining amount with 400', () => {
  assertEqual(setup(100000, 5000).fund(6000).status, 400);
});

test('allows funding when balance exactly equals the amount', () => {
  const r = setup(3000, 5000).fund(3000);
  assertEqual(r.status, 200);
  assertEqual(r.body.userBalance, 0);
});

test('rejects when balance is below the amount with 400', () => {
  assertEqual(setup(2000, 5000).fund(3000).status, 400);
});

test('persists the debited balance on the user', () => {
  const { app, u, fund } = setup(10000, 5000);
  fund(3000);
  assertEqual(app.handle('GET', '/users/' + u.id).body.balance, 7000);
});

test('reports remaining after funding', () => {
  assertEqual(setup(10000, 5000).fund(2000).body.loanRemaining, 3000);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "loan-funding-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    addUser(data) { return transport('POST', '/users', data); },
    addLoan(data) { return transport('POST', '/loan', data); },
    getUser(id) { return transport('GET', '/users/' + id); },
    getLoan(id) { return transport('GET', '/loans/' + id); },
    fund(loanId, body) { return transport('POST', '/loans/' + loanId + '/funds', body); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    addUser(data) { return transport('POST', '/users', data); },
    addLoan(data) { return transport('POST', '/loans', data); },
    getUser(id) { return transport('GET', '/users/' + id); },
    getLoan(id) { return transport('GET', '/loans/' + id); },
    fund(loanId, body) { return transport('POST', '/loans/' + loanId + '/fund', body); },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatMoney(n) {
  return n;
}

function percentFunded(funded, amount) {
  return Math.round(funded / amount) + '%';
}

module.exports = { formatMoney, percentFunded };`,
      solution: `function formatMoney(n) {
  return '$' + n;
}

function percentFunded(funded, amount) {
  return Math.round((funded / amount) * 100) + '%';
}

module.exports = { formatMoney, percentFunded };` },
    { path: 'frontend/src/store/fundingStore.js', kind: 'edit', lang: 'js',
      starter: `function selectProgress(loan) {
  const pct = loan.amount ? Math.round((loan.funded / loan.amount) * 100) : 0;
  return { funded: loan.funded, remaining: loan.amount, pct };
}

module.exports = { selectProgress };`,
      solution: `function selectProgress(loan) {
  const pct = loan.amount ? Math.round((loan.funded / loan.amount) * 100) : 0;
  return { funded: loan.funded, remaining: loan.amount - loan.funded, pct };
}

module.exports = { selectProgress };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import LoanCard from './LoanCard';

export default function App({ transport }) {
  const client = createClient(transport);
  const [loan, setLoan] = useState(null);

  const create = () => setLoan(client.addLoan({ amount: 5000 }).body);

  return (
    <div className="app">
      <h1>Loan Funding</h1>
      <button onClick={create}>New loan</button>
      {loan && <LoanCard loan={loan} />}
    </div>
  );
}` },
    { path: 'frontend/src/components/LoanCard.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatMoney, percentFunded } from '../lib/format';
import { selectProgress } from '../store/fundingStore';

export default function LoanCard({ loan }) {
  const p = selectProgress(loan);
  return (
    <div className="loan-card">
      <div className="amount">{formatMoney(loan.amount)}</div>
      <div className="funded">{formatMoney(p.funded)} funded · {formatMoney(p.remaining)} left</div>
      <div className="pct">{percentFunded(loan.funded, loan.amount)}</div>
    </div>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatMoney, percentFunded } = require('../src/lib/format');
const { selectProgress } = require('../src/store/fundingStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('addUser and addLoan hit the right routes (201)', () => {
  const c = client();
  assertEqual(c.addUser({ name: 'A', balance: 10000 }).status, 201);
  assertEqual(c.addLoan({ amount: 5000 }).status, 201);
});

test('fund posts to the right route (200)', () => {
  const c = client();
  const u = c.addUser({ name: 'A', balance: 10000 }).body;
  const l = c.addLoan({ amount: 5000 }).body;
  assertEqual(c.fund(l.id, { userId: u.id, amount: 3000 }).status, 200);
});

test('formatMoney prefixes a dollar sign', () => {
  assertEqual(formatMoney(7000), '$7000');
});

test('percentFunded computes a percentage', () => {
  assertEqual(percentFunded(3000, 5000), '60%');
});

test('selectProgress computes remaining and pct', () => {
  assertEqual(selectProgress({ amount: 5000, funded: 3000 }), { funded: 3000, remaining: 2000, pct: 60 });
});` },
  ],
  ai: [
    'backend/src/models/funding.js: validateAmount only rejects negatives — it must reject zero and non-integers too (positive integer).',
    'backend/src/services/fundingService.js: there is no overfunding guard — a payment must not exceed the loan remaining.',
    'backend/src/services/fundingService.js: the balance check uses <= and rejects a payment equal to the balance — equal is allowed.',
    'backend/src/services/fundingService.js: the debit is applied to a copy of the user, so the stored balance never changes.',
    'backend/src/services/fundingService.js: the returned loanRemaining is wrong — it should be amount minus funded.',
    'backend/src/controllers/fundingController.js: a FundingError is returned as 500 — it should be a 400.',
    'backend/src/routes/fundingRoutes.js: the fund route is registered with the wrong HTTP method, so the request 404s.',
    'frontend/src/api/client.js: addLoan posts to the wrong path, so the request 404s.',
    'frontend/src/api/client.js: fund posts to the wrong path (/funds), so the request 404s.',
    'frontend/src/lib/format.js: formatMoney does not add a dollar sign.',
    'frontend/src/lib/format.js: percentFunded forgets to multiply by 100.',
    'frontend/src/store/fundingStore.js: remaining is set to the full amount instead of amount minus funded.',
  ],
};

// ── Car Rental Backend ──────────────────────────────────────────────────────
const carRental = {
  id: 'car-rental',
  n: 4,
  emoji: '🚗',
  title: 'Car Rental — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 13,
  description:
    'A full-stack rental fleet app: an Express-style backend (model, repository, service, controller, routes) and a React frontend (api client, lib, store). 13 bugs are planted across BOTH sides — rented cars leak into availability, edits get lost, counts are off, plus routing and client/formatting bugs. Fix them all.',
  readme: `# Car Rental (Full Stack)

Bugs are planted in BOTH the backend and the frontend. Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                             builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/car.js                      validateCar + ValidationError
  src/repositories/carRepository.js      in-memory data access
  src/services/rentalService.js          rental business logic
  src/controllers/rentalController.js    request handlers -> { status, body }
  src/routes/rentalRoutes.js             method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting
  src/store/fleetStore.js      derived fleet counts
  src/components/*.jsx          React UI (reference only, not tested)

## HTTP contract
  POST   /cars              create a car { plate, model } (201); invalid -> 400
  GET    /cars/available    available cars, sorted by model A to Z
  GET    /cars/:id          fetch a car
  POST   /cars/:id/rent     rent { renter }; renting an unavailable car -> 409
  POST   /cars/:id/return   return a car (available again, renter cleared)
  PATCH  /cars/:id          update { model }
  GET    /fleet/size        { size } — total cars, rented or not`,
  tests: ['backend/tests/rental.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "car-rental-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createCarRepository } = require('./repositories/carRepository');
const { createRentalService } = require('./services/rentalService');
const { createRentalController } = require('./controllers/rentalController');
const { rentalRoutes } = require('./routes/rentalRoutes');

function createApp() {
  const repo = createCarRepository();
  const service = createRentalService(repo);
  const controller = createRentalController(service);
  const routes = rentalRoutes(controller);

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
    { path: 'backend/src/models/car.js', kind: 'edit', lang: 'js',
      starter: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

function validateCar(input) {
  if (input.plate == null) throw new ValidationError('plate is required');
  return { plate: input.plate, model: input.model, status: 'available', renter: null };
}

module.exports = { validateCar, ValidationError };`,
      solution: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

function validateCar(input) {
  const plate = typeof input.plate === 'string' ? input.plate.trim() : '';
  if (!plate) throw new ValidationError('plate is required');
  const model = typeof input.model === 'string' ? input.model.trim() : '';
  if (!model) throw new ValidationError('model is required');
  return { plate, model, status: 'available', renter: null };
}

module.exports = { validateCar, ValidationError };` },
    { path: 'backend/src/repositories/carRepository.js', kind: 'read', lang: 'js', content: `function createCarRepository() {
  const cars = [];
  let nextId = 1;
  return {
    add(car) { const c = Object.assign({ id: nextId++ }, car); cars.push(c); return c; },
    all() { return cars.slice(); },
    find(id) { return cars.find((c) => c.id === id); },
  };
}

module.exports = { createCarRepository };` },
    { path: 'backend/src/services/rentalService.js', kind: 'edit', lang: 'js',
      starter: `const { validateCar } = require('../models/car');

function createRentalService(repo) {
  return {
    addCar(input) { return repo.add(validateCar(input)); },
    getCar(id) { return repo.find(id); },
    listAvailable() {
      return repo.all();
    },
    rentCar(id, renter) {
      const car = repo.find(id);
      if (!car) throw new Error('car not found');
      car.status = 'rented';
      car.renter = renter;
      return car;
    },
    returnCar(id) {
      const car = repo.find(id);
      if (!car) throw new Error('car not found');
      car.status = 'available';
      return car;
    },
    updateModel(id, model) {
      const car = Object.assign({}, repo.find(id));
      car.model = model;
      return car;
    },
    fleetSize() { return repo.all().length - 1; },
  };
}

module.exports = { createRentalService };`,
      solution: `const { validateCar } = require('../models/car');

function createRentalService(repo) {
  return {
    addCar(input) { return repo.add(validateCar(input)); },
    getCar(id) { return repo.find(id); },
    listAvailable() {
      return repo.all()
        .filter((c) => c.status === 'available')
        .sort((a, b) => a.model.localeCompare(b.model));
    },
    rentCar(id, renter) {
      const car = repo.find(id);
      if (!car) throw new Error('car not found');
      if (car.status !== 'available') throw new Error('car not available');
      car.status = 'rented';
      car.renter = renter;
      return car;
    },
    returnCar(id) {
      const car = repo.find(id);
      if (!car) throw new Error('car not found');
      car.status = 'available';
      car.renter = null;
      return car;
    },
    updateModel(id, model) {
      const car = repo.find(id);
      if (!car) throw new Error('car not found');
      car.model = model;
      return car;
    },
    fleetSize() { return repo.all().length; },
  };
}

module.exports = { createRentalService };` },
    { path: 'backend/src/controllers/rentalController.js', kind: 'edit', lang: 'js',
      starter: `function createRentalController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try { return ok(service.addCar(body), 201); }
      catch (e) { return fail(500, e.message); }
    },
    available() { return ok(service.listAvailable()); },
    get({ params }) { const c = service.getCar(Number(params.id)); return c ? ok(c) : fail(404, 'car not found'); },
    rent({ params, body }) {
      try { return ok(service.rentCar(Number(params.id), body.renter)); }
      catch (e) { return fail(409, e.message); }
    },
    returnCar({ params }) {
      try { return ok(service.returnCar(Number(params.id))); }
      catch (e) { return fail(404, e.message); }
    },
    update({ params, body }) {
      try { return ok(service.updateModel(Number(params.id), body.model)); }
      catch (e) { return fail(404, e.message); }
    },
    fleet() { return ok({ size: service.fleetSize() }); },
  };
}

module.exports = { createRentalController };`,
      solution: `function createRentalController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try { return ok(service.addCar(body), 201); }
      catch (e) {
        if (e.name === 'ValidationError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    available() { return ok(service.listAvailable()); },
    get({ params }) { const c = service.getCar(Number(params.id)); return c ? ok(c) : fail(404, 'car not found'); },
    rent({ params, body }) {
      try { return ok(service.rentCar(Number(params.id), body.renter)); }
      catch (e) { return fail(409, e.message); }
    },
    returnCar({ params }) {
      try { return ok(service.returnCar(Number(params.id))); }
      catch (e) { return fail(404, e.message); }
    },
    update({ params, body }) {
      try { return ok(service.updateModel(Number(params.id), body.model)); }
      catch (e) { return fail(404, e.message); }
    },
    fleet() { return ok({ size: service.fleetSize() }); },
  };
}

module.exports = { createRentalController };` },
    { path: 'backend/src/routes/rentalRoutes.js', kind: 'edit', lang: 'js',
      starter: `function rentalRoutes(c) {
  return [
    { method: 'POST', path: '/cars', handler: c.create },
    { method: 'GET', path: '/cars/avail', handler: c.available },
    { method: 'POST', path: '/cars/:id/rent', handler: c.rent },
    { method: 'POST', path: '/cars/:id/return', handler: c.returnCar },
    { method: 'PATCH', path: '/cars/:id', handler: c.update },
    { method: 'GET', path: '/cars/:id', handler: c.get },
    { method: 'GET', path: '/fleet/size', handler: c.fleet },
  ];
}

module.exports = { rentalRoutes };`,
      solution: `function rentalRoutes(c) {
  return [
    { method: 'POST', path: '/cars', handler: c.create },
    { method: 'GET', path: '/cars/available', handler: c.available },
    { method: 'POST', path: '/cars/:id/rent', handler: c.rent },
    { method: 'POST', path: '/cars/:id/return', handler: c.returnCar },
    { method: 'PATCH', path: '/cars/:id', handler: c.update },
    { method: 'GET', path: '/cars/:id', handler: c.get },
    { method: 'GET', path: '/fleet/size', handler: c.fleet },
  ];
}

module.exports = { rentalRoutes };` },
    { path: 'backend/tests/rental.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

const addCar = (app, model, plate) => app.handle('POST', '/cars', { plate: plate || ('P-' + model), model }).body;
const avail = (app) => app.handle('GET', '/cars/available');

test('the available route responds (not 404)', () => {
  assertEqual(avail(createApp()).status, 200);
});

test('a new car is available', () => {
  const app = createApp();
  addCar(app, 'Civic');
  assertEqual(avail(app).body.map((c) => c.model), ['Civic']);
});

test('renting removes a car from availability', () => {
  const app = createApp();
  const c = addCar(app, 'Civic');
  app.handle('POST', '/cars/' + c.id + '/rent', { renter: 'sam' });
  assertEqual(avail(app).body.length, 0);
});

test('renting records the renter', () => {
  const app = createApp();
  const c = addCar(app, 'Civic');
  app.handle('POST', '/cars/' + c.id + '/rent', { renter: 'sam' });
  assertEqual(app.handle('GET', '/cars/' + c.id).body.renter, 'sam');
});

test('cannot rent a car that is already rented (409)', () => {
  const app = createApp();
  const c = addCar(app, 'Civic');
  app.handle('POST', '/cars/' + c.id + '/rent', { renter: 'sam' });
  assertEqual(app.handle('POST', '/cars/' + c.id + '/rent', { renter: 'kim' }).status, 409);
});

test('returning a car makes it available again', () => {
  const app = createApp();
  const c = addCar(app, 'Civic');
  app.handle('POST', '/cars/' + c.id + '/rent', { renter: 'sam' });
  app.handle('POST', '/cars/' + c.id + '/return');
  assertEqual(avail(app).body.length, 1);
});

test('returning a car clears the renter', () => {
  const app = createApp();
  const c = addCar(app, 'Civic');
  app.handle('POST', '/cars/' + c.id + '/rent', { renter: 'sam' });
  app.handle('POST', '/cars/' + c.id + '/return');
  assertEqual(app.handle('GET', '/cars/' + c.id).body.renter, null);
});

test('updateModel persists the change', () => {
  const app = createApp();
  const c = addCar(app, 'Civic');
  app.handle('PATCH', '/cars/' + c.id, { model: 'Accord' });
  assertEqual(app.handle('GET', '/cars/' + c.id).body.model, 'Accord');
});

test('listAvailable is sorted by model', () => {
  const app = createApp();
  addCar(app, 'Civic'); addCar(app, 'Audi'); addCar(app, 'BMW');
  assertEqual(avail(app).body.map((c) => c.model), ['Audi', 'BMW', 'Civic']);
});

test('fleetSize counts every car', () => {
  const app = createApp();
  addCar(app, 'Civic');
  const b = addCar(app, 'Audi');
  app.handle('POST', '/cars/' + b.id + '/rent', { renter: 'sam' });
  assertEqual(app.handle('GET', '/fleet/size').body.size, 2);
});

test('a blank model is rejected with 400', () => {
  assertEqual(createApp().handle('POST', '/cars', { plate: 'P1', model: '' }).status, 400);
});

test('a missing plate returns 400 (not 500)', () => {
  assertEqual(createApp().handle('POST', '/cars', { model: 'Civic' }).status, 400);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "car-rental-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    addCar(data) { return transport('POST', '/car', data); },
    listAvailable() { return transport('GET', '/cars/available'); },
    getCar(id) { return transport('GET', '/cars/' + id); },
    rent(id, renter) { return transport('POST', '/cars/' + id + '/rents', { renter: renter }); },
    returnCar(id) { return transport('POST', '/cars/' + id + '/return'); },
    updateModel(id, model) { return transport('PATCH', '/cars/' + id, { model: model }); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    addCar(data) { return transport('POST', '/cars', data); },
    listAvailable() { return transport('GET', '/cars/available'); },
    getCar(id) { return transport('GET', '/cars/' + id); },
    rent(id, renter) { return transport('POST', '/cars/' + id + '/rent', { renter: renter }); },
    returnCar(id) { return transport('POST', '/cars/' + id + '/return'); },
    updateModel(id, model) { return transport('PATCH', '/cars/' + id, { model: model }); },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatStatus(status) {
  return status === 'available' ? 'Rented' : 'Available';
}

function formatCar(car) {
  return car.model + ' (' + car.plate + ')';
}

module.exports = { formatStatus, formatCar };`,
      solution: `function formatStatus(status) {
  return status === 'available' ? 'Available' : 'Rented';
}

function formatCar(car) {
  return car.model + ' (' + car.plate + ')';
}

module.exports = { formatStatus, formatCar };` },
    { path: 'frontend/src/store/fleetStore.js', kind: 'edit', lang: 'js',
      starter: `function selectAvailableCount(cars) {
  return cars.length;
}

module.exports = { selectAvailableCount };`,
      solution: `function selectAvailableCount(cars) {
  return cars.filter((c) => c.status === 'available').length;
}

module.exports = { selectAvailableCount };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import FleetList from './FleetList';

export default function App({ transport }) {
  const client = createClient(transport);
  const [cars, setCars] = useState([]);

  const refresh = () => setCars(client.listAvailable().body || []);

  return (
    <div className="app">
      <h1>Car Rental</h1>
      <button onClick={refresh}>Show available</button>
      <FleetList cars={cars} onRent={(id) => client.rent(id, 'guest')} />
    </div>
  );
}` },
    { path: 'frontend/src/components/FleetList.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatStatus, formatCar } from '../lib/format';
import { selectAvailableCount } from '../store/fleetStore';

export default function FleetList({ cars, onRent }) {
  return (
    <div className="fleet">
      <div className="count">{selectAvailableCount(cars)} available</div>
      <ul>
        {cars.map((c) => (
          <li key={c.id}>
            <span className="car">{formatCar(c)}</span>
            <span className="status">{formatStatus(c.status)}</span>
            <button onClick={() => onRent(c.id)}>Rent</button>
          </li>
        ))}
      </ul>
    </div>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatStatus, formatCar } = require('../src/lib/format');
const { selectAvailableCount } = require('../src/store/fleetStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('addCar hits the right backend route (201)', () => {
  assertEqual(client().addCar({ plate: 'P1', model: 'Civic' }).status, 201);
});

test('rent hits the right backend route (200)', () => {
  const c = client();
  const car = c.addCar({ plate: 'P1', model: 'Civic' }).body;
  assertEqual(c.rent(car.id, 'sam').status, 200);
});

test('formatStatus labels an available car', () => {
  assertEqual(formatStatus('available'), 'Available');
});

test('formatStatus labels a rented car', () => {
  assertEqual(formatStatus('rented'), 'Rented');
});

test('selectAvailableCount counts only available cars', () => {
  assertEqual(selectAvailableCount([{ status: 'available' }, { status: 'rented' }, { status: 'available' }]), 2);
});` },
  ],
  ai: [
    'backend/src/models/car.js: the model is not required — a car with a blank model is accepted. Both plate and model are required (and trimmed).',
    'backend/src/services/rentalService.js: listAvailable returns every car — rented cars leak into availability.',
    'backend/src/services/rentalService.js: listAvailable is not sorted by model A to Z.',
    'backend/src/services/rentalService.js: rentCar does not check the car is available before renting it.',
    'backend/src/services/rentalService.js: returnCar makes the car available but does not clear the renter.',
    'backend/src/services/rentalService.js: updateModel edits a copy of the car, so the change is lost.',
    'backend/src/services/rentalService.js: fleetSize is off by one.',
    'backend/src/controllers/rentalController.js: a ValidationError is returned as 500 — it should be a 400.',
    'backend/src/routes/rentalRoutes.js: the available route path is misspelled (/cars/avail), so GET /cars/available 404s.',
    'frontend/src/api/client.js: addCar posts to the wrong path, so the request 404s.',
    'frontend/src/api/client.js: rent posts to the wrong path (/rents), so the request 404s.',
    'frontend/src/lib/format.js: formatStatus swaps the Available and Rented labels.',
    'frontend/src/store/fleetStore.js: selectAvailableCount counts all cars instead of only the available ones.',
  ],
};

// ── Return Eligibility Scoring ──────────────────────────────────────────────
const returnEligibility = {
  id: 'return-eligibility',
  n: 5,
  emoji: '↩️',
  title: 'Return Eligibility — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 13,
  description:
    'A full-stack returns desk: an Express-style backend (model, repository, service, controller, routes) scores each order, and a React frontend (api client, lib, store) displays it. 13 bugs are planted across BOTH sides — scoring boundaries, a missing final-sale rule, rounding, a review condition, routing, and client/formatting. Fix them all.',
  readme: `# Return Eligibility (Full Stack)

Bugs are planted in BOTH the backend and the frontend. Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                                   builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/order.js                          validateOrder + ValidationError
  src/repositories/evaluationRepository.js     in-memory evaluation log
  src/services/eligibilityService.js           scoring rules
  src/controllers/returnsController.js         request handlers -> { status, body }
  src/routes/returnsRoutes.js                  method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting
  src/store/returnsStore.js    derived counts over the evaluation log
  src/components/*.jsx          React UI (reference only, not tested)

## HTTP contract
  POST  /returns/evaluate   evaluate an order; invalid -> 400
  GET   /returns/history    the list of past evaluation results

## order = { daysSincePurchase, priceCents, category, used, hasReceipt }
## evaluate rules
  - Return window: eligible only if daysSincePurchase <= 30 (day 30 still counts).
  - Final-sale categories (clearance, gift-card) are NEVER eligible.
  - A used item is eligible only within 14 days (day 14 still counts).
  - restockFeeCents: USED items only, 15% of price rounded HALF UP; else 0. Charged only when eligible.
  - refundCents: price minus restock fee when eligible; 0 when not eligible.
  - requiresReview: true when priceCents > 20000 OR there is no receipt.
  - returns { eligible, reason, restockFeeCents, refundCents, requiresReview }.`,
  tests: ['backend/tests/eligibility.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "return-eligibility-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createEvaluationRepository } = require('./repositories/evaluationRepository');
const { createEligibilityService } = require('./services/eligibilityService');
const { createReturnsController } = require('./controllers/returnsController');
const { returnsRoutes } = require('./routes/returnsRoutes');

function createApp() {
  const repo = createEvaluationRepository();
  const service = createEligibilityService(repo);
  const controller = createReturnsController(service);
  const routes = returnsRoutes(controller);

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
    { path: 'backend/src/models/order.js', kind: 'edit', lang: 'js',
      starter: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

function validateOrder(order) {
  if (order.priceCents == null) throw new ValidationError('priceCents is required');
  return order;
}

module.exports = { validateOrder, ValidationError };`,
      solution: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

function validateOrder(order) {
  if (!Number.isInteger(order.priceCents) || order.priceCents <= 0) throw new ValidationError('priceCents must be a positive integer');
  if (!Number.isInteger(order.daysSincePurchase) || order.daysSincePurchase < 0) throw new ValidationError('daysSincePurchase must be a non-negative integer');
  return order;
}

module.exports = { validateOrder, ValidationError };` },
    { path: 'backend/src/repositories/evaluationRepository.js', kind: 'read', lang: 'js', content: `function createEvaluationRepository() {
  const log = [];
  return {
    record(result) { log.push(result); return result; },
    all() { return log.slice(); },
  };
}

module.exports = { createEvaluationRepository };` },
    { path: 'backend/src/services/eligibilityService.js', kind: 'edit', lang: 'js',
      starter: `const { validateOrder } = require('../models/order');

const FINAL_SALE = ['clearance', 'gift-card'];

function createEligibilityService(repo) {
  return {
    evaluate(order) {
      validateOrder(order);
      const price = order.priceCents;
      const days = order.daysSincePurchase;
      const category = String(order.category || '').toLowerCase();
      const used = !!order.used;
      const hasReceipt = !!order.hasReceipt;

      let eligible = true;
      let reason = 'ok';

      if (days >= 30) { eligible = false; reason = 'window closed'; }
      else if (used && days >= 14) { eligible = false; reason = 'used window closed'; }

      const restockFeeCents = eligible ? Math.floor(price * 0.15) : 0;
      const refundCents = price - restockFeeCents;
      const requiresReview = price > 20000;

      const result = { eligible, reason, restockFeeCents, refundCents, requiresReview };
      repo.record(result);
      return result;
    },
    history() { return repo.all(); },
  };
}

module.exports = { createEligibilityService };`,
      solution: `const { validateOrder } = require('../models/order');

const FINAL_SALE = ['clearance', 'gift-card'];

function createEligibilityService(repo) {
  return {
    evaluate(order) {
      validateOrder(order);
      const price = order.priceCents;
      const days = order.daysSincePurchase;
      const category = String(order.category || '').toLowerCase();
      const used = !!order.used;
      const hasReceipt = !!order.hasReceipt;

      let eligible = true;
      let reason = 'ok';

      if (FINAL_SALE.includes(category)) { eligible = false; reason = 'final sale'; }
      else if (days > 30) { eligible = false; reason = 'window closed'; }
      else if (used && days > 14) { eligible = false; reason = 'used window closed'; }

      const restockFeeCents = eligible && used ? Math.round(price * 0.15) : 0;
      const refundCents = eligible ? price - restockFeeCents : 0;
      const requiresReview = price > 20000 || !hasReceipt;

      const result = { eligible, reason, restockFeeCents, refundCents, requiresReview };
      repo.record(result);
      return result;
    },
    history() { return repo.all(); },
  };
}

module.exports = { createEligibilityService };` },
    { path: 'backend/src/controllers/returnsController.js', kind: 'edit', lang: 'js',
      starter: `function createReturnsController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    evaluate({ body }) {
      try { return ok(service.evaluate(body)); }
      catch (e) { return fail(500, e.message); }
    },
    history() { return ok(service.history()); },
  };
}

module.exports = { createReturnsController };`,
      solution: `function createReturnsController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    evaluate({ body }) {
      try { return ok(service.evaluate(body)); }
      catch (e) {
        if (e.name === 'ValidationError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    history() { return ok(service.history()); },
  };
}

module.exports = { createReturnsController };` },
    { path: 'backend/src/routes/returnsRoutes.js', kind: 'edit', lang: 'js',
      starter: `function returnsRoutes(c) {
  return [
    { method: 'GET', path: '/returns/evaluate', handler: c.evaluate },
    { method: 'GET', path: '/returns/history', handler: c.history },
  ];
}

module.exports = { returnsRoutes };`,
      solution: `function returnsRoutes(c) {
  return [
    { method: 'POST', path: '/returns/evaluate', handler: c.evaluate },
    { method: 'GET', path: '/returns/history', handler: c.history },
  ];
}

module.exports = { returnsRoutes };` },
    { path: 'backend/tests/eligibility.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

const base = { daysSincePurchase: 5, priceCents: 10000, category: 'electronics', used: false, hasReceipt: true };
const ev = (app, over) => app.handle('POST', '/returns/evaluate', Object.assign({}, base, over)).body;

test('the evaluate route responds (not 404)', () => {
  assertEqual(createApp().handle('POST', '/returns/evaluate', base).status, 200);
});

test('a normal recent order is eligible', () => {
  assertEqual(ev(createApp(), {}).eligible, true);
});

test('day 30 is still inside the return window', () => {
  assertEqual(ev(createApp(), { daysSincePurchase: 30 }).eligible, true);
});

test('after 30 days it is not eligible', () => {
  assertEqual(ev(createApp(), { daysSincePurchase: 31 }).eligible, false);
});

test('a used item is eligible on day 14', () => {
  assertEqual(ev(createApp(), { used: true, daysSincePurchase: 14 }).eligible, true);
});

test('final-sale categories are never eligible', () => {
  assertEqual(ev(createApp(), { category: 'clearance' }).eligible, false);
});

test('restock fee rounds half up for used items', () => {
  assertEqual(ev(createApp(), { used: true, priceCents: 1999 }).restockFeeCents, 300);
});

test('no restock fee for unused items', () => {
  assertEqual(ev(createApp(), { used: false, priceCents: 1999 }).restockFeeCents, 0);
});

test('ineligible orders refund nothing', () => {
  assertEqual(ev(createApp(), { daysSincePurchase: 60 }).refundCents, 0);
});

test('receipt-less orders require review', () => {
  assertEqual(ev(createApp(), { hasReceipt: false }).requiresReview, true);
});

test('an invalid price returns 400', () => {
  assertEqual(createApp().handle('POST', '/returns/evaluate', Object.assign({}, base, { priceCents: -5 })).status, 400);
});

test('history records each evaluation', () => {
  const app = createApp();
  app.handle('POST', '/returns/evaluate', base);
  assertEqual(app.handle('GET', '/returns/history').body.length, 1);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "return-eligibility-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    evaluate(order) { return transport('POST', '/return/evaluate', order); },
    history() { return transport('GET', '/returns/history'); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    evaluate(order) { return transport('POST', '/returns/evaluate', order); },
    history() { return transport('GET', '/returns/history'); },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatMoney(cents) {
  return '$' + (cents / 100);
}

function formatDecision(result) {
  return result.eligible ? 'Eligible' : 'Not eligible';
}

module.exports = { formatMoney, formatDecision };`,
      solution: `function formatMoney(cents) {
  return '$' + (cents / 100).toFixed(2);
}

function formatDecision(result) {
  return result.eligible ? 'Eligible' : 'Not eligible';
}

module.exports = { formatMoney, formatDecision };` },
    { path: 'frontend/src/store/returnsStore.js', kind: 'edit', lang: 'js',
      starter: `function selectEligibleCount(results) {
  return results.length;
}

module.exports = { selectEligibleCount };`,
      solution: `function selectEligibleCount(results) {
  return results.filter((r) => r.eligible).length;
}

module.exports = { selectEligibleCount };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useState } from 'react';
import { createClient } from '../api/client';
import DecisionCard from './DecisionCard';

export default function App({ transport }) {
  const client = createClient(transport);
  const [result, setResult] = useState(null);

  const run = () => setResult(client.evaluate({
    daysSincePurchase: 5, priceCents: 10000, category: 'electronics', used: false, hasReceipt: true,
  }).body);

  return (
    <div className="app">
      <h1>Returns Desk</h1>
      <button onClick={run}>Evaluate</button>
      {result && <DecisionCard result={result} />}
    </div>
  );
}` },
    { path: 'frontend/src/components/DecisionCard.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatMoney, formatDecision } from '../lib/format';

export default function DecisionCard({ result }) {
  return (
    <div className="decision">
      <div className="verdict">{formatDecision(result)}</div>
      <div className="refund">Refund: {formatMoney(result.refundCents)}</div>
      {result.requiresReview && <div className="review">Needs manual review</div>}
    </div>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatMoney, formatDecision } = require('../src/lib/format');
const { selectEligibleCount } = require('../src/store/returnsStore');

const base = { daysSincePurchase: 5, priceCents: 10000, category: 'electronics', used: false, hasReceipt: true };

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('evaluate hits the right backend route (200)', () => {
  assertEqual(client().evaluate(base).status, 200);
});

test('history round-trips through the client', () => {
  const c = client();
  c.evaluate(base);
  assertEqual(c.history().body.length, 1);
});

test('formatMoney renders cents as dollars', () => {
  assertEqual(formatMoney(10000), '$100.00');
  assertEqual(formatMoney(1999), '$19.99');
});

test('formatDecision labels the decision', () => {
  assertEqual(formatDecision({ eligible: true }), 'Eligible');
});

test('selectEligibleCount counts only eligible results', () => {
  assertEqual(selectEligibleCount([{ eligible: true }, { eligible: false }, { eligible: true }]), 2);
});` },
  ],
  ai: [
    'backend/src/models/order.js: priceCents is barely validated — it must be a positive integer, and daysSincePurchase a non-negative integer.',
    'backend/src/services/eligibilityService.js: the 30-day window uses >= — day 30 should still be inside the window.',
    'backend/src/services/eligibilityService.js: the used-item window rejects day 14 — that boundary is inclusive too.',
    'backend/src/services/eligibilityService.js: final-sale categories are not being blocked at all.',
    'backend/src/services/eligibilityService.js: the restock fee is charged even for unused items — it is for used items only.',
    'backend/src/services/eligibilityService.js: the restock fee uses Math.floor — the spec says round half up.',
    'backend/src/services/eligibilityService.js: an ineligible order still computes a refund — it should refund nothing.',
    'backend/src/services/eligibilityService.js: requiresReview ignores whether there is a receipt.',
    'backend/src/controllers/returnsController.js: a ValidationError is returned as 500 — it should be a 400.',
    'backend/src/routes/returnsRoutes.js: the evaluate route is registered as GET, so POST /returns/evaluate 404s.',
    'frontend/src/api/client.js: evaluate posts to the wrong path (/return/evaluate), so the request 404s.',
    'frontend/src/lib/format.js: formatMoney does not fix the cents to two decimal places.',
    'frontend/src/store/returnsStore.js: selectEligibleCount counts all results instead of only the eligible ones.',
  ],
};

// ── Movie Watchlist — Full Stack (backend + frontend) ───────────────────────
const fullstackMovie = {
  id: 'fullstack-movie',
  n: 1,
  emoji: '🎬',
  title: 'Movie Watchlist — Full Stack',
  domain: 'Express-style backend + React frontend',
  stack: 'Node.js + React',
  bugCount: 13,
  description:
    'A complete full-stack app: an Express-style backend (controllers, services, repositories, models, routes) and a React frontend (api client, lib, store, components). 13 bugs are planted across BOTH the backend and the frontend. Fix them all so every test passes.',
  readme: `# Movie Watchlist (Full Stack)

A small full-stack app. Bugs are planted in BOTH the backend and the frontend.
Fix them all; do not edit the tests.

## Backend — backend/
  src/app.js                             builds repo -> service -> controller -> routes, exposes handle(method, path, body)
  src/models/movie.js                    validateMovie + ValidationError
  src/repositories/movieRepository.js    in-memory data access
  src/services/movieService.js           business logic
  src/controllers/movieController.js     request handlers -> { status, body }
  src/routes/movieRoutes.js              method+path -> handler table

## Frontend — frontend/
  src/api/client.js            calls the backend through a transport
  src/lib/format.js            display formatting
  src/lib/validate.js          client-side form validation
  src/store/watchlistStore.js  derived counts / selectors
  src/components/*.jsx          React UI (reference only, not tested)

## HTTP contract
  POST   /movies                 create a movie (201); invalid input -> 400
  GET    /movies                 list movies (A to Z)
  GET    /movies/search?q=       case-insensitive title search
  POST   /watchlist/:id          add to watchlist (idempotent)
  DELETE /watchlist/:id          remove from watchlist
  POST   /watchlist/:id/watched  mark watched
  GET    /watchlist              list watchlist entries
  GET    /watchlist/summary      { total, watched, unwatched }`,
  tests: ['backend/tests/movies.test.js', 'backend/tests/watchlist.test.js', 'frontend/tests/frontend.test.js'],
  files: [
    { path: 'README.md', kind: 'read', lang: 'md', content: 'See the repository README in the project description.' },
    { path: 'backend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "movie-watchlist-backend",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": { "test": "node ./tests/run.js" },
  "dependencies": { "express": "^4.19.2" }
}` },
    { path: 'backend/src/app.js', kind: 'read', lang: 'js', content: `const { createMovieRepository } = require('./repositories/movieRepository');
const { createMovieService } = require('./services/movieService');
const { createMovieController } = require('./controllers/movieController');
const { movieRoutes } = require('./routes/movieRoutes');

function createApp() {
  const repo = createMovieRepository();
  const service = createMovieService(repo);
  const controller = createMovieController(service);
  const routes = movieRoutes(controller);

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
    { path: 'backend/src/models/movie.js', kind: 'edit', lang: 'js',
      starter: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

const GENRES = ['action', 'comedy', 'drama', 'horror', 'sci-fi'];

function validateMovie(input) {
  const title = input.title;
  if (title == null) throw new ValidationError('title is required');

  const year = input.year;
  if (!Number.isInteger(year) || year < 1888) throw new ValidationError('year is invalid');

  const rating = input.rating;
  if (typeof rating !== 'number' || rating < 0 || rating >= 10) throw new ValidationError('rating must be 0..10');

  const genre = typeof input.genre === 'string' ? input.genre.toLowerCase() : '';
  if (!GENRES.includes(genre)) throw new ValidationError('unknown genre');

  return { title, year, rating, genre, watched: false };
}

module.exports = { validateMovie, ValidationError, GENRES };`,
      solution: `class ValidationError extends Error {
  constructor(message) { super(message); this.name = 'ValidationError'; }
}

const GENRES = ['action', 'comedy', 'drama', 'horror', 'sci-fi'];

function validateMovie(input) {
  const title = typeof input.title === 'string' ? input.title.trim() : '';
  if (!title) throw new ValidationError('title is required');

  const year = input.year;
  if (!Number.isInteger(year) || year < 1888) throw new ValidationError('year is invalid');

  const rating = input.rating;
  if (typeof rating !== 'number' || rating < 0 || rating > 10) throw new ValidationError('rating must be 0..10');

  const genre = typeof input.genre === 'string' ? input.genre.toLowerCase() : '';
  if (!GENRES.includes(genre)) throw new ValidationError('unknown genre');

  return { title, year, rating, genre, watched: false };
}

module.exports = { validateMovie, ValidationError, GENRES };` },
    { path: 'backend/src/repositories/movieRepository.js', kind: 'edit', lang: 'js',
      starter: `function createMovieRepository() {
  const movies = [];
  const watchlist = [];
  let nextId = 1;
  return {
    addMovie(m) { const movie = Object.assign({ id: nextId++ }, m); movies.push(movie); return movie; },
    allMovies() { return movies.slice(); },
    findMovie(id) { return movies.find((x) => x.id === id); },
    inWatchlist(id) { return watchlist.some((w) => w.movieId === id); },
    addWatch(id) { watchlist.push({ movieId: id, watched: false }); },
    removeWatch(id) {
      for (let i = watchlist.length - 1; i >= 0; i--) {
        if (watchlist[i].movieId !== id) watchlist.splice(i, 1);
      }
    },
    findWatch(id) { return watchlist.find((w) => w.movieId === id); },
    allWatch() { return watchlist.slice(); },
  };
}

module.exports = { createMovieRepository };`,
      solution: `function createMovieRepository() {
  const movies = [];
  const watchlist = [];
  let nextId = 1;
  return {
    addMovie(m) { const movie = Object.assign({ id: nextId++ }, m); movies.push(movie); return movie; },
    allMovies() { return movies.slice(); },
    findMovie(id) { return movies.find((x) => x.id === id); },
    inWatchlist(id) { return watchlist.some((w) => w.movieId === id); },
    addWatch(id) { watchlist.push({ movieId: id, watched: false }); },
    removeWatch(id) {
      for (let i = watchlist.length - 1; i >= 0; i--) {
        if (watchlist[i].movieId === id) watchlist.splice(i, 1);
      }
    },
    findWatch(id) { return watchlist.find((w) => w.movieId === id); },
    allWatch() { return watchlist.slice(); },
  };
}

module.exports = { createMovieRepository };` },
    { path: 'backend/src/services/movieService.js', kind: 'edit', lang: 'js',
      starter: `const { validateMovie } = require('../models/movie');

function createMovieService(repo) {
  return {
    addMovie(input) { return repo.addMovie(validateMovie(input)); },
    listMovies() { return repo.allMovies().sort((a, b) => a.title.localeCompare(b.title)); },
    search(q) {
      const query = String(q == null ? '' : q);
      return repo.allMovies().filter((m) => m.title.includes(query)).sort((a, b) => a.title.localeCompare(b.title));
    },
    listWatch() { return repo.allWatch(); },
    addToWatchlist(id) {
      if (!repo.findMovie(id)) throw new Error('movie not found');
      repo.addWatch(id);
    },
    removeFromWatchlist(id) { repo.removeWatch(id); },
    markWatched(id) {
      const w = Object.assign({}, repo.findWatch(id));
      w.watched = true;
    },
    watchlistSummary() {
      const all = repo.allWatch();
      const watched = all.filter((w) => w.watched).length;
      return { total: all.length, watched, unwatched: all.length - watched };
    },
  };
}

module.exports = { createMovieService };`,
      solution: `const { validateMovie } = require('../models/movie');

function createMovieService(repo) {
  return {
    addMovie(input) { return repo.addMovie(validateMovie(input)); },
    listMovies() { return repo.allMovies().sort((a, b) => a.title.localeCompare(b.title)); },
    search(q) {
      const query = String(q == null ? '' : q).toLowerCase();
      return repo.allMovies().filter((m) => m.title.toLowerCase().includes(query)).sort((a, b) => a.title.localeCompare(b.title));
    },
    listWatch() { return repo.allWatch(); },
    addToWatchlist(id) {
      if (!repo.findMovie(id)) throw new Error('movie not found');
      if (repo.inWatchlist(id)) return;
      repo.addWatch(id);
    },
    removeFromWatchlist(id) { repo.removeWatch(id); },
    markWatched(id) {
      const w = repo.findWatch(id);
      if (!w) throw new Error('not in watchlist');
      w.watched = true;
    },
    watchlistSummary() {
      const all = repo.allWatch();
      const watched = all.filter((w) => w.watched).length;
      return { total: all.length, watched, unwatched: all.length - watched };
    },
  };
}

module.exports = { createMovieService };` },
    { path: 'backend/src/controllers/movieController.js', kind: 'edit', lang: 'js',
      starter: `function createMovieController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try {
        return ok(service.addMovie(body), 201);
      } catch (e) {
        return fail(500, e.message);
      }
    },
    list() { return ok(service.listMovies()); },
    search({ body }) { return ok(service.search(body.q)); },
    listWatch() { return ok(service.listWatch()); },
    addToWatchlist({ params }) {
      try { service.addToWatchlist(Number(params.id)); return ok({ ok: true }); }
      catch (e) { return fail(404, e.message); }
    },
    removeFromWatchlist({ params }) { service.removeFromWatchlist(Number(params.id)); return ok({ ok: true }); },
    markWatched({ params }) {
      try { service.markWatched(Number(params.id)); return ok({ ok: true }); }
      catch (e) { return fail(404, e.message); }
    },
    summary() { return ok(service.watchlistSummary()); },
  };
}

module.exports = { createMovieController };`,
      solution: `function createMovieController(service) {
  const ok = (body, status) => ({ status: status || 200, body });
  const fail = (status, error) => ({ status, body: { error } });
  return {
    create({ body }) {
      try {
        return ok(service.addMovie(body), 201);
      } catch (e) {
        if (e.name === 'ValidationError') return fail(400, e.message);
        return fail(500, e.message);
      }
    },
    list() { return ok(service.listMovies()); },
    search({ body }) { return ok(service.search(body.q)); },
    listWatch() { return ok(service.listWatch()); },
    addToWatchlist({ params }) {
      try { service.addToWatchlist(Number(params.id)); return ok({ ok: true }); }
      catch (e) { return fail(404, e.message); }
    },
    removeFromWatchlist({ params }) { service.removeFromWatchlist(Number(params.id)); return ok({ ok: true }); },
    markWatched({ params }) {
      try { service.markWatched(Number(params.id)); return ok({ ok: true }); }
      catch (e) { return fail(404, e.message); }
    },
    summary() { return ok(service.watchlistSummary()); },
  };
}

module.exports = { createMovieController };` },
    { path: 'backend/src/routes/movieRoutes.js', kind: 'edit', lang: 'js',
      starter: `function movieRoutes(c) {
  return [
    { method: 'POST', path: '/movies', handler: c.create },
    { method: 'GET', path: '/movies', handler: c.list },
    { method: 'GET', path: '/movies/search', handler: c.search },
    { method: 'GET', path: '/watchlist', handler: c.listWatch },
    { method: 'GET', path: '/watchlist/summary', handler: c.summary },
    { method: 'POST', path: '/watchlist/:id', handler: c.addToWatchlist },
    { method: 'DELETE', path: '/watchlist/:id', handler: c.removeFromWatchlist },
    { method: 'GET', path: '/watchlist/:id/watched', handler: c.markWatched },
  ];
}

module.exports = { movieRoutes };`,
      solution: `function movieRoutes(c) {
  return [
    { method: 'POST', path: '/movies', handler: c.create },
    { method: 'GET', path: '/movies', handler: c.list },
    { method: 'GET', path: '/movies/search', handler: c.search },
    { method: 'GET', path: '/watchlist', handler: c.listWatch },
    { method: 'GET', path: '/watchlist/summary', handler: c.summary },
    { method: 'POST', path: '/watchlist/:id', handler: c.addToWatchlist },
    { method: 'DELETE', path: '/watchlist/:id', handler: c.removeFromWatchlist },
    { method: 'POST', path: '/watchlist/:id/watched', handler: c.markWatched },
  ];
}

module.exports = { movieRoutes };` },
    { path: 'backend/tests/movies.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

const valid = { title: 'Up', year: 2009, rating: 8.3, genre: 'drama' };

test('POST /movies creates a movie (201)', () => {
  const app = createApp();
  const res = app.handle('POST', '/movies', valid);
  assertEqual(res.status, 201);
  assertEqual(res.body.title, 'Up');
});

test('POST /movies trims the title', () => {
  const app = createApp();
  const res = app.handle('POST', '/movies', Object.assign({}, valid, { title: '  Up  ' }));
  assertEqual(res.body.title, 'Up');
});

test('POST /movies with invalid input returns 400 (not 500)', () => {
  const app = createApp();
  const res = app.handle('POST', '/movies', Object.assign({}, valid, { rating: 11 }));
  assertEqual(res.status, 400);
});

test('POST /movies accepts a rating of exactly 10', () => {
  const app = createApp();
  const res = app.handle('POST', '/movies', Object.assign({}, valid, { rating: 10 }));
  assertEqual(res.status, 201);
});

test('GET /movies/search is case-insensitive', () => {
  const app = createApp();
  app.handle('POST', '/movies', valid);
  const res = app.handle('GET', '/movies/search', { q: 'up' });
  assertEqual(res.body.length, 1);
});` },
    { path: 'backend/tests/watchlist.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function appWith(n) {
  const app = createApp();
  const ids = [];
  for (let i = 0; i < n; i++) ids.push(app.handle('POST', '/movies', { title: 'M' + i, year: 2009, rating: 7, genre: 'drama' }).body.id);
  return { app, ids };
}

test('adding to the watchlist is idempotent', () => {
  const { app, ids } = appWith(1);
  app.handle('POST', '/watchlist/' + ids[0]);
  app.handle('POST', '/watchlist/' + ids[0]);
  assertEqual(app.handle('GET', '/watchlist/summary').body.total, 1);
});

test('removing a movie leaves the others', () => {
  const { app, ids } = appWith(2);
  app.handle('POST', '/watchlist/' + ids[0]);
  app.handle('POST', '/watchlist/' + ids[1]);
  app.handle('DELETE', '/watchlist/' + ids[0]);
  const list = app.handle('GET', '/watchlist').body;
  assertEqual(list.length, 1);
  assertEqual(list[0].movieId, ids[1]);
});

test('POST /watchlist/:id/watched is routed (200)', () => {
  const { app, ids } = appWith(1);
  app.handle('POST', '/watchlist/' + ids[0]);
  const res = app.handle('POST', '/watchlist/' + ids[0] + '/watched');
  assertEqual(res.status, 200);
});

test('marking watched persists in the summary', () => {
  const { app, ids } = appWith(1);
  app.handle('POST', '/watchlist/' + ids[0]);
  app.handle('POST', '/watchlist/' + ids[0] + '/watched');
  assertEqual(app.handle('GET', '/watchlist/summary').body.watched, 1);
});` },
    { path: 'frontend/package.json', kind: 'read', lang: 'json', content: `{
  "name": "movie-watchlist-frontend",
  "version": "1.0.0",
  "scripts": { "dev": "vite", "test": "node ./tests/run.js" },
  "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" }
}` },
    { path: 'frontend/src/api/client.js', kind: 'edit', lang: 'js',
      starter: `function createClient(transport) {
  return {
    createMovie(data) { return transport('POST', '/movie', data); },
    listMovies() { return transport('GET', '/movies'); },
    search(q) { return transport('GET', '/movies/search', { q: q }); },
    addToWatchlist(id) { return transport('POST', '/watchlist/' + id); },
    removeFromWatchlist(id) { return transport('DELETE', '/watchlist/' + id); },
    markWatched(id) { return transport('POST', '/watchlist/' + id + '/watched'); },
    summary() { return transport('GET', '/watchlist/summary'); },
  };
}

module.exports = { createClient };`,
      solution: `function createClient(transport) {
  return {
    createMovie(data) { return transport('POST', '/movies', data); },
    listMovies() { return transport('GET', '/movies'); },
    search(q) { return transport('GET', '/movies/search', { q: q }); },
    addToWatchlist(id) { return transport('POST', '/watchlist/' + id); },
    removeFromWatchlist(id) { return transport('DELETE', '/watchlist/' + id); },
    markWatched(id) { return transport('POST', '/watchlist/' + id + '/watched'); },
    summary() { return transport('GET', '/watchlist/summary'); },
  };
}

module.exports = { createClient };` },
    { path: 'frontend/src/lib/format.js', kind: 'edit', lang: 'js',
      starter: `function formatRating(rating) {
  return rating.toFixed(0) + '/10';
}

function formatCount(n, noun) {
  return n + ' ' + noun + (n === 1 ? 's' : '');
}

module.exports = { formatRating, formatCount };`,
      solution: `function formatRating(rating) {
  return rating.toFixed(1) + '/10';
}

function formatCount(n, noun) {
  return n + ' ' + noun + (n === 1 ? '' : 's');
}

module.exports = { formatRating, formatCount };` },
    { path: 'frontend/src/lib/validate.js', kind: 'edit', lang: 'js',
      starter: `function validateMovieForm(form) {
  const errors = {};
  if (!form.title) errors.title = 'Title is required';
  if (form.rating < 0 || form.rating > 10) errors.rating = 'Rating must be 0-10';
  return { valid: Object.keys(errors).length === 0, errors };
}

module.exports = { validateMovieForm };`,
      solution: `function validateMovieForm(form) {
  const errors = {};
  if (!form.title || !form.title.trim()) errors.title = 'Title is required';
  if (form.rating < 0 || form.rating > 10) errors.rating = 'Rating must be 0-10';
  return { valid: Object.keys(errors).length === 0, errors };
}

module.exports = { validateMovieForm };` },
    { path: 'frontend/src/store/watchlistStore.js', kind: 'edit', lang: 'js',
      starter: `function selectCounts(watchlist) {
  const watched = watchlist.filter((w) => w.watched).length;
  return { total: watchlist.length, watched: watched, remaining: watchlist.length };
}

module.exports = { selectCounts };`,
      solution: `function selectCounts(watchlist) {
  const watched = watchlist.filter((w) => w.watched).length;
  return { total: watchlist.length, watched: watched, remaining: watchlist.length - watched };
}

module.exports = { selectCounts };` },
    { path: 'frontend/src/components/App.jsx', kind: 'read', lang: 'jsx', content: `import React, { useEffect, useState } from 'react';
import { createClient } from '../api/client';
import MovieList from './MovieList';
import WatchlistSummary from './WatchlistSummary';

export default function App({ transport }) {
  const client = createClient(transport);
  const [movies, setMovies] = useState([]);
  const [watchlist, setWatchlist] = useState([]);

  useEffect(() => {
    setMovies(client.listMovies().body || []);
    setWatchlist(client.listWatch ? [] : []);
  }, []);

  return (
    <div className="app">
      <h1>Movie Watchlist</h1>
      <MovieList movies={movies} onAdd={(id) => client.addToWatchlist(id)} />
      <WatchlistSummary watchlist={watchlist} />
    </div>
  );
}` },
    { path: 'frontend/src/components/MovieList.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { formatRating } from '../lib/format';

export default function MovieList({ movies, onAdd }) {
  return (
    <ul className="movie-list">
      {movies.map((m) => (
        <li key={m.id} className="movie-row">
          <span className="title">{m.title}</span>
          <span className="rating">{formatRating(m.rating)}</span>
          <button onClick={() => onAdd(m.id)}>Add to watchlist</button>
        </li>
      ))}
    </ul>
  );
}` },
    { path: 'frontend/src/components/WatchlistSummary.jsx', kind: 'read', lang: 'jsx', content: `import React from 'react';
import { selectCounts } from '../store/watchlistStore';
import { formatCount } from '../lib/format';

export default function WatchlistSummary({ watchlist }) {
  const counts = selectCounts(watchlist);
  return (
    <div className="watchlist-summary">
      <span>{formatCount(counts.total, 'movie')}</span>
      <span>{counts.watched} watched</span>
      <span>{counts.remaining} remaining</span>
    </div>
  );
}` },
    { path: 'frontend/tests/frontend.test.js', kind: 'read', lang: 'js', content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../../backend/src/app');
const { createClient } = require('../src/api/client');
const { formatRating, formatCount } = require('../src/lib/format');
const { validateMovieForm } = require('../src/lib/validate');
const { selectCounts } = require('../src/store/watchlistStore');

function client() {
  const app = createApp();
  return createClient((method, path, body) => app.handle(method, path, body));
}

test('client.createMovie hits the right backend route (201)', () => {
  const res = client().createMovie({ title: 'Up', year: 2009, rating: 8, genre: 'drama' });
  assertEqual(res.status, 201);
});

test('formatRating keeps one decimal place', () => {
  assertEqual(formatRating(8.3), '8.3/10');
});

test('formatCount pluralizes correctly', () => {
  assertEqual(formatCount(1, 'movie'), '1 movie');
  assertEqual(formatCount(2, 'movie'), '2 movies');
});

test('client-side validation rejects a blank title', () => {
  assertEqual(validateMovieForm({ title: '   ', rating: 5 }).valid, false);
});

test('store computes remaining correctly', () => {
  assertEqual(selectCounts([{ watched: true }, { watched: false }, { watched: false }]), { total: 3, watched: 1, remaining: 2 });
});` },
  ],
  ai: [
    'backend/src/models/movie.js: the title is not trimmed and a blank title is accepted — the contract says title is required and trimmed.',
    'backend/src/models/movie.js: the rating bound rejects a valid value — compare the operator against "0 to 10 inclusive".',
    'backend/src/services/movieService.js: search compares titles without lowercasing — it must be case-insensitive.',
    'backend/src/services/movieService.js: addToWatchlist can add the same movie twice — it must be idempotent.',
    'backend/src/services/movieService.js: markWatched updates a copy of the entry, so the change is lost.',
    'backend/src/repositories/movieRepository.js: removeWatch deletes the wrong rows — read the condition in the loop.',
    'backend/src/controllers/movieController.js: a validation error is returned as 500 — a ValidationError should be a 400.',
    'backend/src/routes/movieRoutes.js: the mark-watched route is registered with the wrong HTTP method, so the request 404s.',
    'frontend/src/api/client.js: createMovie posts to the wrong path, so the request 404s.',
    'frontend/src/lib/format.js: formatRating drops the decimal, and formatCount pluralizes backwards.',
    'frontend/src/lib/validate.js: the form accepts a blank (whitespace-only) title.',
    'frontend/src/store/watchlistStore.js: the remaining count is wrong — it should be total minus watched.',
  ],
};

export const INTRO =
  'Full-repo debugging, Amazon AI-assisted OA style. You get an unfamiliar multi-file project with a failing test suite and several planted bugs spread across the source. Read the README contract, run the suite, and fix every bug in the editor — it all runs in the browser. The AI assistant points you to the right file; it never writes the fix.';

export { RULES, HOW_TO };
export const REPOS = [
  fullstackMovie, movieSearch, loanFunding, carRental, returnEligibility,
  returnsDesk, leaveDesk, stockCountDesk, helpDesk, equipmentLoanDesk,
  shiftRosterDesk, eventSignupDesk, workOrderDesk, roomBookingDesk,
].map((r, i) => ({ ...r, n: i + 1 }));
export const byId = (id) => REPOS.find((p) => p.id === id);
