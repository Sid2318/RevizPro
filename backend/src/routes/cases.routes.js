import { Router } from 'express';
import * as cases from '../controllers/cases.controller.js';

const router = Router();
router.get('/', cases.list);
router.get('/:id', cases.get);

export default router;
