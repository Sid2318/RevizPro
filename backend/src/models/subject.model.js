import { join } from 'node:path';
import { existsSync, readdirSync } from 'node:fs';
import { config } from '../config/index.js';
import { readJson, jsonFiles } from '../utils/files.js';

// Loads the algoura subjects (dsa, os, cn, oop, dbms) from data/subjects/<id>/.
const ROOT = join(config.dataDir, 'subjects');

function loadSubject(id) {
  const dir = join(ROOT, id);
  const meta = readJson(join(dir, 'meta.json'));

  const topics = [];
  for (const f of jsonFiles(join(dir, 'topics'), (n) => n.endsWith('.json'))) {
    try { topics.push(...readJson(join(dir, 'topics', f))); }
    catch (e) { console.error(`[subjects] skipping ${id}/topics/${f}: ${e.message}`); }
  }

  const quiz = [];
  for (const f of jsonFiles(dir, (n) => n.startsWith('quiz') && n.endsWith('.json'))) {
    try { quiz.push(...readJson(join(dir, f))); }
    catch (e) { console.error(`[subjects] skipping ${id}/${f}: ${e.message}`); }
  }
  quiz.forEach((q, i) => { q.id = i + 1; });

  const cheat = { sections: [], extra: [] };
  for (const f of jsonFiles(dir, (n) => n.startsWith('cheatsheet') && n.endsWith('.json'))) {
    try {
      const c = readJson(join(dir, f));
      cheat.sections.push(...(c.sections || []));
      cheat.extra.push(...(c.extra || []));
    } catch (e) { console.error(`[subjects] skipping ${id}/${f}: ${e.message}`); }
  }

  return { meta, topics, quiz, cheat };
}

const ids = existsSync(ROOT)
  ? readdirSync(ROOT).filter((d) => existsSync(join(ROOT, d, 'meta.json')))
  : [];
const order = config.subjectOrder;
ids.sort((a, b) => ((order.indexOf(a) + 99) % 99) - ((order.indexOf(b) + 99) % 99));

export const subjectIds = ids;
export const subjects = Object.fromEntries(ids.map((id) => [id, loadSubject(id)]));
