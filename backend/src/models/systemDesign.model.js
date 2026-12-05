import { join } from 'node:path';
import { config } from '../config/index.js';
import { readJson } from '../utils/files.js';
import topicsJs from '../data/topics.js';
import cheatsheetJs from '../data/cheatsheet.js';
import quizJs from '../data/quiz.js';

// System Design content (area "sd"). Core concepts live in topics.js / cheatsheet.js /
// quiz.js; the rest is JSON. Mirrors the original load order in the Express/FastAPI server.
const D = config.dataDir;

export const topics = [...topicsJs, ...readJson(join(D, 'concepts.json'))];

// Attach "types & how they work" breakdowns (kept in a separate JSON so the
// concept sources stay untouched). Keyed by topic id.
const sdTypes = readJson(join(D, 'sd-types.json'));
for (const t of topics) if (sdTypes[t.id]) t.types = sdTypes[t.id];
export const cases = readJson(join(D, 'cases.json'));
export const exercises = readJson(join(D, 'exercises.json'));

export const cheatsheet = {
  ...cheatsheetJs,
  sections: [...cheatsheetJs.sections, ...readJson(join(D, 'cheatsheet2.json')).sections],
};

const quiz2 = readJson(join(D, 'quiz2.json')).map((q, i) => ({ ...q, id: quizJs.length + i + 1 }));
export const quiz = [...quizJs, ...quiz2];
