import { Router } from 'express';
import * as exercises from '../controllers/exercises.controller.js';

const router = Router();
router.get('/', exercises.get);

export default router;
