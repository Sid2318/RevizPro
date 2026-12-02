import express from 'express';
import cors from 'cors';
import { join } from 'node:path';
import { config } from './config/index.js';
import apiRouter from './routes/index.js';
import { notFound } from './middleware/notFound.js';
import { errorHandler } from './middleware/errorHandler.js';

/** Build and configure the Express application. */
export function createApp() {
  const app = express();

  app.use(cors());
  app.use(express.json());

  // API
  app.use('/api', apiRouter);
  app.use('/api', notFound); // unknown /api/* -> JSON 404

  // Built React app (after `npm run build` in frontend/). Static assets first,
  // then an SPA fallback to index.html for any non-API path.
  app.use(express.static(config.distDir));
  app.get(/^\/(?!api).*/, (req, res, next) =>
    res.sendFile(join(config.distDir, 'index.html'), (err) => err && next()),
  );

  app.use(errorHandler);
  return app;
}

export default createApp;
