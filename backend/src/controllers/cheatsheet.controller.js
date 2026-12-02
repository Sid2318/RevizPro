import { cheatsheet } from '../models/systemDesign.model.js';

export const get = (req, res) => res.json(cheatsheet);
