import { Router } from 'express';
import * as subjects from '../controllers/subjects.controller.js';

const router = Router();
router.get('/', subjects.list);
router.get('/:sid', subjects.get);
router.get('/:sid/topics/:tid', subjects.getTopic);
router.get('/:sid/cheatsheet', subjects.cheatsheet);
router.get('/:sid/quiz', subjects.quiz);
router.post('/:sid/quiz/check', subjects.check);

export default router;
