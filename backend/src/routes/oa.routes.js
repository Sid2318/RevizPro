import { Router } from 'express';
import * as oa from '../controllers/oa.controller.js';

const router = Router();
router.get('/', oa.list);
router.get('/:mid', oa.get);

export default router;
