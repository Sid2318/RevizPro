import { Router } from 'express';
import * as quiz from '../controllers/quiz.controller.js';

const router = Router();
router.get('/', quiz.list);
router.post('/check', quiz.check);

export default router;
