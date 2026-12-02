import { readFileSync, readdirSync, existsSync } from 'node:fs';

/** Read and parse a JSON file. */
export const readJson = (p) => JSON.parse(readFileSync(p, 'utf8'));

/** Sorted list of entries in `dir` passing `test`, or [] if the dir is absent. */
export const jsonFiles = (dir, test) =>
  existsSync(dir) ? readdirSync(dir).filter(test).sort() : [];
