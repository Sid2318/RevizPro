// A tiny in-browser CommonJS runtime: links a repo of JS files (require /
// module.exports) and runs its test suite — so a real multi-file project
// executes client-side with no server. Bugs live in the source files; the
// user edits them and runs the suite until every test passes.

function normalize(path) {
  const parts = [];
  for (const seg of path.split('/')) {
    if (seg === '' || seg === '.') continue;
    if (seg === '..') parts.pop();
    else parts.push(seg);
  }
  return parts.join('/');
}

function resolve(dir, req) {
  return req.startsWith('.') ? normalize(dir + '/' + req) : normalize(req);
}

function makeHarness(collected) {
  const assertEqual = (actual, expected, msg) => {
    if (JSON.stringify(actual) !== JSON.stringify(expected))
      throw new Error(`${msg || 'assertEqual'}: expected ${JSON.stringify(expected)} but got ${JSON.stringify(actual)}`);
  };
  const assert = (cond, msg) => { if (!cond) throw new Error(msg || 'assert failed'); };
  const assertThrows = (fn, msg) => {
    let threw = false;
    try { fn(); } catch (_) { threw = true; }
    if (!threw) throw new Error(msg || 'expected the call to throw');
  };
  return {
    api: {
      test: (name, fn) => collected.push({ name, fn }),
      assert,
      assertEqual,
      assertDeepEqual: assertEqual,
      assertThrows,
    },
  };
}

// files: { path: sourceString }  (editable + read-only merged)
// project.tests: [ testFilePath, ... ]
export async function runProject(files, project) {
  const collected = [];
  const harness = makeHarness(collected);
  const cache = {};

  const findKey = (spec) => {
    for (const c of [spec, spec + '.js', spec + '/index.js']) if (files[c] != null) return c;
    return null;
  };

  const load = (key) => {
    if (cache[key]) return cache[key].exports;
    const module = { exports: {} };
    cache[key] = module;
    const dir = key.includes('/') ? key.slice(0, key.lastIndexOf('/')) : '';
    const req = (r) => {
      if (r === '@test') return harness.api;
      const resolved = findKey(resolve(dir, r));
      if (!resolved) throw new Error(`Cannot find module '${r}' (from ${key})`);
      return load(resolved);
    };
    try {
      // eslint-disable-next-line no-new-func
      new Function('require', 'module', 'exports', '__dirname', `"use strict";\n${files[key]}`)(
        req, module, module.exports, dir
      );
    } catch (e) {
      throw new Error(`${key}: ${e && e.message ? e.message : e}`);
    }
    return module.exports;
  };

  // Load every test file — this registers tests and surfaces compile errors.
  try {
    for (const tp of project.tests) {
      const key = findKey(tp);
      if (!key) throw new Error(`test file not found: ${tp}`);
      load(key);
    }
  } catch (e) {
    return { suiteError: String(e && e.message ? e.message : e), results: [], passed: 0, total: 0 };
  }

  const results = [];
  for (const t of collected) {
    try {
      await t.fn();
      results.push({ name: t.name, ok: true, message: '' });
    } catch (e) {
      results.push({ name: t.name, ok: false, message: String(e && e.message ? e.message : e) });
    }
  }
  return {
    suiteError: null,
    results,
    passed: results.filter((r) => r.ok).length,
    total: results.length,
  };
}
