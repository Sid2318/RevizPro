import { Router } from 'express';
import * as cheatsheet from '../controllers/cheatsheet.controller.js';

const router = Router();
router.get('/', cheatsheet.get);

export default router;
