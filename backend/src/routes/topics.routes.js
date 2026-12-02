import { Router } from 'express';
import * as topics from '../controllers/topics.controller.js';

const router = Router();
router.get('/', topics.list);
router.get('/:id', topics.get);

export default router;
