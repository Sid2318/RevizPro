import { exercises } from '../models/systemDesign.model.js';

export const get = (req, res) => res.json(exercises);
