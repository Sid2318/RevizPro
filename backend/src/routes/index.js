import { Router } from 'express';
import topics from './topics.routes.js';
import cases from './cases.routes.js';
import exercises from './exercises.routes.js';
import cheatsheet from './cheatsheet.routes.js';
import quiz from './quiz.routes.js';
import subjects from './subjects.routes.js';
import oa from './oa.routes.js';

// Aggregates every resource router. Mounted at /api by the app.
const api = Router();
api.use('/topics', topics);
api.use('/cases', cases);
api.use('/exercises', exercises);
api.use('/cheatsheet', cheatsheet);
api.use('/quiz', quiz);
api.use('/subjects', subjects);
api.use('/oa', oa);

export default api;
