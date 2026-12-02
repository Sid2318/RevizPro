// Ai Coding — full multi-file repo challenges (Amazon AI-assisted OA style).
// Each project is a small app with ~10 planted bugs across several files and a
// failing test suite. The user edits the source files in a VS Code-style IDE,
// runs the suite (it really executes via repoengine), and an AI assistant gives
// hints by file (never the fix). Reuse the shared meta/rules from aicoding.js.

import { AI_META, RULES, HOW_TO } from './aicoding.js';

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
  title: 'Movie Search API',
  domain: 'Search & filter over a movie catalog',
  stack: 'Node.js',
  bugCount: 5,
  description:
    'A search endpoint over a movie catalog with five rules: case-insensitive match, trimmed query, genre filter, minimum-rating filter, and a defined sort order. Five bugs break the rules — make the tests pass.',
  readme: `# Movie Search API

createApp() exposes addMovie(movie), search(query, options), and all().

## search(query, options) — five rules
1. Match movies whose title CONTAINS query, CASE-INSENSITIVE.
2. The query is TRIMMED first; an empty (or all-spaces) query returns everything.
3. options.genre (optional): keep only that genre, matched CASE-INSENSITIVELY.
4. options.minRating (optional): keep movies with rating >= minRating (INCLUSIVE).
5. Results are sorted by rating HIGHEST first, ties broken by title A to Z.

Fix src/search.js. Do not edit the tests.`,
  tests: ['tests/search.test.js'],
  files: [
    { path: 'src/store.js', kind: 'read', lang: 'js',
      content: `function createStore() {
  return { movies: [], nextId: 1 };
}

module.exports = { createStore };` },
    { path: 'src/app.js', kind: 'read', lang: 'js',
      content: `const { createStore } = require('./store');
const createSearch = require('./search');

function createApp() {
  const store = createStore();
  const search = createSearch(store);
  return {
    addMovie(m) {
      const movie = Object.assign({ id: store.nextId++ }, m);
      store.movies.push(movie);
      return movie;
    },
    search: (q, o) => search.search(q, o),
    all: () => store.movies.slice(),
  };
}

module.exports = { createApp };` },
    { path: 'src/search.js', kind: 'edit', lang: 'js',
      starter: `module.exports = function createSearch(store) {
  return {
    search(query, options) {
      const opts = options || {};
      const q = String(query == null ? '' : query);
      let list = store.movies.filter((m) => m.title.includes(q));
      if (opts.genre) {
        list = list.filter((m) => m.genre === opts.genre);
      }
      if (opts.minRating != null) {
        list = list.filter((m) => m.rating > opts.minRating);
      }
      return list.sort((a, b) => a.rating - b.rating);
    },
  };
};`,
      solution: `module.exports = function createSearch(store) {
  return {
    search(query, options) {
      const opts = options || {};
      const q = String(query == null ? '' : query).trim().toLowerCase();
      let list = store.movies.filter((m) => m.title.toLowerCase().includes(q));
      if (opts.genre) {
        const g = String(opts.genre).toLowerCase();
        list = list.filter((m) => m.genre.toLowerCase() === g);
      }
      if (opts.minRating != null) {
        list = list.filter((m) => m.rating >= opts.minRating);
      }
      return list.sort((a, b) => b.rating - a.rating || a.title.localeCompare(b.title));
    },
  };
};` },
    { path: 'tests/search.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

function seed() {
  const app = createApp();
  app.addMovie({ title: 'Alpha', genre: 'drama', rating: 8 });
  app.addMovie({ title: 'Bravo', genre: 'comedy', rating: 8 });
  app.addMovie({ title: 'Crawl', genre: 'horror', rating: 6 });
  return app;
}

test('empty query returns all', () => {
  assertEqual(seed().search('').length, 3);
});

test('an all-spaces query is trimmed and returns all', () => {
  assertEqual(seed().search('   ').length, 3);
});

test('search is case-insensitive', () => {
  assertEqual(seed().search('ALPHA').map((m) => m.title), ['Alpha']);
});

test('genre filter is case-insensitive', () => {
  assertEqual(seed().search('', { genre: 'Drama' }).map((m) => m.title), ['Alpha']);
});

test('minRating is inclusive', () => {
  assertEqual(seed().search('', { minRating: 8 }).map((m) => m.title).sort(), ['Alpha', 'Bravo']);
});

test('results sort by rating desc then title', () => {
  assertEqual(seed().search('').map((m) => m.title), ['Alpha', 'Bravo', 'Crawl']);
});` },
  ],
  ai: [
    'src/search.js: the query is not trimmed before matching — an all-spaces query should behave like an empty query (return everything).',
    'src/search.js: title matching is case-sensitive — rule 1 says search is case-insensitive.',
    'src/search.js: the genre filter compares raw values — it should match case-insensitively.',
    'src/search.js: the minRating filter excludes a movie whose rating equals the minimum — the bound is inclusive.',
    'src/search.js: results come back in the wrong order — sort by rating highest first, ties broken by title.',
  ],
};

// ── Loan Funding API ────────────────────────────────────────────────────────
const loanFunding = {
  id: 'loan-funding',
  n: 3,
  emoji: '💸',
  title: 'Loan Funding API',
  domain: 'Fund a loan from a user balance',
  stack: 'Node.js',
  bugCount: 5,
  description:
    'A funding service (from the guide worked example): a user funds a loan from their balance. The happy path works but the contract is incomplete — validation, an overfunding guard, a boundary, a lost write, and a wrong total are broken.',
  readme: `# Loan Funding API

createApp() exposes addUser({ name, balance }), addLoan({ amount }),
getUser(id), getLoan(id), and fundLoan(userId, loanId, amount).

## fundLoan(userId, loanId, amount)
- amount must be a POSITIVE INTEGER, else throw.
- the user and loan must exist, else throw.
- may not fund more than the loan's remaining amount (amount <= amount - funded), else throw.
- the user's balance must be >= amount, else throw (exactly equal is allowed).
- on success: debit the user's balance and increase loan.funded (both persisted).
- returns { userBalance, loanFunded, loanRemaining }.

Fix src/funding.js. Do not edit the tests.`,
  tests: ['tests/funding.test.js'],
  files: [
    { path: 'src/store.js', kind: 'read', lang: 'js',
      content: `function createStore() {
  return { users: [], loans: [], nextUserId: 1, nextLoanId: 1 };
}

module.exports = { createStore };` },
    { path: 'src/app.js', kind: 'read', lang: 'js',
      content: `const { createStore } = require('./store');
const createFunding = require('./funding');

function createApp() {
  const store = createStore();
  const funding = createFunding(store);
  return {
    addUser({ name, balance }) {
      const u = { id: store.nextUserId++, name, balance };
      store.users.push(u);
      return u;
    },
    addLoan({ amount }) {
      const l = { id: store.nextLoanId++, amount, funded: 0 };
      store.loans.push(l);
      return l;
    },
    getUser: (id) => store.users.find((u) => u.id === id),
    getLoan: (id) => store.loans.find((l) => l.id === id),
    fundLoan: (u, l, a) => funding.fundLoan(u, l, a),
  };
}

module.exports = { createApp };` },
    { path: 'src/funding.js', kind: 'edit', lang: 'js',
      starter: `class FundingError extends Error {}

function validateAmount(amount) {
  // TODO
}

module.exports = function createFunding(store) {
  const findUser = (id) => store.users.find((u) => u.id === id);
  const findLoan = (id) => store.loans.find((l) => l.id === id);
  return {
    fundLoan(userId, loanId, amount) {
      validateAmount(amount);
      const user = findUser(userId);
      const loan = findLoan(loanId);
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
};`,
      solution: `class FundingError extends Error {}

function validateAmount(amount) {
  if (!Number.isInteger(amount) || amount <= 0) throw new FundingError('amount must be a positive integer');
}

module.exports = function createFunding(store) {
  const findUser = (id) => store.users.find((u) => u.id === id);
  const findLoan = (id) => store.loans.find((l) => l.id === id);
  return {
    fundLoan(userId, loanId, amount) {
      validateAmount(amount);
      const user = findUser(userId);
      const loan = findLoan(loanId);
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
};` },
    { path: 'tests/funding.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual, assertThrows } = require('@test');
const { createApp } = require('../src/app');

function setup(balance, loanAmount) {
  const app = createApp();
  const u = app.addUser({ name: 'A', balance });
  const l = app.addLoan({ amount: loanAmount });
  return { app, u, l };
}

test('funds a loan on the happy path', () => {
  const { app, u, l } = setup(10000, 5000);
  const r = app.fundLoan(u.id, l.id, 3000);
  assertEqual(r.userBalance, 7000);
  assertEqual(r.loanFunded, 3000);
  assertEqual(r.loanRemaining, 2000);
});

test('rejects a non-positive amount', () => {
  const { app, u, l } = setup(10000, 5000);
  assertThrows(() => app.fundLoan(u.id, l.id, 0));
  assertThrows(() => app.fundLoan(u.id, l.id, -100));
});

test('rejects a non-integer amount', () => {
  const { app, u, l } = setup(10000, 5000);
  assertThrows(() => app.fundLoan(u.id, l.id, 10.5));
});

test('rejects funding beyond the remaining amount', () => {
  const { app, u, l } = setup(100000, 5000);
  assertThrows(() => app.fundLoan(u.id, l.id, 6000));
});

test('allows funding when balance exactly equals the amount', () => {
  const { app, u, l } = setup(3000, 5000);
  const r = app.fundLoan(u.id, l.id, 3000);
  assertEqual(r.userBalance, 0);
});

test('rejects when balance is below the amount', () => {
  const { app, u, l } = setup(2000, 5000);
  assertThrows(() => app.fundLoan(u.id, l.id, 3000));
});

test('persists the debited balance on the user', () => {
  const { app, u, l } = setup(10000, 5000);
  app.fundLoan(u.id, l.id, 3000);
  assertEqual(app.getUser(u.id).balance, 7000);
});

test('reports remaining after funding', () => {
  const { app, u, l } = setup(10000, 5000);
  const r = app.fundLoan(u.id, l.id, 2000);
  assertEqual(r.loanRemaining, 3000);
});` },
  ],
  ai: [
    'src/funding.js: validateAmount does nothing — the contract requires a positive integer, so it must reject zero, negatives, and non-integers.',
    'src/funding.js: there is no overfunding guard — a payment must not exceed the loan remaining.',
    'src/funding.js: the balance check rejects a payment that exactly equals the balance — look at the comparison operator.',
    'src/funding.js: the debit is applied to a copy of the user, so the stored balance never changes.',
    'src/funding.js: the loanRemaining in the returned result is computed wrong.',
  ],
};

// ── Car Rental Backend ──────────────────────────────────────────────────────
const carRental = {
  id: 'car-rental',
  n: 4,
  emoji: '🚗',
  title: 'Car Rental Backend',
  domain: 'Fleet availability, renting and returns',
  stack: 'Node.js',
  bugCount: 6,
  description:
    'A rental fleet backend with the classic symptoms from the guide: rented cars leak into availability, edits get lost, and the counts are off. Fix the six bugs so the suite passes.',
  readme: `# Car Rental Backend

createApp() exposes addCar({ plate, model }), listAvailable(), rentCar(id, renter),
returnCar(id), updateModel(id, model), fleetSize(), and getCar(id).

## Rules
- A new car starts available with no renter.
- listAvailable() returns only AVAILABLE cars, sorted by model A to Z.
- rentCar marks the car rented and records the renter; renting a car that is not
  available throws.
- returnCar makes the car available again AND clears the renter.
- updateModel changes the stored car's model.
- fleetSize() is the total number of cars (rented or not).

Fix src/cars.js. Do not edit the tests.`,
  tests: ['tests/rental.test.js'],
  files: [
    { path: 'src/store.js', kind: 'read', lang: 'js',
      content: `function createStore() {
  return { cars: [], nextId: 1 };
}

module.exports = { createStore };` },
    { path: 'src/app.js', kind: 'read', lang: 'js',
      content: `const { createStore } = require('./store');
const createCars = require('./cars');

function createApp() {
  const store = createStore();
  const cars = createCars(store);
  return {
    addCar: (i) => cars.addCar(i),
    listAvailable: () => cars.listAvailable(),
    rentCar: (id, r) => cars.rentCar(id, r),
    returnCar: (id) => cars.returnCar(id),
    updateModel: (id, m) => cars.updateModel(id, m),
    fleetSize: () => cars.fleetSize(),
    getCar: (id) => store.cars.find((c) => c.id === id),
  };
}

module.exports = { createApp };` },
    { path: 'src/cars.js', kind: 'edit', lang: 'js',
      starter: `module.exports = function createCars(store) {
  const find = (id) => store.cars.find((c) => c.id === id);
  return {
    addCar(input) {
      const car = { id: store.nextId++, plate: input.plate, model: input.model, status: 'available', renter: null };
      store.cars.push(car);
      return car;
    },
    listAvailable() {
      return store.cars.slice();
    },
    rentCar(carId, renter) {
      const car = find(carId);
      if (!car) throw new Error('car not found');
      car.status = 'rented';
      car.renter = renter;
      return car;
    },
    returnCar(carId) {
      const car = find(carId);
      if (!car) throw new Error('car not found');
      car.status = 'available';
      return car;
    },
    updateModel(carId, model) {
      const car = Object.assign({}, find(carId));
      car.model = model;
      return car;
    },
    fleetSize() {
      return store.cars.length - 1;
    },
  };
};`,
      solution: `module.exports = function createCars(store) {
  const find = (id) => store.cars.find((c) => c.id === id);
  return {
    addCar(input) {
      const car = { id: store.nextId++, plate: input.plate, model: input.model, status: 'available', renter: null };
      store.cars.push(car);
      return car;
    },
    listAvailable() {
      return store.cars
        .filter((c) => c.status === 'available')
        .sort((a, b) => a.model.localeCompare(b.model));
    },
    rentCar(carId, renter) {
      const car = find(carId);
      if (!car) throw new Error('car not found');
      if (car.status !== 'available') throw new Error('car not available');
      car.status = 'rented';
      car.renter = renter;
      return car;
    },
    returnCar(carId) {
      const car = find(carId);
      if (!car) throw new Error('car not found');
      car.status = 'available';
      car.renter = null;
      return car;
    },
    updateModel(carId, model) {
      const car = find(carId);
      if (!car) throw new Error('car not found');
      car.model = model;
      return car;
    },
    fleetSize() {
      return store.cars.length;
    },
  };
};` },
    { path: 'tests/rental.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual, assertThrows } = require('@test');
const { createApp } = require('../src/app');

const car = (app, model) => app.addCar({ plate: 'P-' + model, model });

test('a new car is available', () => {
  const app = createApp();
  car(app, 'Civic');
  assertEqual(app.listAvailable().map((x) => x.model), ['Civic']);
});

test('renting removes a car from availability', () => {
  const app = createApp();
  const c = car(app, 'Civic');
  app.rentCar(c.id, 'sam');
  assertEqual(app.listAvailable().length, 0);
});

test('renting records the renter', () => {
  const app = createApp();
  const c = car(app, 'Civic');
  app.rentCar(c.id, 'sam');
  assertEqual(app.getCar(c.id).renter, 'sam');
});

test('cannot rent a car that is already rented', () => {
  const app = createApp();
  const c = car(app, 'Civic');
  app.rentCar(c.id, 'sam');
  assertThrows(() => app.rentCar(c.id, 'kim'));
});

test('returning a car makes it available again', () => {
  const app = createApp();
  const c = car(app, 'Civic');
  app.rentCar(c.id, 'sam');
  app.returnCar(c.id);
  assertEqual(app.listAvailable().length, 1);
});

test('returning a car clears the renter', () => {
  const app = createApp();
  const c = car(app, 'Civic');
  app.rentCar(c.id, 'sam');
  app.returnCar(c.id);
  assertEqual(app.getCar(c.id).renter, null);
});

test('updateModel persists the change', () => {
  const app = createApp();
  const c = car(app, 'Civic');
  app.updateModel(c.id, 'Accord');
  assertEqual(app.getCar(c.id).model, 'Accord');
});

test('listAvailable is sorted by model', () => {
  const app = createApp();
  car(app, 'Civic'); car(app, 'Audi'); car(app, 'BMW');
  assertEqual(app.listAvailable().map((x) => x.model), ['Audi', 'BMW', 'Civic']);
});

test('fleetSize counts every car', () => {
  const app = createApp();
  car(app, 'Civic'); const b = car(app, 'Audi');
  app.rentCar(b.id, 'sam');
  assertEqual(app.fleetSize(), 2);
});`,
    },
  ],
  ai: [
    'src/cars.js: listAvailable returns every car — rented cars are leaking into availability.',
    'src/cars.js: listAvailable is not sorted by model.',
    'src/cars.js: rentCar does not check whether the car is already rented before renting it.',
    'src/cars.js: returnCar does not clear the renter.',
    'src/cars.js: updateModel edits a copy of the car, so the change is lost.',
    'src/cars.js: fleetSize is off by one.',
  ],
};

// ── Return Eligibility Scoring ──────────────────────────────────────────────
const returnEligibility = {
  id: 'return-eligibility',
  n: 5,
  emoji: '↩️',
  title: 'Return Eligibility Scoring',
  domain: 'Decide refund eligibility and fees',
  stack: 'Node.js',
  bugCount: 7,
  description:
    'A returns desk scores each order for eligibility, a restock fee, a refund, and whether it needs manual review. Seven rule bugs (boundaries, a missing rule, rounding, and a review condition) break the suite.',
  readme: `# Return Eligibility Scoring

createApp() exposes evaluate(order).

order = { daysSincePurchase, priceCents, category, used, hasReceipt }

## Rules
- Return window: eligible only if daysSincePurchase <= 30 (day 30 still counts).
- Final-sale categories (clearance, gift-card) are NEVER eligible.
- A used item is eligible only within 14 days (day 14 still counts).
- restockFeeCents: for USED items only, 15% of price rounded HALF UP; otherwise 0.
  Charged only when the order is eligible.
- refundCents: price minus restock fee when eligible; 0 when not eligible.
- requiresReview: true when priceCents > 20000 OR there is no receipt.

Returns { eligible, reason, restockFeeCents, refundCents, requiresReview }.
Fix src/eligibility.js. Do not edit the tests.`,
  tests: ['tests/eligibility.test.js'],
  files: [
    { path: 'src/app.js', kind: 'read', lang: 'js',
      content: `const createEligibility = require('./eligibility');

function createApp() {
  const e = createEligibility();
  return { evaluate: (o) => e.evaluate(o) };
}

module.exports = { createApp };` },
    { path: 'src/eligibility.js', kind: 'edit', lang: 'js',
      starter: `const FINAL_SALE = ['clearance', 'gift-card'];

module.exports = function createEligibility() {
  return {
    evaluate(order) {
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

      return { eligible, reason, restockFeeCents, refundCents, requiresReview };
    },
  };
};`,
      solution: `const FINAL_SALE = ['clearance', 'gift-card'];

module.exports = function createEligibility() {
  return {
    evaluate(order) {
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

      return { eligible, reason, restockFeeCents, refundCents, requiresReview };
    },
  };
};` },
    { path: 'tests/eligibility.test.js', kind: 'read', lang: 'js',
      content: `const { test, assert, assertEqual } = require('@test');
const { createApp } = require('../src/app');

const base = { daysSincePurchase: 5, priceCents: 10000, category: 'electronics', used: false, hasReceipt: true };
const ev = (app, over) => app.evaluate(Object.assign({}, base, over));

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
});`,
    },
  ],
  ai: [
    'src/eligibility.js: the 30-day window uses the wrong comparison — day 30 should still be inside the window.',
    'src/eligibility.js: the used-item window rejects day 14 — that boundary is inclusive too.',
    'src/eligibility.js: final-sale categories are not being blocked at all.',
    'src/eligibility.js: the restock fee is charged even for unused items — it is for used items only.',
    'src/eligibility.js: the restock fee rounds the wrong way — the spec says round half up.',
    'src/eligibility.js: an ineligible order should refund nothing.',
    'src/eligibility.js: requiresReview ignores whether there is a receipt.',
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
export const REPOS = [fullstackMovie, movieSearch, loanFunding, carRental, returnEligibility];
export const byId = (id) => REPOS.find((p) => p.id === id);
