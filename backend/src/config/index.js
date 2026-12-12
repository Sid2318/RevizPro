import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const __dirname = dirname(fileURLToPath(import.meta.url));

/** Application configuration and resolved filesystem paths. */
export const config = {
  port: process.env.PORT || 4000,
  // backend/src/data — JSON + ESM content modules
  dataDir: resolve(__dirname, '..', 'data'),
  // built frontend served in production: <repo>/frontend/dist
  distDir: resolve(__dirname, '..', '..', '..', 'frontend', 'dist'),
  // display order for the subject areas
  subjectOrder: ['dsa', 'os', 'cn', 'oop', 'lld', 'dbms', 'dev', 'aptitude', 'behavioral'],
};

export default config;
